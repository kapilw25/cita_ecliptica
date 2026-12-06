#!/usr/bin/env python3
"""kb_tracker.py: finds what is stored twice (redundant) and what fell behind (outdated) in the SwiPO knowledge base, writes TRACKER.md and
fails the 15-minute sync line (kb_cron.sh, system crontab, no Claude session) until each problem is fixed. Ported Sat Dec 5 2026 from the
HospitalBench knowledge base (owner there, Thu Dec 3 2026: "build [redundancy & outdated] tracker"; pick: "Report + fail 15-min line").

Problems (each one fails the line):
  🔁 same name, two values   one number name defined in 2+ files with different values (which one a draft shows depends on load order)
  🔁 same name, same value   one number name defined in 2+ files with the same value (stored twice: the next update can split them)
  🔁 same bytes              two files of the folder are byte-identical under different names
  ⏳ source newer            a GENERATED or copied file older than the source its header names (by more than SLACK_MIN)
  ⏳ picture stale           tables/<name>.pdf missing or older than its .tex or a number list (kb_tex_pdf.py rebuilds it)
  ❌ missing file            a file the .tex loads (\\input, \\includegraphics) exists nowhere the drafts look
Shown, not failing:
  ⚪ unused                  a .tex no open draft loads (from the drafts' LaTeX logs)

  python3 kb_tracker.py            check, write TRACKER.md, print one line; exit 1 when any problem
  python3 kb_tracker.py --selftest
"""
import collections, datetime as dt, glob, hashlib, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SLACK_MIN = 10
DRAFT_LOGS = [os.path.join(ROOT, "Overleaf_draft", "v6_AAAI27_workshops", "v6_Bench2Evidence_4page", "0_main.log"),
              os.path.join(ROOT, "Overleaf_draft", "v7_ACL_2027", "draft", "0_main.log")]
SRC_ROOTS = [ROOT, os.path.join(ROOT, "outputs", "evaluation"), os.path.join(ROOT, "outputs"), HERE]
sys.path.insert(0, HERE)
import kb_tex_pdf as K   # noqa: E402

SRC = re.compile(r"[\w./*{},-]+\.(?:json|jsonl|csv)")   # every data path in a GENERATED header (braces and globs allowed)
LOADS = re.compile(r"\\(?:input|include|includegraphics(?:\[[^\]]*\])?)\{([^}]+)\}")


def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()


def pst(ts=None):
    t = dt.datetime.fromtimestamp(ts, dt.timezone.utc) if ts else dt.datetime.now(dt.timezone.utc)
    t -= dt.timedelta(hours=8)   # California, PST (Nov to Mar)
    return t.strftime("%a %b %-d %-I:%M %p PST")


def braces(p):
    m = re.search(r"\{([^{}]*)\}", p)
    return [x for alt in m.group(1).split(",") for x in braces(p[:m.start()] + alt + p[m.end():])] if m else [p]


def sources(head, roots):
    """the data files a GENERATED header names (first 3 lines), resolved against the roots; [] for a hand-written table"""
    first = "\n".join(head.splitlines()[:3])
    if "GENERATED" not in first: return []
    out = set()
    for tok in SRC.findall(first.split("):", 1)[-1] if "):" in first else first):
        for pat in braces(tok):
            for r in roots:
                hits = glob.glob(os.path.join(r, pat))
                if hits: out.update(hits); break
    return sorted(out)


def resolve(path, roots):
    for r in roots:
        p = os.path.join(r, path)
        if os.path.exists(p): return p
    return None


