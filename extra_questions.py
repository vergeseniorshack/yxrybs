"""Additional mental-work scenarios; all answers use exact rational arithmetic."""
from fractions import Fraction as F
import math


EXTRA_TRACKS = {
    'Calculation speed': ('friendly_products', 'signed_arithmetic', 'ratio_splits', 'structured_sums'),
    'Number sense': ('reverse_percent', 'remainders', 'gcd_lcm', 'fraction_gaps'),
    'Quant reasoning': ('rates', 'binomial', 'total_probability', 'variance_sums'),
}
EXTRA_NAMES = {
    'friendly_products': 'Friendly multipliers',
    'signed_arithmetic': 'Signed arithmetic & grouping',
    'ratio_splits': 'Ratios & proportional splits',
    'structured_sums': 'Sequences & telescoping sums',
    'reverse_percent': 'Reverse percentages',
    'remainders': 'Remainders & last digits',
    'gcd_lcm': 'GCD, LCM & repeating schedules',
    'fraction_gaps': 'Distances between fractions',
    'rates': 'Work rates & average speed',
    'binomial': 'Exact & bounded success counts',
    'total_probability': 'Mixtures & total probability',
    'variance_sums': 'Variance of sums & differences',
}


def generate_extra(family, k, r, make):
    # Imported at call time: engine owns formatting and the Question data model.
    from engine import frac, decimal

    if family == 'friendly_products':
        multiplier = r.choice(((25, 50, 125), (75, 99, 101), (250, 999, 1001))[k])
        n = r.randint(3, (20, 40, 80)[k]) * (4 if multiplier in (25, 75, 250) else 8)
        result = n * multiplier
        if multiplier in (25, 50, 125, 250):
            base, divisor = {25: (100, 4), 50: (100, 2), 125: (1000, 8), 250: (1000, 4)}[multiplier]
            steps = f'{multiplier} = {base}/{divisor}. Divide first: {n}/{divisor} = {n//divisor}.\nThen {n//divisor} × {base} = {result}.'
            notice = 'A familiar multiplier is a power of ten divided by a small integer.'
        elif multiplier == 75:
            steps = f'75 = 3 × 25 = 3 × 100/4.\n{n}/4 = {n//4}; multiply by 3 to get {3*n//4}, then by 100: {result}.'
            notice = 'Three quarters of a hundred is easier than a two-digit multiplication.'
        else:
            base = 100 if multiplier < 200 else 1000
            offset = multiplier - base
            steps = f'{multiplier} = {base} {"+" if offset > 0 else "−"} 1.\n{n} × {base} = {n*base}; {"add" if offset > 0 else "subtract"} {n}: {result}.'
            notice = 'Distribute multiplication over a nearby power of ten.'
        return make(f'{n} × {multiplier}', result, notice, steps,
                    'These are exact identities. Divide first when the chosen factor divides the other operand.',
                    pitfall='When using B − 1, subtract one whole copy of the other factor, not just 1.',
                    check_tip=f'The result divided by {n} must return {multiplier}.',
                    data={'n': n, 'm': multiplier})

    if family == 'signed_arithmetic':
        a, b, c = (r.randint(3, (20, 40, 70)[k]) for _ in range(3))
        if k == 0:
            ans = -a + b - c
            prompt = f'−{a} + {b} − {c}'
            steps = f'Group the negative terms: −({a} + {c}) = −{a+c}.\nThen {b} − {a+c} = {ans}.'
        elif k == 1:
            ans = a - (b - c)
            prompt = f'{a} − ({b} − {c})'
            steps = f'Subtract both terms inside the bracket with reversed signs:\n{a} − {b} + {c} = {a+c} − {b} = {ans}.'
        else:
            c = r.randint(2, 9)
            ans = (a - b) * c - a
            prompt = f'({a} − {b}) × {c} − {a}'
            steps = f'Bracket first: {a} − {b} = {a-b}.\nMultiply: ({a-b}) × {c} = {(a-b)*c}.\nSubtract {a}: {ans}.'
        return make(prompt, ans, 'Keep each sign attached to its term; handle brackets before multiplying.', steps,
                    'Multiplication takes precedence over addition; subtracting a bracket reverses every sign in it.',
                    pitfall='a − (b − c) equals a − b + c, not a − b − c.',
                    check_tip=f'Substitute the original numbers into the grouped expression; the signed total is {ans}.',
                    data={'a': a, 'b': b, 'c': c, 'variant': k})

    if family == 'ratio_splits':
        a, b = sorted(r.sample(range(1, (6, 9, 12)[k]), 2))
        unit = r.randint(3, (12, 20, 30)[k])
        if k == 0:
            total = (a+b)*unit; ans = a*unit
            prompt = f'Split {total} in the ratio A:B = {a}:{b}. What is A’s share?'
            steps = f'Total parts = {a} + {b} = {a+b}.\nOne part = {total}/{a+b} = {unit}.\nA gets {a} parts: {a} × {unit} = {ans}.'
            check = f'A + B = {ans} + {b*unit} = {total}.'
        elif k == 1:
            difference = (b-a)*unit; ans = (a+b)*unit
            prompt = f'A:B = {a}:{b}, and B exceeds A by {difference}. What is A + B?'
            steps = f'The difference is {b} − {a} = {b-a} parts.\nOne part = {difference}/{b-a} = {unit}.\nTotal = {a+b} × {unit} = {ans}.'
            check = f'B − A = {b*unit} − {a*unit} = {difference}.'
        else:
            c = r.randint(2, 9); total = (a+b+c)*unit; ans = b*unit
            prompt = f'Split {total} among A, B, C in the ratio {a}:{b}:{c}. What is B’s share?'
            steps = f'Total parts = {a} + {b} + {c} = {a+b+c}.\nOne part = {total}/{a+b+c} = {unit}.\nB gets {b} parts: {b} × {unit} = {ans}.'
            check = f'The shares {a*unit}, {b*unit}, {c*unit} add to {total}.'
        return make(prompt, ans, 'Find the value of one ratio part before calculating the requested amount.', steps,
                    'All ratio parts refer to quantities in the same units; the ratios describe the whole stated split.',
                    pitfall='A difference corresponds to the difference of the ratio parts, not their sum.', check_tip=check,
                    data={'a': a, 'b': b, 'c': c if k == 2 else 0, 'unit_value': unit, 'variant': k})

    if family == 'structured_sums':
        if k == 0:
            start = r.randint(1, 15); step = r.randint(1, 5); count = r.randint(4, 12)
            end = start + step*(count-1); ans = F(count*(start+end), 2)
            prompt = f'Sum {count} equally spaced terms: first {start}, last {end}, step {step}.'
            steps = f'First + last = {start+end}. Every pair from opposite ends has that sum.\nMean term = ({start} + {end})/2.\nSum = {count} × {start+end}/2 = {frac(ans)}.'
            data = {'variant': k, 'start': start, 'step': step, 'count': count}
            check = f'The sum lies between {count*start} and {count*end}.'
        elif k == 1:
            start = r.randint(2, 12); count = r.randint(3, 9); end = start+count-1
            ans = (end+1)**2-start**2
            prompt = f'Add (j + 1)² − j² for every integer j from {start} through {end}, inclusive.'
            steps = f'Write adjacent terms: ({start+1}² − {start}²) + ({start+2}² − {start+1}²) + …\nInterior squares cancel. Only {end+1}² − {start}² remains.\n= {(end+1)**2} − {start**2} = {ans}.'
            data = {'variant': k, 'start': start, 'end': end}
            check = f'Each term is 2j + 1; their average is {start+end+1}, and there are {count} terms.'
        else:
            start = r.randint(1, 6); end = start+r.randint(3, 8)
            ans = F(1, start)-F(1, end+1)
            prompt = f'Add 1/[j(j + 1)] for every integer j from {start} through {end}, inclusive.'
            steps = f'1/[j(j + 1)] = 1/j − 1/(j + 1).\nThe sum is (1/{start} − 1/{start+1}) + … + (1/{end} − 1/{end+1}).\nInterior fractions cancel: 1/{start} − 1/{end+1} = {frac(ans)}.'
            data = {'variant': k, 'start': start, 'end': end}
            check = f'The sum is positive and less than 1/{start}, since 1/{end+1} is subtracted.'
        return make(prompt, ans, 'Look for equal pairs or cancellation between adjacent terms before adding individually.', steps,
                    'Endpoints are inclusive. Pairing uses equal spacing; telescoping uses the exact consecutive terms shown.',
                    pitfall='Count both endpoints. The final surviving term may involve end + 1.', check_tip=check, data=data)

    if family == 'reverse_percent':
        original = r.randint(4, (20, 40, 70)[k])*20
        p = r.choice((10, 20, 25, 50) if k == 0 else (5, 12, 15, 20, 25))
        second = r.choice((10, 20, 25)) if k == 2 else 0
        multiplier = F(100-p, 100) if k == 0 else F(100+p, 100)*F(100-second, 100)
        final = original*multiplier
        change = f'a {p}% discount' if k == 0 else f'a {p}% rise'
        if k == 2: change += f' followed by a {second}% fall'
        return make(f'After {change}, a value is {decimal(final)}. What was the original value?', original,
                    'Work backwards by dividing by the change multiplier.',
                    f'Final = original × {frac(multiplier)}.\nSo original = {decimal(final)} ÷ {frac(multiplier)}\n= {decimal(final)} × {frac(1/multiplier)} = {original}.',
                    'The multiplier must be nonzero. Successive percentages use each updated value as their base.',
                    pitfall='Adding the discount percentage back to the final value uses the wrong base.',
                    check_tip=f'Apply the stated change forwards: {original} × {frac(multiplier)} = {decimal(final)}.',
                    data={'final': str(final), 'p': p, 'second': second, 'variant': k})

    if family == 'remainders':
        if k == 0:
            divisor = r.randint(3, 12); n = r.randint(5, 40)*divisor+r.randrange(divisor)
            ans = n % divisor
            prompt = f'What is the remainder when {n} is divided by {divisor}?'
            steps = f'The largest multiple no larger than {n} is {n//divisor} × {divisor} = {n-ans}.\nSubtract: {n} − {n-ans} = {ans}.'
            data = {'variant': k, 'n': n, 'd': divisor}
        elif k == 1:
            base = r.choice((2, 3, 7, 8)); exponent = r.randint(5, 40); divisor = 10
            cycle = [pow(base, j, 10) for j in range(1, 5)]; ans = pow(base, exponent, 10)
            slot = (exponent-1) % 4
            prompt = f'What is the last digit of {base}^{exponent}?'
            steps = f'Last digits repeat in the four-step cycle {", ".join(map(str, cycle))}.\n{exponent} leaves remainder {exponent%4} on division by 4.\nUse cycle position {slot+1}: the last digit is {ans}.'
            data = {'variant': k, 'base': base, 'exponent': exponent}
        else:
            divisor = r.choice((7, 9, 11, 13)); a = r.randint(20, 90); b = r.randint(20, 90); c = r.randint(3, 30)
            ans = (a*b+c) % divisor
            prompt = f'What is the remainder of ({a} × {b} + {c}) divided by {divisor}?'
            steps = f'Reduce first: {a} → {a%divisor}, {b} → {b%divisor}, {c} → {c%divisor}.\nThen {a%divisor} × {b%divisor} + {c%divisor} = {(a%divisor)*(b%divisor)+c%divisor}.\nReduce again modulo {divisor}: {ans}.'
            data = {'variant': k, 'a': a, 'b': b, 'c': c, 'd': divisor}
        return make(prompt, ans, 'For a remainder, discard complete multiples of the divisor as early as possible.', steps,
                    'The requested remainder is an integer from 0 through divisor − 1. Last digit means remainder modulo 10.',
                    pitfall='A power-cycle remainder of zero selects the last position of the cycle, not a digit of zero.',
                    check_tip=f'The answer {ans} is within 0 to {divisor-1}.', data=data)

    if family == 'gcd_lcm':
        a = r.randint(2, (9, 12, 15)[k])*r.choice((2, 3, 5)); b = r.randint(2, (9, 12, 15)[k])*r.choice((2, 3, 5))
        gcd = math.gcd(a, b); lcm = a//gcd*b
        x, y = a, b; euclid = []
        while y:
            quotient, remainder = divmod(x, y)
            euclid.append(f'{x} = {quotient} × {y} + {remainder}')
            x, y = y, remainder
        prompt = f'What is the greatest common divisor of {a} and {b}?' if k == 0 else f'What is the least common multiple of {a} and {b}?'
        if k == 2:
            prompt = f'Two timers ring every {a} and {b} seconds. They ring together now. In how many seconds will they next ring together?'
        steps = '\n'.join(euclid)+f'\nThe last nonzero remainder (or divisor on the final line) is {gcd}; that is the GCD.'
        if k: steps += f'\nLCM = ({a}/{gcd}) × {b} = {lcm}.'
        return make(prompt, gcd if k == 0 else lcm, 'Use repeated remainders for the GCD; divide out shared factors once for the LCM.', steps,
                    'Inputs are positive integers. For timers, both start together and their periods remain fixed.',
                    pitfall='Multiplying periods gives a common multiple, but it is the least one only for coprime periods.',
                    check_tip=f'{a} × {b} = {gcd} × {lcm}. The GCD divides both inputs; the LCM is divisible by both.',
                    data={'a': a, 'b': b, 'variant': k})

    if family == 'fraction_gaps':
        denominator = r.choice(((5, 8, 10, 12), (8, 12, 16, 20), (7, 9, 11, 13))[k])
        if k == 0:
            a = F(denominator-r.randint(1, 3), denominator); target = F(1)
            prompt = f'How much must be added to {frac(a)} to reach 1?'
        elif k == 1:
            a = F(r.randint(1, denominator//2-1), denominator); target = F(1, 2)
            prompt = f'How far below 1/2 is {frac(a)}?'
        else:
            a = F(r.randint(denominator+1, 4*denominator), denominator)
            floor = a.numerator//a.denominator
            target = F(floor + (a-floor > F(1, 2)))
            prompt = f'What is the distance from {frac(a)} to the nearest integer?'
        ans = abs(target-a); common = math.lcm(a.denominator, target.denominator)
        steps = f'Use benchmark {frac(target)} and denominator {common}.\nDistance = |{target.numerator*(common//target.denominator)}/{common} − {a.numerator*(common//a.denominator)}/{common}| = {frac(ans)}.'
        if k == 2:
            floor = a.numerator//a.denominator
            steps = f'Distance to {floor}: {frac(a-floor)}; to {floor+1}: {frac(floor+1-a)}. Choose the smaller.\n'+steps
        return make(prompt, ans, 'Measure a small gap from a familiar benchmark instead of converting the whole fraction to a decimal.', steps,
                    'Distance is nonnegative. Nearest-integer distance is at most 1/2; either neighbor gives the same distance at a tie.',
                    pitfall='The question asks for the gap, not the benchmark or the original fraction.',
                    check_tip=f'{frac(a)} {"+" if target >= a else "−"} {frac(ans)} = {frac(target)}.',
                    data={'a': str(a), 'target': str(target), 'variant': k})

    if family == 'rates':
        a = r.choice((4, 6, 8, 10, 12)); b = a+r.choice((2, 4, 6))
        if k == 0:
            ans = F(a*b, a+b)
            prompt = f'A fills a tank in {a} hours; B fills it in {b} hours. How many hours do they take together?'
            rate = F(1, a)+F(1, b)
            steps = f'Hourly rates: 1/{a} and 1/{b} tank.\nTogether: {frac(rate)} tank/hour.\nTime for one tank = 1 ÷ {frac(rate)} = {frac(ans)} hours.'
            check = f'Together they must take less than {min(a,b)} hours, the faster solo time.'
        elif k == 1:
            a *= 5; b *= 5; ans = F(2*a*b, a+b)
            prompt = f'Travel equal distances at {a} km/h and {b} km/h. What is the average speed over the whole trip?'
            distance = math.lcm(a, b); total_time = F(distance, a)+F(distance, b)
            steps = f'Choose {distance} km for each leg. Times are {distance//a} and {distance//b} hours.\nAverage = total distance / total time = {2*distance}/{frac(total_time)} = {frac(ans)} km/h.'
            check = f'The result lies between {a} and {b}, and is below their arithmetic mean {frac(F(a+b,2))}.'
        else:
            ans = F(a*b, b-a); rate = F(1, a)-F(1, b)
            prompt = f'A pipe fills a tank in {a} hours; a drain empties it in {b} hours. Starting empty, how long to fill it with both open?'
            steps = f'Net rate = 1/{a} − 1/{b} = {frac(rate)} tank/hour.\nTime = 1 ÷ {frac(rate)} = {frac(ans)} hours.'
            check = f'The drain slows filling, so the time must exceed {a} hours.'
        return make(prompt, ans, 'Convert times into rates; combine rates, then convert back if needed.', steps,
                    'Rates are constant and add without interference. Equal-distance average speed weights by time, not by distance.',
                    pitfall='Do not average solo completion times. For a drain, subtract its rate, not its completion time.',
                    check_tip=check, data={'a': a, 'b': b, 'variant': k})

    if family == 'binomial':
        n = r.randint(3, (4, 5, 6)[k]); p = r.choice((F(1,2), F(1,3), F(1,4)))
        if k == 0:
            target = r.randint(1, n-1); indices = [target]; wording = f'exactly {target} successes'
        elif k == 1:
            target = 1; indices = [0, 1]; wording = 'at most one success'
        else:
            target = 2; indices = list(range(2, n+1)); wording = 'at least two successes'
        prob = lambda j: F(math.comb(n,j))*p**j*(1-p)**(n-j)
        ans = sum((prob(j) for j in indices), F(0))
        if k == 0:
            steps = f'One specified ordering has probability ({frac(p)})^{target} × ({frac(1-p)})^{n-target}.\nThere are C({n},{target}) = {math.comb(n,target)} orderings.\nMultiply: {math.comb(n,target)} × {frac(p**target*(1-p)**(n-target))} = {frac(ans)}.'
        else:
            small = prob(0)+prob(1)
            steps = f'P(0) = ({frac(1-p)})^{n} = {frac(prob(0))}.\nP(1) = {n} × {frac(p)} × ({frac(1-p)})^{n-1} = {frac(prob(1))}.\n'
            steps += f'Add the disjoint cases: {frac(small)}.' if k == 1 else f'Complement: 1 − ({frac(prob(0))} + {frac(prob(1))}) = {frac(ans)}.'
        return make(f'{n} independent trials each succeed with probability {frac(p)}. What is the probability of {wording}?', ans,
                    'Count the allowed success positions; use a complement when it leaves fewer cases.', steps,
                    'Trials are independent with the same success probability; different success counts are disjoint events.',
                    pitfall='A single ordering is not the event “exactly j successes”: include all C(n,j) orderings.',
                    check_tip=f'The probability {frac(ans)} is between 0 and 1; success counts 0 through {n} exhaust all outcomes.',
                    data={'n': n, 'p': str(p), 'target': target, 'variant': k})

    if family == 'total_probability':
        weights = [r.randint(1, 4) for _ in range(3 if k == 2 else 2)]
        probabilities = [r.choice((F(1,4), F(1,2), F(3,4))) for _ in weights]
        mean = sum((w*p for w,p in zip(weights, probabilities)), F(0))/sum(weights)
        count = r.choice((8, 12, 20)) if k == 1 else 1
        labels = 'ABC'[:len(weights)]
        prompt = f'Source shares {":".join(labels)} are {":".join(map(str, weights))}. Their flag probabilities are {", ".join(map(frac, probabilities))}, respectively. '
        prompt += f'Among {count} items from this mixture, what is the expected number flagged?' if k == 1 else 'What is the probability a random item is flagged?'
        steps = f'Total share parts = {sum(weights)}.\n'
        steps += '\n'.join(f'{label}: ({w}/{sum(weights)}) × {frac(p)} = {frac(F(w,sum(weights))*p)}.' for label,w,p in zip(labels, weights, probabilities))
        steps += f'\nAdd these disjoint paths: P(flag) = {frac(mean)}.'
        if k == 1: steps += f'\nExpected count = {count} × {frac(mean)} = {frac(count*mean)}.'
        return make(prompt, count*mean, 'Weight each conditional probability by the chance of entering that source.', steps,
                    'Sources partition the mixture. For expected counts each item has this same marginal flag probability; independence is unnecessary.',
                    pitfall='Do not average source probabilities equally unless their source shares are equal.',
                    check_tip=f'The mixture probability {frac(mean)} lies between {frac(min(probabilities))} and {frac(max(probabilities))}.',
                    data={'weights': weights, 'probabilities': list(map(str, probabilities)), 'count': count, 'variant': k})

    if family == 'variance_sums':
        sx = r.randint(2, (4, 5, 6)[k]); sy = r.randint(2, (4, 5, 6)[k])
        rho = F(0) if k == 0 else r.choice((F(-1,2), F(0), F(1,2)))
        a = 1 if k < 2 else r.choice((2, 3)); b = r.choice((-1, 1))
        covariance = rho*sx*sy
        ans = a*a*sx*sx + sy*sy + 2*a*b*covariance
        expression = f'{"" if a == 1 else str(a)}X {"+" if b == 1 else "−"} Y'
        relation = 'are independent' if k == 0 else f'have correlation {frac(rho)}'
        prompt = f'X and Y {relation}, with standard deviations {sx} and {sy}. What is Var({expression})?'
        steps = f'Var(X) = {sx}² = {sx*sx}; Var(Y) = {sy}² = {sy*sy}.\nCov(X,Y) = {frac(rho)} × {sx} × {sy} = {frac(covariance)}.\n'
        steps += f'Var(aX + bY) = a²Var(X) + b²Var(Y) + 2abCov(X,Y).\nHere a = {a}, b = {b}: {a*a*sx*sx} + {sy*sy} + ({frac(2*a*b*covariance)}) = {frac(ans)}.'
        return make(prompt, ans, 'Square coefficients for the individual variances; keep signs in the covariance term.', steps,
                    'Both variables have finite positive variance. Independence implies zero covariance; zero correlation alone does not imply independence.',
                    pitfall='Standard deviations do not add like variances. Subtracting Y still adds Var(Y); only the covariance term changes sign.',
                    check_tip=f'Variance must be nonnegative, and lie between ({a*sx} − {sy})² = {(a*sx-sy)**2} and ({a*sx} + {sy})² = {(a*sx+sy)**2}.',
                    data={'sx': sx, 'sy': sy, 'rho': str(rho), 'a': a, 'b': b})

    raise ValueError(f'Unknown extra family: {family}')
