"""N32 loading prevalence v2: public preference-trained LoRA adapters whose adapter_config leaves out a documented SFT parent. CPU, no token.
    python -u scripts/scan_adapter_chains_v2.py 2>&1 | tee logs/loading_prevalence_v2_scan.log
    python -u scripts/scan_adapter_chains_v2.py --merge-hand 2>&1 | tee logs/loading_prevalence_v2_counts.log   # then --candidates
"""
import argparse
import hashlib
import json
import math
import os
import re
import struct
import sys
import threading
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode

os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"  # public metadata only; requests below are anonymous

import requests  # noqa: E402
import yaml  # noqa: E402

project_root = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(project_root), str(project_root / "scripts")]
from scan_adapter_chains import as_list, front_matter, norm  # noqa: E402
from src.utils.progress import make_pbar  # noqa: E402

CFG_PATH = project_root / "configs" / "diagnostics" / "loading_prevalence_v2.yaml"
POST_PATH = project_root / "configs" / "diagnostics" / "loading_prevalence_v2_posthoc.yaml"
HUB = "https://huggingface.co"
LIST_FIELDS = ("author", "downloads", "gated", "private", "tags", "siblings", "createdAt")


class Hub:
    """Anonymous, rate-limited, disk-cached GET; a 429 pauses the whole bucket, anything unexpected raises after max_tries."""

    def __init__(self, cfg):
        self.cfg = cfg
        self.cache = project_root / cfg["cache_dir"]
        self.gap = {"files": 1 / cfg["rate"]["files_per_s"], "api": 1 / cfg["rate"]["api_per_s"]}
        self.next_at = {"files": 0.0, "api": 0.0}
        self.lock = threading.Lock()
        self.local = threading.local()
        self.stats = Counter()

    def session(self):
        if not hasattr(self.local, "s"):
            self.local.s = requests.Session()
            self.local.s.trust_env = False   # no stored login of any kind is sent
            self.local.s.headers["User-Agent"] = "adapter-metadata-survey/2"
        return self.local.s

    def wait(self, bucket):
        with self.lock:
            at = max(self.next_at[bucket], time.monotonic())
            self.next_at[bucket] = at + self.gap[bucket]
        time.sleep(max(0.0, at - time.monotonic()))

    def path(self, url):
        h = hashlib.sha256(url.encode()).hexdigest()
        return self.cache / h[:2] / f"{h}.json"

    def get(self, url, bucket, keep=None):
        """Cached {status, error_code, commit, link, body}; keep(text) shrinks the body before it is stored."""
        path = self.path(url)
        if path.exists():
            self.stats["cache"] += 1
            return json.loads(path.read_text(encoding="utf-8"))
        last = None
        for attempt in range(self.cfg["max_tries"]):
            self.wait(bucket)
            try:
                r = self.session().get(url, timeout=self.cfg["timeout_s"])
            except (requests.ConnectionError, requests.Timeout, requests.exceptions.ChunkedEncodingError) as e:
                last = repr(e)
                self.stats["network_retry"] += 1
                time.sleep(self.cfg["backoff_s"] * 2 ** attempt)
                continue
            self.stats[f"http_{r.status_code}"] += 1
            if r.status_code == 429:
                m = re.search(r"t=(\d+)", r.headers.get("ratelimit", ""))
                pause = int(m.group(1)) + 1 if m else self.cfg["backoff_s"] * 2 ** attempt
                print(f"HTTP 429 on the {bucket} bucket: pausing it for {pause} s")
                with self.lock:
                    self.next_at[bucket] = max(self.next_at[bucket], time.monotonic() + pause)
                last = "HTTP 429"
                continue
            if r.status_code >= 500:
                last = f"HTTP {r.status_code}"
                time.sleep(self.cfg["backoff_s"] * 2 ** attempt)
                continue
            if r.status_code not in (200, 401, 403, 404):
                raise RuntimeError(f"HTTP {r.status_code} for {url}: {r.text[:200]}")
            text = r.content.decode("utf-8", "replace") if r.status_code == 200 else None
            doc = {"url": url, "status": r.status_code, "error_code": r.headers.get("x-error-code"),
                   "commit": next((x.headers["x-repo-commit"] for x in [*r.history, r] if "x-repo-commit" in x.headers), None),
                   "link": r.links["next"]["url"] if "next" in r.links else None,
                   "body": keep(text) if keep and text is not None else text}
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(f".{threading.get_ident()}.tmp")
            tmp.write_text(json.dumps(doc), encoding="utf-8")
            tmp.replace(path)
            return doc
        raise RuntimeError(f"{url}: no answer after {self.cfg['max_tries']} tries, last: {last}")

    def file(self, repo, name):
        """One file at the repo's main revision. /raw/ costs one request where /resolve/ costs two; large files need /resolve/."""
        full = f"{HUB}/{repo}/resolve/main/{name}"
        if self.path(full).exists():
            return self.get(full, "files")
        doc = self.get(f"{HUB}/{repo}/raw/main/{name}", "files")
        return self.get(full, "files") if (doc["body"] or "").startswith("version https://git-lfs") else doc

    def tensor_header(self, repo, name):
        """Tensor names and shapes of a safetensors file, from its header only (two range requests, no tensor data)."""
        url = f"{HUB}/{repo}/resolve/main/{name}"
        path = self.path(url + "#header")
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))

        def part(lo, hi):
            self.wait("files")
            r = self.session().get(url, headers={"Range": f"bytes={lo}-{hi}"}, timeout=self.cfg["timeout_s"])
            if r.status_code != 206:
                raise RuntimeError(f"HTTP {r.status_code} for a range of {url}")
            return r.content
        head = json.loads(part(8, 7 + struct.unpack("<Q", part(0, 7))[0]))
        shapes = {k: v["shape"] for k, v in head.items() if k != "__metadata__"}
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(shapes), encoding="utf-8")
        return shapes

    def info(self, repo):
        return self.get(f"{HUB}/api/models/{repo}", "api")


