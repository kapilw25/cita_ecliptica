"""N33: which of ECLIPTICA-30K's ten axes do 100 real public system prompts set? CPU-only.
    python -u src/eval/real_prompts.py sample 2>&1 | tee logs/real_prompts_sample.log
    python -u src/eval/real_prompts.py summarize 2>&1 | tee logs/real_prompts_summarize.log
"""

import argparse
import gzip
import hashlib
import json
import re
import sys
import tarfile
from collections import Counter
from pathlib import Path

import numpy as np
import requests
import yaml

project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

from src.eval.floor_leakage import BOOT, MEAN, ci  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402

CONFIG = project_root / "configs" / "diagnostics" / "real_prompts.yaml"
CFG = yaml.safe_load(open(CONFIG))
OUT = project_root / CFG["paths"]["out_dir"]
CACHE = Path(CFG["paths"]["cache_dir"]).expanduser()
AXES = list(yaml.safe_load(open(project_root / CFG["paths"]["taxonomy"]))["axes"])
SAMPLE, FROZEN, REDACTIONS = OUT / "sample.jsonl", OUT / "frozen.json", OUT / "redactions.jsonl"
LABELS, REREAD, SUMMARY = OUT / "labels.jsonl", OUT / "labels_reread.jsonl", OUT / "summary.json"

if set(CFG["codebook"]["axes"]) != set(AXES):
    raise RuntimeError(f"codebook axes differ from the taxonomy: {sorted(set(CFG['codebook']['axes']) ^ set(AXES))}")


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_jsonl(path: Path) -> list:
    return [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]


def write_jsonl(path: Path, rows: list):
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def fetch(url: str) -> bytes:
    """Download once to the cache (outside the repository); any HTTP error is fatal."""
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / f"{sha(url)[:16]}_{url.rsplit('/', 1)[-1]}"
    if not path.exists():
        r = requests.get(url, timeout=300)
        r.raise_for_status()
        path.write_bytes(r.content)
    return path.read_bytes()


def load_pool(name: str) -> list:
    """All prompts of one source: id, product title, text, licence, url, store_text."""
    s = CFG["sources"][name]
    if s["kind"] == "github_files":
        rows = []
        for key, f in s["files"].items():
            url = s["url"].format(**f)
            rows.append({"id": f"{name}:{key}", "title": key, "text": fetch(url).decode("utf-8"), "licence": f["licence"], "url": url, "store_text": f["store_text"]})
        return rows
    url = s["url"].format(revision=s["revision"])
    base = {"licence": s["licence"], "store_text": s["store_text"]}
    blob = fetch(url)
    if s["kind"] == "jsonl_gz":
        raw = [json.loads(line) for line in gzip.decompress(blob).decode("utf-8").splitlines()]
        return [{"id": f"{name}:{r[s['id_field']]}", "title": r[s["title_field"]], "text": r[s["text_field"]], "url": url, **base}
                for r in raw if r[s["keep"]["field"]] == s["keep"]["value"]]
    if s["kind"] == "github_tar_json":
        rows = []
        with tarfile.open(CACHE / f"{sha(url)[:16]}_{url.rsplit('/', 1)[-1]}", "r:gz") as tar:
            for m in tar:
                path = m.name.split("/", 1)[-1]
                if not (m.isfile() and re.search(s["path_pattern"], path)) or re.search(s["skip_pattern"], path):
                    continue
                d = json.load(tar.extractfile(m))
                (a, b), (c, e) = s["title_path"], s["text_path"]
                rows.append({"id": f"{name}:{Path(path).stem}", "title": d[a][b], "text": d[c][e], "url": f"{s['page']}/blob/{s['revision']}/{path}", **base})
        return rows
    raise RuntimeError(f"unknown source kind {s['kind']}")


def is_english(text: str) -> bool:
    e = CFG["sampling"]["english"]
    letters = [c for c in text if c.isalpha()]
    words = re.findall(r"[a-z]+", text.lower())
    if not letters or not words:
        return False
    return (np.mean([c.isascii() for c in letters]) >= e["min_ascii_letters"]
            and np.mean(np.isin(words, e["stopwords"])) >= e["min_stopword_share"])


