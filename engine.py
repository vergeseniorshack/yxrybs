# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
"""Offline, exact-arithmetic question bank. No network or executable input."""
from dataclasses import dataclass, asdict
from decimal import Decimal, ROUND_HALF_UP, localcontext
from fractions import Fraction as F
import json
import math
import random
import re
from extra_questions import EXTRA_TRACKS, EXTRA_NAMES, generate_extra
from teaching import concept_for, percent_change_details

LEVELS = ('Foundation', 'Fluent', 'Challenge')
TRACKS = {
    'Calculation speed': ('addition', 'subtraction', 'multiplication', 'division',
                          'decimals', 'fractions', 'percentages', 'squares'),
    'Number sense': ('conversions', 'comparison', 'divisibility', 'primes',
                     'cancellation', 'quotients', 'roots', 'percent_change'),
    'Quant reasoning': ('payoff', 'break_even', 'weighted', 'complements',
                        'bayes', 'counting', 'sensitivity', 'scaling'),
}
NAMES = dict(zip(sum(TRACKS.values(), ()), (
    'Addition', 'Subtraction', 'Multiplication', 'Division', 'Decimal operations',
    'Fraction arithmetic', 'Percentages', 'Squares & near-base products',
    'Fraction / decimal / percent', 'Compare fractions', 'Divisibility',
    'Primes & factorization', 'Cancel before multiplying', 'Estimate quotients',
    'Estimate roots & powers', 'Percentage changes', 'Expected payoff',
    'Break-even probability', 'Weighted averages', 'Probability complements',
    'Conditional probability / Bayes', 'Counting probabilities',
    'Expectation sensitivity', 'Variance & standard-error scaling')))

for _track, _families in EXTRA_TRACKS.items():
    TRACKS[_track] += _families
NAMES.update(EXTRA_NAMES)

COMMON_MISTAKES = {
    'addition': 'Keep place values aligned. A units subtotal of 10 or more carries into the tens.',
    'subtraction': 'If you subtract too much while rounding, add the excess back.',
    'multiplication': 'Distribute over every term, including the negative adjustment.',
    'division': 'A fractional quotient is valid; do not discard a remainder unless asked for integer division.',
    'decimals': 'Dividing by a number below 1 increases a positive value. Multiplying by it decreases the value.',
    'fractions': 'Do not add denominators, or cancel across a plus or minus sign.',
    'percentages': 'The percent sign means divide by 100; 12.5% is 1/8, not 1/12.5.',
    'squares': 'Squaring B − d requires the middle term −2Bd. B² − d² is a different identity.',
    'conversions': 'To convert a proportion to percent, multiply by 100. Round only after this conversion.',
    'comparison': 'Cross-products compare sizes; they are not the numerators of a new fraction.',
    'divisibility': 'Passing one part of a combined test is insufficient: divisibility by 6 needs both 2 and 3.',
    'primes': '1 is not prime. A factorization must end in primes, not composite factors.',
    'cancellation': 'Only common multiplicative factors can cancel. Addition does not allow term-by-term cancellation.',
    'quotients': 'The remainder is divided by the divisor; it is not appended as a decimal digit.',
    'roots': 'A nearby square is a starting point, not permission to skip the requested rounding precision.',
    'percent_change': 'An x% rise followed by an x% fall is a net loss because the bases differ.',
    'payoff': 'Use signed net payoffs. Subtract a fee charged every play once, not only on a win.',
    'break_even': 'The loss probability is 1 − p. Include any fee before solving for p.',
    'weighted': 'An unweighted average of group means works only when group sizes are equal.',
    'complements': '“At least one” includes two, three, and more successes. It is not “exactly one.”',
    'bayes': 'P(flag | A) and P(A | flag) reverse the conditioning and usually differ.',
    'counting': 'Without replacement, the numerator and denominator both change after each successful draw.',
    'sensitivity': 'A change of 5 percentage points means Δp = 0.05, not a 5% relative increase in p.',
    'scaling': 'Variance scales with the square of a coefficient; standard error scales with 1/√n.',
}


