"""Run B scorer for MBPP+ candidate programs.

Reimplemented for this project (not copied from github.com/vermayuvraj/self-improving-agent,
which has no license). Semantics follow EvalPlus MBPP+: a program passes a task if, for every
input in base_input + plus_input, its output equals the canonical solution's output (within atol).

Changes from the first draft, made after the reference gate failed (see results/run-B/reference_check.json):
- TIMEOUT_S 5 -> 60 s per task. The canonical solutions themselves need up to ~21 s on Mbpp/599.
- Inputs are passed as a pickle, not a repr. Some inputs contain inf/nan, which do not round-trip through repr.
- Raw equality is tried before normalisation, so large outputs are not copied unless needed.
- re.Match objects are normalised to (span, matched text) before comparison, because two equal
  matches are different objects and compare unequal.
Each candidate runs in its own subprocess, in an empty temp directory.
"""
import base64
import json
import pickle
import subprocess
import sys
import tempfile

TIMEOUT_S = 60.0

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


def score_program(candidate_code, task):
    """Score one candidate program against one MBPP+ task row.

    task: dict with keys entry_point, canonical_solution, base_input, plus_input, atol.
    Returns dict: passed (bool), reason, fail_index, n_inputs, timed_out.
    """
    inputs = list(task["base_input"]) + list(task["plus_input"])
    script = _SCRIPT.format(
        cand=candidate_code,
        canon=task["canonical_solution"],
        entry=task["entry_point"],
        inputs_b64=base64.b64encode(pickle.dumps(inputs)).decode("ascii"),
        atol=task.get("atol", 0) or 0,
    )
    with tempfile.TemporaryDirectory() as d:
        try:
            proc = subprocess.run(
                [sys.executable, "-I", "-"],
                input=script, capture_output=True, text=True,
                timeout=TIMEOUT_S, cwd=d,
            )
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