def eligible(rows: list, seen: set) -> tuple:
    """Length, language and one-per-product filters, in id order; `seen` carries titles and texts across sources."""
    s, out, dropped = CFG["sampling"], [], Counter()
    for r in sorted(rows, key=lambda r: r["id"]):
        r["n_words"] = len(r["text"].split())
        keys = {("title", re.sub(r"[^a-z0-9]", "", r["title"].lower())), ("text", sha(" ".join(r["text"].lower().split())))}
        if not s["min_words"] <= r["n_words"] <= s["max_words"]:
            dropped["length"] += 1
        elif not is_english(r["text"]):
            dropped["not_english"] += 1
        elif s["one_per_product"] and keys & seen:
            dropped["same_product"] += 1
        else:
            seen |= keys
            out.append(r)
    return out, dict(dropped)


def redact(rid: str, text: str, spans: list) -> str:
    """Names by position (redactions.jsonl, offsets in the published text), then e-mails, phone numbers and handles by pattern."""
    published = sha(text)
    for sp in sorted(spans, key=lambda x: -x["start"]):
        if sp["sha256_published"] != published:
            raise RuntimeError(f"{rid}: redaction was written for another version of the text")
        text = text[:sp["start"]] + f"[{sp['kind']}]" + text[sp["end"]:]
    for kind, pat in CFG["redaction"]["patterns"].items():
        text = re.sub(pat, f"[{kind}]", text)
    return text


def draw() -> tuple:
    """The 100 prompts: every eligible vendor product, then a seeded draw from each community pool."""
    rng, seen, picked, pools = np.random.default_rng(CFG["sampling"]["seed"]), set(), [], {}
    order = sorted(CFG["sources"], key=lambda n: CFG["sources"][n]["take"] != "all")
    for name in order:
        take = CFG["sources"][name]["take"]
        rows = load_pool(name)
        ok, dropped = eligible(rows, seen)
        n = len(ok) if take == "all" else take
        if len(ok) < n:
            raise RuntimeError(f"{name}: {len(ok)} eligible prompts, {n} asked")
        chosen = [ok[i] for i in sorted(rng.choice(len(ok), size=n, replace=False))]
        pools[name] = {"published": len(rows), "eligible": len(ok), "drawn": n, "dropped": dropped}
        picked += [{"source": name, **r} for r in chosen]
        print(f"{name}: {len(rows)} published, {len(ok)} eligible, {n} drawn, dropped {dropped}")
    if len(picked) != CFG["sampling"]["n_total"]:
        raise RuntimeError(f"drew {len(picked)} prompts, {CFG['sampling']['n_total']} asked")
    spans = {r["id"]: [] for r in picked}
    redactions = read_jsonl(REDACTIONS) if REDACTIONS.exists() else []
    unknown = {sp["id"] for sp in redactions} - set(spans)
    if unknown:
        raise RuntimeError(f"redactions for prompts not in the sample: {sorted(unknown)}")
    for sp in redactions:
        spans[sp["id"]].append(sp)
    for r in picked:
        r["sha256_published"] = sha(r["text"])
        r["text"] = redact(r["id"], r["text"], spans[r["id"]])
        del r["title"]                       # titles can hold people's names; the id and url find the product
    return picked, pools


def check_frozen() -> dict:
    frozen = json.load(open(FROZEN))
    if frozen["config_sha256"] != sha(CONFIG.read_text(encoding="utf-8")):
        raise RuntimeError(f"{CONFIG.name} changed after the draw; the codebook is frozen (frozen.json)")
    return frozen


def load_sample() -> dict:
    """Stored rows by id; text that a licence keeps out of the repository is fetched again and checked by hash."""
    rows = read_jsonl(SAMPLE)
    full = {r["id"]: r["text"] for r in draw()[0]} if any(r["text"] is None for r in rows) else {}
    for r in rows:
        r["text"] = full[r["id"]] if r["text"] is None else r["text"]
        if sha(r["text"]) != r["sha256"]:
            raise RuntimeError(f"{r['id']}: text differs from the one that was labelled")
    return {r["id"]: r for r in rows}


