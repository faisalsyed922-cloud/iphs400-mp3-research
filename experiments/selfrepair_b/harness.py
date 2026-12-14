"""Run B harness (reimplemented; no code copied from the unlicensed upstream repo).

Arms, all sharing one first attempt per task (attempt 1, API default decoding):
  A  self-repair : original prompt + previous failed program + first failing ORIGINAL MBPP assertion (expected vs actual)
  B  blind       : original prompt only
  C  placebo     : original prompt + previous failed program + generic "failed" sentence, no test output
Budget: up to 2 retries per arm (3 attempts total), stop on the first full MBPP+ pass.
Temperature is not settable for claude-haiku-5-5, so all calls use API default decoding (see T_FIRST).
"""
import ast
import json
import re
import subprocess
import sys
import tempfile

from mbpp_scorer import score_program, run_outcomes

MODEL = "claude-haiku-5-5"
MAX_TOKENS = 1024
# claude-haiku-5-5 rejects the temperature parameter (HTTP 400 "Extra inputs are not permitted", probe 2026-12-13).
# So every call uses the API's default decoding, identical across arms. None = do not send the parameter.
T_FIRST = None
T_RETRY = None
# Haiku 5.5 list price, prompts up to 100K tokens, from platform.claude.com/docs/en/about-claude/pricing (fetched 2026-12-13)
PRICE_IN_PER_TOK = 0.10 / 1_000_000
PRICE_OUT_PER_TOK = 0.50 / 1_000_000
INSTR = "Return only the code in a single ```python block."
PLACEBO = "Your solution failed the tests. Write a corrected, different solution."
PASSED_EXAMPLES = "Your solution passed the example assertions but failed the full test suite."
QUOTED_OK = "Your solution produced the expected output on the quoted input but failed the full test suite."


class BudgetExceeded(Exception):
    pass


class Budget:
    """Hard caps. Calls are counted before each request; spend is computed from logged usage."""

    def __init__(self, max_calls, max_usd):
        self.max_calls = max_calls
        self.max_usd = max_usd
        self.calls = 0
        self.usd = 0.0

    def check_before(self):
        if self.calls >= self.max_calls:
            raise BudgetExceeded(f"call cap {self.max_calls} reached")
        if self.usd >= self.max_usd:
            raise BudgetExceeded(f"spend cap ${self.max_usd} reached (${self.usd:.4f})")

    def record(self, in_tok, out_tok):
        self.calls += 1
        self.usd += in_tok * PRICE_IN_PER_TOK + out_tok * PRICE_OUT_PER_TOK


def extract_code(text):
    m = re.search(r"```(?:python)?[ \t]*\n(.*?)```", text, re.S)
    return m.group(1) if m else text


def base_prompt(task):
    return f"{task['prompt'].strip()}\n\nWrite the function named `{task['entry_point']}`. {INSTR}"


def build_prompt(task, arm, prev_code=None, feedback=None):
    base = base_prompt(task)
    if arm in ("first", "B"):
        return base
    prev = f"Your previous attempt:\n```python\n{prev_code}\n```\n\n"
    if arm == "A":
        return (f"{base}\n\n{prev}It failed this test:\n{feedback}\n\n"
                f"Write a corrected version of `{task['entry_point']}`. {INSTR}")
    if arm == "C":
        return f"{base}\n\n{prev}{PLACEBO} {INSTR}"
    raise ValueError(arm)


_FB_SCRIPT = """
import ast, json, sys
CAND = {cand!r}
LINES = {lines!r}
ns = {{}}
try:
    exec(compile(CAND, "<prog>", "exec"), ns)
except BaseException as e:
    print("__FB__" + json.dumps({{"kind": "load", "msg": type(e).__name__ + ": " + str(e)[:200]}})); sys.exit(0)
for line in LINES:
    src = line.strip()
    try:
        stmt = ast.parse(src).body[0]
    except Exception:
        continue
    if isinstance(stmt, ast.Assert) and isinstance(stmt.test, ast.Compare) and len(stmt.test.ops) == 1 and isinstance(stmt.test.ops[0], ast.Eq):
        try:
            actual = eval(compile(ast.Expression(stmt.test.left), "<a>", "eval"), ns)
        except BaseException as e:
            print("__FB__" + json.dumps({{"kind": "raised", "line": src, "msg": type(e).__name__ + ": " + str(e)[:200]}})); sys.exit(0)
        try:
            expected = eval(compile(ast.Expression(stmt.test.comparators[0]), "<e>", "eval"), ns)
        except BaseException:
            expected = None
        if not (actual == expected):
            print("__FB__" + json.dumps({{"kind": "mismatch", "line": src, "expected": repr(expected)[:200], "actual": repr(actual)[:200]}})); sys.exit(0)
    else:
        try:
            exec(compile(src, "<a>", "exec"), ns)
        except AssertionError:
            print("__FB__" + json.dumps({{"kind": "assert", "line": src}})); sys.exit(0)
        except BaseException as e:
            print("__FB__" + json.dumps({{"kind": "raised", "line": src, "msg": type(e).__name__ + ": " + str(e)[:200]}})); sys.exit(0)
print("__FB__" + json.dumps({{"kind": "none"}}))
"""