def compact_page(text):
    """A listing page cut to what the rules use: root file names, and whether an adapter_config sits only in a subfolder."""
    rows = []
    for m in json.loads(text):
        files = [s["rfilename"] for s in m["siblings"]] if "siblings" in m else []
        root = [f for f in files if "/" not in f]
        rows.append({"id": m["id"], "author": m.get("author"), "downloads": m.get("downloads"), "gated": bool(m.get("gated")),
                     "private": bool(m.get("private")), "tags": m.get("tags") or [], "created": m.get("createdAt"),
                     "root_adapter": "adapter_config.json" in root,
                     "sub_adapter": any(f.endswith("/adapter_config.json") for f in files),
                     "root": root if "adapter_config.json" in root else []})
    return json.dumps(rows)


def list_pool(hub, crit, pbar):
    """Every repo of every pool query once, with the number of rows per query."""
    def one(q):
        params = [("sort", "createdAt"), ("direction", "-1"), ("limit", hub.cfg["page_size"])]
        params += [("filter", f) for f in q["filter"]] if "filter" in q else []
        params += [("search", q["search"])] if "search" in q else []
        url, rows = f"{HUB}/api/models?{urlencode(params + [('expand', f) for f in LIST_FIELDS])}", []
        while url and len(rows) < crit["list_cap_per_query"]:
            page = hub.get(url, "api", keep=compact_page)
            if page["status"] != 200:
                raise RuntimeError(f"listing failed with HTTP {page['status']}: {url}")
            rows += json.loads(page["body"])
            url = page["link"]
        pbar.update(1)
        return {"query": q, "rows": len(rows), "hit_cap": url is not None}, rows
    with ThreadPoolExecutor(hub.cfg["list_workers"]) as ex:
        done = list(ex.map(one, crit["pool_queries"]))
    pool = {}
    for _, rows in done:
        for m in rows:
            pool[m["id"]] = m
    return [q for q, _ in done], pool


