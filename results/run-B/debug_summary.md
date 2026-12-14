# Run B debug summary

Harness check, not a result. Model: claude-haiku-5-5. ≤ 20 calls, $10 spend stop.

- Calls made: 18 of 19 (+1 earlier probe, HTTP 400 on the temperature parameter). Spend from logged usage: $0.00172.
- Decoding: temperature is rejected by claude-haiku-5-5, so all calls use API default decoding. No greedy first attempt; retries are not temperature 0.8.
- Error stop: none.
- Real first attempts (default decoding, n = 10): passed 8/10 = 80% (Wilson 95% CI 49–94%). Too few tasks for the S0 ceiling rule, which is applied at Stage 1.
- Tokens over all 18 debug calls: input 2283, output 2985. Average per call: input 127, output 166.
- Measured cost per call: $0.000096.
- Estimated full-plan cost at measured per-call cost: MBPP-only path (638 calls) $0.061; HumanEval fallback path (802 calls) $0.077. These use the debug averages, which may differ on the full set.

## Real first attempts

| task | passed | reason |
|---|---|---|
| Mbpp/435 | True | None |
| Mbpp/459 | False | wrong_output |
| Mbpp/62 | True | None |
| Mbpp/270 | True | None |
| Mbpp/591 | True | None |
| Mbpp/576 | False | wrong_output |
| Mbpp/450 | True | None |
| Mbpp/299 | True | None |
| Mbpp/568 | True | None |
| Mbpp/418 | True | None |

## Retries (real failures and forced-failure checks)

| task | forced | arm | attempt | passed | reason | identical to previous attempt | feedback |
|---|---|---|---|---|---|---|---|
| Mbpp/725 | True | A | 2 | True | None | False | The assertion `assert extract_quotation('Cortex "A53" Based "multi" tasking "Processor"') == ['A53', 'multi', 'Processor']` failed: the function returned None, but the expected value is ['A53', 'multi', 'Processor']. |
| Mbpp/725 | True | B | 2 | True | None | False |  |
| Mbpp/725 | True | C | 2 | True | None | False |  |
| Mbpp/244 | True | A | 2 | False | runtime:TypeError | False | The assertion `assert next_Perfect_Square(35) == 36` failed: the function returned None, but the expected value is 36. |
| Mbpp/244 | True | B | 2 | False | runtime:ValueError | False |  |
| Mbpp/244 | True | C | 2 | True | None | False |  |
| Mbpp/459 | False | A | 2 | False | wrong_output | False | Your solution passed the example assertions but failed the full test suite. |
| Mbpp/576 | False | B | 2 | False | wrong_output | False |  |

Retries identical to the previous attempt: 0 of 8. Identical retries mean the arm adds no new program.