def check(tab, kb, texdirs, logs, src_roots, pdf_stale):
    names = sorted(f[:-4] for f in os.listdir(tab) if f.endswith(".tex"))
    srcs = {n: open(os.path.join(tab, n + ".tex"), errors="replace").read() for n in names}
    P = collections.defaultdict(list)            # kind -> rows
    # redundant: one name, several files
    by = collections.defaultdict(list)
    for n in names:
        for nm, _, raw in K.defs(srcs[n]): by[nm].append((n, raw.strip()))
    for nm, occ in sorted(by.items()):
        fs = sorted({f for f, _ in occ})
        if len(fs) < 2: continue
        vals = {v for _, v in occ}
        P["two_values" if len(vals) > 1 else "same_value"].append((nm, ", ".join(fs), " | ".join(sorted(vals))[:60]))
    # redundant: identical bytes
    seen = collections.defaultdict(list)
    for d, _, fs in os.walk(kb):
        for f in fs:
            p = os.path.join(d, f); rel = os.path.relpath(p, kb)
            if f.startswith(".") or rel in ("manifest.json", "TRACKER.md") or f.endswith((".py", ".pyc")): continue
            seen[sha(p)].append(rel)
    for h, rels in seen.items():
        if len(rels) > 1: P["same_bytes"].append((", ".join(sorted(rels)), h[:12], ""))
    # outdated: source newer than the generated file
    for n in names:
        ss = sources(srcs[n], src_roots)
        if not ss: continue
        s = max(ss, key=os.path.getmtime)
        if os.path.getmtime(s) - os.path.getmtime(os.path.join(tab, n + ".tex")) > SLACK_MIN * 60:
            P["source_newer"].append((n + ".tex", os.path.relpath(s, ROOT), pst(os.path.getmtime(s))))
    # outdated: picture
    for n in names:
        if pdf_stale(n): P["pdf_stale"].append((n + ".pdf", "missing" if not os.path.exists(os.path.join(tab, n + ".pdf")) else "older than its inputs", ""))
    # missing loads
    for n in names:
        for ref in LOADS.findall(re.sub(r"(?<!\\)%.*", "", srcs[n])):
            if "#" in ref or "\\" in ref: continue
            cands = [ref, ref + ".tex", ref + ".pdf", ref + ".png"]
            if not any(resolve(c, texdirs) for c in cands): P["missing"].append((n + ".tex", ref, ""))
    # unused by open drafts
    used = ""
    for lg in logs:
        if os.path.exists(lg):
            used += "".join(l.rstrip("\n") if len(l.rstrip("\n")) == 79 else l for l in open(lg, errors="replace"))
    if used:
        for n in names:
            if not re.search(r"[/(]" + re.escape(n) + r"\.tex", used): P["unused"].append((n + ".tex", "", ""))
    return P


FAIL = ["two_values", "same_value", "same_bytes", "source_newer", "pdf_stale", "missing"]
LABEL = {"two_values": "🔁 same name, two values", "same_value": "🔁 same name, same value", "same_bytes": "🔁 same bytes",
         "source_newer": "⏳ source newer", "pdf_stale": "⏳ picture stale", "missing": "❌ missing file", "unused": "⚪ unused by open drafts"}
HEADS = {"two_values": ("🔢 Name", "📁 Files", "🔀 Values"), "same_value": ("🔢 Name", "📁 Files", "🟰 Value"),
         "same_bytes": ("📁 Files", "#️⃣ sha256", ""), "source_newer": ("📄 Table", "📦 Source", "🕒 Source changed"),
         "pdf_stale": ("🖼️ PDF", "⏳ Why", ""), "missing": ("📄 Table", "❓ Loads", ""), "unused": ("📄 File", "", "")}
ELI5 = {"two_values": "one name, two different numbers: the paper shows whichever file loads last.",
        "same_value": "the same number written in two places: the next update may change only one.",
        "same_bytes": "two files that are exact copies of each other.",
        "source_newer": "the data changed after this table was made, so the table may be old.",
        "pdf_stale": "the picture of the table is older than the table.",
        "missing": "the table asks for a file that is not there.",
        "unused": "no open paper uses this file; it may be left over."}


def report(P):
    n = sum(len(P[k]) for k in FAIL)
    out = ["# Knowledge-base tracker: redundant and outdated", "",
           "Written by kb_tracker.py in the 15-minute sync (owner Thu Dec 3 2026: fail the sync line until each problem is fixed; "
           "paper builds still run). Do not edit by hand.", "",
           "**Legend:** 🔁 redundant · ⏳ outdated · ❌ broken · ⚪ shown only · ✅ none · 🔧 to fix", "",
           "| 🧩 Check | 🔢 Found | 📍 State |", "|---|---|---|"]
    for k in FAIL + ["unused"]:
        c = len(P[k]); out.append(f"| {LABEL[k]} | {c} | {'✅ none' if not c else ('⚪ shown' if k == 'unused' else '🔧 to fix')} |")
    out += ["", f"🧒 ELI5: {n} things to tidy; each row below says what and where.", ""]
    for k in FAIL + ["unused"]:
        if not P[k]: continue
        h = [x for x in HEADS[k] if x]
        out += [f"## {LABEL[k]} ({len(P[k])})", "", "| " + " | ".join(h) + " |", "|" + "---|" * len(h)]
        out += ["| " + " | ".join(str(v).replace("|", "/") for v in r[:len(h)]) + " |" for r in P[k]]
        out += ["", f"🧒 ELI5: {ELI5[k]}", ""]
    return n, "\n".join(out) + "\n"


