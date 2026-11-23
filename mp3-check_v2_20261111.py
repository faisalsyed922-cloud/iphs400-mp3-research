#!/usr/bin/env python3
"""MP3 checker, rubric mp3-v2-20261111 (IPHS 400, Fall 2026).

Two commands, standard library only. Run both from the root of YOUR project repository:

    uv run python mp3-check_v2_20261111.py collect   # copy raw Claude Code transcripts into transcripts/
    uv run python mp3-check_v2_20261111.py check     # run the 56 script checks of the rubric

`collect` copies every session file that Claude Code saved for this project from
~/.claude/projects/ into transcripts/, replaces anything that looks like an Anthropic API key with
[REDACTED-API-KEY], and writes transcripts/INDEX.md (one row per session) and
transcripts/DIALOGUE.md (every turn you typed, with the end of the agent message it answers).

`check` prints PASS, FAIL or SKIP for each script check and writes notes/check-output.md. The
instructor runs this same file on your mp3-final tag. The 44 human checks are listed as HUMAN: the
script cannot decide them, the instructor does, from the place your REPORT.md points to.

Options: check --no-build (do not rebuild the PDF), --online (look references up on arXiv and Crossref),
--count-sdk-turns (instructor's simulated example only), collect --also DIR (an extra session folder).
"""
import argparse, gzip, json, re, shutil, subprocess, sys, tempfile, time, urllib.parse, urllib.request
from collections import Counter
from pathlib import Path

RUBRIC = "mp3-v2-20261111"
KEY_RE = re.compile(r"sk-ant-[A-Za-z0-9_\-]{16,}")
GATE = "[[GATE:"
DECISION_RE = re.compile(r"DECISION:\s*\**\s*(ACCEPT|REJECT|MODIFY)", re.I)
BUDGET_RE = re.compile(r"\b\d[\d,]*\s+(?:\w+\s+){0,2}calls?\b|\bno (?:more|further|extra|new) (?:\w+\s+){0,2}calls?\b", re.I)
NOISE_PREFIX = ("<task-notification", "<local-command", "<system-reminder", "[Request interrupted", "Caveat:", "<bash-", "<user-prompt-submit-hook")
SUBSTANTIVE_WORDS = 25


# ---------------------------------------------------------------- transcripts
def open_text(path):
    if str(path).endswith(".gz"):
        return gzip.open(path, "rt", encoding="utf-8", errors="replace")
    return open(path, encoding="utf-8", errors="replace")


