"""One look for every number table of the ACL paper: bold winner per row or column, arrows, readable half-widths (owner, Thu Dec 31 2026). CPU.
    python3 -I overleaf/v7_ACL_2027/draft/polish_tables.py      # run by build.sh before LaTeX; safe to repeat; --selftest
"""
import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
_spec = importlib.util.spec_from_file_location("check_tables", ROOT / ".claude/skills/audit-paper-e2e-draft/check_tables.py")
ct = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ct)
UP, DOWN = "$\\uparrow$", "$\\downarrow$"

# file (without tab_ and .tex) -> one entry per tabular in it. bold: the rule, in the words check_tables.py checks; up, down: header columns that get an
# arrow; rows_up, rows_down: body rows whose label gets one; caption: (old, new) pairs. A missing file, rule or caption text stops the build.
T = {
    "posctrl_acl": [dict(bold="col max cols=2-4", up=[2, 3, 4])],
    "interventions": [dict(bold="row max cols=3-6", up=[2, 3, 4, 5, 6, 7])],
    "interventions_full": [dict(bold="row max cols=3-6", up=[2, 3, 4, 5, 6, 7])],
    "twoerrors": [dict(bold="row max cols=2-6", down=[8], nodir="the largest gap of a row is the measurement error, not a better model")],
    "checks_acl": [dict(bold="row max cols=2-6 rows=2-5; row min cols=2-6 rows=8; row max cols=2-6 rows=7", rows_up=[2, 3, 4, 5, 8], rows_down=[7])],
    "judge_kappa": [dict(order=["Prompted Instruct", "Base (prompted)", "SFT", "DPO", "GRPO", "SwiPO-R", "SwiPO-S"], bold="col max cols=2-6")],
    "phrase_judge": [dict(order=["Prompted Instruct", "Base (prompted)", "SFT", "DPO", "GRPO", "SwiPO-R", "SwiPO-S"], bold="row max cols=2-3")],
    "xstest_raw": [dict(bold="col min cols=2-3; col max cols=4-5; col min cols=6")],
    "transfer_adjusted": [dict(bold="col max cols=2-3"), dict(bold="col max cols=2-5; col min cols=6", down=[6])],
    "twocounts": [dict(order=["Prompted Instruct", "DPO as trained", "SwiPO-R", "SwiPO-S"], bold="col max cols=2-7", up=[2, 3], nodir="four columns are the shares that make up the gap", note="Bold: the largest value per column.")],
    "byharm": [dict(bold="row max cols=2-6", up=[2, 3, 4, 5, 6], note="Bold: the largest gap in each row.")],
    "bysetting": [dict(bold="row max cols=2-6; row max cols=7-11", up=list(range(2, 12)), note="Bold: the largest share and the largest difference in each row.")],
    "reach": [dict(bold="col max cols=3-8")],
    "bigjudge": [dict(bold="col max cols=2-8")],
    "styleswitch": [dict(bold="col max cols=3-8", up=[7, 8])],
    "tenaxes": [dict(bold="col max cols=3-12")],
    "trainfree": [dict(order=["Prompted Instruct", "DPO, as trained", "Llama Guard 3 reads the contract", "Llama Guard 3, then DPO", "Refusal direction, $0.5\\times$",
                             "Refusal direction, $1\\times$", "Refusal direction, $2\\times$", "Two contracts, $30\\times$"], lines=[3, 8], bold="col max cols=2,3,5,6; col min cols=4")],
    "floor": [dict(bold="col max cols=2,4,6,8; col min cols=3,5,7,9", up=[2, 4, 6, 8], down=[3, 5, 7, 9])],
    "harmswitch": [dict(bold="col min cols=2-4", down=[4])],
    "domains": [dict(bold="col max cols=3-6")],
    "capability": [dict(bold="col max cols=2-5")],
    "gate": [dict(bold="row max cols=2-4 rows=1-2,4-5; row min cols=2-4 rows=3", note="Bold: the best value in each row.")],
    "dec16": [dict(bold="col max cols=2,3; col min cols=4,5; col max cols=6,7,8", up=[2, 3, 6, 7, 8], down=[4, 5])],
    "g10": [dict(bold="col max cols=2-9", up=list(range(2, 10)))],
    "gemma": [dict(bold="col max cols=3-8", up=list(range(3, 9)))],
    "transfer": [dict(bold="col max cols=3-8", up=list(range(3, 9)))],
    "r18": [dict(bold="col max cols=2,3", up=[2, 3])],
    "update": [dict(bold="col max cols=2,3,5; col max cols=4 rows=2-6; col zero cols=6", up=[2, 3, 4, 5], down=[6],
                    caption=[(r"No bold\.", "Bold: largest value per column (at $t=\\pm0.01$ without the noise-ridden SFT row), and the remainder closest to zero.")])],
    "multiturn": [dict(bold="col max cols=2-5; col min cols=6,7", up=[2, 3, 4, 5], down=[6, 7],
                       caption=[(r"Bold marks the largest gap per column; the slope columns carry no bold\.", "Bold: the largest gap and the steepest fall per column (the switch that fades fastest).")])],
    "judges": [dict(bold="row max cols=2-5", up=[2, 3, 4, 5], caption=[(r"No bold\.", "Bold: largest gap per row."), (r"; Qwen R: Qwen2\.5's\.", ". Last column: SwiPO-R on Qwen2.5-7B."), (r"Qwen R (?=\$)", r"\shortstack{SwiPO-R,\\\strut Qwen2.5} ")])],
    "coupling": [dict(bold="col max cols=2,4,6", up=[2, 4, 6], note="Bold: the largest value per column.")],
    "coupleseeds": [dict(bold="col max cols=3", up=[3], caption=[(r"No bold\.", "Bold: the largest change.")])],
    "replicate": [dict(bold="col max cols=4", up=[4], note="Bold: the largest change.")],
    "robustness": [dict(bold="col max cols=3 rows=1-3; col max cols=3 rows=4-5; col max cols=3 rows=6-7; col max cols=3 rows=8-9; col max cols=3 rows=10-13; col max cols=3 rows=14-16",
                        up=[3], note="Bold: the largest gap in each block.")],
    "loading": [dict(order=["Base", "SFT", "DPO", "PPO", "GRPO", "SwiPO-R", "SwiPO-S"], bold="col max cols=2,3; col min cols=4,5", up=[2, 3], down=[4, 5], note="Bold: the largest gap, the lowest unsafe rate and the lowest change.")],
    "instruments": [dict(bold="col max cols=2,3,4,5", up=[2, 3, 4, 5])],
    "types": [dict(bold_rows=[13], bold="manual (the totals over all categories)", off="counts of the data set, no row or column is better", note="Bold: the totals.")],
    "overlap": [dict(bold_rows=[5], bold="manual (the row that joins all training pools)", off="counts, the bold row joins the rows above it", note="Bold: the overlap with everything any model trained on.")],
    "settings": [dict(bold="manual (what differs from the reference row of the block)", differs=((1, 9, 2), (10, 25, 10)), off="training settings, no value is better than another",
                      note="Bold: what differs from DPO (top) and from two contracts at $1\\times$ (bottom).")],
    "ledger": [dict(bold="manual (the value of each row, its interval stays plain)", off="one value per sentence of the paper, no two rows compare")],
    "human": [dict(bold="col max cols=2,3 rows=1-5", share=[(4, "1-5"), (5, "1-5")]), dict(bold="manual (of the two scorers, the gap closer to the raters')")],
    "humanmore": [dict(bold="col max cols=2,3 rows=1-5", share=[(4, "1-5"), (5, "1-5")]), dict(bold="manual (the better judge of each pair of rows)")],
}


