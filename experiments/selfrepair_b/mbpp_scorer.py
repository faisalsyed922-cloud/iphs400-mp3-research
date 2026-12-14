"""Run B scorer for MBPP+ candidate programs.

Reimplemented for this project (not copied from github.com/vermayuvraj/self-improving-agent, no license).
Semantics follow EvalPlus MBPP+: a program passes a task if, for every scored input (base_input + plus_input,
minus any excluded index), its output equals the canonical solution's output within atol.

Notes on the scorer (see refine-logs/EXPERIMENT_PLAN.md §5a):
- TIMEOUT_S is 60 s per task (the reference solution for Mbpp/599 needs about 21 s).
- Inputs are passed as a pickle (inf/nan do not survive repr).
- re.Match objects compare by (span, text) after normalisation. Raw equality is tried first.
- exclude: index into base_input + plus_input that is removed from scoring (section 2a quoted input).
- run_outcomes: per-input status (ok / wrong_output / timeout / runtime:*) with a per-input alarm, used to find the
  first failing plus input and to build feedback.
"""
import base64
import json
import pickle
import subprocess
import sys
import tempfile

TIMEOUT_S = 60.0
PER_INPUT_S = 10.0

_SCRIPT = """
import base64, copy, json, math, pickle, re, sys
CAND = {cand!r}
CANON = {canon!r}
ENTRY = {entry!r}
INPUTS = pickle.loads(base64.b64decode({inputs_b64!r}))
ATOL = {atol!r}

def load(src):
    ns = {{}}
    exec(compile(src, "<prog>", "exec"), ns)
    return ns[ENTRY]

def norm(x):
    if isinstance(x, re.Match):
        return ("re.Match", x.span(), x.group(0))
    if isinstance(x, (list, tuple)):
        return type(x).__name__, [norm(v) for v in x]
    return x

def same(a, b):
    if a == b:
        return True
    a, b = norm(a), norm(b)
    if a == b:
        return True
    if isinstance(a, float) and isinstance(b, float):
        return (math.isnan(a) and math.isnan(b)) or math.isclose(a, b, abs_tol=ATOL)
    return False

out = {{"passed": True, "n_inputs": len(INPUTS), "fail_index": None, "reason": None}}
try:
    canon = load(CANON)
except BaseException as e:
    out.update(passed=False, reason="canonical_load:" + type(e).__name__)
    print("__RESULT__" + json.dumps(out)); sys.exit(0)
try:
    cand = load(CAND)
except BaseException as e:
    out.update(passed=False, reason="candidate_load:" + type(e).__name__)
    print("__RESULT__" + json.dumps(out)); sys.exit(0)

for i, args in enumerate(INPUTS):
    try:
        expected = canon(*copy.deepcopy(args))
    except BaseException as e:
        out.update(passed=False, fail_index=i, reason="canonical_error:" + type(e).__name__)
        break
    try:
        got = cand(*copy.deepcopy(args))
    except BaseException as e:
        out.update(passed=False, fail_index=i, reason="runtime:" + type(e).__name__)
        break
    if not same(got, expected):
        out.update(passed=False, fail_index=i, reason="wrong_output")
        break
print("__RESULT__" + json.dumps(out))
"""