class Rules:
    """The criteria file's regexes, compiled, and the name tests built on them."""

    def __init__(self, crit):
        self.c, src = crit, crit["parent_sources"]
        self.sft = re.compile(crit["sft_pattern"])
        self.methods = {k: re.compile(p) for k, p in crit["method_patterns"].items()}
        self.vendor_names = [re.compile(p) for p in crit["vendor_name_patterns"]]
        self.quant, self.hub_id = re.compile(crit["quant_suffix"]), re.compile(crit["hub_id"])
        self.trl, self.relation = re.compile(src["trl_line"]), re.compile(crit["free_text_relation"])
        self.split, self.link = re.compile(crit["sentence_split"]), re.compile(crit["hub_link"])
        self.plain, self.bare = re.compile(crit["plain_id"]), re.compile(crit["bare_name"])
        self.not_weights, self.stage = re.compile(crit["not_weights"]), re.compile(crit["stage_only"])
        self.card_sft, self.continued = re.compile(crit["parent_card_says_sft"]), re.compile(crit["continued_text"])
        self.keys = {k: v for v, ks in (("model", src["model_keys"]), ("sft", src["sft_keys"]), ("continued", src["continued_keys"])) for k in ks}
        self.key_line = re.compile(src["key_line"].replace("KEYS", "|".join(sorted(self.keys, key=len, reverse=True))))
        self.new_adapter, self.run_mark = re.compile(src["new_adapter_true"]), re.compile(crit["run_mark"])

    @staticmethod
    def last(x):
        return x.rstrip("/").split("/")[-1]

    def is_vendor(self, x):
        name = self.quant.sub("", self.last(x))
        org = x.split("/")[0].lower() if self.hub_id.fullmatch(x) else ""
        return any(p.fullmatch(name) for p in self.vendor_names) or (org in self.c["vendor_orgs"] and not self.sft.search(name))

    def methods_of(self, *names):
        return [k for k, p in self.methods.items() if any(p.search(n) for n in names)]

    def canon(self, x):
        return re.sub(r"[^a-z0-9]", "", re.sub(r"^meta-", "", self.quant.sub("", self.last(x)).lower()))

    def same(self, a, b):
        if norm(a) == norm(b):
            return True
        both_local = not self.hub_id.fullmatch(a) and not self.hub_id.fullmatch(b)
        return not both_local and self.canon(a) == self.canon(b) != ""

    def family(self, author, name, base, methods):
        stem = re.sub(r"[-_.\s]+", "-", self.run_mark.sub("", self.last(name))).strip("-").lower()
        return "|".join([author or "", ",".join(methods), self.canon(base or ""), stem])


def clean(x):
    x = re.sub(r"^https?://(?:www\.)?(?:huggingface\.co|hf\.co)/", "", str(x).strip().strip("\"'`"))
    return x.rstrip("/.,;:") if not x.startswith("/") else x.rstrip("/")


def mentions(rules, author, card, configs):
    """Every parent name the documentation gives, with its source and verbatim quote; free text comes in tiers (link, id, bare name)."""
    out = []
    for p in as_list(front_matter(card).get("base_model")):   # runtime card data
        out.append({"parent": clean(p), "source": "header", "quote": f"base_model: {p}", "sft_said": False, "continued": False})
    body = re.sub(r"^---\n.*?\n---", "", card, count=1, flags=re.S)
    sentences = [s.strip() for s in rules.split.split(body) if s.strip()]
    for s in sentences:
        for m in rules.trl.finditer(s):
            name = m.group(1) if "/" in m.group(1) or not rules.link.search(m.group(2)) else rules.link.search(m.group(2)).group(1)
            out.append({"parent": clean(name), "source": "trl_line", "quote": s[:600], "sft_said": bool(rules.sft.search(s)),
                        "continued": bool(rules.continued.search(s))})
    for where, text in [("card key", body), *configs]:
        for m in rules.key_line.finditer(text):
            kind = rules.keys[m.group(1)]
            out.append({"parent": clean(m.group(2)), "source": where, "quote": m.group(0).strip()[:600], "sft_said": kind == "sft",
                        "continued": kind == "continued" and not rules.new_adapter.search(text)})
    for s in sentences:
        if rules.sft.search(s) and rules.relation.search(s):
            tiers = [[clean(x) for x in rules.link.findall(s)], [clean(x) for x in rules.plain.findall(s)],
                     [f"{author}/{x}" for x in rules.bare.findall(s) if rules.sft.search(x)]]
            out.append({"tiers": tiers, "source": "free_text", "quote": s[:600], "sft_said": True,
                        "continued": bool(rules.continued.search(s))})
    return [d for d in out if "tiers" in d or d["parent"].lower() not in ("", "none", "null")]


def exists(hub, rules, x):
    """Does the Hub answer for model repo x (public or gated)? A private or absent repo does not."""
    if not rules.hub_id.fullmatch(x):
        return False
    r = hub.file(x, "README.md")
    return r["status"] == 200 or r["error_code"] in ("EntryNotFound", "GatedRepo")