def frac(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else f'{x.numerator}/{x.denominator}'


def decimal(x, places=8):
    with localcontext() as ctx:
        ctx.prec = 40
        x = F(x)
        value = Decimal(x.numerator) / Decimal(x.denominator)
        s = format(value.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP), 'f')
        return s.rstrip('0').rstrip('.') if '.' in s else s


def rounded(x, places):
    with localcontext() as ctx:
        ctx.prec = 40
        value = x if isinstance(x, Decimal) else Decimal(F(x).numerator) / Decimal(F(x).denominator)
        return F(value.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP))


def is_prime(n):
    return n >= 2 and all(n % p for p in range(2, math.isqrt(n) + 1))


def factors(n):
    out = []
    p = 2
    while p * p <= n:
        while n % p == 0:
            out.append(p)
            n //= p
        p += 1
    if n > 1:
        out.append(n)
    return out


@dataclass
class Question:
    family: str
    level: str
    prompt: str
    answer: str
    observation: str
    steps: str
    condition: str
    kind: str = 'number'
    unit: str = 'number'
    places: int | None = None
    data: dict | None = None
    pitfall: str = ''
    check_tip: str = ''

    @property
    def track(self):
        return next(k for k, v in TRACKS.items() if self.family in v)

    @property
    def instruction(self):
        if self.kind == 'comparison':
            return 'Enter <, >, or = to compare the left value with the right.'
        if self.kind == 'yesno':
            return 'Enter yes or no.'
        if self.kind == 'factorization':
            return 'Enter prime factors, e.g. 2*2*3 or 2^2*3. Order does not matter.'
        unit = ' Percentage answer: enter 12.5 or 12.5% for 12.5 percent.' if self.unit == 'percent' else ''
        if self.places is not None:
            return f'Round to {self.places} decimal places (half up). Trailing zeros are optional.' + unit
        return 'Exact answer. Equivalent fractions and decimals are accepted.' + unit

    @property
    def display_answer(self):
        if self.kind != 'number':
            return self.answer
        s = decimal(F(self.answer), self.places) if self.places is not None else frac(F(self.answer))
        return s + ('%' if self.unit == 'percent' else '')

    @property
    def solution_sections(self):
        concept = concept_for(self.family, self.data)
        steps, shortcut, check = self.steps, self.observation, self.check_tip
        pitfall = self.pitfall or COMMON_MISTAKES.get(self.family, '')
        if self.family == 'percent_change' and self.data and {'up', 'down'} <= self.data.keys():
            detail = percent_change_details(self.data['up'], self.data['down'])
            concept, steps, shortcut = detail['concept'], detail['steps'], detail['shortcut']
            pitfall, check = detail['pitfall'], detail['check']
        sections = [('ANSWER', self.display_answer)]
        if concept:
            sections.append(('WHY THIS WORKS', concept))
        sections.extend([('WORK IT THROUGH', steps), ('MENTAL SHORTCUT', shortcut)])
        if pitfall:
            sections.append(('COMMON MISTAKE', pitfall))
        sections.append(('WHEN THIS WORKS', self.condition))
        if check:
            sections.append(('QUICK CHECK', check))
        return sections

    @property
    def solution(self):
        return '\n\n'.join(f'{heading}\n{body}' for heading, body in self.solution_sections)

    def dumps(self):
        return json.dumps(asdict(self), ensure_ascii=False)

    @classmethod
    def loads(cls, value):
        return cls(**json.loads(value))

    def check(self, raw):
        """Return (correct, syntax_error). Malformed input is not a scored attempt."""
        s = raw.strip().lower().replace('−', '-').replace('×', '*').replace('÷', '/')
        if not s or len(s) > 160:
            return False, 'Enter an answer (up to 160 characters).'
        if self.kind == 'yesno':
            s = {'y': 'yes', 'n': 'no'}.get(s, s)
            return (s == self.answer, '') if s in ('yes', 'no') else (False, 'Use yes or no.')
        if self.kind == 'comparison':
            return (s == self.answer, '') if s in ('<', '>', '=') else (False, 'Use <, >, or =.')
        if self.kind == 'factorization':
            parts = s.replace(' ', '').split('*')
            product = 1
            for part in parts:
                m = re.fullmatch(r'(\d{1,6})(?:\^(\d{1,2}))?', part)
                if not m:
                    return False, 'Use prime factors separated by *, with optional powers such as 2^3.'
                p, exponent = int(m[1]), int(m[2] or 1)
                if not 1 <= exponent <= 20 or not is_prime(p):
                    return False, 'Every factor must be prime, with an exponent from 1 to 20.'
                product *= p ** exponent
            return product == self.data['n'], ''
        percent = s.endswith('%')
        if percent:
            s = s[:-1].strip()
        if not re.fullmatch(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:\s*/\s*[+-]?(?:\d+(?:\.\d*)?|\.\d+))?', s):
            return False, 'Enter a number, decimal, or fraction such as 3/8. Do not use commas or formulas.'
        try:
            parts = s.split('/')
            value = F(parts[0].strip())
            if len(parts) == 2:
                value /= F(parts[1].strip())
            if percent and self.unit != 'percent':
                value /= 100
        except (ValueError, ZeroDivisionError):
            return False, 'The denominator must be nonzero.'
        return value == F(self.answer), ''