def text_of(content):
    """Text of a message; None when the record is a tool result and not something a person typed."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        if any(isinstance(c, dict) and c.get("type") == "tool_result" for c in content):
            return None
        return "\n".join(c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text")
    return None


def parse_session(path):
    """One session file -> summary dict with its turns in file order."""
    s = {"file": Path(path).name, "path": str(path), "bad": 0, "records": 0, "models": Counter(), "turns": [],
         "assistant": [], "gates": 0, "first": None, "last": None, "session_id": None, "modes": Counter(),
         "has_origin": False, "cwd": None}
    last_text, idx = "", 0
    with open_text(path) as fh:
        for line in fh:
            idx += 1
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except Exception:
                s["bad"] += 1
                continue
            s["records"] += 1
            ts = r.get("timestamp")
            if ts:
                s["first"] = s["first"] or ts
                s["last"] = ts
            s["session_id"] = s["session_id"] or r.get("sessionId")
            s["cwd"] = s["cwd"] or r.get("cwd")
            msg = r.get("message") or {}
            kind = r.get("type")
            if kind == "assistant":
                model = msg.get("model")
                if model and model.startswith("claude-"):
                    s["models"][model] += 1
                txt = text_of(msg.get("content")) or ""
                if txt.strip():
                    last_text = txt
                    s["assistant"].append((idx, txt))
                    if GATE in txt:
                        s["gates"] += 1
            elif kind == "user":
                if "turnOrigin" in r or "promptSource" in r:
                    s["has_origin"] = True
                if r.get("permissionMode"):
                    s["modes"][r["permissionMode"]] += 1
                if r.get("isMeta") or r.get("isCompactSummary") or r.get("isSidechain"):
                    continue
                txt = text_of(msg.get("content"))
                if txt is None or not txt.strip() or txt.lstrip().startswith(NOISE_PREFIX):
                    continue
                origin = r.get("turnOrigin") or ("human" if r.get("promptSource") == "typed" else None)
                command = "<command-name>" in txt
                s["turns"].append({"idx": idx, "ts": ts, "text": txt, "origin": origin, "command": command,
                                   "before": last_text, "has_before": bool(last_text)})
    return s


def is_human(turn, session):
    if turn["origin"] == "human":
        return True
    if turn["origin"] is None and not session["has_origin"]:
        return True                      # older Claude Code: no origin field at all
    return bool(session.get("count_sdk") and turn["origin"] == "sdk")


def load_transcripts(root, count_sdk=False):
    tdir = root / "transcripts"
    files = sorted(p for p in tdir.glob("*.jsonl*") if p.suffix in (".jsonl", ".gz")) if tdir.is_dir() else []
    sessions = [parse_session(p) for p in files]
    for s in sessions:
        s["count_sdk"] = count_sdk and s["gates"] > 0      # simulated example: only where the agent stopped at gates
        s["human"] = [t for t in s["turns"] if is_human(t, s) and not t["command"]]
        s["commands"] = [t for t in s["turns"] if t["command"]]
        s["run_a"] = any("AUTO_PROCEED: true" in t["text"] for t in s["turns"])
        s["steering"] = [] if s["run_a"] else [t for t in s["human"] if t["has_before"]]
    return sessions


def words(text):
    return len(re.findall(r"\S+", text))


def norm(text):
    """Normalise for quote matching: quotes, markdown marks and whitespace do not count."""
    text = text.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    text = text.replace("\u2014", "-").replace("\u2013", "-").replace("\u2212", "-")
    text = re.sub(r"[*_`~\\]", "", text)
    return re.sub(r"\s+", " ", text).strip().lower()


def quote_in(quote, haystack, min_words):
    """True if the quote (parts separated by ... must all appear, in order) is in the haystack."""
    parts = [p for p in re.split(r"\s*(?:\.\.\.|\u2026)\s*", norm(quote)) if p]
    if not parts or sum(words(p) for p in parts) < min_words:
        return False
    hay, pos = norm(haystack), 0
    for p in parts:
        pos = hay.find(p, pos)
        if pos < 0:
            return False
        pos += len(p)
    return True


# ---------------------------------------------------------------- collect
def cmd_collect(args):
    root = Path.cwd()
    enc = re.sub(r"[^A-Za-z0-9]", "-", str(root.resolve()))
    base = Path.home() / ".claude" / "projects"
    sources = [d for d in base.glob("*") if d.is_dir() and (d.name == enc or d.name.startswith(enc + "-"))]
    sources += [Path(a).expanduser() for a in args.also]
    if not sources:
        sys.exit(f"No session folder found for this project. Expected {base / enc}. Run this from the project "
                 f"root you started `claude` in, or pass --also <folder under ~/.claude/projects>.")
    out = root / "transcripts"
    (out / "calls").mkdir(parents=True, exist_ok=True)
    copied = redacted = 0
    for src in sources:
        for f in sorted(src.glob("*.jsonl")):
            raw = f.read_text(encoding="utf-8", errors="replace")
            clean, n = KEY_RE.subn("[REDACTED-API-KEY]", raw)
            redacted += n
            s = parse_session(f)
            single_call = not any(t["origin"] == "human" for t in s["turns"]) and sum(s["models"].values()) <= 3 and len(clean) < 200_000
            dest = (out / "calls" if single_call else out) / f.name
            other = (out if single_call else out / "calls") / f.name
            for stale in (other, Path(str(other) + ".gz")):      # the same session filed elsewhere by an earlier run
                stale.unlink(missing_ok=True)
            if len(clean.encode()) > 45_000_000:
                with gzip.open(str(dest) + ".gz", "wt", encoding="utf-8") as g:
                    g.write(clean)
                dest.unlink(missing_ok=True)
            else:
                dest.write_text(clean, encoding="utf-8")
            copied += 1
    sessions = load_transcripts(root, args.count_sdk_turns)
    write_index(root, sessions)
    write_dialogue(root, sessions)
    n_calls = len(list((out / "calls").glob("*.jsonl")))
    print(f"Copied {copied} session files from {len(sources)} folder(s): {len(sessions)} in transcripts/, "
          f"{n_calls} single-call sessions in transcripts/calls/. API keys redacted: {redacted}.")
    print("Wrote transcripts/INDEX.md and transcripts/DIALOGUE.md. Read DIALOGUE.md before you commit.")


def write_index(root, sessions):
    rows = ["# Transcript index", "", f"Generated by mp3-check ({RUBRIC}). Do not edit by hand; run `collect` again.", "",
            "| Session file | First record (UTC) | Last record (UTC) | Model(s) | Turns you typed | Replies to the agent | Gate stops | Run A |",
            "|---|---|---|---|---:|---:|---:|---|"]
    for s in sorted(sessions, key=lambda x: x["first"] or ""):
        models = ", ".join(f"{m} ({n})" for m, n in s["models"].most_common()) or "none"
        rows.append(f"| `{s['file']}` | {(s['first'] or '')[:16]} | {(s['last'] or '')[:16]} | {models} | "
                    f"{len(s['human'])} | {len(s['steering'])} | {s['gates']} | {'yes' if s['run_a'] else ''} |")
    (root / "transcripts" / "INDEX.md").write_text("\n".join(rows) + "\n", encoding="utf-8")


def write_dialogue(root, sessions):
    out = ["# Dialogue digest", "",
           "Every turn you typed, in time order, with the end of the agent message it answers. Generated by "
           "mp3-check from the raw files in this folder; the raw files are the evidence, this is the reading copy.", ""]
    for s in sorted(sessions, key=lambda x: x["first"] or ""):
        shown = s["human"] + s["commands"]
        if not shown:
            continue
        out += [f"## `{s['file']}`", "", f"Models: {', '.join(s['models']) or 'none'}. "
                f"{'Run A (AUTO_PROCEED: true). ' if s['run_a'] else ''}Records {s['records']}.", ""]
        for n, t in enumerate(sorted(shown, key=lambda t: t["idx"]), 1):
            label = "command" if t["command"] else ("reply" if t["has_before"] else "opening prompt")
            if t["has_before"] and not t["command"]:
                tail = t["before"].strip()[-700:]
                out += [f"**Agent, before turn {n}** (end of its message):", "", "> " + tail.replace("\n", "\n> "), ""]
            out += [f"### Turn {n} ({label}; record {t['idx']}; {(t['ts'] or '')[:19]}; {words(t['text'])} words)", "",
                    t["text"].strip(), ""]
    (root / "transcripts" / "DIALOGUE.md").write_text("\n".join(out) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- helpers for check
def run(cmd, cwd=None, timeout=600):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout + p.stderr
    except Exception as e:                                   # tool missing or timed out
        return 127, str(e)


def read(path):
    try:
        return Path(path).read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""


def first_existing(root, *names):
    for n in names:
        if (root / n).is_file():
            return root / n
    return None


def tex_source(root):
    main = root / "paper" / "main.tex"
    src = read(main)
    for inc in re.findall(r"\\(?:input|include)\{([^}]+)\}", src):
        p = main.parent / (inc if inc.endswith(".tex") else inc + ".tex")
        src += "\n" + read(p)
    return re.sub(r"(?<!\\)%.*", "", src)


def detex(s):
    s = re.sub(r"\\(?:cite[a-z]*|ref|label|url)\*?(?:\[[^\]]*\])*\{[^}]*\}", " ", s)
    s = re.sub(r"\$[^$]*\$", " X ", s)
    s = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?", " ", s)
    return re.sub(r"[{}~]", " ", s)


def pdf_pages(pdf):
    out = run(["pdfinfo", str(pdf)])[1]
    m = re.search(r"Pages:\s+(\d+)", out)
    if m:
        return int(m.group(1))
    try:
        return len(re.findall(rb"/Type\s*/Page[^s]", Path(pdf).read_bytes())) or None
    except Exception:
        return None


def pdf_text(pdf):
    rc, out = run(["pdftotext", "-layout", str(pdf), "-"])
    return out if rc == 0 else None


def bib_entries(root):
    text = read(root / "paper" / "references.bib")
    entries = {}
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,(.*?)(?=\n@|\Z)", text, re.S):
        if m.group(1).lower() in ("comment", "string", "preamble"):
            continue
        entries[m.group(2)] = m.group(3)
    return entries


def cite_keys(src):
    keys = set()
    for m in re.finditer(r"\\[a-zA-Z]*cite[a-zA-Z]*\*?(?:\[[^\]]*\])*\{([^}]+)\}", src):
        keys.update(k.strip() for k in m.group(1).split(",") if k.strip())
    return keys


def md_sections(text):
    """'## N. Title' sections of REPORT.md -> {N: (title, body)}."""
    out, parts = {}, re.split(r"(?m)^##\s+(\d)\.\s*(.*)$", text)
    for i in range(1, len(parts) - 2, 3):
        out[int(parts[i])] = (parts[i + 1].strip(), parts[i + 2])
    return out


def facts_table(body):
    facts = {}
    for line in body.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 2 and cells[0] and not set(cells[0]) <= set("-: "):
            facts[cells[0].lower()] = cells[1]
    return facts


def field(block, label):
    """Text after '- **Label:**' (or '- Label:') up to the next list field."""
    m = re.search(rf"(?ims)^\s*[-*]\s*\**{re.escape(label)}\**\s*:\**\s*(.*?)(?=^\s*[-*]\s*\**[A-Z][^:\n]{{1,40}}:|\Z)", block)
    return m.group(1).strip() if m else ""


def quoted(text):
    """The quotation in a field: from the first opening quote mark to the last closing one."""
    m = re.search(r'["\u201c](.+)["\u201d]', text, re.S)
    return m.group(1).strip() if m else ""


def backticked(text):
    return re.findall(r"`([^`\n]+)`", text)


def as_path(token):
    """Repo path named by a backticked token, or None when the token is a command, key or tag."""
    token = token.strip()
    if " " in token or token.startswith(("~", "/", "http", "-", "<", "$", "\\", "@")) or "*" in token or "<" in token:
        return None
    token = re.sub(r":[\w\-.,\u2013]+$", "", token)           # drop :line, :12-15 or :key
    if "/" in token or re.search(r"\.(md|tex|bib|pdf|json|jsonl|csv|py|txt|gz|toml|lock|sh|yaml|yml)$", token):
        return token
    return None


def table_rows(text, heading_word):
    """Data rows of the first markdown table under a heading that contains heading_word."""
    m = re.search(rf"(?ims)^#+[^\n]*{heading_word}[^\n]*\n(.*?)(?=^#+\s|\Z)", text)
    if not m:
        return 0
    rows = [l for l in m.group(1).splitlines() if l.strip().startswith("|")]
    return max(0, len([l for l in rows if not set(l.strip()) <= set("|-: ")]) - 1)


def lookup_reference(body):
    """Compare a .bib entry with the arXiv or Crossref record. Returns (status, detail)."""
    title = re.search(r"title\s*=\s*[{\"](.+?)[}\"]\s*,?\s*\n", body, re.S)
    author = re.search(r"author\s*=\s*[{\"](.+?)[}\"]\s*,?\s*\n", body, re.S)
    want_title = norm(re.sub(r"[{}]", "", title.group(1))) if title else ""
    first = re.sub(r"[{}]", "", author.group(1)).split(" and ")[0].strip() if author else ""
    surname = (first.split(",")[0] if "," in first else first.split()[-1] if first else "").lower()
    arx = re.search(r"(?<![\d.])(\d{4}\.\d{4,5})(?!\d)", body)
    doi = re.search(r"10\.\d{4,9}/[^\s{}\",]+", body)
    try:
        if arx:
            url = "https://export.arxiv.org/api/query?id_list=" + arx.group(1)
            xml = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "mp3-check"}), timeout=30).read().decode()
            entry = xml.split("<entry>")[1] if "<entry>" in xml else ""
            got_title = norm(re.sub(r"<[^>]+>", "", (re.findall(r"<title>(.*?)</title>", entry, re.S) or [""])[0]))
            got_authors = " ".join(re.findall(r"<name>(.*?)</name>", entry)).lower()
        elif doi:
            url = "https://api.crossref.org/works/" + urllib.parse.quote(doi.group(0))
            msg = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "mp3-check"}), timeout=30).read())["message"]
            got_title = norm((msg.get("title") or [""])[0])
            got_authors = " ".join(a.get("family", "") for a in msg.get("author", [])).lower()
        else:
            return "manual", "no arXiv ID or DOI in the entry; the instructor checks the URL by hand"
    except Exception as e:
        return "pending", f"lookup failed ({type(e).__name__}); not counted against you"
    finally:
        time.sleep(3)
    squash = lambda t: re.sub(r"[^a-z0-9]", "", t)
    if not got_title:
        return "mismatch", "no record found for this identifier"
    if squash(want_title) != squash(got_title):
        return "mismatch", f"title differs: record says '{got_title[:70]}'"
    if surname and surname not in got_authors:
        return "mismatch", f"first author '{surname}' not in the record"
    return "ok", "title and first author match the record"


# ---------------------------------------------------------------- check
class Results:
    def __init__(self):
        self.rows = []

    def add(self, cid, ok, detail):
        state = "SKIP" if ok is None else ("PASS" if ok else "FAIL")
        self.rows.append((cid, state, detail))

    def human(self, cid, detail):
        self.rows.append((cid, "HUMAN", detail))


def cmd_check(args):
    root = Path(args.repo).resolve()
    R = Results()
    paper = root / "paper"
    src = tex_source(root)
    pdf = paper / "main.pdf" if (paper / "main.pdf").is_file() else paper / "paper.pdf"
    report = read(root / "REPORT.md")
    sec = md_sections(report)
    facts = facts_table(sec.get(1, ("", ""))[1])
    sessions = load_transcripts(root, args.count_sdk_turns)
    git_ok = run(["git", "rev-parse", "--git-dir"], cwd=root)[0] == 0

    # ---- F1 the paper builds
    R.add("F1.1", (paper / "main.tex").is_file() and (paper / "references.bib").is_file(), "paper/main.tex and paper/references.bib exist")
    if args.no_build:
        R.add("F1.2", None if pdf.is_file() else False, "paper/main.pdf exists; rebuild skipped (--no-build)")
    else:
        built, how = None, "no LaTeX engine found (tectonic or latexmk); the grader rebuilds"
        if (paper / "main.tex").is_file() and (shutil.which("tectonic") or shutil.which("latexmk")):
            with tempfile.TemporaryDirectory() as tmp:
                shutil.copytree(paper, Path(tmp) / "paper")
                cmd = ["tectonic", "main.tex"] if shutil.which("tectonic") else ["latexmk", "-pdf", "-interaction=nonstopmode", "main.tex"]
                rc, out = run(cmd, cwd=Path(tmp) / "paper", timeout=900)
                built, how = rc == 0, f"`{' '.join(cmd)}` exit {rc}" + ("" if rc == 0 else ": " + out.strip()[-200:])
        R.add("F1.2", (built and pdf.is_file()) if built is not None else (None if pdf.is_file() else False), f"paper/main.pdf exists and main.tex rebuilds: {how}")
    pages = pdf_pages(pdf) if pdf.is_file() else None
    R.add("F1.3", pages is not None and 4 <= pages <= 10, f"the PDF has {pages} pages (4 to 10 required)")
    abstract = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", src, re.S)
    abs_words = words(detex(abstract.group(1))) if abstract else 0
    head_re = r"\\(?:sub)*section\*?\{([^}]*)\}|\\paragraph\*?\{([^}]*)\}|\\textbf\{([^}]{3,40})\}"
    heads = " | ".join("".join(t) for t in re.findall(head_re, src)).lower()
    need = {"introduction": r"introduction", "related work": r"related|background|prior work", "method or setup": r"method|setup|approach|design",
            "results": r"result|experiment|evaluation|finding", "limitations": r"limitation", "conclusion": r"conclusion"}
    missing = [k for k, pat in need.items() if not re.search(pat, heads)]
    R.add("F1.4", bool(abstract) and abs_words <= 250 and not missing, f"abstract {abs_words} words (250 at most); missing sections: {', '.join(missing) or 'none'}")
    ptxt = pdf_text(pdf) if pdf.is_file() else None
    scan = ptxt if ptxt is not None else detex(src)
    marks = [m for m in ("[VERIFY", "TODO", "[Author", "??", "Lorem ipsum", "[citation needed]", "XXX") if m in scan]
    R.add("F1.5", (not marks) if (ptxt is not None or src) else None, f"placeholder marks in the {'PDF text' if ptxt is not None else 'LaTeX source'}: {', '.join(marks) or 'none'}")
    floats = len(re.findall(r"\\begin\{(?:table|figure)\*?\}", src))
    R.add("F1.6", floats >= 1 and "\\caption" in src, f"{floats} table or figure environment(s) with a caption")

    # ---- F2, F3
    raw_paths = [p for p in map(as_path, backticked(facts.get("raw result rows", ""))) if p]
    raw_lines = sum(len(read(root / p).splitlines()) for p in raw_paths if (root / p).is_file())
    R.add("F2.1", bool(raw_paths) and all((root / p).is_file() for p in raw_paths) and raw_lines >= 30,
          f"raw result rows named in REPORT facts: {', '.join(raw_paths) or 'none'} ({raw_lines} rows; 30 at least)")
    R.human("F2.2", "the baseline arm implements the base paper's mechanism, and the paper names the base-paper section")
    R.human("F2.3", "three arms on the same items: base method, your change, a simple control or ablation")
    R.human("F2.4", "30 distinct items per arm, or 3 independent batches, or a stop rule written before the run fired and is reported with counts")
    R.human("F2.5", "the README's one recompute command rebuilds the main table from the committed raw rows with no model call (run in the grader's sandbox)")
    R.human("F3.1", "the plan records the debug-run baseline score before the main run (transcript or commit order shows it)")
    R.human("F3.2", "ceiling or floor decision: if the debug baseline was within 5 points of 0% or 100%, the plan says what changed or why the run went ahead")
    R.human("F3.3", "every rate in the abstract and the main results table has its count beside it (12/30, not only 40%)")
    R.human("F3.4", "an interval or the count of discordant items for the main comparison, and one sentence on the small-sample limit")

    # ---- T1 transcripts
    tdir = root / "transcripts"
    R.add("T1.1", bool(sessions) and all(s["bad"] == 0 and s["records"] > 0 for s in sessions),
          f"{len(sessions)} raw session file(s) in transcripts/; unparseable lines: {sum(s['bad'] for s in sessions)}")
    interactive = [s for s in sessions if s["human"]]
    n_human = sum(len(s["human"]) for s in sessions)
    R.add("T1.2", bool(interactive), f"{len(interactive)} session(s) contain turns you typed ({n_human} turns in total)")
    entry = [t for s in sessions for t in s["turns"] if "/research-pipeline" in t["text"] and re.search(r"ref paper\s*:", t["text"], re.I)]
    R.add("T1.3", bool(entry), "`/research-pipeline ... ref paper:` appears in a turn of a transcript" + ("" if entry else " (not found)"))
    run_a_dir = (root / "runs" / "A").is_dir() and any((root / "runs" / "A").iterdir())
    tag_a = git_ok and run(["git", "rev-parse", "-q", "--verify", "mp3-run-a^{commit}"], cwd=root)[0] == 0
    sess_a = any(s["run_a"] for s in sessions)
    R.add("T1.4", bool(run_a_dir and (tag_a or sess_a)), f"run A: runs/A/ {'present' if run_a_dir else 'missing'}; tag mp3-run-a {'found' if tag_a else 'not found'}; AUTO_PROCEED: true session {'found' if sess_a else 'not found'}")
    lead = max(sessions, key=lambda s: len(s["human"]), default=None)
    exec_model = lead["models"].most_common(1)[0][0] if lead and lead["models"] else None
    reviewers = [s for s in sessions if s["models"] and s is not lead and s["models"].most_common(1)[0][0] != exec_model]
    R.add("T1.5", bool(reviewers), f"{len(reviewers)} session(s) run by a model other than the executor ({exec_model}); if 0, the instructor reads the raw reviewer reply files instead")
    stated = norm(facts.get("executor model", "") + " " + facts.get("reviewer model", ""))
    rev_model = reviewers[0]["models"].most_common(1)[0][0] if reviewers else None
    R.add("T1.6", bool(exec_model and rev_model and exec_model in stated and rev_model in stated),
          f"REPORT facts name the executor and reviewer models seen in the transcripts ({exec_model}, {rev_model})")
    index = read(tdir / "INDEX.md")
    R.add("T1.7", bool(sessions) and all(s["file"] in index for s in sessions) and (tdir / "DIALOGUE.md").is_file(),
          "transcripts/INDEX.md lists every session file and transcripts/DIALOGUE.md exists")
    tracked = run(["git", "ls-files"], cwd=root)[1].splitlines() if git_ok else [str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and ".git" not in p.parts]
    leaks = []
    for name in tracked:
        p = root / name
        if p.is_file() and p.stat().st_size < 80_000_000 and not name.endswith((".pdf", ".png", ".jpg")):
            fh = open_text(p)
            try:
                if KEY_RE.search(fh.read()):
                    leaks.append(name)
            except Exception:
                pass
            finally:
                fh.close()
    R.add("T1.8", not leaks, f"files containing an Anthropic API key pattern: {', '.join(leaks[:5]) or 'none'}")

    # ---- T2 the dialogue, counted
    steering = [t for s in sessions for t in s["steering"]]
    n_steer = len(steering)
    n_decision = sum(bool(DECISION_RE.search(t["text"])) for t in steering)
    n_long = sum(words(t["text"]) >= SUBSTANTIVE_WORDS for t in steering)
    n_budget = sum(bool(BUDGET_RE.search(t["text"])) for t in steering)
    n_file = sum(any((root / p).exists() for p in filter(None, map(as_path, backticked(t["text"])))) for t in steering)
    R.add("T2.1", n_steer >= 3, f"{n_steer} replies you typed to the agent outside run A (3 at least)")
    R.add("T2.2", n_steer >= 6, f"{n_steer} replies you typed to the agent outside run A (6 at least)")
    R.add("T2.3", n_decision >= 3, f"{n_decision} replies carry a `DECISION: ACCEPT|REJECT|MODIFY` line (3 at least)")
    R.add("T2.4", n_steer > 0 and n_long * 2 >= n_steer, f"{n_long} of {n_steer} replies have {SUBSTANTIVE_WORDS} words or more (half at least)")
    R.add("T2.5", n_budget >= 2, f"{n_budget} replies set a call budget for the next step (2 at least)")
    R.add("T2.6", n_file >= 3, f"{n_file} replies name, in backticks, a file that exists in the repository (3 at least)")

    # ---- T3, T4
    reviews = [p for pat in ("review-stage/*.md", "runs/*/review-stage/*.md", ".aris/traces/**/*") for p in root.glob(pat) if p.is_file()]
    R.add("T3.1", bool(reviews), f"{len(reviews)} reviewer reply file(s) under review-stage/ or .aris/traces/")
    R.human("T3.2", "REPORT section 4 or the review file quotes one reviewer criticism from the raw reply")
    R.human("T3.3", "its disposition (fixed, accepted as a limitation, or rejected with a reason) is visible in a file or the paper")
    bypass = sum(s["modes"].get("bypassPermissions", 0) for s in sessions)
    R.add("T4.1", bool(sessions) and bypass == 0, f"turns sent in bypassPermissions mode: {bypass} (0 required)")
    plan = first_existing(root, "notes/plan.md", "notes/budget-plan.md", "refine-logs/EXPERIMENT_PLAN.md")
    ptext = read(plan).lower() if plan else ""
    lacking = [k for k, pat in {"hypothesis or question": "hypothes|question|decision criteri", "control or ablation": "control|ablation", "call cap": r"\bcalls?\b", "stop rule": "stop"}.items() if not re.search(pat, ptext)]
    R.add("T4.2", bool(plan) and not lacking, f"{plan.relative_to(root) if plan else 'notes/plan.md'}: missing {', '.join(lacking) or 'nothing'}" if plan else "no plan found (notes/plan.md, notes/budget-plan.md or refine-logs/EXPERIMENT_PLAN.md)")
    ledger = read(root / "notes" / "usage-ledger.csv")
    uncovered = [s["file"][:8] for s in interactive if (s["session_id"] or s["file"])[:8] not in ledger]
    R.add("T4.3", bool(ledger) and bool(interactive) and not uncovered, f"usage ledger rows missing for session(s): {', '.join(uncovered) or 'none'}")

    # ---- D documentation
    bib, cited = bib_entries(root), cite_keys(src)
    used = cited & set(bib)
    R.add("D1.1", len(used) >= 5, f"{len(used)} references are both in references.bib and cited in main.tex (5 at least)")
    undefined, uncited = sorted(cited - set(bib)), sorted(set(bib) - cited)
    R.add("D1.2", bool(bib) and not undefined and not uncited, f"cited but not in the .bib: {', '.join(undefined) or 'none'}; in the .bib but never cited: {', '.join(uncited) or 'none'}")
    if args.online and bib:
        looked = {k: lookup_reference(v) for k, v in bib.items()}
        bad = [f"{k} ({d})" for k, (st, d) in looked.items() if st == "mismatch"]
        open_ = [k for k, (st, _) in looked.items() if st in ("pending", "manual")]
        note = f"mismatches: {'; '.join(bad) or 'none'}; left for the instructor: {', '.join(open_) or 'none'}"
        R.add("D1.3", None if open_ and len(bad) <= 1 else len(bad) <= 1, "at most one reference with a metadata mismatch. " + note)
        R.add("D1.4", None if open_ and not bad else not bad, "no reference with a metadata mismatch. " + note)
    else:
        R.add("D1.3", None, "at most one reference with a metadata mismatch (run with --online; the instructor confirms)")
        R.add("D1.4", None, "no reference with a metadata mismatch (run with --online; the instructor confirms)")
    audit = first_existing(root, "notes/audit.md")
    atext = read(audit) if audit else ""
    n_ref = table_rows(atext, "reference") if audit else table_rows(read(root / "notes/reference-check.md"), "")
    n_num = table_rows(atext, "number") if audit else table_rows(read(root / "notes/claims.md"), "")
    n_prose = table_rows(atext, "prose") if audit else table_rows(read(root / "notes/human-revision.md"), "")
    R.add("D1.5", bool(bib) and n_ref >= len(bib), f"audit references table has {n_ref} rows for {len(bib)} .bib entries")
    R.human("D2.1", "at least 80% of the numbers in the abstract trace to a raw file and a formula in the audit numbers table")
    R.human("D2.2", "all of them do")
    R.human("D2.3", "of the first five sentences in Related Work that attribute a claim to a source, at least four are supported by the quoted passage in the audit")
    R.human("D2.4", "all five are")
    draft = git_ok and run(["git", "rev-parse", "-q", "--verify", "mp3-ai-draft^{commit}"], cwd=root)[0] == 0
    final = git_ok and run(["git", "rev-parse", "-q", "--verify", "mp3-final^{commit}"], cwd=root)[0] == 0
    anc = draft and final and run(["git", "merge-base", "--is-ancestor", "mp3-ai-draft", "mp3-final"], cwd=root)[0] == 0
    R.add("D3.1", bool(anc), f"tags: mp3-ai-draft {'found' if draft else 'missing'}, mp3-final {'found' if final else 'missing'}, draft is an ancestor of final: {'yes' if anc else 'no'}")
    R.add("D3.2", min(n_ref, n_num, n_prose) >= 1, f"audit tables: references {n_ref} rows, numbers {n_num} rows, prose {n_prose} rows (1 at least in each)")
    R.human("D3.3", "the first numbers row and the first prose row of the audit reproduce: the stated check or edit is what the files show")
    R.human("D3.4", "the abstract's main claim is no wider than the main results table supports")
    readme = read(root / "README.md").lower()
    lack = [k for k, pat in {"what this is": r"summary|what this (is|project)|overview", "rebuild the PDF": r"tectonic|latexmk|pdflatex|overleaf",
                             "recompute the results": r"recompute|reproduce|replay", "repository map": r"repo(sitory)? map|layout|where things are|structure"}.items() if not re.search(pat, readme)]
    R.add("D4.1", bool(readme) and not lack, f"README is missing: {', '.join(lack) or 'nothing'}")
    all_models = sorted({m for s in sessions for m in s["models"]})
    unnamed = [m for m in all_models if m not in readme and re.sub(r"claude-(\w+)-(\d+)-(\d+).*", r"\1 \2.\3", m) not in readme]
    R.add("D4.2", bool(all_models) and "generative ai use" in readme and not unnamed, f"README AI-use statement; models in transcripts not named there: {', '.join(unnamed) or 'none'}")

    # ---- C creativity and extension
    for c, d in (("C1.1", "the gap is one specific unmet condition, stated in one sentence"), ("C1.2", "a quoted base-paper passage with its section or page shows the gap"),
                 ("C1.3", "the three closest related works are named, each with its mechanism in one sentence"), ("C1.4", "the paper says how the change differs from each of the three"),
                 ("C1.5", "the novelty claim is bounded by the search that was done (no 'first' or 'novel' without it)"), ("C2.1", "the change is an operational rule or pseudocode, not a rewording")):
        R.human(c, d)
    code = [p for p in map(as_path, backticked(facts.get("method code", ""))) if p]
    R.add("C2.2", bool(code) and all((root / p).is_file() for p in code), f"method code named in REPORT facts exists: {', '.join(code) or 'none named'}")
    R.human("C2.3", "a falsifiable hypothesis and the outcome that would refute it are in the plan")
    R.human("C2.4", "the paper says which alternative explanation the control or ablation rules out")
    R.human("C2.5", "the paper says what was learned about the mechanism, also when the result is null")
    by_file = {s["file"]: s for s in sessions}
    blocks = re.split(r"(?m)^###\s+Decision\s+\d", sec.get(3, ("", ""))[1])[1:4]
    for n in (1, 2, 3):
        block = blocks[n - 1] if len(blocks) >= n else ""
        named = [Path(p).name for p in map(as_path, backticked(field(block, "Session"))) if p]
        s = next((by_file[f] for f in named if f in by_file), None)
        mine, theirs = quoted(field(block, "My words")), quoted(field(block, "Agent proposed"))
        turn = next((t for t in (s["turns"] if s else []) if is_human(t, s) and quote_in(mine, t["text"], 12)), None)
        where = f"`{named[0]}`" if named else "no session named"
        R.add(f"C3.{n}a", turn is not None, f"decision {n}: your quoted words (12 or more) are in a turn you typed in {where}" + (f" (record {turn['idx']})" if turn else ""))
        prior = s is not None and any(quote_in(theirs, txt, 8) for i, txt in s["assistant"] if turn is None or i < turn["idx"])
        R.add(f"C3.{n}b", bool(prior), f"decision {n}: the agent's quoted proposal (8 words or more) is in an agent message before it")
        R.human(f"C3.{n}c", f"decision {n}: what you say you checked is true in the file you name")
        R.human(f"C3.{n}d", f"decision {n}: its effect is visible afterwards in a file, a commit or a later record")
    R.human("C4.1", "the three decisions come from at least two stages (choice or design, experiment, review or writing)")
    R.human("C4.2", "two threats to validity, each with its likely direction of effect, are in the paper")
    R.human("C4.3", "a next experiment and the outcome that would change the conclusion are stated")

    # ---- R report
    titles = [sec[i][0].lower() if i in sec else "" for i in range(1, 8)]
    expect = ["fact", "test", "decision", "run", "audit", "result", "thinking"]
    R.add("R1.1", sorted(sec) == list(range(1, 8)) and all(e in t for e, t in zip(expect, titles)), "the seven numbered sections are present, in order: " + "; ".join(f"{i}. {t or 'MISSING'}" for i, t in enumerate(titles, 1)))
    n_words = words(report)
    R.add("R1.2", 900 <= n_words <= 1500, f"REPORT.md has {n_words} words by this count (900 to 1,500)")
    R.add("R1.3", bool(report) and "<<" not in report, f"unfilled template fields (<<...>>) left: {report.count('<<')}")
    ptrs = sorted({p for p in map(as_path, backticked(report)) if p})
    dead = [p for p in ptrs if not (root / p).exists()]
    share = 1 - len(dead) / len(ptrs) if ptrs else 0
    R.add("R1.4", len(ptrs) >= 10 and share >= 0.9, f"{len(ptrs) - len(dead)} of {len(ptrs)} file pointers in REPORT.md resolve (10 pointers at least, 90% at least)")
    R.add("R1.5", len(ptrs) >= 10 and not dead, f"pointers that do not resolve: {', '.join(dead[:6]) or 'none'}")

    def declared(name, actual):
        m = re.search(r"\d+", facts.get(name, ""))
        return (m is not None and actual is not None and int(m.group(0)) == actual), f"REPORT says {facts.get(name, 'nothing')!r}; the files say {actual}"
    for cid, name, actual in (("R2.1", "paper pages", pages), ("R2.2", "references cited", len(used)), ("R2.3", "transcript sessions", len(sessions)),
                              ("R2.4", "replies to the agent", n_steer), ("R2.5", "replies with a decision line", n_decision)):
        ok, detail = declared(name, actual)
        R.add(cid, ok, f"fact '{name}': {detail}")
    ab = [l for l in sec.get(4, ("", ""))[1].splitlines() if l.strip().startswith("|") and not set(l.strip()) <= set("|-: ")]
    filled = [l for l in ab[1:] if all(c.strip() for c in l.strip().strip("|").split("|")[:3])]
    R.add("R3.1", len(filled) >= 6, f"run A / run B table: {len(filled)} rows with both runs filled (6 at least)")
    R.human("R3.2", "one difference between the runs is attributed to one of your three decisions, or the report says no decision changed the outcome")
    R.human("R3.3", "the report says where run B was not better, or what it cost")
    R.human("R3.4", "the ceiling check result is stated with its number")
    s5 = sec.get(5, ("", ""))[1]
    said = [re.search(r"\d+", field(s5, lab)) for lab in ("References checked", "Numbers traced", "Prose edits")]
    got = [n_ref, n_num, n_prose]
    R.add("R4.1", all(m and int(m.group(0)) == g for m, g in zip(said, got)), f"audit counts in REPORT ({', '.join(m.group(0) if m else '?' for m in said)}) against rows in the audit tables ({', '.join(map(str, got))})")
    before, after = quoted(field(s5, "Before")), quoted(field(s5, "After"))
    draft_tex = run(["git", "show", "mp3-ai-draft:paper/main.tex"], cwd=root)[1] if draft else ""
    R.add("R4.2", bool(draft_tex) and quote_in(before, draft_tex, 5) and quote_in(after, read(paper / "main.tex"), 5) and not quote_in(before, read(paper / "main.tex"), 5),
          "the Before quotation is in main.tex at mp3-ai-draft and gone from the final; the After quotation is in the final main.tex")
    R.human("R4.3", "one check that found nothing wrong is reported, with what was checked")
    R.human("R5.1", "the result is stated with counts")
    R.human("R5.2", "the weakest point and the test that would settle it are named")
    R.human("R5.3", "one number from the abstract is traced: value, raw file, formula")
    R.human("R5.4", "the instructor's recomputation of that number from the raw file matches")
    s7 = sec.get(7, ("", ""))[1]
    for cid, lab in (("R6.1", "At the start"), ("R6.2", "Turning point")):
        f = field(s7, lab)
        q, files = quoted(f), [p for p in map(as_path, backticked(f)) if p and (root / p).is_file()]
        hay = ""
        for p in files:
            if p.endswith((".jsonl", ".jsonl.gz")):          # a transcript: search what was said, not the raw JSON
                sess = parse_session(root / p)
                hay += "\n".join(t["text"] for t in sess["turns"]) + "\n" + "\n".join(txt for _, txt in sess["assistant"])
            else:
                hay += read(root / p)
        R.add(cid, bool(files) and quote_in(q, hay, 8), f"'{lab}': the quotation (8 words or more) is in the file named ({', '.join(files) or 'no existing file named'})")
    R.human("R6.3", "what changed in your thinking is stated and follows from the turning point you quote")
    R.human("R6.4", "one concrete thing you would do differently next time")

    # ---- output
    order = {"PASS": 0, "FAIL": 0, "SKIP": 0, "HUMAN": 0}
    lines = [f"# mp3-check output ({RUBRIC})", "", f"Repository: `{root.name}`. Script checks: PASS earns the point, FAIL does not, "
             "SKIP could not be decided on this machine and is decided by the instructor. HUMAN checks are always decided by the instructor.", "",
             "| Check | Result | What was checked |", "|---|---|---|"]
    for cid, state, detail in R.rows:
        order[state] += 1
        lines.append(f"| {cid} | {state} | {detail.replace('|', '/')} |")
    n_script = order["PASS"] + order["FAIL"] + order["SKIP"]
    lines += ["", f"Script checks: {order['PASS']} PASS, {order['FAIL']} FAIL, {order['SKIP']} SKIP of {n_script}. "
              f"Human checks: {order['HUMAN']}. Total checks: {len(R.rows)} (one point each)."]
    if args.count_sdk_turns:
        lines.append("\nRun with --count-sdk-turns: turns injected by a program were counted as typed turns. This is for the instructor's simulated example and is never used on a student submission.")
    text = "\n".join(lines) + "\n"
    print(text)
    if not args.no_write:
        (root / "notes").mkdir(exist_ok=True)
        (root / "notes" / "check-output.md").write_text(text, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("collect", help="copy raw transcripts into transcripts/ and write INDEX.md and DIALOGUE.md")
    c.add_argument("--also", action="append", default=[], help="an extra folder under ~/.claude/projects to copy from")
    c.add_argument("--count-sdk-turns", action="store_true", help="instructor's simulated example only")
    c.set_defaults(fn=cmd_collect)
    k = sub.add_parser("check", help="run the script checks of the rubric")
    k.add_argument("--repo", default=".")
    k.add_argument("--no-build", action="store_true")
    k.add_argument("--online", action="store_true")
    k.add_argument("--no-write", action="store_true")
    k.add_argument("--count-sdk-turns", action="store_true")
    k.set_defaults(fn=cmd_check)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