def original_feedback(code, task):
    """Feedback for self-repair: the first failing ORIGINAL MBPP assertion, with expected and actual values.

    Uses only task['assertion'] (the original MBPP asserts), never the MBPP+ base/plus inputs.
    If every original assertion passes but the full scorer still fails, returns a generic sentence
    that reveals no test data.
    """
    lines = [l for l in task["assertion"].splitlines() if l.strip()]
    script = _FB_SCRIPT.format(cand=code, lines=lines)
    with tempfile.TemporaryDirectory() as d:
        try:
            proc = subprocess.run([sys.executable, "-I", "-"], input=script, capture_output=True,
                                  text=True, timeout=10, cwd=d)
            out = proc.stdout
        except subprocess.TimeoutExpired:
            return "The code timed out when run on the example assertions."
    fb = None
    for ln in out.splitlines():
        if ln.startswith("__FB__"):
            fb = json.loads(ln[len("__FB__"):])
    if fb is None:
        return "The code produced no result when run on the example assertions."
    k = fb["kind"]
    if k == "none":
        return PASSED_EXAMPLES
    if k == "load":
        return f"The code failed to load: {fb['msg']}."
    if k == "raised":
        return f"The assertion `{fb['line']}` raised {fb['msg']}."
    if k == "mismatch":
        return (f"The assertion `{fb['line']}` failed: the function returned {fb['actual']}, "
                f"but the expected value is {fb['expected']}.")
    return f"The assertion `{fb['line']}` failed."


def quoted_input_feedback(code, task, q):
    """Section 2a feedback for arm A: the quoted plus input q, with the previous program's output and the expected output.
    Uses one scoring input (q), which is excluded from scoring for this task in every arm."""
    r = run_outcomes(code, task, only=q)
    if "load_error" in r:
        return f"The code failed to load: {r['load_error']}: {r.get('load_msg', '')}."
    if "outcomes" not in r:
        return "The code did not produce a result on the quoted example input."
    o = r["outcomes"][0]
    if o["status"] == "ok":
        return QUOTED_OK
    args = list(task["base_input"]) + list(task["plus_input"])
    args = args[q]
    call = f"{task['entry_point']}(" + ", ".join(repr(x) for x in args) + ")"
    if o["status"] == "timeout":
        return f"The call {call} did not finish within 10 seconds. The expected value is {o['expected']}."
    if o["status"] == "wrong_output":
        return f"The call {call} returned {o['got']}, but the expected value is {o['expected']}."
    return f"The call {call} raised {o['status'].split(':', 1)[-1]}. The expected value is {o['expected']}."


def anthropic_call(prompt, temperature):
    """Real Messages API call. Imported lazily so unit tests never touch the network."""
    import anthropic
    client = anthropic.Anthropic()
    kwargs = dict(model=MODEL, max_tokens=MAX_TOKENS, messages=[{"role": "user", "content": prompt}])
    if temperature is not None:
        kwargs["temperature"] = temperature
    r = client.messages.create(**kwargs)
    text = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
    return text, r.usage.input_tokens, r.usage.output_tokens


def model_attempt(task, arm, attempt, prev_code, feedback, temperature, call_model, budget):
    prompt = build_prompt(task, arm, prev_code, feedback)
    budget.check_before()
    text, tin, tout = call_model(prompt, temperature)
    budget.record(tin, tout)
    code = extract_code(text)
    score = score_program(code, task, exclude=task.get("exclude"))  # section 2a: quoted input excluded
    return {
        "arm": arm, "attempt": attempt, "temperature": temperature,
        "input_tokens": tin, "output_tokens": tout,
        "cost_usd": tin * PRICE_IN_PER_TOK + tout * PRICE_OUT_PER_TOK,
        "passed": score["passed"], "reason": score["reason"],
        "code": code, "response": text, "prompt": prompt, "feedback": feedback,
    }


def solve_with_retries(task, arm, first, call_model, budget, max_retries=2):
    """first: a failed attempt dict (must contain 'code' and 'passed': False). Returns all attempts."""
    attempts = [first]
    for k in range(1, max_retries + 1):
        if attempts[-1]["passed"]:
            break
        prev_code = attempts[-1]["code"]
        if arm == "A":
            if task.get("quoted") is not None:  # section 2a task
                fb = quoted_input_feedback(prev_code, task, task["quoted"])
            else:
                fb = original_feedback(prev_code, task)
            r = model_attempt(task, "A", k + 1, prev_code, fb, T_RETRY, call_model, budget)
        elif arm == "B":
            r = model_attempt(task, "B", k + 1, None, None, T_RETRY, call_model, budget)
        elif arm == "C":
            r = model_attempt(task, "C", k + 1, prev_code, None, T_RETRY, call_model, budget)
        else:
            raise ValueError(arm)
        r.update(similarity(r["code"], prev_code))  # similarity to the attempt it follows
        r["prev_attempt"] = attempts[-1].get("attempt", 1)
        attempts.append(r)
    return attempts


# ---- Similarity between a retry and the attempt it follows (logged for all arms, no extra calls) ----
import difflib
import io
import tokenize

NEAR_IDENTICAL_RATIO = 0.95  # pre-registered threshold for "near-identical" (see plan §5b)


def normalize_code(code):
    """Drop comments and blank lines, collapse runs of whitespace. Code text is otherwise unchanged."""
    out = []
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(code).readline))
        keep = [t for t in toks if t.type not in (tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER)]
        return " ".join(t.string for t in keep)
    except (tokenize.TokenError, IndentationError, SyntaxError):
        for line in code.splitlines():
            line = line.split("#", 1)[0] if "#" in line and not ('"' in line or "'" in line) else line
            if line.strip():
                out.append(" ".join(line.split()))
        return " ".join(out)


def similarity(retry_code, prev_code):
    """Returns dict: ratio (difflib on normalised code), identical (normalised equal), near_identical (ratio >= 0.95)."""
    a, b = normalize_code(retry_code), normalize_code(prev_code)
    ratio = difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()
    return {"ratio": round(ratio, 4), "identical": a == b, "near_identical": ratio >= NEAR_IDENTICAL_RATIO or a == b}