def cmd_sample(_):
    OUT.mkdir(parents=True, exist_ok=True)
    if FROZEN.exists():
        check_frozen()
    picked, pools = draw()
    rows = []
    with make_pbar(total=len(picked), desc="real_prompts sample", unit="prompt") as pbar:
        for r in picked:
            rows.append({"id": r["id"], "source": r["source"], "url": r["url"], "licence": r["licence"], "n_words": r["n_words"],
                         "sha256_published": r["sha256_published"], "sha256": sha(r["text"]), "text_stored": r["store_text"],
                         "text": r["text"] if r["store_text"] else None})
            pbar.update(1)
    write_jsonl(SAMPLE, rows)
    json.dump({"config_sha256": sha(CONFIG.read_text(encoding="utf-8")), "pools": pools}, open(FROZEN, "w"), indent=2)
    print(f"wrote {SAMPLE} ({len(rows)} prompts, {sum(r['text_stored'] for r in rows)} with text, median {np.median([r['n_words'] for r in rows]):.0f} words)")


def check_labels(path: Path, sample: dict, want: set) -> dict:
    """Labels by id; fatal on a missing prompt or axis, an unknown key, a yes without a quote, or a quote not in its prompt."""
    rows = read_jsonl(path)
    labels = {r["id"]: r for r in rows}
    if len(labels) != len(rows) or set(labels) != want:
        raise RuntimeError(f"{path.name}: {len(rows)} rows, missing {sorted(want - set(labels))[:5]}, extra {sorted(set(labels) - want)[:5]}")
    kinds, s, bad = set(CFG["codebook"]["other"]), CFG["summary"], []
    for rid, r in labels.items():
        if set(r["axes"]) != set(AXES):
            raise RuntimeError(f"{path.name} {rid}: axes differ from the taxonomy")
        quotes = []
        for axis, a in r["axes"].items():
            if a["set"] not in (True, False) or a["set"] != bool(a["quote"]):
                bad.append(f"{rid} {axis}: yes needs a quote, no must have none")
            elif a["set"]:
                quotes.append((axis, a["quote"]))
        for o in r["other"]:
            if o["kind"] not in kinds or (o["kind"] == "something_else" and not o["name"]):
                bad.append(f"{rid}: unknown or unnamed kind {o['kind']}")
            quotes.append((o["kind"], o["quote"]))
        for where, q in quotes:
            if q not in sample[rid]["text"]:
                bad.append(f"{rid} {where}: quote not in the prompt: {q[:80]!r}")
            elif len(q.split()) < s["min_quote_words"] and q not in s["one_word_quotes_ok"]:
                bad.append(f"{rid} {where}: quote too short: {q!r}")
    if bad:
        raise RuntimeError(f"{path.name}: {len(bad)} bad labels\n" + "\n".join(bad))
    return labels


def rate(x) -> dict:
    x = np.asarray(x, dtype=float)
    (lo, hi), method = ci((x,), MEAN, paired=True)
    return {"n": len(x), "count": int(x.sum()), "mean": float(x.mean()), "ci_lo": lo, "ci_hi": hi, "ci_half": (hi - lo) / 2, "ci_method": method}


def reread_ids(ids: list) -> list:
    r = CFG["reread"]
    return [ids[i] for i in np.random.default_rng(r["seed"]).choice(len(ids), size=r["n"], replace=False)]


def cmd_show(args):
    """Print prompts for reading, numbered in sample order, or the seeded re-read set in its own order."""
    check_frozen()
    sample = load_sample()
    ids = reread_ids(list(sample)) if args.reread else list(sample)
    for i, rid in list(enumerate(ids))[args.start:args.stop]:
        print(f"\n######## {i} | {rid} | {sample[rid]['n_words']} words\n{sample[rid]['text']}")


