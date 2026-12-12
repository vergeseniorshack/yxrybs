# Practice guide

Choose a track or mixed practice, then a difficulty. You can focus on one skill with the skill dropdown. Practice sessions contain 20 questions; sprints last 2, 5, or 10 minutes.

## Understanding a solution

Reveal a solution to see why the method works, the calculation, a mental shortcut, and common mistakes. **Read full solution** opens the same explanation in a larger scrollable window. Press Escape to close it. The conceptual explanations also appear for saved review questions.

For example, a 10% rise followed by a 20% fall becomes 100 → 110 → 88. The second change removes 20% of 110, which is 22. The shortcut is 1.10 × 0.80 = 0.88: 88% of the original remains, so the net change is −12%.

## Entering answers

- Equivalent fractions and decimals work: `3/8`, `6/16`, and `0.375`.
- For an ordinary number or probability, `37.5%` means `0.375`.
- When a question asks for a percentage, `12.5` and `12.5%` both mean 12.5 percent.
- For rounding questions, enter the requested rounded value. For example, `0.33` is accepted when asked for two decimal places; `1/3` is not. Rounding is half up.
- Factorizations accept `2*2*3` or `2^2*3`. All factors must be prime.
- Comparisons use `<`, `>`, or `=`. Yes/no questions also accept `y` and `n`.
- Calculator expressions, scientific notation, and thousands separators are not supported. Invalid formatting does not count as a wrong attempt.

## Results and review

First-try accuracy counts unassisted first-try successes out of questions with a submitted answer. Skips and reveals without a submission are reported separately. A correct retry does not erase the original miss.

Clean median time includes reading time and only uses unassisted first-try successes. Compare the same skill and difficulty when judging speed.

Wrong, skipped, revealed, and unfinished questions enter the review queue. An unassisted first-try answer during review clears that question. Review sessions do not affect the skill averages.

## Saved progress

On Windows, progress lives in `%LOCALAPPDATA%\QuantDrill\progress-expanded.sqlite3`. Close the app before copying this file for a backup. Version 1.1 imports a version 1.0 `progress.sqlite3` once if no expanded database exists. It leaves the original file alone.

For a different location:

```sh
QuantDrill.exe --data-dir "D:\QuantDrillData"
```

The app makes no network calls and collects no telemetry. Questions and solutions are generated locally. Error details, if any, go to `error.log` in the data folder.

## Question families

| Calculation speed | Number sense | Quant reasoning |
|---|---|---|
| Addition | Fraction/decimal/percent conversion | Expected payoff |
| Subtraction | Fraction comparison | Break-even probability |
| Multiplication | Divisibility | Weighted averages |
| Division | Primes and factorization | Probability complements |
| Decimals | Cancellation | Bayes |
| Fractions | Quotient estimation | Counting probabilities |
| Percentages | Roots and powers | Expectation sensitivity |
| Squares and near-base products | Percentage changes | Standard-error scaling |
| Friendly multipliers | Reverse percentages | Work rates and average speed |
| Signed arithmetic | Remainders and last digits | Exact and bounded success counts |
| Ratio splits | GCD and LCM | Total probability |
| Structured and telescoping sums | Fraction gaps | Variance of sums and differences |


---

[📡 free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