def main():
    # tracker_ablation.md: the one file listing every ablation and how each open draft shows it (owner Sat Dec 5 2026 ~1:00 AM PST)
    try:
        _r = subprocess.run([sys.executable, os.path.join(HERE, "kb_ablation_tracker.py")], capture_output=True, text=True, timeout=600)
        ABL = (_r.stdout.strip().splitlines() or ["ablation tracker: no output"])[-1]
    except Exception as _e: ABL = f"ablation tracker: failed ({_e})"
    P = check(K.TAB, HERE, K.TEXDIRS, DRAFT_LOGS, SRC_ROOTS, K.stale)
    n, md = report(P)
    md = md.rstrip("\n") + f"\n\n## 🧪 Ablations\n\nAll ablations and where each draft shows them: [tracker_ablation.md](tracker_ablation.md) ({ABL}).\n"
    path = os.path.join(HERE, "TRACKER.md")
    old = open(path).read() if os.path.exists(path) else ""
    if old != md: open(path, "w").write(md)
    parts = [f"{len(P[k])} {LABEL[k].split(' ', 1)[1]}" for k in FAIL if P[k]]
    print(f"tracker: {n} problems ({'; '.join(parts)}), {len(P['unused'])} unused" if n else f"tracker: clean, {len(P['unused'])} unused")
    return 1 if n else 0


def selftest():
    t = tempfile.mkdtemp(prefix="kbtrack_"); tab = os.path.join(t, "tables"); os.makedirs(tab)
    w = lambda f, s: open(os.path.join(tab, f), "w").write(s)
    w("a_macros.tex", "\\newcommand{\\x}{1}\n\\newcommand{\\y}{5}\n")
    w("b_macros.tex", "\\newcommand{\\x}{2}\n\\newcommand{\\y}{5}\n")
    w("c.tex", "\\newcommand{\\z}{3}\n"); w("d.tex", "\\newcommand{\\z}{3}\n")    # identical bytes (and \z same value)
    src = os.path.join(t, "data.json"); open(src, "w").write("{}")
    w("e_table.tex", "% GENERATED by x.py e(): data.json; do not edit.\n\\begin{tabular}{l}a\\end{tabular}\n\\input{nothere}\n")
    old = os.path.getmtime(os.path.join(tab, "e_table.tex")) - 3600; os.utime(os.path.join(tab, "e_table.tex"), (old, old))
    log = os.path.join(t, "draft.log"); open(log, "w").write("(" + tab + "/a_macros.tex)\n")
    P = check(tab, t, [tab], [log], [t], lambda n: n == "c")
    cases = [("one name, two values (real kind: \\x in two files)", [r[0] for r in P["two_values"]], ["x"]),
             ("same name, same value", sorted(r[0] for r in P["same_value"]), ["y", "z"]),
             ("byte-identical files", len(P["same_bytes"]), 1),
             ("source newer than its table", [r[0] for r in P["source_newer"]], ["e_table.tex"]),
             ("stale picture", [r[0] for r in P["pdf_stale"]], ["c.pdf"]),
             ("missing \\input", [r[1] for r in P["missing"]], ["nothere"]),
             ("unused by the draft log", sorted(r[0] for r in P["unused"]), ["b_macros.tex", "c.tex", "d.tex", "e_table.tex"]),
             ("problems counted", report(P)[0], 7)]
    ok = 0
    for name, got, want in cases:
        ok += got == want; print(f"{'ok  ' if got == want else 'FAIL'} {name}: {got} (want {want})")
    print(f"selftest {ok}/{len(cases)}"); return 0 if ok == len(cases) else 1


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else main())