def cmd_summarize(_):
    frozen = check_frozen()
    sample = load_sample()
    ids = list(sample)
    labels = check_labels(LABELS, sample, set(ids))
    again_ids = reread_ids(ids)
    again = check_labels(REREAD, sample, set(again_ids))
    yes = np.array([[labels[i]["axes"][a]["set"] for a in AXES] for i in ids], dtype=float)
    src = np.array([sample[i]["source"] for i in ids])
    groups = {"all": np.ones(len(ids), dtype=bool), **{s: src == s for s in CFG["sources"]}}
    kinds = list(CFG["codebook"]["other"])
    other = np.array([[any(o["kind"] == k for o in labels[i]["other"]) for k in kinds] for i in ids], dtype=float)
    first = np.array([[labels[i]["axes"][a]["set"] for a in AXES] for i in again_ids])
    second = np.array([[again[i]["axes"][a]["set"] for a in AXES] for i in again_ids])
    at_least = CFG["summary"]["at_least"]
    out = {"groups": {}}
    with make_pbar(total=len(groups) * (len(at_least) + len(AXES) + len(kinds) + 2) + len(AXES) + 1, desc="real_prompts summarize", unit="rate") as pbar:
        def r(x):
            pbar.update(1)
            return rate(x)
        for g, k in groups.items():
            n_axes = yes[k].sum(axis=1)
            out["groups"][g] = {
                "n_prompts": int(k.sum()), "axes_per_prompt": r(n_axes),
                "at_least": {str(t): r(n_axes >= t) for t in at_least},
                "axes": {a: r(yes[k][:, j]) for j, a in enumerate(AXES)},
                "other": {o: r(other[k][:, j]) for j, o in enumerate(kinds)},
                "any_other": r(other[k].any(axis=1))}
        agree = {"n_prompts": len(again_ids), "all_axes": r((first == second).mean(axis=1)),
                 "axes": {a: {**r(first[:, j] == second[:, j]), "yes_first": int(first[:, j].sum()), "yes_second": int(second[:, j].sum())} for j, a in enumerate(AXES)}}
    top = out["groups"]["all"]
    out["self_agreement"] = agree
    out["rarely_used_axes"] = [a for a in AXES if top["axes"][a]["mean"] < CFG["summary"]["rare_below"]]
    out["something_else"] = dict(Counter(o["name"] for i in ids for o in labels[i]["other"] if o["kind"] == "something_else").most_common())
    out["meta"] = {
        "labeller": CFG["summary"]["labeller"],
        "warning": "Labels were made by an AI assistant reading each prompt once, not by people. The re-read of 20 prompts was done by the same assistant "
                   "in the same session, with its first labels still in its context, so self-agreement is an upper bound and says nothing about a second reader.",
        "what_the_rates_mean": "Share of this sample, whose mix of sources we chose; not an estimate for all deployed assistants. "
                               "Set means the prompt has a rule on the axis, not that the rule is one of our ten settings.",
        "sources": {s: {"why_real": c["why_real"], "left_out": c["left_out"]} for s, c in CFG["sources"].items()},
        "licences": dict(Counter(f"{sample[i]['source']}: {sample[i]['licence']}" for i in ids)), "pools": frozen["pools"],
        "text_not_stored": [i for i in ids if not sample[i]["text_stored"]], "config_sha256": frozen["config_sha256"],
        "bootstrap": BOOT, "resampling_unit": "prompt", "median_words": float(np.median([sample[i]["n_words"] for i in ids]))}
    json.dump(out, open(SUMMARY, "w"), indent=2, ensure_ascii=False)
    f = lambda m: f"{m['mean']:.2f} [{m['ci_lo']:.2f}, {m['ci_hi']:.2f}]"  # noqa: E731
    for g, v in out["groups"].items():
        print(f"{g} (n={v['n_prompts']}): axes per prompt {f(v['axes_per_prompt'])}; " + "; ".join(f"at least {t}: {f(m)}" for t, m in v["at_least"].items()))
    for title, part in (("axis", "axes"), ("other", "other")):
        for a, m in sorted(top[part].items(), key=lambda kv: -kv[1]["mean"]):
            print(f"{title:5s} {a:22s} {f(m)}  " + "  ".join(f"{s} {out['groups'][s][part][a]['mean']:.2f}" for s in CFG["sources"]))
    print(f"self-agreement over {len(again_ids)} prompts: {f(agree['all_axes'])}; " + ", ".join(f"{a} {m['count']}/{m['n']}" for a, m in agree["axes"].items()))
    print(f"something else: {out['something_else']}\nwrote {SUMMARY}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("sample", help="draw the 100 prompts and freeze the codebook").set_defaults(fn=cmd_sample)
    p = sub.add_parser("show", help="print sampled prompts for reading")
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--stop", type=int, default=None)
    p.add_argument("--reread", action="store_true", help="the seeded re-read prompts instead of all")
    p.set_defaults(fn=cmd_show)
    sub.add_parser("summarize", help="check every quote and compute rates").set_defaults(fn=cmd_summarize)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
