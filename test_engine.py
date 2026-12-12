# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
import math
import itertools
import json
from decimal import Decimal
from fractions import Fraction as F
import random
import tempfile
from pathlib import Path
import unittest

from engine import TRACKS, LEVELS, Question, QuestionStream, generate, rounded, factors, is_prime, decimal
from model import Attempt, Session, Store, expanded_database
from extra_questions import EXTRA_NAMES
from teaching import CONCEPTS, concept_for, percent_change_details


def independent_answer(q):
    """Recompute from operands, using alternate forms where appropriate."""
    d=q.data; f=q.family
    if f=='addition': return F(sum(d['nums']))
    if f=='subtraction': return F(d['a']-d['b'])
    if f in ('multiplication','squares'): return F(d['a']*d['b'])
    if f=='division': return F(d['a'])/d['b']
    if f=='decimals': return F(d['a'])/F(d['b']) if d['divide'] else F(d['a'])*F(d['b'])
    if f=='fractions':
        a,b=F(d['a']),F(d['b'])
        return a+b if d['op']=='+' else a-b if d['op']=='−' else a*b if d['op']=='×' else a/b
    if f=='percentages': return F(d['p'])*F(d['x'],100)
    if f=='conversions': return F(d['a'])*(100 if d['mode']=='percent' else 1)
    if f=='comparison':
        a,b=F(d['a']),F(d['b']); return '<' if a<b else '>' if a>b else '='
    if f=='divisibility': return 'yes' if d['n']%d['d']==0 else 'no'
    if f=='primes':
        if q.kind=='factorization': return d['n']
        prime=all(d['n']%i for i in range(2,d['n']))
        return 'yes' if prime else 'no'
    if f=='cancellation': return F(d['a']*d['b'],d['c'])
    if f=='quotients': return F(d['a'],d['b'])
    if f=='roots': return F(d['base'])**d['power'] if 'base' in d else Decimal(d['n']).sqrt()
    if f=='percent_change': return F(100+d['up'])*(100-d['down'])/100-100
    if f=='payoff': return F(d['p'])*(d['win']+d['loss'])-d['loss']-d['fee']
    if f=='break_even': return F(d['loss']+d['fee'],d['win']+d['loss'])
    if f=='weighted': return F(sum([d['a']]*d['w']+[d['b']]*d['v']),d['w']+d['v'])
    if f=='complements':
        p=F(d['p']); n=d['n']
        return sum(F(math.comb(n,i))*p**i*(1-p)**(n-i) for i in range(1,n+1))
    if f=='bayes': return 1/(1+((1-F(d['prior']))/F(d['prior']))*(F(d['pb'])/F(d['pa'])))
    if f=='counting':
        ans=F(1)
        for i in range(d['n']): ans*=F(d['red']-i,d['red']+d['blue']-i)
        return ans
    if f=='sensitivity':
        before=F(1,2); after=before+F(d['pp'])/100
        return (after*d['win']-(1-after)*d['loss'])-(before*d['win']-(1-before)*d['loss'])
    if f=='scaling':
        if d['variant']=='se': return Decimal(d['n']/d['new']).sqrt()
        return F(d['a'])**2*d['variance']
    if f=='friendly_products': return F(sum([d['n']]*d['m']))
    if f=='signed_arithmetic':
        a,b,c=d['a'],d['b'],d['c']
        return F(b-a-c if d['variant']==0 else a-b+c if d['variant']==1 else (c-1)*a-c*b)
    if f=='ratio_splits':
        a,b,c,u=d['a'],d['b'],d['c'],d['unit_value']
        if d['variant']==0: return F(a,a+b)*((a+b)*u)
        if d['variant']==1: return F(a+b,b-a)*((b-a)*u)
        return F(b,a+b+c)*((a+b+c)*u)
    if f=='structured_sums':
        if d['variant']==0: return F(sum(d['start']+i*d['step'] for i in range(d['count'])))
        if d['variant']==1: return F(sum(2*i+1 for i in range(d['start'],d['end']+1)))
        return sum((F(1,i*(i+1)) for i in range(d['start'],d['end']+1)),F(0))
    if f=='reverse_percent':
        value=F(d['final'])
        if d['variant']==0: return value*100/(100-d['p'])
        value=value*100/(100-d['second'])
        return value*100/(100+d['p'])
    if f=='remainders':
        if d['variant']==1:
            value=1
            for _ in range(d['exponent']): value=value*d['base']%10
            return F(value)
        value=d['n'] if d['variant']==0 else d['a']*d['b']+d['c']
        return F(value-(value//d['d'])*d['d'])
    if f=='gcd_lcm':
        if d['variant']==0:
            return F(max(i for i in range(1,min(d['a'],d['b'])+1) if d['a']%i==d['b']%i==0))
        return F(next(i for i in range(max(d['a'],d['b']),d['a']*d['b']+1) if i%d['a']==i%d['b']==0))
    if f=='fraction_gaps':
        a=F(d['a'])
        if d['variant']==2: return min(abs(F(i)-a) for i in range(6))
        return (F(1) if d['variant']==0 else F(1,2))-a
    if f=='rates':
        a,b=F(d['a']),F(d['b'])
        if d['variant']==0: return 1/(1/a+1/b)
        if d['variant']==1: return 2/(1/a+1/b)
        return 1/(1/a-1/b)
    if f=='binomial':
        total=F(0); p=F(d['p'])
        for outcomes in itertools.product((0,1),repeat=d['n']):
            successes=sum(outcomes)
            wanted=successes==d['target'] if d['variant']==0 else successes<=1 if d['variant']==1 else successes>=2
            if wanted: total+=math.prod(p if x else 1-p for x in outcomes)
        return total
    if f=='total_probability':
        # Expand integer shares into equal-size subpopulations.
        population=[]
        for w,p in zip(d['weights'],d['probabilities']): population.extend([F(p)]*w)
        return sum(population)/len(population)*d['count']
    if f=='variance_sums':
        # Realize the specified correlation with a four-point joint distribution.
        # Both signs have mean 0 and variance 1; E[UV] = rho.
        total=F(0)
        for u,v in itertools.product((-1,1),repeat=2):
            probability=(1+F(d['rho'])*u*v)/4
            total+=probability*(d['a']*d['sx']*u+d['b']*d['sy']*v)**2
        return total
    raise AssertionError(f)


class Questions(unittest.TestCase):
    def test_all_families_levels(self):
        families=sum(TRACKS.values(),())
        self.assertEqual(len(families),36)
        self.assertEqual(len(set(families)),len(families))
        for i,family in enumerate(families):
            for level in LEVELS:
                rng=random.Random(100+i)
                for _ in range(150):
                    q=generate(family,level,rng)
                    with self.subTest(family=family,level=level,prompt=q.prompt):
                        oracle=independent_answer(q)
                        if q.kind=='number':
                            if q.places is not None:
                                self.assertEqual(F(q.answer),rounded(oracle,q.places))
                            elif isinstance(oracle,Decimal):
                                self.assertAlmostEqual(float(F(q.answer)),float(oracle),places=12)
                            else: self.assertEqual(F(q.answer),oracle)
                        elif q.kind=='factorization':
                            self.assertEqual(math.prod(map(int,q.answer.split('*'))),oracle)
                        else: self.assertEqual(q.answer,oracle)
                        self.assertEqual(q.check(q.display_answer),(True,''))
                        self.assertEqual(Question.loads(q.dumps()),q)
                        self.assertTrue(q.observation and q.steps and q.condition)
                        self.assertIn('WHY THIS WORKS',q.solution)
                        self.assertIn('COMMON MISTAKE',q.solution)
                        if family in EXTRA_NAMES:
                            self.assertIn('QUICK CHECK',q.solution)
                        if family in ('break_even','complements','bayes','counting','binomial'):
                            self.assertTrue(0<=F(q.answer)<=1)
                        if family=='total_probability':
                            self.assertTrue(0<=F(q.answer)<=q.data['count'])
                        if family=='variance_sums':
                            self.assertGreaterEqual(F(q.answer),0)

    def test_coverage_and_variety(self):
        stream=QuestionStream('Mixed practice','Challenge',seed=12)
        count=sum(map(len,TRACKS.values()))
        first=[stream.next() for _ in range(count)]
        self.assertEqual(len(set(q.family for q in first)),count)
        for family in sum(TRACKS.values(),()):
            rng=random.Random(3)
            self.assertGreater(len({generate(family,'Fluent',rng).prompt for _ in range(30)}),5, family)

    def test_original_saved_questions_remain_readable(self):
        original=generate('fractions',rng=random.Random(4))
        payload=json.loads(original.dumps())
        del payload['pitfall']; del payload['check_tip']
        restored=Question.loads(json.dumps(payload))
        self.assertEqual(restored.answer,original.answer)
        self.assertEqual(restored.check(restored.display_answer),(True,''))
        self.assertIn('COMMON MISTAKE',restored.solution)

    def test_concept_explanations_cover_all_families_and_match_scenarios(self):
        self.assertEqual(set(CONCEPTS),set(sum(TRACKS.values(),())))
        self.assertIn('equal travel times',concept_for('rates',{'variant':1}))
        self.assertIn('nonpositive net rate',concept_for('rates',{'variant':2}))
        self.assertIn('σ²/n',concept_for('scaling',{'variant':'se'}))
        self.assertIn('multiply both sides',concept_for('fractions',{'op':'÷'}))
        self.assertIn('equally sized pieces',concept_for('fractions',{'op':'−'}))
        self.assertIn('modulo 11',concept_for('divisibility',{'d':11}))
        self.assertIn('21b',concept_for('divisibility',{'d':7}))

    def test_saved_percentage_example_teaches_the_changing_base(self):
        q=Question('percent_change','Foundation','A value rises 10%, then falls 20%.','-12',
                   'Multiply the factors.','Multiplier = 1.1 × 0.8.','Successive changes.',
                   unit='percent',data={'up':10,'down':20})
        payload=json.loads(q.dumps())
        payload.pop('pitfall'); payload.pop('check_tip')
        restored=Question.loads(json.dumps(payload))
        sections=dict(restored.solution_sections)
        self.assertIn('1 + 0.1',sections['WHY THIS WORKS'])
        self.assertIn('1 − 0.2 = 0.8',sections['WHY THIS WORKS'])
        self.assertIn('110 × 0.2 = 22',sections['WORK IT THROUGH'])
        self.assertIn('110 − 22 = 88',sections['WORK IT THROUGH'])
        self.assertIn('(88 − 100) / 100 × 100 = -12%',sections['WORK IT THROUGH'])
        self.assertIn('1.1 × 0.8 = 0.88',sections['MENTAL SHORTCUT'])
        self.assertIn('88% − 100% = -12%',sections['MENTAL SHORTCUT'])
        self.assertEqual(restored.check('-12%'),(True,''))
        self.assertEqual(restored.steps,q.steps)
        for up,down in ((25,20),(10,10),(50,10),(7,25)):
            detail=percent_change_details(up,down)
            actual=F(100+up)*(100-down)/100-100
            self.assertIn(f'{decimal(actual)}%',detail['shortcut'])

    def test_new_scenario_coverage(self):
        rng=random.Random(47)
        for family in ('signed_arithmetic','ratio_splits','structured_sums','reverse_percent',
                       'remainders','gcd_lcm','fraction_gaps','rates','binomial','total_probability'):
            scenarios={generate(family,level,rng).data['variant'] for level in LEVELS}
            self.assertEqual(scenarios,{0,1,2},family)
        operations={generate('fractions','Fluent',rng).data['op'] for _ in range(100)}
        self.assertEqual(operations,{'+','−','×','÷'})
        # Exercise power-cycle remainder zero, unequal weights, and covariance signs.
        powers=[generate('remainders','Fluent',rng) for _ in range(100)]
        self.assertTrue(any(q.data['exponent']%4==0 for q in powers))
        correlated=[generate('variance_sums','Challenge',rng) for _ in range(100)]
        self.assertEqual({F(q.data['rho']) for q in correlated},{F(-1,2),F(0),F(1,2)})
        self.assertEqual({q.data['b'] for q in correlated},{-1,1})

    def test_input(self):
        q=Question('addition','Foundation','test','3/8','notice','steps','condition')
        for value in ('3/8','6/16','0.375','.375','37.5%','0.75/2'):
            self.assertEqual(q.check(value),(True,''))
        for value in ('','1/0','NaN','1e100','2+3','__import__("os")','1,000','1/2/3','9'*161):
            self.assertTrue(q.check(value)[1],value)
        self.assertEqual(q.check('0.374'),(False,''))
        q.unit='percent'; q.answer='25/2'
        for value in ('12.5','12.5%','25/2'):
            self.assertEqual(q.check(value),(True,''))
        self.assertFalse(q.check('0.125')[0])
        q.places=2; q.unit='number'; q.answer='33/100'
        self.assertTrue(q.check('0.3300')[0]); self.assertFalse(q.check('1/3')[0])
        self.assertEqual(rounded(F('1.005'),2),F('1.01'))
        self.assertEqual(rounded(F('-1.005'),2),F('-1.01'))

    def test_factorization(self):
        q=Question('primes','Fluent','Factor 12','2*2*3','notice','steps','condition',kind='factorization',data={'n':12})
        for value in ('2*2*3','3 × 2^2','3*2*2'):
            self.assertEqual(q.check(value),(True,''))
        self.assertTrue(q.check('2*6')[1]); self.assertFalse(q.check('2*3')[0])
        self.assertTrue(q.check('2^99')[1]); self.assertTrue(q.check('1*12')[1])


class Scoring(unittest.TestCase):
    def setUp(self): self.q=Question('addition','Foundation','1+1','2','n','s','c')

    def test_retry_does_not_become_first_correct(self):
        a=Attempt(self.q,0)
        self.assertEqual(a.submit('bad',1)[0],'invalid'); self.assertEqual(a.tries,0)
        self.assertEqual(a.submit('3',2)[0],'incorrect')
        self.assertEqual(a.submit('2',4)[0],'correct')
        self.assertFalse(a.first_correct); self.assertEqual(a.first_seconds,2)
        s=Session(); s.records.append(a.record(5,'solved'))
        self.assertIsNone(s.summary()['median']); self.assertEqual(s.summary()['accuracy'],0)

    def test_reveal_is_permanent(self):
        a=Attempt(self.q,0); a.reveal(); a.submit('2',3)
        self.assertTrue(a.assisted); self.assertFalse(a.first_correct)
        a.reveal(); self.assertTrue(a.assisted)
        s=Session(); s.records.append(a.record(4,'solved'))
        self.assertEqual(s.summary()['clean'],0); self.assertEqual(s.summary()['assisted'],1)

    def test_explanation_after_success_is_not_assistance(self):
        a=Attempt(self.q,0); a.submit('2',2); a.reveal()
        self.assertTrue(a.first_correct); self.assertFalse(a.assisted)
        self.assertEqual(a.submit('2',3)[0],'closed')
        s=Session(); s.records.append(a.record(4,'solved'))
        self.assertEqual(s.summary()['median'],2)
        with self.assertRaises(ValueError): a.record(5,'solved')

    def test_sprint_and_practice_completion(self):
        now=[0]; s=Session('Timed sprint',2,clock=lambda:now[0])
        now[0]=119.999; self.assertFalse(s.complete())
        now[0]=120; self.assertTrue(s.expired()); self.assertEqual(s.remaining(),0)
        s=Session('Practice',count=2); s.records=[{},{}]; self.assertTrue(s.complete())

    def test_sqlite_restart_review_and_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'progress.sqlite3'; store=Store(path)
            store.set_settings({'level':'Challenge','minutes':5})
            sid=store.start('Practice','Mixed practice','Foundation')
            a=Attempt(self.q,0); a.submit('3',1); rid=store.save_attempt(sid,a.record(2,'skipped'))
            store.finish(sid); store.close()
            store=Store(path)
            self.assertEqual(store.get_settings()['minutes'],5)
            self.assertEqual(store.review()[0][0],rid)
            self.assertEqual(store.review()[0][1],self.q)
            rsid=store.start('Review','Saved questions','Original difficulty')
            b=Attempt(self.q,0,review_id=rid); b.reveal()
            store.save_attempt(rsid,b.record(1,'revealed'))
            self.assertEqual(len(store.review()),1)
            c=Attempt(self.q,0,review_id=rid); c.submit('2',1)
            store.save_attempt(rsid,c.record(2,'solved'))
            self.assertEqual(store.review(),[])
            self.assertEqual(store.progress()[('addition','Foundation')]['clean'],0)
            store.close()

    def test_source_history_import_keeps_original_exe_database_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            old_path=Path(tmp)/'progress.sqlite3'
            old=Store(old_path)
            old.set_settings({'level':'Fluent'})
            sid=old.start('Practice','Mixed practice','Foundation')
            a=Attempt(self.q,0); a.reveal(); old.save_attempt(sid,a.record(1,'revealed'))
            old.finish(sid)
            # The source DB can be imported while the old app's connection is open.
            path=expanded_database(tmp)
            self.assertNotEqual(path,old_path)
            new=Store(path)
            self.assertEqual(new.get_settings()['level'],'Fluent')
            self.assertEqual(len(new.review()),1)
            sid=new.start('Practice','Mixed practice','Challenge')
            a=Attempt(generate('variance_sums','Challenge',random.Random(5)),0)
            a.reveal(); new.save_attempt(sid,a.record(1,'revealed'))
            new.finish(sid); new.close()
            self.assertEqual(len(old.review()),1)
            self.assertEqual(len(old.history()),1)
            # Subsequent launches keep the expanded data instead of reimporting.
            self.assertEqual(expanded_database(tmp),path)
            new=Store(path)
            self.assertEqual(len(new.review()),2)
            self.assertEqual(len(new.history()),2)
            new.close(); old.close()
            self.assertEqual(list(Path(tmp).glob('progress-import-*')),[])


if __name__=='__main__': unittest.main(verbosity=2)