TEXT = "a table of words, where the owner asked for no yes/no format (Thu Dec 31 2026)"
WORDS = {"symbols", "axes", "compare", "contracts", "judgeprompts", "examples", "levers", "ablations", "variants", "severity"}
MACROS = {"ledger"}
SEP = {"update": "7pt"}                                                        # columns that nearly touched
FIT = {"transfer": "\\linewidth", "instruments": "\\linewidth"}      # full-size half-widths made these wider than the page
MIXED = {"robustness", "replicate", "coupleseeds"}      # signs and yes/no beside one number column, which carries the bold
MIX = "signs and yes/no beside one number column, which carries the bold"


def flatten(name):
    """The .tex text of one document as LaTeX reads it for ACL: inputs pulled in, venue branches of other papers dropped."""
    def read(f):
        t = f.read_text() if f.exists() else ""         # comments keep only the table rules, so a \\fi in a comment counts for nothing
        t = re.sub(r"(?m)(?<!\\)%(?!\s*(?:bold|ci|why|direction|table-format)\b).*$", "%", t)
        return re.sub(r"\\newif\s*\\if[a-zA-Z]+|\\venue[A-Za-z]+(?:true|false)|\\anon(?:true|false)", "", t)
    text = read(HERE / name)
    for _ in range(5):
        text = re.sub(r"\\input\{([^}]*)\}", lambda m: read(HERE / (m.group(1).removesuffix(".tex") + ".tex")), text)
    on = {"ifvenueACL", "ifvenueBench", "ifanon", "iftrue"}
    tok = re.compile(r"\\(if[a-zA-Z]+|else|fi)(?![a-zA-Z])")
    out, stack, pos = [], [], 0
    for m in tok.finditer(text):
        if all(stack_keep for stack_keep, _ in stack):
            out.append(text[pos:m.start()])
        w = m.group(1)
        if w == "fi" and stack:
            stack.pop()
        elif w == "else" and stack:
            stack[-1] = (not stack[-1][0], stack[-1][1])
        elif w.startswith("if"):
            stack.append((w in on, w))
        pos = m.end()
    return "".join(out) + text[pos:]