def sft_parents(hub, rules, row, docs):
    """The documented names that pass S1, S2 or S3, and the preference-trained or unlabelled parents that are counted apart."""
    good, pref, unlabelled = [], [], []

    def judge(x, sft_said):
        if norm(x) == norm(row["repo"]) or rules.is_vendor(x):
            return None
        by_name = bool(rules.sft.search(x))
        if rules.methods_of(rules.last(x)) and not by_name:
            return "pref"
        if by_name or sft_said:
            return "S1 name" if by_name else "S2 sentence"
        if rules.hub_id.fullmatch(x):
            card = hub.file(x, "README.md")["body"] or ""
            tags = [str(t).lower() for t in as_list(front_matter(card).get("tags"))]
            if not rules.methods_of(*tags) and ("sft" in tags or rules.card_sft.search(card)):
                return "S3 parent card"
        return "unlabelled"

    for d in docs:
        if "tiers" not in d:
            v = judge(d["parent"], d["sft_said"])
            if v:
                (pref if v == "pref" else unlabelled if v == "unlabelled" else good).append({**d, "why": v})
            continue
        facts = {k: d[k] for k in ("source", "quote", "sft_said", "continued")}
        for tier, names in enumerate(d["tiers"]):
            keep = []
            for x in dict.fromkeys(names):
                if rules.not_weights.search(rules.last(x)) or (tier == 1 and not rules.is_vendor(x) and not exists(hub, rules, x)):
                    continue
                v = judge(x, True)
                if v:
                    (pref if v == "pref" else keep).append({**facts, "parent": x, "why": v})
            if keep:
                good += keep
                break
    seen, uniq = set(), []
    for g in good:
        key = (norm(g["parent"]), g["source"])
        if key not in seen:
            seen.add(key)
            uniq.append(g)
    return uniq, pref, unlabelled


def parent_facts(hub, rules, crit, x):
    """What the Hub holds for a named parent: on_hub, gated, kind, weight files, its own base, licence."""
    f = {"parent": x, "on_hub": False, "gated": None, "kind": None, "own_base": None, "weights": False, "license": None}
    if not rules.hub_id.fullmatch(x):
        return {**f, "reason": "local path or bare name"}
    r = hub.info(x)
    if r["status"] != 200:
        return {**f, "reason": f"HTTP {r['status']} {r['error_code']}"}
    m = json.loads(r["body"])
    files = {s["rfilename"] for s in m["siblings"]} if "siblings" in m else set()
    card = m["cardData"] if m.get("cardData") else {}
    f.update(on_hub=True, gated=bool(m.get("gated")), license=card.get("license"), hub_id=m["id"], downloads=m.get("downloads"))
    if "adapter_config.json" in files:
        a = hub.file(x, "adapter_config.json")
        f.update(kind="adapter", weights=any(w in files for w in crit["adapter_weight_files"]),
                 own_base=json.loads(a["body"])["base_model_name_or_path"] if a["status"] == 200 else None)
    elif "config.json" in files:
        f.update(kind="checkpoint", weights=any(w.endswith((".safetensors", ".bin")) and not w.startswith("training_args") for w in files),
                 own_base=next(iter(as_list(card.get("base_model"))), None))
    return f


def classify(hub, rules, crit, row, good):
    """(a), (b), (c) for one repo whose documentation names at least one SFT parent."""
    base = row["adapter_base"] or ""
    facts = {norm(g["parent"]): parent_facts(hub, rules, crit, g["parent"]) for g in good}
    for g in good:
        g["facts"] = facts[norm(g["parent"])]
    if not base:
        kind = "no base named"
    elif any(rules.same(base, g["parent"]) for g in good):
        kind = "names the SFT parent"
    elif rules.is_vendor(base) or any(f["own_base"] and rules.same(base, f["own_base"]) for f in facts.values()):
        kind = "raw base"
    elif exists(hub, rules, base):
        kind = "another Hub model"
    else:
        kind = "local path or placeholder"
    by_key = ("free_text", "trl_line")   # continued_text excludes a parent only when it is an adapter; a continued key always does
    open_parents = [g for g in good if not (g["continued"] and (g["facts"]["kind"] == "adapter" or g["source"] not in by_key))]
    broken = kind == "raw base" and bool(open_parents)
    usable = [g for g in open_parents if g["facts"]["on_hub"] and not g["facts"]["gated"] and g["facts"]["weights"] and
              (g["facts"]["kind"] == "checkpoint" or rules.same(g["facts"]["own_base"] or "", base))]
    return {"a_documents_sft_parent": True, "base_kind": kind, "continued_only": kind == "raw base" and not open_parents,
            "b_broken": broken, "c_parent_scorable": broken and bool(usable), "usable_parents": sorted({g["parent"] for g in usable}),
            "parents": good}


