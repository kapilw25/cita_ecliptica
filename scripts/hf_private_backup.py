"""Copy local model and result folders to one PRIVATE Hugging Face repo and prove every file by sha256 or git blob id. Never deletes anything. CPU.
    keyrun HF_TOKEN -- venv_CITA/bin/python -u scripts/hf_private_backup.py --repo anonymousML123/swipo-private-backup outputs/training box_back_up/2026-12-27 2>&1 | tee -a logs/hf_private_backup.log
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


def verify(api, repo, folder):
    """Files of the folder that the repo lacks or holds with other bytes. Hidden files are never sent."""
    remote = {f.path: f for f in api.list_repo_tree(repo, path_in_repo=folder, recursive=True) if hasattr(f, "blob_id")}
    bad = []
    files = [p for p in sorted((ROOT / folder).rglob("*")) if p.is_file() and not any(x.startswith(".") for x in p.relative_to(ROOT).parts)]
    for p in tqdm(files, desc=f"verify {folder}", unit="file"):
        r = remote.get(str(p.relative_to(ROOT)))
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
    ap.add_argument("folders", nargs="+")
    a = ap.parse_args()
    api = HfApi()
    api.create_repo(a.repo, private=True, exist_ok=True)
    if not api.repo_info(a.repo).private:
        raise SystemExit(f"FATAL: {a.repo} is not private")
    out = {}
    for folder in a.folders:
        api.upload_folder(repo_id=a.repo, folder_path=ROOT / folder, path_in_repo=folder, ignore_patterns=SKIP, commit_message=f"backup of {folder}")
        n, bad = verify(api, a.repo, folder)
        out[folder] = {"files": n, "bad": bad}
        print(f"{folder}: {n} files checked, {len(bad)} missing or different")
    (ROOT / "logs/hf_private_backup.json").write_text(json.dumps(out, indent=1))
    if any(v["bad"] for v in out.values()):
        raise SystemExit("FATAL: the copy is not complete; delete nothing")
    print("BACKUP COMPLETE")


if __name__ == "__main__":
    main()
