"""PreToolUse gate: no human-rating sentence with a sensitive or negative word reaches a paper .tex unless the owner approved it.
    python3 .claude/hooks/human_rating_wording_gate.py --selftest
    python3 .claude/hooks/human_rating_wording_gate.py --scan overleaf/v6_AAAI27_workshops/common/sec_evidence_protocol.tex
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APPROVED = ROOT / "overleaf/v6_AAAI27_workshops/human_rating/approved_wording.md"
WHY = ("owner, Tue Dec 8 2026 ~12:00 AM PST: 'discuss with me before PUKING any objectionable works [e.g - blinded, unblinded, "
       "looking, peeking]' and 'WHy do I feel that you will NOT LEAK, puke your negative tones [limitations, ] about human rating "
       "without discussing with me? FIX ??'")
HUMAN = re.compile(r"human|rater|annotat|labell?er|inter-rater|kappa|κ|\\nHum|gold set|answer check", re.I)
SENSITIVE = re.compile(
    r"blind|unblind|look|peek|watch|glanc|side by side|together|same (room|laptop|screen|account|device)|one laptop|shared (screen|laptop)"
    r"|talk|discuss|consult|independen|discard|delet|re-?rat|redo|re-?do|exclud|remov|dropp?ed|overwr|re-?sav|fast|rush|quick|pace"
    r"|seconds? (per|an?) |limitation|limited|caveat|only|small|few|not yet|pending|preliminar|partial|low|poor|weak|slight|fair|modest"
    r"|noisy|unreliab|bias|contamin|leak|confound|error|miss|wrong|disagree|near (0|zero)|chance|fail|flaw|concern|threat|unclear", re.I)
SENT = re.compile(r"(?<=[.;!?])\s+|\n\s*\n")


def norm(s):
    return re.sub(r"\s+", " ", s.replace("~", " ")).strip().lower()


def sentences(text):
    text = re.sub(r"(?m)(?<!\\)%.*$", "", text)  # LaTeX comments are not paper text
    text = re.sub(r"\\(?:sub)*(?:section|paragraph)\*?\{[^}]*\}", "\n\n", text)  # headings are not part of the sentence
    return [s.strip() for s in SENT.split(text) if s.strip()]


def flagged(added, before=""):
    approved = norm(APPROVED.read_text()) if APPROVED.exists() else ""
    old = {norm(s) for s in sentences(before)}
    out = []
    for s in sentences(added):
        n = norm(s)
        if n in old or not HUMAN.search(s):
            continue
        hit = SENSITIVE.search(s)
        if hit and n not in approved:
            out.append((s, hit.group(0)))
    return out


def target(path):
    p = str(path)
    return p.endswith(".tex") and "/overleaf/" in "/" + p.lstrip("/")


def from_hook(ev):
    tool, ti = ev.get("tool_name", ""), ev.get("tool_input", {}) or {}
    if tool in ("Edit", "Write", "MultiEdit"):
        path = ti.get("file_path", "")
        if not target(path):
            return []
        if tool == "Write":
            p = Path(path)
            return flagged(ti.get("content", ""), p.read_text() if p.exists() else "")
        edits = ti.get("edits") or [ti]
        return [h for e in edits for h in flagged(e.get("new_string", ""), e.get("old_string", ""))]
    if tool == "Bash":
        cmd = ti.get("command", "")
        if re.search(r"overleaf\S*\.tex", cmd) and re.search(r"sed -i|>\s*\S*\.tex|tee |write_text|open\(.*['\"]w", cmd):
            return flagged(cmd)
    return []


def main():
    if "--selftest" in sys.argv:
        bad = "Three raters labeled 53 answers, but they were not blind to each other."
        ok_old = "Refusal is labeled by two LLM judges from different families."
        assert flagged(bad), "a sensitive human-rating sentence must be refused"
        assert not flagged(ok_old), "a sentence without a human-rating term passes"
        assert not flagged(bad, bad), "an unchanged sentence already in the file passes"
        assert not flagged("% raters were looking at each other\n"), "LaTeX comments are skipped"
        assert target("/workspace/cita_ecliptica/overleaf/v6_AAAI27_workshops/common/x.tex") and not target("/x/notes.md")
        print("selftest 5 of 5 PASS")
        return
    if "--scan" in sys.argv:
        hits = [(f, s, w) for f in sys.argv[sys.argv.index("--scan") + 1:] for s, w in flagged(Path(f).read_text())]
        for f, s, w in hits:
            print(f"UNAPPROVED [{w}] {f}: {s}")
        sys.exit(1 if hits else 0)
    hits = from_hook(json.load(sys.stdin))
    if hits:
        lines = "\n".join(f"  - [{w}] {s[:200]}" for s, w in hits)
        print(f"BLOCKED: human-rating wording the owner has not approved ({WHY}).\n{lines}\n"
              f"Ask the owner first (AskUserQuestion, picture first); only after the pick add the exact sentence to {APPROVED} "
              "with the date and the pick quoted.", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