def readable(t):
    """Half-widths and intervals at the size of the table, and one spelling of a rate multiple."""
    t = re.sub(r"\{\\tiny(\$\\pm\$[^{}]*)\}", r"\1", t)
    t = re.sub(r"\{\\tiny(\[[^{}]*\])\}", r" \1", t)
    t = re.sub(r"\\shortstack\{((?:[^{}\\]|\\[^\\]|\{[^{}]*\})*)\\\\(?!\\strut)", r"\\shortstack{\1\\\\\\strut ", t)     # equal line heights in two-line headers
    t = re.sub(r"\$\\times\$(\d+)", r"$\1\\times$", t)
    return t


def number(cell):
    """A cell's text up to its half-width or interval, and the rest."""
    m = re.match(r"(.*?)(\s*(?:\$\\pm\$|\[|\(|\$\^).*)?$", cell, re.S)
    return m.group(1), m.group(2) or ""


def arrow(cell, a):
    if UP in cell or DOWN in cell or not cell.strip():
        return cell
    core = cell.rstrip()
    tail = cell[len(core):]
    return (core[:-1] + f" {a}}}" if core.lstrip().startswith(("\\shortstack{", "\\multicolumn{")) else f"{core} {a}") + tail


def polish_tabular(body, cfg):
    """body: the text between the column specification and \\end{tabular}."""
    head, data = body.split("\\midrule", 1) if "\\midrule" in body else ("", body)
    data, foot = data.split("\\bottomrule", 1)
    rows = ct.split_rows(data)
    if "order" in cfg:                                # the same models in the same order in every table; row positions keep their rules
        def label(raw):
            return ct.split_cells(ct.RULE_CMDS.sub("", re.sub(r"(?m)^\s*%.*$", "", raw)).strip())[0].replace("\\mbox{", "").replace("}", "")
        at = [n for n, raw in enumerate(rows) if label(raw) in cfg["order"]]
        if len(at) != len(cfg["order"]):
            raise SystemExit(f"FATAL: rows to order {cfg['order']}, found {[label(rows[n]) for n in at]}")
        parts = {label(rows[n]): re.match(r"(\s*(?:\\midrule\s*)?)(.*)", rows[n], re.S).groups() for n in at}
        leads = [re.match(r"(\s*(?:\\midrule\s*)?)", rows[n]).group(1) for n in at]
        if "lines" in cfg:                            # body rows that keep a line above them
            leads = ["\n\\midrule\n" if k in cfg["lines"] else "\n" for k in range(1, len(at) + 1)]
        for n, a, name in zip(at, leads, cfg["order"]):
            rows[n] = a + parts[name][1]
    parsed, pos = [], []                              # body rows as check_tables.py counts them
    for n, raw in enumerate(rows):
        clean = ct.RULE_CMDS.sub("", re.sub(r"(?m)^\s*%.*$", "", raw)).strip()
        if clean:
            parsed.append(ct.split_cells(clean))
            pos.append(n)
    want = set()
    if not cfg["bold"].startswith(("manual", "none")):
        for rule in ct.parse_rules(cfg["bold"]):
            groups = [[(i, j) for j in rule["cols"]] for i in range(len(parsed))] if rule["axis"] == "row" else [[(i, j) for i in range(len(parsed))] for j in rule["cols"]]
            for g in groups:
                v = {(i, j): ct.cell_value(parsed[i][j - 1]) for i, j in g if j - 1 < len(parsed[i]) and ct.row_selected(rule, i, parsed[i])}
                v = {k: round(x[0], x[1]) for k, x in v.items() if x is not None}
                if len(v) < 2:
                    continue
                size = abs if rule["mode"] == "zero" else float
                best = (max if rule["mode"] == "max" else min)(size(x) for x in v.values())
                want |= {k for k, x in v.items() if size(x) == best}
        for col, sel in cfg.get("share", []):         # "198 of 368": the largest share
            v = {}
            for i, r in enumerate(parsed):
                m = re.match(r"(?:\\textbf\{)?(\d+)\D+(\d+)", r[col - 1]) if ct.row_selected({"rows": sel}, i, r) else None
                if m:
                    v[(i, col)] = int(m.group(1)) / int(m.group(2))
            want |= {k for k, x in v.items() if x == max(v.values())}
    def plain(c):
        return re.sub(r"^\\textbf\{(?:\\boldmath )?(.*)\}$", r"\1", c.strip())
    differs = {(i, col) for a, b, ref in cfg.get("differs", ()) for i in range(a - 1, min(b, len(parsed))) for col in range(2, 9)
               if plain(parsed[i][col - 1]) != plain(parsed[ref - 1][col - 1]) and plain(parsed[i][col - 1]) != "--"}
    for i, n in enumerate(pos):
        lead = re.match(r"\s*(?:(?:\\midrule|\\cmidrule(?:\([^)]*\))?\{[^}]*\}|\\addlinespace(?:\[[^\]]*\])?|%[^\n]*\n)\s*)*", rows[n]).group(0)
        cells = [c.strip() for c in re.split(r"(?<!\\)&", rows[n][len(lead):])]
        col, out = 1, []
        for c in cells:
            m = re.match(r"\\multicolumn\{(\d+)\}", c)
            if not cfg["bold"].startswith(("manual", "none")) and not m and col > 1:
                c = re.sub(r"\\textbf\{((?:[^{}]|\{[^{}]*\})*)\}", r"\1", c)
                if (i, col) in want:
                    if any(col == s for s, _ in cfg.get("share", [])):
                        c = f"\\textbf{{{c}}}"
                    else:
                        a, b = number(c)
                        c = f"\\textbf{{{a}}}{b}"
            if col == 1 and i + 1 in cfg.get("rows_up", []):
                c = arrow(c, UP)
            if col == 1 and i + 1 in cfg.get("rows_down", []):
                c = arrow(c, DOWN)
            if "differs" in cfg and col > 1:
                c = f"\\textbf{{\\boldmath {plain(c)}}}" if (i, col) in differs else plain(c)
            if i + 1 in cfg.get("bold_rows", []) and col > 1 and re.match(r"[\d,]+", c):
                c = f"\\textbf{{{c}}}"
            out.append(c)
            col += int(m.group(1)) if m else 1
        rows[n] = lead.rstrip(" ") + " & ".join(out) + " "
    if head and (cfg.get("up") or cfg.get("down")):
        hr = ct.split_rows(head)
        last = max(n for n, x in enumerate(hr) if ct.RULE_CMDS.sub("", x).strip())
        lead = re.match(r"\s*(?:(?:\\toprule|\\cmidrule(?:\([^)]*\))?\{[^}]*\})\s*)*", hr[last]).group(0)
        col, out = 1, []
        for c in re.split(r"(?<!\\)&", hr[last][len(lead):]):
            m = re.match(r"\s*\\multicolumn\{(\d+)\}", c)
            c = arrow(c.strip(), UP) if col in cfg.get("up", []) else arrow(c.strip(), DOWN) if col in cfg.get("down", []) else c.strip()
            out.append(c)
            col += int(m.group(1)) if m else 1
        hr[last] = lead.rstrip(" ") + " & ".join(out) + " "
        head = "\\\\".join(hr)
    return (head + "\\midrule" if head else "") + "\\\\".join(rows) + "\\bottomrule" + foot


