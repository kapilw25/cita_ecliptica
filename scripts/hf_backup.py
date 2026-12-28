"""Copy one folder to a Hugging Face repo (private unless --public) and prove every file by hash. Never deletes anything. CPU.
    keyrun HF_TOKEN -- venv_CITA/bin/python -u scripts/hf_backup.py --public --repo anonymousML123/swipo-artifacts box_back_up/hf_stage 2>&1 | tee -a logs/hf_backup.log
"""
import argparse
import hashlib
import json
from pathlib import Path

from huggingface_hub import HfApi
from tqdm import tqdm

ROOT = Path(__file__).resolve().parents[1]
SKIP = [".cache/**", "**/.cache/**", "**/.*"]


def digest(p, algo, head=b""):
    h = hashlib.new(algo, head)
    with open(p, "rb") as f:
        while b := f.read(1 << 22):
            h.update(b)
    return h.hexdigest()


def verify(api, repo, base):
    """Files under base that the repo lacks or holds with other bytes. Hidden files are never sent."""
    remote = {f.path: f for f in api.list_repo_tree(repo, recursive=True) if hasattr(f, "blob_id")}
    bad = []
    files = [p for p in sorted(base.rglob("*")) if p.is_file() and not any(x.startswith(".") for x in p.relative_to(base).parts)]
    for p in tqdm(files, desc="verify", unit="file"):
        r = remote.get(str(p.relative_to(base)))
        if r is None:
            bad.append(str(p))
        elif r.lfs is not None:
            if digest(p, "sha256") != r.lfs.sha256:
                bad.append(str(p))
        elif digest(p, "sha1", f"blob {p.stat().st_size}\0".encode()) != r.blob_id:
            bad.append(str(p))
    return len(files), bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", required=True)
    ap.add_argument("--public", action="store_true", help="only after the owner says so and the folder is scanned for secrets and names")
    ap.add_argument("folder", help="folder whose content becomes the repo")
    a = ap.parse_args()
    base = Path(a.folder).resolve()
    api = HfApi()
    api.create_repo(a.repo, private=not a.public, exist_ok=True)
    if api.repo_info(a.repo).private == a.public:
        raise SystemExit(f"FATAL: {a.repo} has the wrong visibility")
    api.upload_large_folder(repo_id=a.repo, folder_path=base, repo_type="model", ignore_patterns=SKIP, print_report_every=300)
    n, bad = verify(api, a.repo, base)
    print(f"{n} files checked, {len(bad)} missing or different")
    (ROOT / "logs/hf_backup.json").write_text(json.dumps({"repo": a.repo, "files": n, "bad": bad}, indent=1))
    if bad:
        raise SystemExit("FATAL: the copy is not complete; delete nothing")
    print("BACKUP COMPLETE")


if __name__ == "__main__":
    main()
