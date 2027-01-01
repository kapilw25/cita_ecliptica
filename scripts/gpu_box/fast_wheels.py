"""On a box where PyPI gives one slow stream: resolve with uv, fetch every wheel in 32 parallel range requests, check each sha256, install offline.
    /root/venv_dl/bin/python -u scripts/gpu_box/fast_wheels.py cita vllm 2>&1 | tee /root/fast_wheels.log
"""
import hashlib
import os
import subprocess
import sys
import tomllib
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPException
from pathlib import Path
from urllib.parse import unquote, urlparse
from urllib.request import Request, urlopen

from packaging.tags import sys_tags
from packaging.utils import parse_wheel_filename
from tqdm import tqdm

WHEELS, CHUNK, STREAMS = Path("/root/wheels"), 16 << 20, 32
ENVS = {"cita": ("venv_CITA", [["requirements.txt"], ["requirements_gpu.txt"]], "torch==2.15.0\n"),   # the same pins as setup_env_uv.sh --gpu, in its order
        "vllm": ("venv_vllm", [["requirements_vllm.txt"]], "")}
TAGS = {t: i for i, t in enumerate(sys_tags())}


def run(*cmd):
    subprocess.run(cmd, check=True)


def lock(name, i, reqs, limits):
    out = Path(f"/root/pylock.{name}{i}.toml")
    con = Path(f"/root/limits_{name}.txt")
    con.write_text(limits)
    run("uv", "pip", "compile", "-q", "--python-version", "3.12", "--format", "pylock.toml", "-c", str(con), "-o", str(out), *reqs)
    files = []
    for p in tomllib.loads(out.read_text())["packages"]:
        fit = [(min(TAGS[t] for t in parse_wheel_filename(w["url"].split("/")[-1])[3] if t in TAGS), w) for w in p.get("wheels", [])
               if any(t in TAGS for t in parse_wheel_filename(w["url"].split("/")[-1])[3])]
        best = min(fit, key=lambda x: x[0])[1] if fit else p["sdist"]
        files.append((best["url"], best["size"], best["hashes"]["sha256"]))
    return files


def part(job):
    url, path, a, b, bar = job
    for k in range(8):
        try:
            with urlopen(Request(url, headers={"Range": f"bytes={a}-{b - 1}"}), timeout=30) as r:
                data = r.read()
            if len(data) != b - a:
                raise OSError(f"{len(data)} of {b - a} bytes")
            fd = os.open(path, os.O_WRONLY)
            os.pwrite(fd, data, a)
            os.close(fd)
            bar.update(b - a)
            return
        except (OSError, HTTPException) as e:
            last = e
    raise SystemExit(f"FATAL: {url}: {last}")


def main():
    WHEELS.mkdir(exist_ok=True)
    names = sys.argv[1:]
    want = {f[0]: f for n in names for i, r in enumerate(ENVS[n][1]) for f in lock(n, i, r, ENVS[n][2])}
    todo = [(u, WHEELS / unquote(urlparse(u).path.split("/")[-1]), s, h) for u, s, h in want.values()]
    todo = [t for t in todo if not (t[1].exists() and hashlib.file_digest(open(t[1], "rb"), "sha256").hexdigest() == t[3])]
    with tqdm(total=sum(t[2] for t in todo), unit="B", unit_scale=True, desc="wheels", mininterval=5) as bar, ThreadPoolExecutor(STREAMS) as ex:
        jobs = []
        for u, p, s, _ in todo:
            with open(p, "wb") as f:
                f.truncate(s)
            jobs += [(u, p, a, min(a + CHUNK, s), bar) for a in range(0, s, CHUNK)]
        list(ex.map(part, jobs))
    bad = [p.name for _, p, _, h in todo if hashlib.file_digest(open(p, "rb"), "sha256").hexdigest() != h]
    if bad:
        raise SystemExit(f"FATAL: wrong checksum: {bad}")
    for n in names:
        venv, steps, limits = ENVS[n]
        run("uv", "venv", "--clear", "--python", "3.12", venv)
        for reqs in steps:
            run("uv", "pip", "install", "-p", venv, "--no-index", "--find-links", str(WHEELS), "-c", f"/root/limits_{n}.txt", *[x for r in reqs for x in ("-r", r)])
        print(f"INSTALLED {venv}", flush=True)


if __name__ == "__main__":
    main()
