# free signals: https://194-242-56-10.sslip.io/m/gh
"""Concept explanations shared by new questions and saved review questions."""
from fractions import Fraction as F


CONCEPTS = {
    'addition': (
        'A number is a collection of place-value parts: hundreds, tens, and units. '
        'Adding combines those quantities, so you can regroup the parts without changing the total. '
        'For example, 38 + 27 = (30 + 20) + (8 + 7) = 50 + 15. '
        'The extra ten in 15 is what carrying represents.'),
    'subtraction': (
        'Subtraction measures the gap between two numbers. Replacing the amount being subtracted '
        'with a nearby round number changes that gap, so you must compensate. '
        'For example, subtracting 40 instead of 38 removes 2 too much: a − 38 = a − 40 + 2. '
        'If you round the subtracted number down, remove the missing amount afterwards.'),
    'multiplication': (
        'Multiplication distributes over a sum because each part contributes its own groups. '
        'For example, 23 × 19 means 19 groups of 23. Take 20 groups and remove one: '
        '23 × (20 − 1) = 460 − 23. The adjustment is one entire group of 23, not just 1.'),
    'division': (
        'a ÷ b asks how many groups of size b fit into a. Complete groups give the whole-number part. '
        'Any leftover amount is still part of a group: if a = bq + r, dividing every term by b gives '
        'a/b = q + r/b. This is why a remainder of 3 when dividing by 4 contributes 3/4, not 0.3.'),
    'decimals': (
        'Decimal places name fractions of a whole: 0.1 is one tenth and 0.01 is one hundredth. '
        'Converting to fractions keeps the scale explicit. Multiplying two tenths produces hundredths. '
        'For division, multiplying BOTH operands by the same power of ten preserves the quotient: '
        '1.2 ÷ 0.3 = 12 ÷ 3 because the relative sizes have not changed.'),
    'fractions': (
        'A denominator names the size of each piece; a numerator counts the pieces. '
        'You can add or subtract counts only after expressing the pieces in the same size. '
        'Multiplication takes a fraction of a fraction. Division asks how many copies of the divisor '
        'fit into the dividend; multiplying by the divisor’s reciprocal undoes that division.'),
    'percentages': (
        'Percent means “per hundred,” so p% of x means p/100 of x. '
        'For example, 25% = 25/100 = 1/4: finding 25% of a quantity means dividing it into four equal parts '
        'and taking one. Useful fractions such as 1/2, 1/4, and 1/8 turn percentage questions into small divisions.'),
    'squares': (
        'A square is a product of two equal factors. Expanding (B − d)(B − d) gives '
        'B² − Bd − Bd + d²: there are TWO middle terms. '
        'In (B − d)(B + d), those middle terms have opposite signs and cancel, leaving B² − d². '
        'The two shortcuts look similar but describe different products.'),
    'conversions': (
        'Fractions, decimals, and percentages express the same amount using different units. '
        'A fraction a/b means a ÷ b. A terminating decimal is an integer divided by a power of ten. '
        'To write a proportion as a percentage, count hundredths: 0.25 of a whole is 25 hundredths, or 25%. '
        'Changing the notation must not change the quantity.'),
    'comparison': (
        'To compare fractions, put them on the same scale. With positive b and d, a/b and c/d '
        'can be written as ad/(bd) and bc/(bd). Their common denominator is positive, so only '
        'the numerators ad and bc decide which is larger. Cross-multiplication is this common-denominator '
        'comparison with the unnecessary denominator left unwritten.'),
    'divisibility': (
        'Divisibility asks whether a number contains an exact whole number of groups of the divisor. '
        'A shortcut works by removing an amount that is already a multiple of that divisor. '
        'Removing complete groups preserves whether the remainder is zero.'),
    'primes': (
        'A prime integer is greater than 1 and has no positive divisors except 1 and itself. '
        'If n = ab is composite, at least one of a and b is no larger than √n; otherwise ab would exceed n. '
        'A composite divisor also has a prime divisor, so testing just primes up to √n is enough. '
        'Factorization repeatedly divides out those prime building blocks until only 1 remains.'),
    'cancellation': (
        'A common nonzero factor in a numerator and denominator contributes a ratio of 1. '
        'For example, (6 × 5)/(6 × 2) = (6/6) × (5/2) = 5/2. '
        'Cancelling does not change the quotient; it removes redundant scaling before the numbers grow. '
        'This needs multiplication: in (6 + 5)/(6 + 2), neither entire sum has a factor of 6.'),
    'quotients': (
        'First find whole groups of the divisor, then measure the leftover as part of one group. '
        'If a = bq + r, the quotient is q + r/b. To find decimal digits, multiply the remainder by 10 '
        'and divide by b again; repeat with each new remainder. Keep one extra digit to decide whether '
        'the last requested digit rounds up.'),
    'roots': (
        '√n is the nonnegative number whose square is n. Nearby known squares give bounds because '
        'squaring increases as positive numbers increase. To refine a positive guess g, compare it '
        'with n/g: their product is n, and the true root lies between them. '
        'Averaging the pair gives the next Newton estimate. Keep guard digits before rounding.'),
    'percent_change': (
        'A percentage change is measured relative to the value BEFORE that change. '
        'Keeping the original 100% and adding p% gives a multiplier 1 + p/100. '
        'Removing q% means keeping 100 − q percent, giving a multiplier 1 − q/100. '
        'The second change acts on the already-updated amount, so the two multipliers multiply.'),
    'payoff': (
        'Expected payoff is a probability-weighted average of signed outcomes. '
        'A win contributes its gain times its probability; a loss contributes a negative amount. '
        'A fixed fee is paid in every outcome, so it reduces the average by exactly that fee. '
        'The expectation describes an average, not what must happen on a particular play.'),
    'break_even': (
        'Break-even in expectation means the weighted gains exactly cover weighted losses and fees. '
        'If the gain is W and the loss is L, increasing the success probability by Δp shifts that much '
        'probability from −L to +W. The payoff gap is W + L. '
        'Thus E = p(W + L) − L − fee, and setting E to zero gives p = (L + fee)/(W + L).'),
    'weighted': (
        'A mean is a total divided by a count. A group with n observations and mean m therefore has '
        'total nm. Reconstruct each group total, add the totals, and divide by the combined count. '
        'A larger group contributes more observations and must have more influence; averaging group '
        'means equally is justified only when their counts are equal.'),
    'complements': (
        '“At least one success” and “no successes” are mutually exclusive and cover every possibility. '
        'Their probabilities therefore add to 1. No successes means every trial fails. '
        'Each failure has probability 1 − p; independence lets you multiply these probabilities. '
        'Subtracting that all-failure probability avoids separately counting one, two, three, and more successes.'),
    'bayes': (
        'Conditioning restricts attention to the cases where the observed event happened. '
        'Among flagged items, the fraction from A is the flagged mass from A divided by ALL flagged mass. '
        'Multiply each source’s original share by its flag rate before comparing them. '
        'A rare source can flag often within its own group yet still supply few of the flags overall.'),
    'counting': (
        'Without replacement, each draw changes what remains in the bag. '
        'For all draws to be red, the first must be red AND the second must be red given the first, and so on. '
        'Multiply these conditional chances; do not treat them as identical independent draws. '
        'Counting all-red subsets and dividing by all possible subsets gives the same probability under uniform sampling.'),
    'sensitivity': (
        'Changing a probability moves probability mass between outcomes. '
        'An extra Δp chance of winning adds WΔp to expected gain, while the matching reduction in loss '
        'probability saves LΔp. The total change is (W + L)Δp. '
        'A percentage-point change converts directly to Δp by dividing by 100; it is not a relative percentage change.'),
    'scaling': (
        'Variance averages SQUARED distances from the mean. Adding a constant shifts both a value '
        'and its mean equally, so their difference is unchanged. Multiplying values by a scales '
        'every difference by a and every squared difference by a². Therefore Var(aX + b) = a²Var(X).'),
    'friendly_products': (
        'A friendly multiplier replaces a large multiplication with an equivalent small operation. '
        'For example, 25 = 100/4, so multiplying by 25 is taking one quarter and multiplying by 100. '
        'For a near-base number such as 99 = 100 − 1, use 100 copies and remove one copy. '
        'These shortcuts come from regrouping factors or distributing multiplication, not from approximation.'),
    'signed_arithmetic': (
        'A sign describes the direction of a contribution: positive adds, negative takes away. '
        'Subtracting a whole bracket adds its opposite, so EVERY term inside changes sign. '
        'For example, −(b − c) = −b + c. Once signs are attached correctly, regroup additions '
        'to make convenient totals; respect brackets and multiplication before adding.'),
    'ratio_splits': (
        'A ratio describes numbers of equal-sized parts, not amounts by itself. '
        'If A:B = a:b, write A = au and B = bu, where u is the unknown value of one part. '
        'A known total equals (a + b)u; a known difference equals (b − a)u. '
        'Recover u from the information given, then count the parts in the quantity requested.'),
    'structured_sums': (
        'An arithmetic sequence has equal spacing. Pairing terms from opposite ends always produces '
        'first + last, so the mean term is (first + last)/2. Multiplying that mean by the number '
        'of terms gives the sum. This also works for an odd number of terms because the unpaired '
        'middle term equals the same mean.'),
    'reverse_percent': (
        'A percentage change scales the original quantity; reversing it means undoing that scaling. '
        'After a 20% discount, 80% of the original remains: final = 0.8 × original. '
        'So original = final/0.8. Adding 20% of the FINAL value back does not undo the discount, '
        'because that percentage is being taken from a smaller base.'),
    'remainders': (
        'A remainder is what is left after removing complete multiples of a divisor. '
        'Numbers with the same remainder differ by a multiple of that divisor. '
        'Replacing a factor or term by its remainder changes a sum or product only by another multiple, '
        'so the final remainder is preserved. Reduce again after combining the smaller numbers.'),
    'gcd_lcm': (
        'The GCD is the largest integer group size that divides both quantities exactly. '
        'If a = qb + r, every common divisor of a and b also divides r; conversely a divisor of b and r '
        'divides a. This is why repeated remainders preserve the GCD. '
        'The LCM uses every prime factor needed by either number; a × b counts their shared factors twice, '
        'so dividing by the GCD removes the extra copy.'),
    'fraction_gaps': (
        'A distance is the nonnegative difference between two positions on the number line. '
        'A fraction close to a familiar benchmark is often easier to describe by its missing piece: '
        '7/8 is 1/8 below 1 because 1 = 8/8. Use a common denominator to measure the difference '
        'in equal pieces. For a nearest integer, compare the two neighboring integers and take the smaller gap.'),
    'rates': (
        'Time per job and jobs per unit time are reciprocals. A worker finishing one job in a hours '
        'does 1/a of the job each hour. Independent contributions add as rates, so two workers together '
        'do 1/a + 1/b of the job per hour. Divide one complete job by that combined rate to recover the time.'),
    'binomial': (
        'Exactly j successes can occur in several different positions. One specified ordering has '
        'probability p^j(1 − p)^(n − j) because the independent trial probabilities multiply. '
        'There are C(n,j) choices of the success positions. Those orderings are disjoint, so add their '
        'equal probabilities by multiplying by C(n,j). For a range of success counts, add disjoint counts or use a complement.'),
    'total_probability': (
        'An outcome can be reached through several disjoint sources. Its probability through one '
        'source is P(source) × P(outcome | source). Add those paths to obtain the overall probability. '
        'This is a weighted average of the source rates, with source shares as weights. '
        'For an expected count, each item contributes an indicator worth 1 if flagged and 0 otherwise; '
        'adding their expectations gives count × marginal flag probability without needing independence.'),
    'variance_sums': (
        'Variance measures the average squared deviation from a mean. In aX + bY, the centered '
        'deviation is a(X − E[X]) + b(Y − E[Y]). Squaring produces two squared terms AND a cross-term. '
        'Averaging gives a²Var(X) + b²Var(Y) + 2abCov(X,Y), where Cov(X,Y) = correlation × SD(X) × SD(Y). '
        'This is why subtraction still adds Y’s variance but reverses the covariance contribution.'),
}


