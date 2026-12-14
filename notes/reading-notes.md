# Reading notes: arXiv 2607.26117

## 1. What is self-repair? What does the model see when it retries?
when the code fails, you give the model back its own broken program + the test output and ask it to fix it. the paper's point is that people always compare this to "don't retry at all," which mixes up two things: the value of the feedback and the value of just getting another shot (Intro, p.1).

## 2. What is blind resampling? How is it different?
same original prompt, sampled again, zero mention of the failed attempt. it's the "placebo" control. the paper says self-repair should only get credit for what it does beyond k uninformed retries.

## 3. The four retry conditions (what each adds to the prompt) (Section 3, p.2)
- resample: nothing added. measures the value of just one more draw
- placebo: failed code + a content-free "this was wrong." measures re-reading your own attempt
- feedback: failed code + real test output (failing input, expected, observed). measures the diagnostic info
- reflect: feedback + "diagnose the failure in words first." measures verbal reasoning
going resample → placebo isolates "seeing your own code," placebo → feedback isolates "the actual info."

## 4. Task and score (Section 3, p.2)
MBPP+ (378 short python function tasks) from EvalPlus, which adds way more tests than the original MBPP. HumanEval+ (164) is secondary and too small (only 32–75 failing tasks per cell). pass@1 = passes all tests. they score by differential testing: a candidate passes an input if it matches the reference solution on that input.
setup: Qwen2.5-Coder 1.5B/3B/7B, quantized, on one 6GB GPU. first try is greedy; retries at temp 0.8 (greedy retries just give the identical program back). max 8 retries, a task stops once it passes. one k=8 run gives you pass@1 at every k ≤ 8.

## 5. Main findings (Sections 4–8)
- pass@1 at k=8 (Table 1):
  - 1.5B: resample .749, placebo/feedback/reflect all .688
  - 3B: resample .778, placebo .709, feedback .735, reflect .743
  - 7B: resample .820, placebo .802, feedback .810, reflect .828
- blind resampling is best at 1.5B and 3B, tied at 7B, and cheapest everywhere (2.5–5.5x fewer tokens)
- feedback − placebo is basically zero at every scale (+0.000, +0.026, +0.008), so the actual error info adds nothing measurable
- seeing your own failed code hurts: placebo − resample is −0.061 at 1.5B (p=0.006), −0.069 at 3B
- most gains happen in the first 2 retries (46–53% of all gain by k=2); basically nothing after k=7
- mechanism = anchoring: shown its old code, the model makes near-identical code in 33–68% of retries vs 2–14% for blind resampling (Section 5)
- reflection weakens the anchor a bit but costs way more tokens (Section 7)
- retrieved examples from other tasks do nothing, bounded to ±3.5 points (Section 6), so the harm is specifically about seeing your OWN code, not prompt length
- holds at full precision and on a second model family, DeepSeek-Coder (Section 8)
- the penalty shrinks as the model gets better: correlation with baseline quality r=0.96 (Table 4). 7B baseline is only 0.709

## 6. What they did not test (copy the exact sentence from the PDF)
- Section 10, Conclusion, p.6, last paragraph, starts "The capability relationship suggests the sharpest remaining test: ..." → they say the next test is a model whose first attempts are strong enough that anchoring costs nothing, and that this is "not far beyond the 7B point." ← main gap candidate
- Section 9, "Threats to validity," p.6–7 → arms use different token amounts because of early exit; feedback quotes failing inputs from the same tests used for scoring (possible leakage)
- Section 9, p.6, the paragraph after that → scope is one benchmark family, function-level code only, lexical (not semantic) retrieval, and one reflection prompt wording
- Section 10, last sentence → semantic retrieval or distilled lessons instead of raw examples is untested

## Ideas for my gap
- does blind resampling still beat self-repair with a much stronger model like haiku, where first attempts are way better than 7B? the paper literally names this as "the sharpest remaining test" (Sec 10)
- since most gains come by k=2, does the ordering hold with a tiny budget like k=2 instead of 8? (cheaper for me too)
- arms are compared at matched attempts, not matched tokens (Sec 9), so does the result change if you compare at equal tokens?

## For the plan gate (run B)
- plan must fix the Haiku model ID, first-attempt decoding (greedy like the paper), retry temperature (0.8), and the exact prompt before Stage 1
- failures must be scored with the paper's rule: EvalPlus differential testing against the reference, or F near 30 could be off