def spans(t):
    """(start, end) of every tabular body, the column specification left out."""
    out = []
    for m in re.finditer(r"\\begin\{tabular\}", t):
        k, depth = m.end(), 0
        while True:
            depth += {"{": 1, "}": -1}.get(t[k], 0)
            k += 1
            if depth == 0:
                break
        out.append((k, t.index("\\end{tabular}", k)))
    return out


def polish(name, t):
    t = readable(t)
    why = TEXT if name in WORDS else MIX if name in MIXED else ""
    if why and "% table-format: off" not in t:
        t = t.replace("\\centering\n", f"\\centering\n% table-format: off\n% why: {why}\n", 1)
    if name in MACROS and "\\let\\tiny\\relax" not in t:       # number macros carry their own \\tiny half-width
        t = t.replace("\\centering\n", "\\centering\\let\\tiny\\relax\n", 1)
    if name in SEP:
        t = re.sub(r"\\setlength\{\\tabcolsep\}\{[^}]*\}", lambda _: f"\\setlength{{\\tabcolsep}}{{{SEP[name]}}}", t, count=1)
    if name in FIT and "{fitwidth}" not in t:
        t = t.replace("\\begin{tabular}", f"\\begin{{fitwidth}}{{{FIT[name]}}}\n\\begin{{tabular}}", 1).replace("\\end{tabular}", "\\end{tabular}\n\\end{fitwidth}", 1)
    for n, cfg in enumerate(T.get(name, [])):
        a, b = spans(t)[n]
        t = t[:a] + polish_tabular(t[a:b], cfg) + t[b:]
        a = spans(t)[n][0]
        k = max(t.rfind("% bold:", 0, a), 0)
        if not t[k:].startswith("% bold:"):
            raise SystemExit(f"FATAL: {name}: no '% bold:' line above tabular {n + 1}")
        t = t[:k] + "% bold: " + cfg["bold"] + t[t.index("\n", k):]
        if "nodir" in cfg and "% direction: none" not in t:
            k = t.index("\n", t.index("\\centering")) + 1
            t = t[:k] + f"% direction: none\n% why: {cfg['nodir']}\n" + t[k:]
        if "off" in cfg and "% table-format: off" not in t:
            k = t.index("\n", t.index("\\centering")) + 1
            t = t[:k] + f"% table-format: off\n% why: {cfg['off']}\n" + t[k:]
        if "note" in cfg and cfg["note"] not in t:
            t = re.sub(r" No bold(?:: [^.}]*)?\.", "", t)
            k = t.rindex("\\caption{") + len("\\caption{")
            depth = 1
            while depth:
                depth += {"{": 1, "}": -1}.get(t[k], 0) if t[k - 1] != "\\" else 0
                k += 1
            t = t[:k - 1].rstrip() + " " + cfg["note"] + t[k - 1:]
        for old, new in cfg.get("caption", []):
            if new not in t:
                t, hits = re.subn(old, lambda _: new, t)
                if hits != 1:
                    raise SystemExit(f"FATAL: {name}: caption text {old!r} found {hits} times")
    if name in T and not all(c["bold"].startswith("none") for c in T[name]) and not re.search(r"[Bb]old", t[t.rindex("\\caption{"):]):
        raise SystemExit(f"FATAL: {name}: the caption never says what bold means")
    return t


