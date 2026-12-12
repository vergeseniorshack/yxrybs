"""Session state and local persistence, independent of the UI."""
from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
import statistics
import time
import tempfile
from engine import Question


def expanded_database(directory):
    """Seed source-edition history once, without changing the original EXE's DB."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    target = directory/'progress-expanded.sqlite3'
    original = directory/'progress.sqlite3'
    if target.exists() or not original.exists():
        return target
    # SQLite backup gives a consistent snapshot even if the old app is open.
    # Publish only a completed backup; a failed import never leaves a partial DB.
    with tempfile.NamedTemporaryFile(dir=directory, prefix='progress-import-', suffix='.sqlite3', delete=False) as temp:
        staging = Path(temp.name)
    try:
        source = sqlite3.connect(original.resolve().as_uri()+'?mode=ro', uri=True)
        try:
            destination = sqlite3.connect(staging)
            try:
                source.backup(destination)
            finally:
                destination.close()
        finally:
            source.close()
        # Windows rename refuses to overwrite an existing destination, including
        # one created by a second app instance during this first-launch import.
        if not target.exists():
            try:
                staging.rename(target)
            except FileExistsError:
                pass
    finally:
        staging.unlink(missing_ok=True)
    return target


@dataclass
class Attempt:
    question: Question
    started: float
    tries: int = 0
    first_correct: bool = False
    assisted: bool = False
    solved: bool = False
    first_seconds: float | None = None
    last_answer: str = ''
    finalized: bool = False
    review_id: int | None = None

    def submit(self, answer, now):
        if self.finalized or self.solved:
            return 'closed', ''
        correct, error = self.question.check(answer)
        if error: return 'invalid', error
        self.tries += 1
        self.last_answer = answer
        if self.tries == 1:
            self.first_correct = correct and not self.assisted
            self.first_seconds = max(0, now-self.started)
        self.solved = correct
        return ('correct' if correct else 'incorrect'), ''

    def reveal(self):
        if not self.solved and not self.finalized:
            self.assisted = True

    def record(self, now, status):
        if self.finalized: raise ValueError('Attempt already saved')
        self.finalized = True
        return dict(question=self.question.dumps(), family=self.question.family,
                    level=self.question.level, tries=self.tries, first_correct=int(self.first_correct),
                    assisted=int(self.assisted), solved=int(self.solved),
                    first_seconds=self.first_seconds, seconds=max(0,now-self.started),
                    answer=self.last_answer, status=status, review_id=self.review_id)


class Session:
    def __init__(self, mode='Practice', minutes=2, count=20, clock=time.monotonic):
        self.clock=clock; self.mode=mode; self.minutes=minutes; self.target=count
        self.started=clock(); self.records=[]; self.ended=False

    def remaining(self):
        return max(0,self.minutes*60-(self.clock()-self.started))

    def expired(self):
        return self.mode=='Timed sprint' and self.remaining()<=0

    def complete(self):
        return self.expired() or (self.mode!='Timed sprint' and len(self.records)>=self.target)

    def summary(self):
        submitted=[x for x in self.records if x['tries']]
        clean=[x for x in self.records if x['first_correct'] and not x['assisted']]
        times=[x['first_seconds'] for x in clean if x['first_seconds'] is not None]
        return dict(total=len(self.records), submitted=len(submitted), clean=len(clean),
                    accuracy=(len(clean)/len(submitted)*100 if submitted else None),
                    assisted=sum(x['assisted'] for x in self.records),
                    retry=sum(x['solved'] and not x['first_correct'] and not x['assisted'] for x in self.records),
                    median=statistics.median(times) if times else None,
                    skipped=sum(x['status']=='skipped' for x in self.records))


class Store:
    def __init__(self, path):
        path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(path)
        self.db.execute('PRAGMA busy_timeout=3000')
        self.db.executescript('''
        CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS sessions (
          id INTEGER PRIMARY KEY, started TEXT NOT NULL, ended TEXT,
          mode TEXT NOT NULL, track TEXT NOT NULL, level TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS attempts (
          id INTEGER PRIMARY KEY, session_id INTEGER NOT NULL, question TEXT NOT NULL,
          family TEXT NOT NULL, level TEXT NOT NULL, tries INTEGER NOT NULL,
          first_correct INTEGER NOT NULL, assisted INTEGER NOT NULL, solved INTEGER NOT NULL,
          first_seconds REAL, seconds REAL NOT NULL, answer TEXT, status TEXT,
          review_id INTEGER, resolved INTEGER NOT NULL DEFAULT 0);
        ''')
        self.db.commit()

    def get_settings(self):
        return {k:json.loads(v) for k,v in self.db.execute('SELECT key,value FROM settings')}

    def set_settings(self, values):
        with self.db:
            self.db.executemany('INSERT OR REPLACE INTO settings VALUES (?,?)',[(k,json.dumps(v)) for k,v in values.items()])

    def start(self,mode,track,level):
        with self.db:
            return self.db.execute('INSERT INTO sessions(started,mode,track,level) VALUES (?,?,?,?)',
                (datetime.now(timezone.utc).isoformat(),mode,track,level)).lastrowid

    def finish(self,session_id):
        with self.db:
            self.db.execute('UPDATE sessions SET ended=? WHERE id=?',(datetime.now(timezone.utc).isoformat(),session_id))

    def save_attempt(self, session_id, rec):
        keys=('question','family','level','tries','first_correct','assisted','solved','first_seconds','seconds','answer','status','review_id')
        with self.db:
            rowid=self.db.execute(f'INSERT INTO attempts(session_id,{",".join(keys)}) VALUES ({",".join("?" for _ in range(len(keys)+1))})',
                (session_id,)+tuple(rec[k] for k in keys)).lastrowid
            if rec['review_id'] and rec['first_correct'] and not rec['assisted']:
                self.db.execute('UPDATE attempts SET resolved=1 WHERE id=?',(rec['review_id'],))
        return rowid

    def review(self,limit=20):
        # Only original misses enter the queue: failed reviews leave the original pending.
        return [(i,Question.loads(q)) for i,q in self.db.execute('''
          SELECT id,question FROM attempts WHERE resolved=0 AND review_id IS NULL
          AND (first_correct=0 OR assisted=1) ORDER BY id LIMIT ?''',(limit,))]

    def progress(self):
        rows=self.db.execute('''SELECT family,attempts.level,tries,first_correct,assisted,first_seconds
          FROM attempts JOIN sessions ON sessions.id=attempts.session_id
          WHERE sessions.mode != 'Review' ''').fetchall()
        groups={}
        for family,level,tries,first,assisted,seconds in rows:
            g=groups.setdefault((family,level),dict(seen=0,submitted=0,clean=0,assisted=0,times=[]))
            g['seen']+=1; g['submitted']+=int(tries>0); g['clean']+=int(first and not assisted); g['assisted']+=assisted
            if first and not assisted and seconds is not None: g['times'].append(seconds)
        return groups

    def history(self):
        return self.db.execute('''SELECT started,mode,track,sessions.level,COUNT(attempts.id),
             COALESCE(SUM(first_correct),0),COALESCE(SUM(assisted),0)
          FROM sessions LEFT JOIN attempts ON sessions.id=attempts.session_id
          GROUP BY sessions.id ORDER BY sessions.id DESC LIMIT 30''').fetchall()

    def close(self): self.db.close()
