"""Unit tests for the Run B harness. Uses only mock models: no API calls. Run: uv run --with evalplus python -I test_harness.py"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from evalplus.data import get_mbpp_plus  # noqa: E402
import harness as H  # noqa: E402

T = get_mbpp_plus()
task = T["Mbpp/404"]  # minimum(a, b)
GOOD = "def minimum(a, b):\n    return min(a, b)\n"
BAD = "def minimum(a, b):\n    return a\n"
STUB = "def minimum(a, b):\n    return None\n"


def mock(responses):
    calls = []
    def f(prompt, temperature):
        calls.append((prompt, temperature))
        text = responses[min(len(calls) - 1, len(responses) - 1)]
        return text, 100, 50
    f.calls = calls
    return f


# 1. code extraction
assert H.extract_code("hi\n```python\nx = 1\n```\nbye") == "x = 1\n"
assert H.extract_code("def f(): pass") == "def f(): pass"

# 2. arm prompts
p_first = H.build_prompt(task, "first")
assert "failed" not in p_first and "previous" not in p_first
p_B = H.build_prompt(task, "B", prev_code=BAD, feedback="x")
assert "previous" not in p_B and BAD not in p_B and "It failed" not in p_B
p_A = H.build_prompt(task, "A", prev_code=BAD, feedback="The assertion `assert minimum(1,2) == 1` failed: the function returned 2, but the expected value is 1.")
assert BAD in p_A and "returned 2" in p_A and "expected value is 1" in p_A
p_C = H.build_prompt(task, "C", prev_code=BAD)
assert BAD in p_C and H.PLACEBO in p_C and "returned" not in p_C and "expected" not in p_C

# 3. original-assertion feedback: wrong code gets a mismatch with expected/actual; correct code gets the generic line
WRONG = "def minimum(a, b):\n    return max(a, b)\n"  # fails original assert minimum(1,2) == 1
fb_wrong = H.original_feedback(WRONG, task)
assert "returned 2" in fb_wrong and "expected value is 1" in fb_wrong, fb_wrong
# BAD passes all original asserts but fails the full scorer: generic sentence, no test data
assert H.original_feedback(BAD, task) == H.PASSED_EXAMPLES
assert H.original_feedback(GOOD, task) == H.PASSED_EXAMPLES
assert "failed to load" in H.original_feedback("def minimum(:", task)

# 4. retries stop on first full pass; token and cost logging
budget = H.Budget(max_calls=20, max_usd=10.0)
first = {"code": BAD, "passed": False}
m = mock(["```python\n" + GOOD + "```"])
attempts = H.solve_with_retries(task, "B", first, m, budget, max_retries=2)
assert len(m.calls) == 1, "should stop after the first passing retry"
assert attempts[-1]["passed"] and attempts[-1]["attempt"] == 2
assert attempts[-1]["input_tokens"] == 100 and attempts[-1]["output_tokens"] == 50
assert abs(attempts[-1]["cost_usd"] - (100 * 0.10 + 50 * 0.50) / 1e6) < 1e-12
assert budget.calls == 1

# 5. full loop with two failing retries makes exactly 2 retry calls and no more
budget = H.Budget(max_calls=20, max_usd=10.0)
m = mock(["```python\n" + BAD + "```"])
attempts = H.solve_with_retries(task, "A", {"code": BAD, "passed": False}, m, budget, max_retries=2)
assert len(m.calls) == 2 and len(attempts) == 3 and not attempts[-1]["passed"]
assert all(t == H.T_RETRY for _, t in m.calls)
assert "previous" in m.calls[0][0] and "It failed this test" in m.calls[0][0]  # arm A used feedback

# 6. placebo and blind retries use the right temperature and prompts
budget = H.Budget(max_calls=20, max_usd=10.0)
m = mock(["```python\n" + BAD + "```"])
H.solve_with_retries(task, "C", {"code": BAD, "passed": False}, m, budget, max_retries=1)
assert H.PLACEBO in m.calls[0][0] and "returned" not in m.calls[0][0]

# 7. budget caps are enforced before the call is made
budget = H.Budget(max_calls=1, max_usd=10.0)
m = mock(["```python\n" + BAD + "```"])
try:
    H.solve_with_retries(task, "B", {"code": BAD, "passed": False}, m, budget, max_retries=2)
    raise SystemExit("FAIL: call cap not enforced")
except H.BudgetExceeded:
    assert len(m.calls) == 1
budget = H.Budget(max_calls=20, max_usd=0.0)
try:
    budget.check_before()
    raise SystemExit("FAIL: spend cap not enforced")
except H.BudgetExceeded:
    pass

print("all harness tests passed")

# 8. similarity: comments and whitespace ignored; a real change is not near-identical
assert H.similarity("def f(x):\n    return x  # note\n", "def f(x):\n\n    return x\n")["identical"]
s_diff = H.similarity("def f(x):\n    return x + 1\n", "def f(x):\n    return x\n")
assert not s_diff["identical"] and s_diff["ratio"] < 1.0
assert H.similarity("def f(x):\n    return x\n", "def f(x):\n    return x\n")["near_identical"]
print("similarity tests passed")