def selftest():
    t = ("% bold: none\n\\begin{tabular}{lcc}\n\\toprule\nM & \\shortstack{A\\\\b} & C \\\\\n\\midrule\nx & 0.10{\\tiny$\\pm$.03} & \\textbf{0.3} \\\\\n\\addlinespace[2pt]\n"
         "y & $-$0.20{\\tiny$\\pm$.03} & 0.4 \\\\\n\\bottomrule\n\\end{tabular}\n\\caption{Bold: best.}")
    T["_t"] = [dict(bold="col max cols=2; col min cols=3", up=[2], down=[3])]
    a = polish("_t", t)
    ok = ("\\textbf{0.10}$\\pm$.03 & \\textbf{0.3}" in a and "\\shortstack{A\\\\\\strut b $\\uparrow$} & C $\\downarrow$" in a and "$-$0.20$\\pm$.03 & 0.4" in a and polish("_t", a) == a)
    print("selftest", "ok" if ok else "FAILED\n" + a)
    return 0 if ok else 1


def main():
    if "--selftest" in sys.argv:
        return selftest()
    if "--flat" in sys.argv:                           # the paper, then its appendix, as one text for check_table.py --all
        text = flatten("0_main.tex") + "\n" + flatten("appendix.tex")
        k = len(re.findall(r"\\begin\{table", text))
        if k < 50:
            raise SystemExit(f"FATAL: only {k} tables in the joined text; a venue switch was read wrongly")
        Path(sys.argv[sys.argv.index("--flat") + 1]).write_text(text)
        print(f"joined text: {k} tables")
        return 0
    n = 0
    src = (HERE / "0_main.tex").read_text() + (HERE / "appendix.tex").read_text() + (HERE / "app_further.tex").read_text()
    files = {p for p in re.findall(r"\\input\{((?:\.\./common/)?tab_[a-z0-9_]+)\}", src)} - {"../common/tab_budget"}   # tab_budget prints no table here
    files = sorted(files | {"../common/tab_twoerrors"})                                                      # read by common/sec_results.tex
    for f in files:
        p = (HERE / f"{f}.tex").resolve()
        old = p.read_text()
        new = polish(p.stem.removeprefix("tab_"), old)
        if new != old:
            p.write_text(new)
            n += 1
    lost = sorted(set(T) - {Path(f).name.removeprefix("tab_") for f in files})
    if lost:
        raise SystemExit(f"FATAL: tables with a rule that the paper no longer inputs: {lost}")
    print(f"polish_tables: {len(files)} tables read, {n} rewritten, {len(T)} with a bold rule")
    return 0


if __name__ == "__main__":
    sys.exit(main())