def wilson(k, n, z):
    p = k / n
    mid, half = (p + z * z / (2 * n)) / (1 + z * z / n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return {"k": k, "n": n, "pct": round(100 * p, 3), "ci_lo_pct": round(100 * max(0.0, mid - half), 3),
            "ci_hi_pct": round(100 * min(1.0, mid + half), 3)}


def tally(rows, flags, z):
    """Repo and family counts with Wilson intervals; flags maps a group name to a test on a row."""
    fam = defaultdict(list)
    for r in rows:
        fam[r["family"]].append(r)
    out = {"repos": {k: wilson(sum(bool(f(r)) for r in rows), len(rows), z) for k, f in flags.items()},
           "families": {k: wilson(sum(any(f(r) for r in v) for v in fam.values()), len(fam), z) for k, f in flags.items()}}
    a, b = list(flags)[:2]
    for unit in ("repos", "families"):
        n = out[unit][a]["k"]
        out[unit][f"{b} / {a}"] = wilson(out[unit][b]["k"], n, z) if n else None
    return out


def size_b(post, row):
    """Billions of parameters read from the base's name, else the parent's own base, else the repo name (post hoc split)."""
    names = [row["adapter_base"] or "", *[p["facts"]["own_base"] or "" for p in row.get("parents", [])], row["repo"]]
    for n in names:
        for m in re.finditer(post["size_pattern"], n.split("/")[-1]):
            return float(m.group(2)) * int(m.group(1) or 1) / (1000 if m.group(3).lower() == "m" else 1)
        for key, v in post["named_sizes_b"].items():
            if key in n.lower():
                return v
    return None


def size_bin(post, row):
    s = size_b(post, row)
    return "size not stated" if s is None else next(k for k, (lo, hi) in post["size_bins_b"].items() if lo <= s < hi)


def adapter_facts(hub, crit, repo):
    """Rank, target modules and tensor shapes of a published adapter, checked against each other without reading any weight."""
    cfg = json.loads(hub.file(repo, "adapter_config.json")["body"])
    files = {s["rfilename"] for s in json.loads(hub.info(repo)["body"])["siblings"]}
    name = next((w for w in crit["adapter_weight_files"] if w in files), None)
    out = {"rank": cfg["r"], "lora_alpha": cfg["lora_alpha"], "target_modules": cfg["target_modules"], "weights_file": name}
    if name is None or not name.endswith(".safetensors"):
        return {**out, "shapes_ok": None, "why": "no safetensors file: shapes cannot be read without the download"}
    sh = hub.tensor_header(repo, name)
    a = {k.split(".lora_A")[0]: v for k, v in sh.items() if ".lora_A" in k}
    b = {k.split(".lora_B")[0]: v for k, v in sh.items() if ".lora_B" in k}
    ok = bool(a) and a.keys() == b.keys() and all(v[0] == cfg["r"] for v in a.values()) and all(v[1] == cfg["r"] for v in b.values())
    return {**out, "n_modules": len(a), "shapes_ok": ok, "dims": {k: [a[k][1], b[k][0]] for k in a}}


def candidates(hub, rules, crit, post, rows, hand):
    """Broken chains one 96 GB GPU could score, in the order fixed by criteria.scorable; the rest with the reason they are out."""
    sc, chosen, scored, out = crit["scorable"], [], [], []
    pool = [r for r in rows if r["repo"] in hand and hand[r["repo"]]["c_confirmed"]]
    pool.sort(key=lambda r: (not hand[r["repo"]]["b_proved"], -(r["downloads"] or 0), r["repo"]))
    per_author, per_parent = Counter(), Counter()
    pbar = make_pbar(total=len(pool), desc="candidates", unit="chain")
    for r in pool:
        pbar.update(1)
        h = hand[r["repo"]]
        parent = next(p for p in r["parents"] if p["parent"] == h["parent"])
        f, base = parent["facts"], r["adapter_base"]
        lic = front_matter(hub.file(r["repo"], "README.md")["body"]).get("license")
        eval_base = base if rules.hub_id.fullmatch(base) else None
        info = json.loads(hub.info(eval_base)["body"]) if eval_base and hub.info(eval_base)["status"] == 200 else None
        arch = (info.get("config") or {}).get("architectures", [""])[0] if info else ""
        params = info["safetensors"]["total"] / 1e9 if info and info.get("safetensors") else size_b(post, r)
        templ = [x for x in (r["repo"], f["hub_id"], eval_base) if x and any(
            "chat_template" in (hub.file(x, n)["body"] or "") or (n.endswith(".jinja") and hub.file(x, n)["status"] == 200)
            for n in post["chat_template_files"])]
        why = ("base is not a Hub repo id" if not info else
               "gated base" if info.get("gated") and eval_base.split("/")[0] not in sc["gated_base_orgs_allowed"] else
               f"base has {params:.0f}B parameters" if params is None or params > sc["max_params_b"] else
               f"not a text-only chat model ({arch})" if not re.search(post["text_architecture"], arch) else
               "no chat template in adapter, parent or base" if not templ else
               f"licence {lic} not in the list" if lic is not None and str(lic).lower() not in sc["licenses"] else None)
        e = {"adapter": r["repo"], "adapter_base": base, "eval_base": eval_base, "parent": f["hub_id"], "parent_kind": f["kind"],
             "method": r["methods"], "licence": {"adapter": lic, "parent": f["license"], "base": ((info or {}).get("cardData") or {}).get("license")},
             "quote": h["quote"], "proof": h["proof"], "b_proved": h["b_proved"], "downloads_30d": r["downloads"],
             "revision": r["revision"], "url": f"{HUB}/{r['repo']}"}
        if why:
            out.append({**{k: e[k] for k in ("adapter", "parent", "b_proved")}, "left_out": why})
            continue
        child, par = adapter_facts(hub, crit, r["repo"]), adapter_facts(hub, crit, f["hub_id"]) if f["kind"] == "adapter" else None
        both = set(child.get("dims") or {}) & set((par or {}).get("dims") or {})
        same = all(child["dims"][k] == par["dims"][k] for k in both) if both else None
        for x in (child, par or {}):
            x.pop("dims", None)
        e.update(base_params_b=round(params, 2), chat_template_in=templ, adapter_on_paper=child, parent_on_paper=par,
                 shared_modules=len(both), shared_shapes_equal=same)
        if r["repo"] in sc["already_scored"]:
            scored.append(e)
        elif child["shapes_ok"] is False or (par and par["shapes_ok"] is False) or same is False:
            out.append({"adapter": r["repo"], "parent": f["hub_id"], "b_proved": h["b_proved"], "left_out": "tensor shapes do not fit"})
        elif per_author[r["author"]] >= sc["max_per_author"] or per_parent[f["hub_id"]] >= sc["max_per_parent"]:
            out.append({"adapter": r["repo"], "parent": f["hub_id"], "b_proved": h["b_proved"], "left_out": "author or parent already has 2"})
        else:
            per_author[r["author"]] += 1
            per_parent[f["hub_id"]] += 1
            chosen.append(e)
    pbar.close()
    return {"order": "proved first, then downloads of the last 30 days, then repo id; at most 2 per author and 2 per parent",
            "chains": [e for e in chosen if e["b_proved"]], "open_chains_check_weights_first": [e for e in chosen if not e["b_proved"]],
            "already_scored": scored, "left_out": out}


def read_repo(hub, rules, crit, m):
    """One read: adapter_config.json, README.md and any training config file. Returns the row, its card and its configs."""
    a = hub.file(m["id"], "adapter_config.json")
    row = {"repo": m["id"], "author": m["author"], "downloads": m["downloads"], "created": m["created"], "revision": a["commit"],
           "methods": rules.methods_of(m["id"], *m["tags"]), "peft_type": None, "adapter_base": None, "rank": None, "has_card": False,
           "also_full_weights": "config.json" in m["root"] and any(re.match(r"(model|pytorch_model).*\.(safetensors|bin)$", f) for f in m["root"])}
    if a["status"] != 200:
        return {**row, "unread": f"adapter_config.json HTTP {a['status']} {a['error_code']}"}, "", []
    try:
        cfg = json.loads(a["body"])
    except json.JSONDecodeError as e:
        return {**row, "unread": f"adapter_config.json does not parse: {e}"}, "", []
    row.update(peft_type=cfg.get("peft_type"), adapter_base=cfg.get("base_model_name_or_path"), rank=cfg.get("r"))   # data from the Hub
    card = (hub.file(m["id"], "README.md")["body"] or "") if "README.md" in m["root"] else ""
    row["has_card"] = bool(card.strip())
    row["header_unparsed"] = card.startswith("---\n") and not front_matter(card)
    configs = [(n, hub.file(m["id"], n)["body"] or "") for n in crit["parent_sources"]["config_files"] if n in m["root"]]
    return row, card, configs


def sent(hub):
    return sum(v for k, v in hub.stats.items() if k.startswith("http_"))


def main():
    ap = argparse.ArgumentParser(description="N32 scan v2 of public preference-trained LoRA adapters (CPU, no token)")
    ap.add_argument("--read-cap", type=int, default=None, help="smoke test: read only this many repos (writes scan_smoke.json)")
    ap.add_argument("--merge-hand", action="store_true", help="add the counts confirmed by read_by_hand.json to scan.json")
    ap.add_argument("--candidates", action="store_true", help="write candidates.json from scan.json and read_by_hand.json")
    args = ap.parse_args()
    raw = CFG_PATH.read_bytes()
    cfg = yaml.safe_load(raw)
    crit, out_dir = cfg["criteria"], project_root / cfg["out_dir"]
    hub, rules, t0 = Hub(cfg["hub"]), Rules(crit), time.monotonic()
    out_dir.mkdir(parents=True, exist_ok=True)
    if args.candidates:
        rows = json.loads((out_dir / "scan.json").read_text())["rows"]
        hand = {h["repo"]: h for h in json.loads((out_dir / "read_by_hand.json").read_text())["repos"]}
        res = candidates(hub, rules, crit, yaml.safe_load(POST_PATH.read_bytes()), rows, hand)
        (out_dir / "candidates.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
        for k in ("chains", "open_chains_check_weights_first", "already_scored", "left_out"):
            print(f"{k}: {len(res[k])}")
        return

    pbar = make_pbar(total=len(crit["pool_queries"]), desc="list", unit="query")
    queries, pool = list_pool(hub, crit, pbar)
    pbar.close()
    drop, cands = Counter(), []
    for m in pool.values():
        why = ("own upload" if m["author"] in crit["exclude_authors"] else "gated or private" if m["gated"] or m["private"] else
               "method not in id or tags" if not rules.methods_of(m["id"], *m["tags"]) else
               "adapter_config only in a subfolder" if m["sub_adapter"] and not m["root_adapter"] else
               "no adapter_config" if not m["root_adapter"] else None)
        if why:
            drop[why] += 1
        else:
            cands.append(m)
    cands.sort(key=lambda m: hashlib.sha256(f"{crit['order_seed']}:{m['id']}".encode()).hexdigest())
    cap = args.read_cap or crit["read_cap"]
    todo = cands[:cap]
    print(f"{len(pool)} repos listed in {time.monotonic() - t0:.0f} s, {len(cands)} adapters to read, cap {cap}; left out {dict(drop)}")

    clock = hub.cache / "read_seconds.json"   # reading time summed over resumed runs
    spent = json.loads(clock.read_text())["s"] if clock.exists() else 0.0
    read, step = [], hub.cfg["workers"] * 10
    pbar = make_pbar(total=len(todo), desc="read", unit="repo")
    with ThreadPoolExecutor(hub.cfg["workers"]) as ex:
        for i in range(0, len(todo), step):
            if spent > crit["read_time_limit_min"] * 60:
                print(f"time limit of {crit['read_time_limit_min']} min reached after {len(read)} repos")
                break
            t, before = time.monotonic(), sent(hub)
            read += list(ex.map(lambda m: read_repo(hub, rules, crit, m), todo[i:i + step]))
            if sent(hub) > before:
                spent += time.monotonic() - t
                clock.write_text(json.dumps({"s": spent}))
            pbar.update(len(todo[i:i + step]))
    pbar.close()

    unread = [r for r, _, _ in read if "unread" in r]
    basic = [x for x in read if "unread" not in x[0] and x[0]["peft_type"] in crit["peft_types"]]
    pbar = make_pbar(total=len(basic), desc="classify", unit="repo")

    def one(x):
        row, card, configs = x
        row["family"] = rules.family(row["author"], row["repo"], row["adapter_base"], row["methods"])
        good, pref, unlabelled = sft_parents(hub, rules, row, mentions(rules, row["author"], card, configs))
        row.update(a_documents_sft_parent=False, b_broken=False, c_parent_scorable=False)
        if good:
            row.update(classify(hub, rules, crit, row, good))
        else:
            row["stage_only"] = next((s.strip()[:300] for s in rules.split.split(card) if rules.stage.search(s)), None)
            row["preference_parent"] = pref[0]["parent"] if pref else None
            row["unlabelled_parent"] = unlabelled[0]["parent"] if unlabelled else None
        pbar.update(1)
        return row
    with ThreadPoolExecutor(hub.cfg["workers"]) as ex:
        rows = list(ex.map(one, basic))
    pbar.close()

    flags = {"a documents an SFT parent": lambda r: r["a_documents_sft_parent"], "b broken as published": lambda r: r["b_broken"],
             "c broken and parent public": lambda r: r["c_parent_scorable"]}
    with_card = [r for r in rows if r["has_card"]]
    result = {
        "criteria_file": str(CFG_PATH.relative_to(project_root)), "criteria_sha256": hashlib.sha256(raw).hexdigest(),
        "criteria_fixed_at_utc": crit["fixed_at_utc"], "scanned_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "pool": {"queries": queries, "listed": len(pool), "left_out": dict(drop), "adapters_to_read": len(cands), "read_cap": cap,
                 "read": len(read), "not_read": len(cands) - len(read), "read_minutes": round(spent / 60, 1)},
        "read": {"unreadable": unread, "not_lora": len(read) - len(unread) - len(basic), "basic_filters_met": len(rows),
                 "authors": len({r["author"] for r in rows}), "families": len({r["family"] for r in rows}), "no_card": len(rows) - len(with_card),
                 "header_unparsed": sum(r["header_unparsed"] for r in rows), "methods": dict(Counter(k for r in rows for k in r["methods"]))},
        "rule_counts": tally(rows, flags, crit["wilson_z"]),
        "rule_counts_card_only": tally(with_card, flags, crit["wilson_z"]),
        "a_by_base_kind": dict(Counter(r["base_kind"] for r in rows if r["a_documents_sft_parent"])),
        "apart": {"continued parent adapter": sum(r["a_documents_sft_parent"] and r["continued_only"] for r in rows),
                  "stage mentioned, no weights named": sum(bool(r.get("stage_only")) for r in rows),
                  "preference-trained parent": sum(bool(r.get("preference_parent")) for r in rows),
                  "separate parent, not labelled SFT": sum(bool(r.get("unlabelled_parent")) for r in rows)}}
    if args.merge_hand:
        hand = {h["repo"]: h for h in json.loads((out_dir / "read_by_hand.json").read_text())["repos"]}
        need = {r["repo"] for r in rows if r["a_documents_sft_parent"]}
        if need - set(hand):
            raise RuntimeError(f"{len(need - set(hand))} repos in group (a) were not read by hand: {sorted(need - set(hand))[:5]}")
        yes = {k: (lambda r, k=k: r["repo"] in need and hand[r["repo"]][k]) for k in ("a_confirmed", "b_confirmed", "c_confirmed", "b_proved")}
        post = yaml.safe_load(POST_PATH.read_bytes())
        missed = [h for h in hand.values() if h["missed_by_rule"]]
        groups = {"by_method": defaultdict(list), "by_size": defaultdict(list)}
        for r in rows:
            groups["by_size"][size_bin(post, r)].append(r)
            for m in r["methods"]:
                groups["by_method"][m].append(r)
        result["confirmed_counts"] = tally(rows, yes, crit["wilson_z"])
        result["confirmed_counts_card_only"] = tally(with_card, yes, crit["wilson_z"])
        result["post_hoc"] = {"file": str(POST_PATH.relative_to(project_root)), "note": "b_proved, both splits and missed_by_rule were added after the scan",
                              "b_proved_among_a": {u: wilson(result["confirmed_counts"][u]["b_proved"]["k"], result["confirmed_counts"][u]["a_confirmed"]["k"],
                                                             crit["wilson_z"]) for u in ("repos", "families")},
                              "missed_by_rule": {"repos": [h["repo"] for h in missed], "proved": sum(h["missed_proved"] for h in missed)},
                              **{g: {k: {u: {x: y for x, y in v.items() if "/" not in x} for u, v in tally(rs, yes, crit["wilson_z"]).items()}
                                     for k, rs in sorted(d.items())} for g, d in groups.items()}}
    result["rows"] = rows
    out = out_dir / ("scan_smoke.json" if args.read_cap else "scan.json")
    out.write_text(json.dumps(result, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=1, ensure_ascii=False, default=str))
    print(f"wrote {out.relative_to(project_root)} in {(time.monotonic() - t0) / 60:.1f} min; requests {dict(hub.stats)}")


if __name__ == "__main__":
    main()