_OUTCOME_SCRIPT = """
import base64, copy, json, math, pickle, re, signal, sys
CAND = {cand!r}
CANON = {canon!r}
ENTRY = {entry!r}
INPUTS = pickle.loads(base64.b64decode({inputs_b64!r}))
ATOL = {atol!r}
PER = {per!r}
ONLY = {only!r}

def norm(x):
    if isinstance(x, re.Match):
        return ("re.Match", x.span(), x.group(0))
    if isinstance(x, (list, tuple)):
        return type(x).__name__, [norm(v) for v in x]
    return x

def same(a, b):
    if a == b:
        return True
    a, b = norm(a), norm(b)
    if a == b:
        return True
    if isinstance(a, float) and isinstance(b, float):
        return (math.isnan(a) and math.isnan(b)) or math.isclose(a, b, abs_tol=ATOL)
    return False

class _Timeout(BaseException):
    pass

def _on_alarm(signum, frame):
    raise _Timeout()

signal.signal(signal.SIGALRM, _on_alarm)

def load(src):
    ns = {{}}
    exec(compile(src, "<prog>", "exec"), ns)
    return ns[ENTRY]

try:
    canon = load(CANON)
    cand = load(CAND)
except BaseException as e:
    print("__OUT__" + json.dumps({{"load_error": type(e).__name__, "load_msg": str(e)[:200]}})); sys.exit(0)

res = []
idx = range(len(INPUTS)) if ONLY is None else [ONLY]
for i in idx:
    args = INPUTS[i]
    exp = None
    got = None
    signal.setitimer(signal.ITIMER_REAL, PER)
    try:
        exp = canon(*copy.deepcopy(args))
        got = cand(*copy.deepcopy(args))
        status = "ok" if same(got, exp) else "wrong_output"
    except _Timeout:
        status = "timeout"
    except BaseException as e:
        status = "runtime:" + type(e).__name__
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
    res.append({{"i": i, "status": status, "expected": repr(exp)[:300], "got": repr(got)[:300]}})
print("__OUT__" + json.dumps({{"outcomes": res}}))
"""


def _inputs(task):
    return list(task["base_input"]) + list(task["plus_input"])


def score_program(candidate_code, task, exclude=None):
    """Score one candidate against one MBPP+ task. exclude: input index removed from scoring."""
    all_inputs = _inputs(task)
    inputs = [x for i, x in enumerate(all_inputs) if i != exclude]
    script = _SCRIPT.format(
        cand=candidate_code,
        canon=task["canonical_solution"],
        entry=task["entry_point"],
        inputs_b64=base64.b64encode(pickle.dumps(inputs)).decode("ascii"),
        atol=task.get("atol", 0) or 0,
    )
    with tempfile.TemporaryDirectory() as d:
        try:
            proc = subprocess.run([sys.executable, "-I", "-"], input=script, capture_output=True,
                                  text=True, timeout=TIMEOUT_S, cwd=d)
        except subprocess.TimeoutExpired:
            return {"passed": False, "reason": "timeout", "fail_index": None,
                    "n_inputs": len(inputs), "timed_out": True}
    for line in proc.stdout.splitlines():
        if line.startswith("__RESULT__"):
            res = json.loads(line[len("__RESULT__"):])
            res["timed_out"] = False
            return res
    return {"passed": False, "reason": "no_result:exit" + str(proc.returncode),
            "fail_index": None, "n_inputs": len(inputs), "timed_out": False,
            "stderr_tail": proc.stderr[-300:]}


def run_outcomes(candidate_code, task, only=None, total_s=None):
    """Per-input outcomes. only=None runs every input; only=k runs input k alone.
    Returns {"outcomes": [{i, status, expected, got}, ...]} or {"error": ...}."""
    script = _OUTCOME_SCRIPT.format(
        cand=candidate_code,
        canon=task["canonical_solution"],
        entry=task["entry_point"],
        inputs_b64=base64.b64encode(pickle.dumps(_inputs(task))).decode("ascii"),
        atol=task.get("atol", 0) or 0,
        per=PER_INPUT_S,
        only=only,
    )
    with tempfile.TemporaryDirectory() as d:
        try:
            proc = subprocess.run([sys.executable, "-I", "-"], input=script, capture_output=True,
                                  text=True, timeout=total_s or TIMEOUT_S * 3, cwd=d)
        except subprocess.TimeoutExpired:
            return {"error": "total_timeout"}
    for line in proc.stdout.splitlines():
        if line.startswith("__OUT__"):
            return json.loads(line[len("__OUT__"):])
    return {"error": "no_output:exit" + str(proc.returncode)}