def concept_for(family, data=None):
    """Choose a concept for the actual scenario, including older saved questions."""
    d = data or {}
    if family == 'fractions':
        if d.get('op') in ('+', '−'):
            return ('The denominator names the size of a piece, and the numerator counts pieces. '
                    'To add or subtract, first use equally sized pieces. For example, 1/2 = 3/6 and '
                    '1/3 = 2/6, so their sum is 5/6 and their difference is 1/6. Multiplying numerator '
                    'and denominator by the same number changes the partition, not the quantity. '
                    'After that, add or subtract the numerators and keep the common denominator.')
        if d.get('op') == '÷':
            return ('Dividing by a fraction asks how many pieces of that size fit into a quantity. '
                    'For example, 1/2 ÷ 1/4 = 2 because two quarters fit into one half. In general, '
                    'to solve x × (c/d) = a/b, multiply both sides by d/c: the c/d cancels to 1. '
                    'Thus (a/b) ÷ (c/d) = (a/b) × (d/c). The divisor must be nonzero.')
        if d.get('op') == '×':
            return ('Multiplying fractions means taking a part of a part. Taking 2/3 of 3/4 of a whole '
                    'gives (2 × 3)/(3 × 4) = 6/12 = 1/2. The denominators describe how finely '
                    'the whole is partitioned; the numerators count the selected pieces. Common factors '
                    'can be divided out before multiplying because a nonzero factor over itself equals 1.')
    if family == 'divisibility':
        divisor = d.get('d')
        if divisor in (3, 9):
            return (f'For a divisor of {divisor}, every power of ten has remainder 1. '
                    f'Replacing 100s, 10s, and other place values by 1s therefore preserves the remainder '
                    f'modulo {divisor}. The number and its digit sum are divisible by {divisor} together. '
                    'You can repeat the digit-sum step if the sum is still large.')
        if divisor in (2, 5):
            return (f'Every multiple of 10 is divisible by {divisor}. Remove all the tens, hundreds, '
                    f'and higher place values; only the last digit can affect divisibility by {divisor}. '
                    'This is a remainder argument, not a pattern that happens to work for small numbers.')
        if divisor in (4, 8):
            power = 100 if divisor == 4 else 1000
            digits = 2 if divisor == 4 else 3
            return (f'{power} is divisible by {divisor}, so all higher place-value blocks contribute '
                    f'complete multiples. Only the last {digits} digits determine the remainder. '
                    f'Check whether that smaller integer is divisible by {divisor}.')
        if divisor == 11:
            return ('Modulo 11, 10 behaves like −1, 100 like +1, and successive powers alternate signs. '
                    'The alternating digit sum therefore has the same remainder modulo 11 as the original '
                    'number, up to an overall sign. If it is 0 or any positive or negative multiple of 11, '
                    'the original number is divisible by 11.')
        if divisor == 7:
            return ('Write the number as 10a + b, where b is the last digit. Compare it with '
                    '10(a − 2b): their difference is 21b, a multiple of 7. They are divisible by 7 '
                    'together. Since 10 shares no factor with 7, testing a − 2b alone is sufficient. '
                    'This explains “double the last digit and subtract.”')
        if divisor in (6, 12, 15):
            a, b = {6: (2, 3), 12: (3, 4), 15: (3, 5)}[divisor]
            return (f'{divisor} = {a} × {b}, and these factors share no prime factors. '
                    f'Being divisible by BOTH {a} and {b} therefore supplies all the factors needed '
                    f'for divisibility by {divisor}. One test alone is insufficient. Combining tests '
                    'this way needs coprime factors: divisibility by 2 and 4, for example, does not imply divisibility by 8.')
    if family == 'roots' and 'base' in d:
        return ('A positive integer power means repeated multiplication, not multiplication by the exponent. '
                'For a base 1 + x, expanding (1 + x)^p produces 1 + px plus terms containing x², x³, and higher powers. '
                'The shortcut 1 + px ignores those terms; it may be useful as an estimate but can miss the '
                'requested decimal precision. Repeated multiplication retains them, provided you do not round too early.')
    if family == 'scaling' and d.get('variant') == 'se':
        return ('For n independent observations of variance σ², the sum has variance nσ². '
                'The mean divides that sum by n, so its variance is nσ²/n² = σ²/n. '
                'Standard error is the standard deviation of the mean: the square root gives σ/√n. '
                'With σ unchanged, the ratio is √(n_old/n_new). Four times the data halves the standard error; '
                'it does not divide the standard error by four.')
    if family == 'structured_sums':
        if d.get('variant') == 1:
            return ('Each term ends where the next begins: (j + 1)² − j². When you add neighboring '
                    'terms, the positive interior square appears again with a negative sign and cancels. '
                    'Only the very last positive square and the very first negative square survive. '
                    'Writing two or three adjacent terms makes the endpoint pattern visible.')
        if d.get('variant') == 2:
            return ('Rewrite 1/[j(j + 1)] as 1/j − 1/(j + 1). This is exact because a common '
                    'denominator gives [(j + 1) − j]/[j(j + 1)] = 1/[j(j + 1)]. '
                    'Across consecutive j values, each negative interior fraction cancels the next positive one. '
                    'Only 1/start − 1/(end + 1) remains.')
    if family == 'remainders' and d.get('variant') == 1:
        return ('Only the last digit matters for the last digit of a product. Keep multiplying the '
                'current last digit by the base and discard the tens. For the bases 2, 3, 7, and 8 '
                'used here, the first four last digits repeat in a cycle of length four. '
                'Position 1 represents exponent 1; an exponent divisible by 4 selects position 4, not position 0.')
    if family == 'rates':
        if d.get('variant') == 1:
            return ('Average speed is TOTAL distance divided by TOTAL time. Equal distances do not '
                    'take equal times: the slower leg takes longer and influences the average more. '
                    'For distance D on each leg, times are D/v1 and D/v2. The average is '
                    '2D/(D/v1 + D/v2) = 2/(1/v1 + 1/v2), the harmonic mean. '
                    'An arithmetic mean of speeds applies to equal travel times instead.')
        if d.get('variant') == 2:
            return ('A fill time of a hours means 1/a of a tank arrives each hour. A drain time of '
                    'b hours means 1/b of a tank leaves each hour. Subtract these rates to find the '
                    'net gain per hour, then take its reciprocal for the time to gain one whole tank. '
                    'A nonpositive net rate cannot fill an empty tank under this constant-rate model.')
    return CONCEPTS.get(family, '')