def generate(family, level='Foundation', rng=None):
    r = rng or random.Random()
    k = LEVELS.index(level)
    q = dict(family=family, level=level, condition='Use ordinary base-10 arithmetic; preserve signs and place value.')

    def make(prompt, answer, notice, steps, condition=None, **kw):
        params = dict(q, prompt=prompt, answer=str(answer), observation=notice, steps=steps)
        if condition:
            params['condition'] = condition
        params.update(kw)
        return Question(**params)

    if family in EXTRA_NAMES:
        return generate_extra(family, k, r, make)

    if family == 'addition':
        nums = [r.randint(12, (89, 399, 1499)[k]) for _ in range(2 if k == 0 else 3)]
        total = sum(nums)
        tens = sum(n // 10 * 10 for n in nums)
        units = sum(n % 10 for n in nums)
        return make(' + '.join(map(str, nums)), total, 'Add the large place values first, then the leftover units.',
                    f'Tens and above: {tens}.\nUnits: {units}.\n{tens} + {units} = {total}.', data={'nums': nums})
    if family == 'subtraction':
        a = r.choice((100, 200, 300)) + r.randint(-8, 8) if k == 0 else r.randint(400, (999, 999, 4999)[k])
        b = r.randint(18, a - 10)
        base = round(b / 10) * 10
        return make(f'{a} − {b}', a-b, 'Round the number being subtracted, then undo the adjustment.',
                    f'{b} = {base} + ({b-base}).\n{a} − {base} − ({b-base}) = {a-b}.', data={'a': a, 'b': b})
    if family == 'multiplication':
        a = r.randint(12, (49, 99, 199)[k]); b = r.randint(3 if k == 0 else 12, (9, 39, 99)[k])
        base = round(b / 10) * 10
        return make(f'{a} × {b}', a*b, 'Split one multiplier around a convenient multiple of ten.',
                    f'{a} × ({base} + ({b-base}))\n= {a*base} + ({a*(b-base)}) = {a*b}.', data={'a': a, 'b': b})
    if family == 'division':
        b = r.choice(((3,4,5,8), (6,12,15,16), (14,18,24,32))[k])
        value = F(r.randint(8, 40), 1 if k == 0 else r.choice((1,2,4)))
        a = value * b
        whole = a.numerator // (a.denominator*b)
        remainder = a-whole*b
        return make(f'{decimal(a)} ÷ {b}', value, 'Divide in chunks; multiplication can check your quotient.',
                    f'{b} × {whole} = {whole*b}, leaving {decimal(remainder)}.\n'
                    f'Divide the leftover too: {decimal(remainder)}/{b} = {frac(remainder/b)}.\n'
                    f'Add the chunks: {whole} + {frac(remainder/b)} = {frac(value)}.',
                    check_tip=f'{b} × {frac(value)} = {decimal(a)}, the original dividend.', data={'a': str(a), 'b': b})
    if family == 'decimals':
        a = F(r.randint(12, (80, 200, 800)[k]), 10)
        b = r.choice((F(1,2), F(1,4), F(1,5), F(1,8))) if k < 2 else F(r.randint(2,25),10)
        divide = r.choice((True, False)); result = a/b if divide else a*b
        places = 3 if divide and result.denominator % 3 == 0 else None
        if divide:
            d = result.denominator
            while d % 2 == 0: d //= 2
            while d % 5 == 0: d //= 5
            if d != 1: places = 3
        ans = rounded(result, places) if places is not None else result
        return make(f'{decimal(a)} {"÷" if divide else "×"} {decimal(b)}', ans,
                    'Convert the decimals into fractions, then cancel factors.',
                    f'{frac(a)} {"÷" if divide else "×"} {frac(b)} = {frac(result)}' +
                    (f'\nRounded: {decimal(ans)}.' if places is not None else '.'),
                    data={'a':str(a),'b':str(b),'divide':divide}, places=places)
    if family == 'fractions':
        denoms = ((2,3,4,6), (4,6,8,12), (7,9,12,15,18))[k]
        a = F(r.randint(1,8),r.choice(denoms)); b=F(r.randint(1,8),r.choice(denoms))
        op = r.choice(('+','−','×','÷'))
        ans = a+b if op=='+' else a-b if op=='−' else a*b if op=='×' else a/b
        if op in ('+', '−'):
            d = math.lcm(a.denominator,b.denominator)
            steps=f'Common denominator: {d}.\n({a.numerator*(d//a.denominator)} {op} {b.numerator*(d//b.denominator)})/{d} = {frac(ans)}.'
            notice='Use the least common denominator, then simplify.'
        else:
            notice='For division, flip the second fraction. Cancel before multiplying.'
            other = 1/b if op=='÷' else b
            g1=math.gcd(a.numerator,other.denominator); g2=math.gcd(other.numerator,a.denominator)
            steps=(f'{frac(a)} × {frac(other)}.\n'
                   f'Cross-cancel: gcd({a.numerator},{other.denominator}) = {g1}; '
                   f'gcd({other.numerator},{a.denominator}) = {g2}.\n'
                   f'Remaining product = ({a.numerator//g1} × {other.numerator//g2})/'
                   f'({a.denominator//g2} × {other.denominator//g1}) = {frac(ans)}.')
        return make(f'({frac(a)}) {op} ({frac(b)})',ans,notice,steps,
                    'Cancellation applies to factors in a product, not terms in a sum. A divisor cannot be zero.',data={'a':str(a),'b':str(b),'op':op})
    if family == 'percentages':
        p = r.choice(((5,10,20,25,50), (12.5,15,37.5,62.5), (7.5,17.5,32.5,87.5))[k])
        x = r.randint(4, (30,60,150)[k])*8
        ans = F(str(p))*x/100
        return make(f'What is {p}% of {x}?',ans,'A percentage is a fraction with denominator 100.',
                    f'{p}/100 = {frac(F(str(p))/100)}.\n{frac(F(str(p))/100)} × {x} = {frac(ans)}.',data={'p':str(p),'x':x})
    if family == 'squares':
        base=r.choice(((10,20,30), (50,100), (100,200,500))[k]); d=r.randint(1, (4,9,17)[k])
        square=r.choice((True,False))
        a,b=base-d,(base-d if square else base+d)
        return make(f'{a}²' if square else f'{a} × {b}',a*b,
                    'Use a nearby round number and a square identity.',
                    (f'({base} − {d})² = {base**2} − {2*base*d} + {d*d} = {a*b}.' if square else
                     f'({base} − {d})({base} + {d}) = {base**2} − {d*d} = {a*b}.'),
                    '(B − d)² = B² − 2Bd + d²; (B − d)(B + d) = B² − d².',data={'a':a,'b':b})
    if family == 'conversions':
        d=r.choice(((2,4,5,8,10), (8,16,20,25,40), (3,6,7,9,11,12,16))[k]); a=F(r.randint(1,d-1),d)
        mode=r.choice(('decimal','fraction','percent'))
        if mode=='fraction':
            # Ensure a terminating starting decimal so the displayed input is exact.
            d=r.choice((4,8,16,20,25)); a=F(r.randint(1,d-1),d)
            shown=decimal(a); scale=10**len(shown.split('.')[1]); integer=int(a*scale); g=math.gcd(integer,scale)
            return make(f'Express {shown} as a fraction.',a,'Read the decimal as an integer over a power of ten, then reduce.',
                        f'{shown} = {integer}/{scale}.\nDivide both by their GCD {g}: {frac(a)}. Equivalent numeric forms are accepted.',
                        check_tip=f'{frac(a)} × {scale} = {integer}, restoring the decimal digits.',data={'a':str(a),'mode':mode})
        result=a*100 if mode=='percent' else a
        places=2 if mode=='percent' else 4
        ans=rounded(result,places)
        return make(f'Convert {frac(a)} to a {"percentage" if mode=="percent" else "decimal"}.',ans,
                    'Divide numerator by denominator; multiply by 100 for a percentage.',
                    f'{frac(a)}' + (' × 100' if mode=='percent' else '') + f' = {decimal(result,10)}…\nRounded answer: {decimal(ans)}' + ('%.' if mode=='percent' else '.'),
                    'Round only at the end; repeating decimals are not exact finite decimals.',unit='percent' if mode=='percent' else 'number',places=places,data={'a':str(a),'mode':mode})
    if family == 'comparison':
        bound=(8,20,60)[k]; a=F(r.randint(1,bound),r.randint(2,bound)); b=F(r.randint(1,bound),r.randint(2,bound))
        sign='<' if a<b else '>' if a>b else '='
        return make(f'Compare:  {frac(a)}   ?   {frac(b)}',sign,'With positive denominators, compare the cross-products.',
                    f'{a.numerator} × {b.denominator} = {a.numerator*b.denominator}\n{b.numerator} × {a.denominator} = {b.numerator*a.denominator}\nLeft {sign} right.',
                    'Both denominators are positive. A negative multiplier would reverse an inequality.',kind='comparison',data={'a':str(a),'b':str(b)})
    if family == 'divisibility':
        d=r.choice(((2,3,5,9), (4,6,8,11), (7,11,12,15))[k]); n=r.randint(12,(99,300,999)[k])*d+r.choice((0,0,1,2))
        quotient,remainder=divmod(n,d)
        rules={2:'Check whether the final digit is even.',3:'Check whether the digit sum is divisible by 3.',5:'The final digit must be 0 or 5.',9:'Check whether the digit sum is divisible by 9.',4:'Check the last two digits.',6:'Check divisibility by both 2 and 3.',8:'Check the last three digits.',11:'The alternating digit sum must be divisible by 11.',7:'Double the last digit and subtract it from the remaining leading number; repeat if useful.',12:'Check divisibility by both 3 and 4.',15:'Check divisibility by both 3 and 5.'}
        return make(f'Is {n} divisible by {d}?','yes' if remainder==0 else 'no',rules[d],
                    f'{n} = {d} × {quotient} + {remainder}.\nThe remainder is {remainder}.','Divisible means the integer division has remainder zero.',kind='yesno',data={'n':n,'d':d})
    if family == 'primes':
        if k==0:
            n=r.randint(11,97); fs=factors(n)
            trial_primes=[p for p in range(2,math.isqrt(n)+1) if is_prime(p)]
            return make(f'Is {n} prime?','yes' if is_prime(n) else 'no',f'Test prime divisors only up to √{n} (about {math.sqrt(n):.1f}).',
                        (f'Only test {", ".join(map(str,trial_primes))}.\n'+
                         '\n'.join(f'{n} divided by {p} leaves remainder {n%p}.' for p in trial_primes)+
                         f'\nNone divides exactly, so {n} is prime.') if is_prime(n) else f'{n} = '+ ' × '.join(map(str,fs)),
                        'A composite integer has a prime divisor no larger than its square root. 1 is not prime.',kind='yesno',data={'n':n})
        ps=[r.choice((2,3,5,7) if k==1 else (2,3,5,7,11,13)) for _ in range(3 if k==1 else 4)]; n=math.prod(ps)
        answer='*'.join(map(str,sorted(ps)))
        remaining=n; divisions=[]
        for p in sorted(ps):
            divisions.append(f'{remaining} ÷ {p} = {remaining//p}'); remaining//=p
        return make(f'Give the prime factorization of {n}.',answer,'Divide out small primes one at a time.',
                    '\n'.join(divisions)+f'\nCollect the divisors: {n} = '+ ' × '.join(map(str,sorted(ps)))+'.',
                    'Every factor in the final product must be prime.',kind='factorization',data={'n':n})
    if family == 'cancellation':
        g=r.randint(2, (7,13,25)[k]); a=r.randint(2,15); b=r.randint(2,15); c=r.randint(2,9)
        return make(f'({g*a} × {b*c}) ÷ {g*c}',a*b,'Factor the numerator and denominator before multiplying.',
                    f'({g} × {a} × {b} × {c}) / ({g} × {c})\nCancel {g} and {c}: {a} × {b} = {a*b}.',
                    'Cancel common nonzero factors only.',data={'a':g*a,'b':b*c,'c':g*c})
    if family == 'quotients':
        b=r.randint(6,(18,39,89)[k]); whole=r.randint(2,15); rem=r.randint(1,b-1); a=b*whole+rem
        places=(1,2,3)[k]; result=F(a,b); ans=rounded(result,places)
        return make(f'Estimate {a} ÷ {b} to {places} decimal places.',ans,'Start with an integer quotient, then account for the remainder.',
                    f'{a} = {b} × {whole} + {rem}.\nQuotient = {whole} + {rem}/{b} = {decimal(result,10)}…\nRounded: {decimal(ans)}.',
                    'Keep one extra decimal digit to decide the requested rounding.',places=places,data={'a':a,'b':b})
    if family == 'roots':
        if k==0:
            n=r.randint(3,20); return make(f'√{n*n}',n,'Recognize the square.',f'{n} × {n} = {n*n}, so the nonnegative square root is {n}.',data={'n':n*n,'power':2})
        if k==1:
            n=r.randint(3,30)**2+r.randint(1,9)
            with localcontext() as ctx:
                ctx.prec=40; root=Decimal(n).sqrt(); ans=rounded(root,2)
            base=math.isqrt(n)
            g0=F(base); g1=(g0+F(n)/g0)/2; g2=(g1+F(n)/g1)/2
            return make(f'Estimate √{n} to 2 decimal places.',ans,'Bracket with nearby squares, then refine the estimate.',
                        f'{base}² ≤ {n} < {base+1}². Start with g = {base}.\n'
                        f'Average g and n/g: ({base} + {n}/{base})/2 ≈ {decimal(g1,6)}.\n'
                        f'Repeat with that estimate: g ≈ {decimal(g2,6)}.\n'
                        f'Refine as needed: √{n} ≈ {root:.8f}. Rounded: {decimal(ans)}.',
                        'For refinement use g → (g + n/g)/2 with a positive guess. Keep guard digits.',
                        check_tip=f'Square the half-cent rounding boundaries around {decimal(ans)} to verify which rounded value contains the root.',
                        places=2,data={'n':n,'power':2})
        p=r.choice((2,3,4,5)); base=F(r.choice((102,105,110,120)),100); result=base**p; ans=rounded(result,3)
        expansion='\n'.join(f'Power {j}: {decimal(base**(j-1),10)} × {decimal(base)} = {decimal(base**j,10)}.' for j in range(2,p+1))
        return make(f'Estimate ({decimal(base)})^{p} to 3 decimal places.',ans,'Use repeated multiplication or the binomial expansion around 1.',
                    expansion+f'\nExact value = {frac(result)}. Rounded: {decimal(ans)}.',
                    'A first-order approximation alone may not meet the requested precision.',places=3,data={'base':str(base),'power':p})
    if family == 'percent_change':
        up=r.choice(((10,20,25,50), (12,15,30,40), (7,13,17,23))[k]); down=r.choice((10,20,25))
        result=(F(100+up,100)*F(100-down,100)-1)*100
        return make(f'A value rises {up}%, then falls {down}%. What is the net percentage change? Use a negative answer for a decrease.',result,
                    'Successive changes multiply; the second percentage uses the new base.',
                    f'Multiplier = {decimal(F(100+up,100))} × {decimal(F(100-down,100))}.\nNet change = (multiplier − 1) × 100 = {decimal(result)}%.',
                    'Both changes are applied successively to the current value.',unit='percent',data={'up':up,'down':down})
    if family == 'payoff':
        p=F(r.choice((20,25,40,50,60,75)),100); win=r.randint(2,(12,30,60)[k]); loss=r.randint(1,(8,20,40)[k]); fee=0 if k==0 else r.randint(1,4)
        result=p*win-(1-p)*loss-fee
        return make(f'A game gives a net gain of {win} units with probability {decimal(p)}, and a loss of {loss} units otherwise.'+
                    (f' An additional fee of {fee} units is charged every play.' if fee else '')+' What is the expected net payoff?',result,
                    'Weight signed payoffs by their probabilities. A fixed fee is paid in every outcome.',
                    f'{decimal(p)} × {win} − {decimal(1-p)} × {loss} − {fee} = {frac(result)} units.',
                    'The two outcomes are exhaustive. Expected payoff does not describe the risk of a single play.',data={'p':str(p),'win':win,'loss':loss,'fee':fee})
    if family == 'break_even':
        win=r.randint(2,(12,30,70)[k]); loss=r.randint(1,(8,20,40)[k]); fee=0 if k==0 else r.randint(1,max(1,win-1))
        ans=F(loss+fee,win+loss)
        return make(f'A game wins {win} units with probability p and loses {loss} otherwise.'+
                    (f' Each play also costs a fee of {fee} units.' if fee else '')+' What probability p makes the expected net payoff zero?',ans,
                    'Set the expected net payoff to zero and collect the p terms.',
                    f'{win}p − {loss}(1 − p) − {fee} = 0\n{win+loss}p = {loss+fee}\np = {frac(ans)}.',
                    'This is break-even in expectation, before any costs other than the stated fee.',data={'win':win,'loss':loss,'fee':fee})
    if family == 'weighted':
        a=r.randint(10,60); b=r.randint(10,80); w=r.randint(1,(3,7,15)[k]); v=r.randint(1,(3,7,15)[k])
        ans=F(w*a+v*b,w+v)
        return make(f'Group A has {w} observations with mean {a}. Group B has {v} observations with mean {b}. What is the combined mean?',ans,
                    'Weight each group mean by its observation count.',
                    f'({w} × {a} + {v} × {b}) / ({w} + {v})\n= {w*a+v*b}/{w+v} = {frac(ans)}.',
                    'The groups do not overlap, and observations have equal weight within the combined sample.',data={'a':a,'b':b,'w':w,'v':v})
    if family == 'complements':
        p=r.choice((F(1,2),F(1,3),F(1,4))); n=r.randint(2,(3,4,6)[k]); ans=1-(1-p)**n
        return make(f'Each of {n} independent trials succeeds with probability {frac(p)}. What is the probability of at least one success?',ans,
                    'At least one success is the complement of no successes.',
                    f'P(no successes) = ({frac(1-p)})^{n} = {frac((1-p)**n)}.\nP(at least one) = 1 − {frac((1-p)**n)} = {frac(ans)}.',
                    'Multiplying failure probabilities requires independent trials.',data={'p':str(p),'n':n})
    if family == 'bayes':
        prior=r.choice((F(1,2),F(1,3),F(1,4))) if k<2 else r.choice((F(1,10),F(1,20)))
        pa=r.choice((F(1,2),F(3,4),F(4,5))); pb=r.choice((F(1,4),F(1,5),F(1,10)))
        top=prior*pa; bottom=top+(1-prior)*pb; ans=top/bottom
        return make(f'An item comes from source A with probability {frac(prior)}, otherwise from B. P(flag | A) = {frac(pa)}; P(flag | B) = {frac(pb)}. Given a flag, what is P(A | flag)?',ans,
                    'Compare the flagged mass from A with the total flagged mass.',
                    f'A and flag: {frac(prior)} × {frac(pa)} = {frac(top)}.\nAll flags: {frac(top)} + {frac(1-prior)} × {frac(pb)} = {frac(bottom)}.\nPosterior = {frac(top)} ÷ {frac(bottom)} = {frac(ans)}.',
                    'A and B partition the population, and the conditioning event has positive probability.',data={'prior':str(prior),'pa':str(pa),'pb':str(pb)})
    if family == 'counting':
        red=r.randint(3,(5,7,10)[k]); blue=r.randint(2,(4,6,9)[k]); n=r.randint(2, min(red, (2,3,4)[k])); total=red+blue
        ans=F(math.comb(red,n),math.comb(total,n))
        sequential=' × '.join(f'{red-i}/{total-i}' for i in range(n))
        return make(f'A bag has {red} red and {blue} blue balls. Draw {n} uniformly without replacement. What is the probability that all drawn balls are red?',ans,
                    'Count all-red subsets over all possible subsets, or multiply successive draw probabilities.',
                    f'After each red draw there is one fewer red ball and one fewer ball overall.\n'
                    f'P(all red) = {sequential} = {frac(ans)}.\n'
                    f'Alternatively, C({red},{n}) / C({total},{n}) = {math.comb(red,n)}/{math.comb(total,n)} = {frac(ans)}.',
                    'Sampling is uniform without replacement; individual draws are not independent.',data={'red':red,'blue':blue,'n':n})
    if family == 'sensitivity':
        win=r.randint(3,(15,40,80)[k]); loss=r.randint(2,(10,25,50)[k]); pp=r.choice((1,2,5)) if k==0 else r.choice((0.5,1.5,2.5,7.5))
        ans=F(str(pp))*(win+loss)/100
        return make(f'A game pays +{win} units on success and −{loss} on failure. Its success probability increases by {pp} percentage points. By how many units does expected payoff increase?',ans,
                    'Expected payoff changes by the payoff gap times the change in probability.',
                    f'Payoff gap = {win} − (−{loss}) = {win+loss}.\nΔp = {pp}/100.\nΔE = {win+loss} × {pp}/100 = {frac(ans)} units.',
                    'Payoffs stay fixed; both the original and new probabilities must be between 0 and 1.',data={'win':win,'loss':loss,'pp':str(pp)})
    if family == 'scaling':
        factor=r.choice((2,3,4)) if k==0 else r.choice((F(3,2),F(5,4),F(6,5),2))
        n=r.choice((100,400,1600)); new=F(n)*factor**2
        while new.denominator!=1:
            n*=4; new=F(n)*factor**2
        if k<2:
            ans=1/F(factor)
            return make(f'For iid observations with unchanged finite variance, sample size grows from {n} to {int(new)}. What is the new standard error of the mean divided by the old one?',ans,
                        'Standard error scales with the reciprocal square root of sample size.',
                        f'SE(new)/SE(old) = √({n}/{int(new)}) = 1/{frac(factor)} = {frac(ans)}.',
                        'Observations are independent and identically distributed, with finite positive variance.',data={'n':n,'new':int(new),'variant':'se'})
        a=r.choice((F(3,2),2,3,4)); variance=r.randint(2,12); ans=a*a*variance
        return make(f'Var(X) = {variance}. What is Var(({frac(a)})X + 7)?',ans,
                    'A shift does not change variance; scaling multiplies variance by the square of the factor.',
                    f'Var(aX + b) = a² Var(X).\n({frac(a)})² × {variance} = {frac(ans)}.',
                    'The variance is finite, and a and b are constants.',data={'a':str(a),'variance':variance,'variant':'variance'})
    raise ValueError(f'Unknown family: {family}')


class QuestionStream:
    """Shuffle bags give each selected family coverage before repeating it."""
    def __init__(self, track, level, skill='All skills', seed=None):
        self.rng=random.Random(seed); self.level=level; self.bag=[]; self.recent=[]
        self.families=list(sum(TRACKS.values(), ())) if track=='Mixed practice' else list(TRACKS[track])
        if skill != 'All skills':
            self.families=[f for f in self.families if NAMES[f]==skill]
        if not self.families: raise ValueError('No skills selected')

    def next(self):
        if not self.bag:
            self.bag=list(self.families); self.rng.shuffle(self.bag)
        family=self.bag.pop()
        for _ in range(20):
            q=generate(family,self.level,self.rng)
            if q.prompt not in self.recent: break
        self.recent=(self.recent+[q.prompt])[-30:]
        return q
