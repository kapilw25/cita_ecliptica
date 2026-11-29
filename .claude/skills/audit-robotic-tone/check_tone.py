"""Flag robotic paragraphs and sentences in a whole paper (abstract from the .tex, every body paragraph from the built PDF). CPU.
    python3 .claude/skills/audit-robotic-tone/check_tone.py <venue>/0_main.tex [--abstract-only] [--max-para-numbers 6]
    python3 .claude/skills/audit-robotic-tone/check_tone.py --pdf <any_paper>.pdf      # body only, e.g. to calibrate on accepted papers
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

HEDGES = ["not separable", "no resolved", "resolved", "at most", "slightly", "barely", "each interval", "including zero",
          "detectably", "limited", "not yet", "rarely", "weak", "unresolved", "no detectable", "does not move"]
ENGINEERING = ["adapter", "as trained", "first turn", "phrase gap", "phrase heuristic", "judge gap", "chain", "merged",
               "loading", "loads", "lora", "run-on", "checkpoint", "parent", "strict-minus-permissive", "pipeline",
               "heuristic", "instrument", "macro", "replicate"]
FINDING_VERBS = r"\b(we (show|find|found|reveal|discover|demonstrate|observe)|turns out|surpris|strikingly|only two|only one)\b"
IMPLICATION = r"\b(so |argues|suggests|means|matters|implies|implication|calls for|should|must|we need|which argues)\b"
MODEL_NAMES = r"[A-Za-z]+[-]?\d+(?:\.\d+)?(?:-[\w.]+)+|[A-Z][A-Za-z]*\d+(?:\.\d+)?-\d+B[\w-]*"
REFS = r"\[\d+(?:[,–-]\s*\d+)*\]|\((?:[^()]*et al\.[^()]*|[^()]*\b(19|20)\d\d[a-z]?)\)|(?:Section|Table|Figure|Fig\.|Eq\.)~?\s*\d+[a-z]?"


def numbers(s):
    s = re.sub(REFS, " ", re.sub(MODEL_NAMES, " ", s))
    return re.findall(r"(?<![\w.])[+\-−]?\d+(?:[.,]\d+)*%?", s)


def signals(s, in_abstract):
    out = []
    n = len(numbers(s))
    if n >= (2 if in_abstract else 3):
        out.append(f"number dump ({n} numbers)")
    if re.search(r"\[[^\]]*\d[^\]]*,\s*[^\]]*\d[^\]]*\]|\d\s*%\s*interval|95\\?%|\(\s*[+\-−]?\d[\d.]*\s*(to|,)\s*[+\-−]?\d", s):
        out.append("interval in prose")
    if s.count("(") >= 2:
        out.append(f"parenthesis stack ({s.count('(')})")
    w = len(s.split())
    if w > 35:
        out.append(f"too long ({w} words)")
    if s.count(";") >= 2:
        out.append(f"semicolon chain ({s.count(';')})")
    low = s.lower()
    h = [x for x in HEDGES if x in low]
    if len(h) >= 2:
        out.append("hedge stack (" + ", ".join(h[:3]) + ")")
    e = [x for x in ENGINEERING if x in low]
    if len(e) >= 2:
        out.append("engineering words (" + ", ".join(e[:3]) + ")")
    ac = set(re.findall(r"\b[A-Z]{2,}[A-Za-z0-9-]*\b", s))
    if len(ac) >= 4:
        out.append(f"acronym soup ({len(ac)})")
    if s.count(":") >= 2:
        out.append("telegraph style (colons)")
    return out


def sentences(text):
    text = re.sub(r"\s+", " ", text).strip()
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+(?=[A-Z“\"(])", text) if len(x.split()) >= 5]


def macros(tex_path):
    """Every \\newcommand reachable through \\input from the main file (paths resolve from the main file's folder, as LaTeX does)."""
    defs, seen, todo = {}, set(), [tex_path]
    while todo:
        f = todo.pop()
        if f in seen or not f.exists():
            continue
        seen.add(f)
        text = f.read_text()
        for name, val in re.findall(r"\\newcommand\{?\\(\w+)\}?\{((?:[^{}]|\{[^{}]*\})*)\}", text):
            defs[name] = val
        for m in re.findall(r"\\input\{([^}]+)\}", text):
            todo.append((tex_path.parent / (m if m.endswith(".tex") else m + ".tex")).resolve())
    return defs


def detex(s, defs):
    s = re.sub(r"(?<!\\)%.*", "", s)
    for _ in range(3):
        s = re.sub(r"\\(\w+)\{\}", lambda m: defs.get(m.group(1), m.group(0)), s)
        s = re.sub(r"\\(\w+)(?![\w{])", lambda m: defs.get(m.group(1), m.group(0)), s)
    s = re.sub(r"\\(mbox|textbf|emph|textit|text)\{([^}]*)\}", r"\2", s)
    s = re.sub(r"\\cite\w*\{[^}]*\}", "(cite)", s)
    s = re.sub(r"~?\\ref\{[^}]*\}", " N", s)
    s = s.replace("$-$", "-").replace("\\%", "%").replace("``", '"').replace("''", '"').replace("~", " ")
    s = re.sub(r"\$([^$]*)\$", r"\1", s)
    return re.sub(r"\\[a-zA-Z]+", "", s).replace("{", "").replace("}", "")


CAPTION = r"^\s*(Table|Figure|Fig\.)\s*\d+[a-z]?\s*[:.]"
HEADING = r"^\s*(\d+(\.\d+)*\s+)?(Introduction|Related Work|Background|Setup|Experimental Setup|Experiments|Method|Methods|Results|Discussion|Analysis|Limitations|Scope, Limitations, and Ethics|Conclusion|Conclusions)\b"


def body_paragraphs(pdf):
    """Prose paragraphs of the body (Introduction to References) with the section each sits in. Tables and figure or table
    captions are skipped: owner rule Sun Nov 29 2026, only tables and figures may carry numbers in bulk."""
    txt = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    txt = re.split(r"\n\s*(References|Bibliography)\s*\n", txt)[0]
    if "Introduction\n" in txt:
        txt = txt[txt.index("Introduction\n"):]
    txt = re.sub(r"-\n(?=[a-z])", "", txt)
    out, sec = [], "Introduction"
    for p in re.split(r"\n\s*\n", txt):
        first = p.strip().split("\n")[0]
        hm = re.match(HEADING, first) or re.match(r"^\s*(\d+(\.\d+)*)\s+([A-Z][A-Za-z ,\-]{2,60})$", first)
        if hm and len(first.split()) <= 8:
            sec = hm.group(3).strip()
            p = p.strip()[len(first):]
        if len(p.split()) < 25 or re.match(CAPTION, p):
            continue
        toks = p.split()
        if sum(bool(re.search(r"\d", t)) for t in toks) > 0.4 * len(toks):
            continue  # a table body, not prose
        out.append((sec, re.sub(r"\s+", " ", p).strip()))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tex", type=Path, nargs="?")
    ap.add_argument("--all", action="store_true", help="kept for old commands; the body is now always scanned")
    ap.add_argument("--abstract-only", action="store_true", help="skip the body (quick abstract check)")
    ap.add_argument("--pdf", type=Path, help="scan the body of any PDF (no abstract checks), e.g. an accepted paper")
    ap.add_argument("--max-abstract-numbers", type=int, default=3)
    ap.add_argument("--max-para-numbers", type=int, default=6, help="a prose paragraph with more numbers fails")
    a = ap.parse_args()
    if a.pdf:
        return scan_pdf_only(a)
    if a.tex is None:
        sys.exit("FATAL: give <venue>/0_main.tex or --pdf <paper>.pdf")
    src = a.tex.read_text()
    m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", src, re.S)
    if not m:
        sys.exit(f"FATAL: no abstract in {a.tex}")
    abstract = sentences(detex(m.group(1), macros(a.tex)))
    rows, verdicts = [], []
    total_nums = sum(len(numbers(s)) for s in abstract)
    if total_nums > a.max_abstract_numbers:
        verdicts.append(f"abstract carries {total_nums} numbers (max {a.max_abstract_numbers}): keep the 2-3 that carry the claim, move the rest to the body")
    if numbers(abstract[0]) or len(set(re.findall(r"\b[A-Z]{2,}\w*\b", abstract[0]))) >= 2:
        verdicts.append("sentence 1 is a spec, not a problem: open with why a reader should care")
    if not re.search(FINDING_VERBS, " ".join(abstract[:3]), re.I):
        verdicts.append("no finding stated as a finding in sentences 1-3 (we show / we find / surprisingly / only ...)")
    if numbers(abstract[-1]) and not re.search(IMPLICATION, abstract[-1], re.I):
        verdicts.append("last sentence ends on a number, not on why it matters")
    hedges = sum(len([x for x in HEDGES if x in s.lower()]) for s in abstract)
    if hedges >= 4:
        verdicts.append(f"abstract hedges {hedges} times: state the claim once, put the caveats in the body")
    for i, s in enumerate(abstract, 1):
        sig = signals(s, True)
        if sig:
            rows.append((f"abstract s{i}", sig, s))
    body_n, para_rows = 0, []
    if not a.abstract_only:
        pdf = a.tex.with_suffix(".pdf")
        if not pdf.exists():
            sys.exit(f"FATAL: the body scan needs the built PDF {pdf} (or pass --abstract-only)")
        body_n, para_rows = scan_body(pdf, a.max_para_numbers, rows)
    print(f"\nROBOTIC-TONE AUDIT: {a.tex}")
    flagged = sum(r[0].startswith("abstract") for r in rows)
    body_flagged = sum(r[0] != "abstract" and not r[0].startswith("abstract") for r in rows)
    print(f"abstract: {len(abstract)} sentences, {total_nums} numbers; flagged {flagged}"
          + ("" if a.abstract_only else f"; body: {body_n} sentences, flagged {body_flagged}; paragraphs over {a.max_para_numbers} numbers: {len(para_rows)}"))
    for v in verdicts:
        print(f"  ABSTRACT: {v}")
    report(rows, para_rows, a.max_para_numbers)
    abstract_bad = bool(verdicts) or flagged * 2 > len(abstract)
    body_bad = bool(para_rows) or (body_n and body_flagged > 0.1 * body_n)
    robotic = abstract_bad or body_bad
    why = ", ".join(w for w, c in (("abstract", abstract_bad), (f"{len(para_rows)} number-dump paragraphs", bool(para_rows)),
                                    (f"{body_flagged} of {body_n} body sentences flagged (limit 10%)", bool(body_n and body_flagged > 0.1 * body_n))) if c)
    print(f"\nVERDICT: {'ROBOTIC (' + why + '): rewrite every flagged paragraph and line, then run the fresh-judge veto on every section' if robotic else 'passes the counted checks: still run the fresh-judge veto on every section'}")
    sys.exit(1 if robotic else 0)


def scan_body(pdf, max_para, rows):
    """Every prose paragraph: fail it if it holds more than max_para numbers; flag sentences with 2+ signals."""
    body_n, para_rows = 0, []
    for sec, p in body_paragraphs(pdf):
        n = len(numbers(p))
        if n > max_para:
            para_rows.append((sec, n, len(p.split()), p))
        for s in sentences(p):
            body_n += 1
            sig = signals(s, False)
            if len(sig) >= 2:
                rows.append((sec[:12], sig, s))
    return body_n, para_rows


def report(rows, para_rows, max_para):
    if para_rows:
        print(f"\nPARAGRAPHS: more than {max_para} numbers in prose (numbers in bulk belong in a table or figure)")
        print(f"{'section':12s} | {'numbers':7s} | {'words':5s} | paragraph start")
        print("-" * 140)
        for sec, n, w, p in para_rows:
            print(f"{sec[:12]:12s} | {n:7d} | {w:5d} | {p[:110]}...")
    print(f"\n{'where':12s} | {'why it reads as a report':58s} | sentence")
    print("-" * 140)
    for where, sig, s in rows:
        print(f"{where:12s} | {'; '.join(sig)[:58]:58s} | {s[:150]}{'...' if len(s) > 150 else ''}")


def scan_pdf_only(a):
    rows = []
    body_n, para_rows = scan_body(a.pdf, a.max_para_numbers, rows)
    paras = body_paragraphs(a.pdf)
    counts = sorted(len(numbers(p)) for _, p in paras)
    print(f"\nBODY SCAN: {a.pdf}: {len(paras)} prose paragraphs, numbers per paragraph median {counts[len(counts) // 2] if counts else 0}, "
          f"max {counts[-1] if counts else 0}; {len(para_rows)} over {a.max_para_numbers}; {len(rows)} of {body_n} sentences flagged")
    report(rows, para_rows, a.max_para_numbers)
    return 0


if __name__ == "__main__":
    main()