def percent_change_details(up, down):
    """Explain the actual percentages without changing the stored question or score."""
    from engine import decimal
    first = F(100+up)
    removed = first*down/100
    final = first-removed
    change = final-100
    growth = F(100+up, 100)
    retained = F(100-down, 100)
    combined = growth*retained
    return {
        'concept': (
            f'The original whole is 100%, represented by 1. A {up}% rise keeps that whole and '
            f'adds {up}/100 of it: new value = V + ({up}/100)V = (1 + {decimal(F(up,100))})V. '
            f'That is why the first multiplier is {decimal(growth)}.\n\n'
            f'A {down}% fall removes {down}% of the CURRENT value, leaving {100-down}%. '
            f'The multiplier is therefore 1 − {decimal(F(down,100))} = {decimal(retained)}. '
            'The second change acts on the result of the first, so the multipliers multiply.'),
        'steps': (
            '1. Start with 100. This is a convenient example: the final percentage change is '
            'the same for any positive starting value because both operations scale it.\n\n'
            f'2. Rise {up}%: add {up}% of 100 = {up}. The value becomes 100 + {up} = {decimal(first)}.\n\n'
            f'3. Fall {down}%: remove {down}% of {decimal(first)}, NOT of 100. '
            f'The amount removed is {decimal(first)} × {decimal(F(down,100))} = {decimal(removed)}.\n'
            f'The final value is {decimal(first)} − {decimal(removed)} = {decimal(final)}.\n\n'
            f'4. Compare with the ORIGINAL 100:\n'
            f'Percentage change = (final − original) / original × 100\n'
            f'= ({decimal(final)} − 100) / 100 × 100 = {decimal(change)}%.\n'
            f'This represents {"a decrease" if change < 0 else "an increase" if change > 0 else "no change"}. '
            + ('The negative sign records the decrease.' if change < 0 else '')),
        'shortcut': (
            f'Rise multiplier: 1 + {up}/100 = {decimal(growth)}.\n'
            f'Fall multiplier: 1 − {down}/100 = {decimal(retained)}.\n'
            f'Combined multiplier: {decimal(growth)} × {decimal(retained)} = {decimal(combined)}.\n'
            f'The final value is {decimal(final)}% OF the original. To get the CHANGE, '
            f'subtract the original 100%: {decimal(final)}% − 100% = {decimal(change)}%.'),
        'pitfall': (
            f'{up}% − {down}% = {up-down}% treats both percentages as if they used the original base. '
            f'Here the fall is measured from {decimal(first)}, so it removes {decimal(removed)}, not {down}, '
            'in the start-at-100 example.'),
        'check': (
            f'An independent shortcut is up − down − (up × down)/100:\n'
            f'{up} − {down} − ({up} × {down})/100 = {decimal(change)}%.\n'
            'The extra product term accounts for applying the fall to the earlier increase too.'),
    }
