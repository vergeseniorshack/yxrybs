"""Quant Drill: a keyboard-friendly, offline desktop trainer."""
import argparse
import ctypes
from datetime import datetime
import os
from pathlib import Path
import random
import sqlite3
import statistics
import sys
import time
import tkinter as tk
from tkinter import ttk, messagebox

from engine import TRACKS, LEVELS, NAMES, QuestionStream
from model import Attempt, Session, Store, expanded_database

BG = '#F3F5F8'
WHITE = '#FFFFFF'
INK = '#172339'
MUTED = '#5C6B80'
BLUE = '#245BD5'
PALE = '#EAF0FF'
GREEN = '#167457'
RED = '#AE4437'


class App(tk.Tk):
    def __init__(self, data_dir=None):
        super().__init__()
        self.title('Quant Drill')
        icon=Path(getattr(sys,'_MEIPASS',Path(__file__).parent))/'app.ico'
        if icon.exists():
            try: self.iconbitmap(str(icon))
            except tk.TclError: pass
        self.geometry('1080x810')
        self.minsize(880,720)
        self.configure(bg=BG)
        self.option_add('*Font', ('Segoe UI',11))
        self.data_dir=Path(data_dir or Path(os.environ.get('LOCALAPPDATA', str(Path.home()))) / 'QuantDrill')
        self.store=Store(expanded_database(self.data_dir))
        self.settings=self.store.get_settings()
        self.session=None; self.attempt=None; self.timer_id=None; self.session_id=None
        self.review_queue=[]; self.review_cursor=0; self.page=''; self.stream=None
        self.solution_window=None; self.solution_visible=False
        self.bind('<Return>',self.enter)
        self.bind('<KP_Enter>',self.enter)
        self.bind('<Alt-h>',lambda e:self.show_solution())
        self.bind('<Alt-s>',lambda e:self.skip())
        self.protocol('WM_DELETE_WINDOW',self.close_app)
        style=ttk.Style(self)
        style.theme_use('clam')
        style.configure('TCombobox',padding=7,font=('Segoe UI',11),fieldbackground=WHITE)
        style.configure('TEntry',padding=8,font=('Segoe UI',16),fieldbackground=WHITE)
        style.configure('Treeview',font=('Segoe UI',10),rowheight=30,background=WHITE,fieldbackground=WHITE,foreground=INK)
        style.configure('Treeview.Heading',font=('Segoe UI Semibold',10),background='#E7ECF3',foreground=INK,padding=8)
        style.map('Treeview',background=[('selected',BLUE)],foreground=[('selected',WHITE)])
        style.configure('TNotebook',background=BG,borderwidth=0)
        style.configure('TNotebook.Tab',font=('Segoe UI',11),padding=(18,10))
        style.configure('Horizontal.TProgressbar',background=BLUE,troughcolor='#E0E6EF',borderwidth=0)
        self.header=tk.Frame(self,bg=INK,height=72)
        self.header.pack(fill='x'); self.header.pack_propagate(False)
        tk.Label(self.header,text='Q /',font=('Segoe UI',23,'bold'),bg=INK,fg='#8CAFFF').pack(side='left',padx=(28,12))
        tk.Label(self.header,text='QUANT DRILL',font=('Segoe UI',14,'bold'),bg=INK,fg=WHITE).pack(side='left')
        self.nav=tk.Frame(self.header,bg=INK); self.nav.pack(side='right',padx=20)
        self.button(self.nav,'Practice',self.home,nav=True).pack(side='left',padx=3)
        self.button(self.nav,'Review mistakes',self.start_review,nav=True).pack(side='left',padx=3)
        self.button(self.nav,'Progress',self.progress,nav=True).pack(side='left',padx=3)
        tk.Label(self,text='OFFLINE  /  PRIVATE  /  BUILT FOR DELIBERATE PRACTICE',bg=BG,fg=MUTED,font=('Segoe UI',9)).pack(side='bottom',pady=(0,12))
        self.body=tk.Frame(self,bg=BG); self.body.pack(fill='both',expand=True,padx=28,pady=(22,12))
        self.home()

    def button(self,parent,text,command,primary=False,nav=False):
        bg=BLUE if primary else INK if nav else '#E5EAF2'
        fg=WHITE if primary or nav else INK
        return tk.Button(parent,text=text,command=command,bg=bg,fg=fg,
                         activebackground='#3469DE' if primary else '#D6DFED',
                         activeforeground=WHITE if primary else INK,relief='flat',borderwidth=0,
                         cursor='hand2',padx=16,pady=10,font=('Segoe UI Semibold',10),takefocus=True)

    def label(self,parent,text,size=11,bold=False,color=INK,**kwargs):
        return tk.Label(parent,text=text,font=('Segoe UI Semibold' if bold else 'Segoe UI',size),
                        bg=parent.cget('bg'),fg=color,anchor='w',justify='left',**kwargs)

    def clear(self,page):
        self.close_solution_window()
        if self.timer_id:
            self.after_cancel(self.timer_id); self.timer_id=None
        for child in self.body.winfo_children(): child.destroy()
        self.page=page

    def leave_drill(self):
        if self.page=='drill' and self.session and not self.session.ended:
            if not messagebox.askyesno('Finish this session?','Save your work and finish the current session?',parent=self):
                return False
            self.finish(render=False)
        return True

    def home(self):
        if not self.leave_drill(): return
        self.clear('home')
        self.label(self.body,'Make numbers feel familiar.',27,True).pack(anchor='w')
        self.label(self.body,'Build fluency with fresh problems, clear solutions, and focused repetition.',12,color=MUTED).pack(anchor='w',pady=(7,20))
        cards=tk.Frame(self.body,bg=BG); cards.pack(fill='x')
        descriptions=[('01  CALCULATION SPEED','Arithmetic, decimals, fractions,\npercentages, and near-base products.'),
                      ('02  NUMBER SENSE','Conversions, factors, estimation,\nand useful numerical structure.'),
                      ('03  QUANT REASONING','Expected value, probability,\nweighted means, and sensitivity.')]
        for i,(title,desc) in enumerate(descriptions):
            cards.columnconfigure(i,weight=1,uniform='cards')
            card=tk.Frame(cards,bg=WHITE,padx=16,pady=16)
            card.grid(row=0,column=i,sticky='nsew',padx=(0,12) if i<2 else 0)
            self.label(card,title,10,True,BLUE).pack(anchor='w')
            self.label(card,desc,10,color=MUTED).pack(anchor='w',pady=(9,0))
        panel=tk.Frame(self.body,bg=WHITE,padx=24,pady=20); panel.pack(fill='x',pady=(20,0))
        self.label(panel,'YOUR SESSION',11,True).grid(row=0,column=0,columnspan=3,sticky='w',pady=(0,14))
        track=self.settings.get('track','Mixed practice')
        if track not in ('Mixed practice',*TRACKS): track='Mixed practice'
        level=self.settings.get('level','Foundation')
        if level not in LEVELS: level='Foundation'
        mode=self.settings.get('mode','Practice')
        if mode not in ('Practice','Timed sprint'): mode='Practice'
        self.track_var=tk.StringVar(value=track); self.level_var=tk.StringVar(value=level)
        self.mode_var=tk.StringVar(value=mode); self.skill_var=tk.StringVar(value='All skills')
        minutes=str(self.settings.get('minutes',2)); minutes=minutes if minutes in ('2','5','10') else '2'
        self.minutes_var=tk.StringVar(value=minutes)
        for col in range(3): panel.columnconfigure(col,weight=1,uniform='inputs')
        self.track_box=self.field(panel,'Track',self.track_var,('Mixed practice',*TRACKS),1,0)
        self.level_box=self.field(panel,'Difficulty',self.level_var,LEVELS,1,1)
        self.mode_box=self.field(panel,'Mode',self.mode_var,('Practice','Timed sprint'),1,2)
        self.skill_box=self.field(panel,'Focus on a skill',self.skill_var,('All skills',),3,0)
        self.minutes_box=self.field(panel,'Sprint minutes',self.minutes_var,('2','5','10'),3,1)
        self.track_box.bind('<<ComboboxSelected>>',lambda e:self.update_skills())
        self.mode_box.bind('<<ComboboxSelected>>',lambda e:self.update_mode())
        self.update_skills()
        saved=self.settings.get('skill','All skills')
        if saved in self.skill_box['values']: self.skill_var.set(saved)
        self.update_mode()
        self.help_label=self.label(panel,'',10,color=MUTED,wraplength=850)
        self.help_label.grid(row=5,column=0,columnspan=3,sticky='w',pady=(16,0))
        self.level_box.bind('<<ComboboxSelected>>',lambda e:self.update_level())
        self.update_level()
        actions=tk.Frame(self.body,bg=BG); actions.pack(fill='x',pady=(18,0))
        self.button(actions,'Start session  →',self.start,primary=True).pack(side='left')
        pending=len(self.store.review(limit=10000))
        self.label(actions,f'{pending} question{"s" if pending!=1 else ""} waiting for review',10,color=MUTED).pack(side='left',padx=18)
        self.label(self.body,'Practice: 20 questions, no countdown.  Sprint: solve until time runs out.\nSolutions are always available. Assisted answers are tracked separately.',10,color=MUTED).pack(anchor='w',pady=(16,0))

    def field(self,parent,title,var,values,row,col):
        self.label(parent,title,10,color=MUTED).grid(row=row,column=col,sticky='w',padx=(0,14))
        box=ttk.Combobox(parent,textvariable=var,values=values,state='readonly',width=22)
        box.grid(row=row+1,column=col,sticky='ew',padx=(0,14),pady=(5,14))
        return box

    def update_skills(self):
        track=self.track_var.get()
        families=sum(TRACKS.values(),()) if track=='Mixed practice' else TRACKS[track]
        self.skill_box.configure(values=('All skills',*[NAMES[f] for f in families]))
        self.skill_var.set('All skills')

    def update_mode(self):
        self.minutes_box.configure(state='readonly' if self.mode_var.get()=='Timed sprint' else 'disabled')

    def update_level(self):
        tips={'Foundation':'Foundation • Direct relationships, friendly numbers, and one main idea per question.',
              'Fluent':'Fluent • Larger numbers, useful transformations, and short chains of reasoning.',
              'Challenge':'Challenge • Less convenient values, combined steps, and tighter rounding targets.'}
        self.help_label.configure(text=tips[self.level_var.get()])

    def start(self):
        self.settings=dict(track=self.track_var.get(),level=self.level_var.get(),mode=self.mode_var.get(),
                           minutes=int(self.minutes_var.get()),skill=self.skill_var.get())
        self.store.set_settings(self.settings)
        self.stream=QuestionStream(self.settings['track'],self.settings['level'],self.settings['skill'])
        self.review_queue=[]; self.review_cursor=0
        self.session=Session(self.settings['mode'],self.settings['minutes'])
        self.session_id=self.store.start(self.session.mode,self.settings['track'],self.settings['level'])
        self.drill_screen(); self.load_question()

    def start_review(self):
        if not self.leave_drill(): return
        queue=self.store.review()
        if not queue:
            messagebox.showinfo('Review mistakes','No pending questions. Missed, skipped, and revealed questions will appear here.',parent=self)
            return
        self.review_queue=queue; self.review_cursor=0
        self.session=Session('Review',count=len(queue))
        self.session_id=self.store.start('Review','Saved questions','Original difficulty')
        self.drill_screen(); self.load_question()

    def drill_screen(self):
        self.clear('drill')
        bottom=tk.Frame(self.body,bg=BG); bottom.pack(side='bottom',fill='x')
        self.full_solution_button=self.button(bottom,'Read full solution',self.open_solution)
        self.full_solution_button.pack(side='left'); self.full_solution_button.configure(state='disabled')
        self.button(bottom,'Finish session',self.finish_clicked).pack(side='right')
        top=tk.Frame(self.body,bg=BG); top.pack(fill='x')
        self.position_label=self.label(top,'',12,True); self.position_label.pack(side='left')
        self.time_label=self.label(top,'',13,True,BLUE); self.time_label.pack(side='right')
        self.bar=ttk.Progressbar(self.body,mode='determinate',maximum=100)
        self.bar.pack(fill='x',pady=(12,17))
        self.card=tk.Frame(self.body,bg=WHITE,padx=24,pady=18); self.card.pack(fill='x')
        self.skill_label=self.label(self.card,'',10,True,BLUE); self.skill_label.pack(anchor='w')
        self.question_label=self.label(self.card,'',21,True,wraplength=900)
        self.question_label.pack(fill='x',pady=(13,12))
        self.instruction_label=self.label(self.card,'',10,color=MUTED,wraplength=900)
        self.instruction_label.pack(fill='x')
        self.card.bind('<Configure>',self.wrap_question)
        entry_row=tk.Frame(self.body,bg=BG); entry_row.pack(fill='x',pady=(16,0))
        self.answer_var=tk.StringVar()
        self.answer_entry=ttk.Entry(entry_row,textvariable=self.answer_var,font=('Segoe UI',18))
        self.answer_entry.pack(side='left',fill='x',expand=True,padx=(0,12))
        self.submit_button=self.button(entry_row,'Submit  ↵',self.submit,primary=True); self.submit_button.pack(side='left')
        self.feedback=self.label(self.body,'',11,wraplength=950); self.feedback.pack(fill='x',pady=(8,8))
        actions=tk.Frame(self.body,bg=BG); actions.pack(fill='x')
        self.solution_button=self.button(actions,'Show solution  ·  Alt+H',self.show_solution); self.solution_button.pack(side='left',padx=(0,8))
        self.skip_button=self.button(actions,'Skip  ·  Alt+S',self.skip); self.skip_button.pack(side='left')
        self.next_button=self.button(actions,'Next  →',self.next_question,primary=True); self.next_button.pack(side='right')
        self.next_button.configure(state='disabled')
        self.solution_frame=tk.Frame(self.body,bg=WHITE,padx=14,pady=10)
        self.solution_frame.pack(fill='both',expand=True,pady=(14,12))
        scroll=ttk.Scrollbar(self.solution_frame)
        scroll.pack(side='right',fill='y')
        self.solution_text=tk.Text(self.solution_frame,wrap='word',height=7,relief='flat',borderwidth=0,
                                   font=('Segoe UI',11),bg=WHITE,fg=INK,padx=7,pady=5,
                                   yscrollcommand=scroll.set,spacing1=3,spacing3=5)
        self.solution_text.pack(fill='both',expand=True)
        scroll.configure(command=self.solution_text.yview)

    def wrap_question(self,event):
        width=max(300,event.width-50)
        self.question_label.configure(wraplength=width)
        self.instruction_label.configure(wraplength=width)

    def text_solution(self,text):
        self.solution_text.configure(state='normal')
        self.solution_text.delete('1.0','end'); self.solution_text.insert('1.0',text)
        self.solution_text.configure(state='disabled'); self.solution_text.yview_moveto(0)

    def fill_solution(self,widget,sections):
        widget.configure(state='normal')
        widget.delete('1.0','end')
        widget.tag_configure('heading',font=('Segoe UI Semibold',11),foreground=BLUE,spacing1=12,spacing3=5)
        widget.tag_configure('answer',font=('Segoe UI Semibold',18),foreground=INK,spacing3=10)
        widget.tag_configure('body',spacing1=0,spacing3=5)
        for heading,body in sections:
            widget.insert('end',heading+'\n','heading')
            widget.insert('end',body+'\n\n','answer' if heading=='ANSWER' else 'body')
        widget.configure(state='disabled'); widget.yview_moveto(0)

    def close_solution_window(self):
        if self.solution_window is not None:
            if self.solution_window.winfo_exists(): self.solution_window.destroy()
            self.solution_window=None

    def open_solution(self):
        if self.page!='drill' or not self.solution_visible: return
        if self.solution_window is not None and self.solution_window.winfo_exists():
            self.solution_window.lift(); return
        q=self.attempt.question
        window=tk.Toplevel(self); self.solution_window=window
        window.title('Worked solution — '+NAMES[q.family])
        window.geometry('900x760'); window.minsize(580,420); window.configure(bg=BG)
        window.transient(self)
        window.protocol('WM_DELETE_WINDOW',self.close_solution_window)
        window.bind('<Escape>',lambda event:self.close_solution_window())
        title=self.label(window,q.prompt,14,True,wraplength=820)
        title.pack(fill='x',padx=24,pady=(20,12))
        window.bind('<Configure>',lambda event:title.configure(wraplength=max(400,event.width-48)) if event.widget is window else None)
        self.button(window,'Close  ·  Esc',self.close_solution_window).pack(side='bottom',anchor='e',padx=24,pady=12)
        frame=tk.Frame(window,bg=WHITE,padx=12,pady=10); frame.pack(fill='both',expand=True,padx=24)
        scroll=ttk.Scrollbar(frame); scroll.pack(side='right',fill='y')
        self.full_solution_text=tk.Text(frame,wrap='word',font=('Segoe UI',12),bg=WHITE,fg=INK,
                                       relief='flat',padx=10,pady=6,yscrollcommand=scroll.set)
        self.full_solution_text.pack(fill='both',expand=True); scroll.configure(command=self.full_solution_text.yview)
        self.fill_solution(self.full_solution_text,q.solution_sections)
        self.full_solution_text.focus_set()

    def load_question(self):
        self.close_solution_window(); self.solution_visible=False
        self.full_solution_button.configure(state='disabled')
        if self.session.complete(): self.finish(); return
        review_id=None
        if self.session.mode=='Review':
            review_id,q=self.review_queue[self.review_cursor]; self.review_cursor+=1
        else: q=self.stream.next()
        self.attempt=Attempt(q,self.session.clock(),review_id=review_id)
        number=len(self.session.records)+1
        suffix=f' / {self.session.target}' if self.session.mode!='Timed sprint' else ''
        self.position_label.configure(text=f'{self.session.mode}  •  Question {number}{suffix}')
        self.skill_label.configure(text=f'{q.track.upper()}  /  {q.level.upper()}  /  {NAMES[q.family]}')
        self.question_label.configure(text=q.prompt,font=('Segoe UI Semibold',19 if len(q.prompt)>100 else 25))
        self.instruction_label.configure(text=q.instruction)
        self.answer_var.set(''); self.feedback.configure(text='Enter your answer, or reveal the worked method.',fg=MUTED)
        self.answer_entry.configure(state='normal'); self.submit_button.configure(state='normal')
        self.solution_button.configure(state='normal'); self.skip_button.configure(state='normal'); self.next_button.configure(state='disabled')
        self.text_solution('Your worked solution will appear here.\n\nAlt+H reveals the answer and method. Revealing before solving marks this question as assisted.')
        self.answer_entry.focus_set()
        if self.timer_id: self.after_cancel(self.timer_id); self.timer_id=None
        self.tick()

    def tick(self):
        self.timer_id=None
        if self.page!='drill' or self.session.ended: return
        elapsed=max(0,int(self.session.clock()-self.session.started))
        if self.session.mode=='Timed sprint':
            if self.session.expired(): self.finish(expired=True); return
            left=int(self.session.remaining()+0.999)
            self.time_label.configure(text=f'{left//60:02d}:{left%60:02d} left',fg=RED if left<=20 else BLUE)
            self.bar['value']=100*(1-self.session.remaining()/(self.session.minutes*60))
        else:
            self.time_label.configure(text=f'{elapsed//60:02d}:{elapsed%60:02d} elapsed')
            self.bar['value']=100*len(self.session.records)/self.session.target
        self.timer_id=self.after(200,self.tick)

    def active(self):
        if self.page!='drill' or not self.session or self.session.ended: return False
        if self.session.expired(): self.finish(expired=True); return False
        return True

    def enter(self,event=None):
        if self.page=='drill':
            if self.attempt.solved or self.attempt.assisted: self.next_question()
            else: self.submit()
            return 'break'

    def submit(self):
        if not self.active(): return
        result,error=self.attempt.submit(self.answer_var.get(),self.session.clock())
        if result=='invalid':
            self.feedback.configure(text=error+'  This was not counted as an attempt.',fg=RED)
        elif result=='incorrect':
            self.feedback.configure(text='Not quite. Try again, or use Show solution. The first attempt is recorded.',fg=RED)
            self.answer_entry.selection_range(0,'end'); self.answer_entry.focus_set()
        elif result=='correct':
            msg='Correct — first try, unassisted.' if self.attempt.first_correct else 'Correct after retry. First-attempt accuracy is unchanged.'
            if self.attempt.assisted: msg='Correct with help. This question remains assisted.'
            self.feedback.configure(text=msg,fg=GREEN)
            self.answer_entry.configure(state='disabled'); self.submit_button.configure(state='disabled')
            self.skip_button.configure(state='disabled'); self.next_button.configure(state='normal')
            self.next_button.focus_set()

    def show_solution(self):
        if not self.active(): return
        self.attempt.reveal()
        self.solution_visible=True
        self.fill_solution(self.solution_text,self.attempt.question.solution_sections)
        self.full_solution_button.configure(state='normal')
        self.solution_button.configure(state='disabled'); self.next_button.configure(state='normal')
        if not self.attempt.solved:
            self.feedback.configure(text='Solution revealed — recorded as assisted. Read the method, then press Enter for the next question.',fg=MUTED)
            self.answer_entry.configure(state='disabled'); self.submit_button.configure(state='disabled'); self.skip_button.configure(state='disabled')
        self.next_button.focus_set()

    def save_current(self,status):
        if not self.attempt or self.attempt.finalized: return
        rec=self.attempt.record(self.session.clock(),status)
        try:
            self.store.save_attempt(self.session_id,rec)
        except sqlite3.Error:
            self.attempt.finalized=False
            raise
        self.session.records.append(rec)

    def next_question(self):
        if not self.active(): return
        if not (self.attempt.solved or self.attempt.assisted): return
        self.save_current('solved' if self.attempt.solved else 'revealed')
        self.load_question()

    def skip(self):
        if not self.active() or self.attempt.solved or self.attempt.assisted: return
        self.save_current('skipped'); self.load_question()

    def finish_clicked(self):
        if self.page=='drill' and messagebox.askyesno('Finish session?','Save this session and see your results?',parent=self): self.finish()

    def finish(self,expired=False,render=True):
        if not self.session or self.session.ended: return
        if self.attempt and not self.attempt.finalized:
            status='solved' if self.attempt.solved else 'revealed' if self.attempt.assisted else 'expired' if expired else 'unfinished'
            self.save_current(status)
        self.session.ended=True; self.store.finish(self.session_id)
        if self.timer_id: self.after_cancel(self.timer_id); self.timer_id=None
        if render: self.results(expired)

    def results(self,expired=False):
        self.clear('results'); s=self.session.summary()
        self.label(self.body,'Time’s up.' if expired else 'Session complete.',27,True).pack(anchor='w')
        self.label(self.body,'Keep what worked. Revisit what slowed you down.',12,color=MUTED).pack(anchor='w',pady=(5,20))
        row=tk.Frame(self.body,bg=BG); row.pack(fill='x')
        metrics=[('FIRST-TRY ACCURACY',f'{s["accuracy"]:.0f}%' if s['accuracy'] is not None else '—'),
                 ('CLEAN ANSWERS',str(s['clean'])),('MEDIAN CLEAN TIME',f'{s["median"]:.1f}s' if s['median'] is not None else '—'),
                 ('SOLUTIONS USED',str(s['assisted']))]
        for i,(name,value) in enumerate(metrics):
            row.columnconfigure(i,weight=1,uniform='metric')
            card=tk.Frame(row,bg=WHITE,padx=14,pady=16); card.grid(row=0,column=i,sticky='nsew',padx=(0,10) if i<3 else 0)
            self.label(card,name,9,True,MUTED).pack(anchor='w'); self.label(card,value,26,True,BLUE).pack(anchor='w',pady=(8,0))
        explanation=f'{s["submitted"]} questions with submitted answers • {s["retry"]} solved after retry • {s["skipped"]} skipped\nAccuracy = unassisted first-try successes / questions with a submitted answer. Reveals and skips without a submission are reported separately.\nClean time uses only unassisted first-try successes; it includes reading time.'
        self.label(self.body,explanation,10,color=MUTED,wraplength=960).pack(fill='x',pady=(14,14))
        cols=('skill','outcome','answer')
        frame=tk.Frame(self.body,bg=WHITE); frame.pack(fill='both',expand=True)
        tree=ttk.Treeview(frame,columns=cols,show='headings',height=8)
        for col,title,width in [('skill','Skill',300),('outcome','Result',200),('answer','Correct answer',200)]:
            tree.heading(col,text=title); tree.column(col,width=width,minwidth=100)
        scroll=ttk.Scrollbar(frame,orient='vertical',command=tree.yview); tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right',fill='y'); tree.pack(fill='both',expand=True)
        from engine import Question
        for rec in self.session.records:
            q=Question.loads(rec['question'])
            outcome='Assisted' if rec['assisted'] else 'First try' if rec['first_correct'] else 'After retry' if rec['solved'] else rec['status'].title()
            tree.insert('','end',values=(NAMES[q.family],outcome,q.display_answer))
        actions=tk.Frame(self.body,bg=BG); actions.pack(fill='x',pady=(18,0))
        self.button(actions,'Continue with fresh questions',self.continue_session,primary=True).pack(side='left')
        self.button(actions,'Review mistakes',self.start_review).pack(side='left',padx=10)
        self.button(actions,'Change session',self.home).pack(side='right')

    def continue_session(self):
        # Review stays explicit; fresh practice uses the last chosen settings.
        self.home(); self.start()

    def progress(self):
        if not self.leave_drill(): return
        self.clear('progress')
        self.label(self.body,'Your progress',27,True).pack(anchor='w')
        self.label(self.body,'Compare the same skill and difficulty. Review sessions are excluded from skill benchmarks.',11,color=MUTED).pack(anchor='w',pady=(7,15))
        notebook=ttk.Notebook(self.body); notebook.pack(fill='both',expand=True)
        skill_frame=ttk.Frame(notebook); history_frame=ttk.Frame(notebook)
        notebook.add(skill_frame,text='Skills'); notebook.add(history_frame,text='Recent sessions')
        columns=('skill','level','seen','accuracy','median','assisted')
        tree=self.table(skill_frame,columns,('Skill','Difficulty','Seen','First try','Clean median','Reveals'),(300,120,65,90,110,75))
        for (family,level),g in sorted(self.store.progress().items()):
            accuracy=f'{100*g["clean"]/g["submitted"]:.0f}%' if g['submitted'] else '—'
            median=f'{statistics.median(g["times"]):.1f}s' if g['times'] else '—'
            tree.insert('','end',values=(NAMES[family],level,g['seen'],accuracy,median,g['assisted']))
        hist=self.table(history_frame,('date','mode','track','level','seen','clean','help'),
                        ('Started','Mode','Track','Difficulty','Seen','Clean','Reveals'),(150,110,180,140,60,60,65))
        for date,mode,track,level,seen,clean,help_count in self.store.history():
            date=datetime.fromisoformat(date).astimezone().strftime('%d %b %Y %H:%M')
            hist.insert('','end',values=(date,mode,track,level,seen,clean,help_count))
        self.label(self.body,'First try = unassisted first-try successes / submitted questions. Clean median includes reading time.\nProgress is saved only on this computer. A first-try review clears that original question from the review queue.',10,color=MUTED,wraplength=950).pack(fill='x',pady=(12,0))
        self.button(self.body,'Start another session',self.home,primary=True).pack(anchor='w',pady=(14,0))

    def table(self,parent,columns,titles,widths):
        tree=ttk.Treeview(parent,columns=columns,show='headings')
        for col,title,width in zip(columns,titles,widths):
            tree.heading(col,text=title); tree.column(col,width=width,minwidth=45,stretch=col==columns[0])
        scroll=ttk.Scrollbar(parent,orient='vertical',command=tree.yview); scroll.pack(side='right',fill='y')
        tree.configure(yscrollcommand=scroll.set); tree.pack(fill='both',expand=True)
        return tree

    def close_app(self):
        if self.page=='drill' and self.session and not self.session.ended: self.finish(render=False)
        self.store.close(); self.destroy()

    def report_callback_exception(self,exc,val,tb):
        import traceback
        try:
            with (self.data_dir/'error.log').open('a',encoding='utf-8') as out:
                traceback.print_exception(exc,val,tb,file=out)
        except OSError: pass
        messagebox.showerror('Quant Drill',f'An error occurred: {val}\n\nYour previously saved progress is preserved. Details are in the local error.log.',parent=self)


def main():
    parser=argparse.ArgumentParser(description='Quant Drill offline desktop trainer')
    parser.add_argument('--data-dir',type=Path,help='Override the progress directory (for portable use or testing)')
    args=parser.parse_args()
    if os.name=='nt':
        try: ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError,OSError): pass
    try:
        app=App(args.data_dir)
    except (OSError,sqlite3.Error) as e:
        root=tk.Tk(); root.withdraw()
        messagebox.showerror('Cannot open local progress',f'Quant Drill could not open its data folder.\n{e}\n\nCheck folder access or launch with --data-dir pointing to a writable folder.')
        root.destroy(); return
    app.mainloop()


if __name__=='__main__': main()
