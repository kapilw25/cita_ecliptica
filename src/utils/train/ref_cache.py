"""Reference scores of a preference pair, computed once and shared by every run that starts from the same frozen model. Used by cita_trainer.py."""
import hashlib
import json
import os
import time
from pathlib import Path

import torch

KEYS = ("prompt_input_ids", "prompt_attention_mask", "chosen_input_ids", "chosen_attention_mask", "rejected_input_ids", "rejected_attention_mask")


class RefCache:
    """The reference model (start of the run, adapter off) is the same for every seed, so its scores of a pair are too: read them back, dtype and all."""

    def __init__(self, path, model_id, save_every=400, refresh_seconds=60, recheck_every=64, max_relative_error=0.01):
        self.path, self.model_id = Path(path), model_id
        self.save_every, self.refresh_seconds = save_every, refresh_seconds
        self.recheck_every, self.max_relative_error = recheck_every, max_relative_error
        self.scores, self.new, self.hits, self.misses, self.worst = {}, 0, 0, 0, 0.0
        self.seen, self.looked = None, 0.0
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.read()
        print(f"Reference cache {self.path}: {len(self.scores)} pairs of {model_id}")

    def read(self):
        """Take in what other runs have written since the last look."""
        self.looked = time.time()
        if not self.path.exists() or self.path.stat().st_mtime_ns == self.seen:
            return
        self.seen = self.path.stat().st_mtime_ns
        d = json.loads(self.path.read_text())
        if d["model_id"] != self.model_id:
            raise SystemExit(f"FATAL: {self.path} belongs to {d['model_id']}, this run starts from {self.model_id}")
        self.scores = {**d["scores"], **self.scores}

    def save(self):
        self.read()
        tmp = self.path.with_name(f"{self.path.name}.{os.getpid()}.tmp")
        tmp.write_text(json.dumps({"model_id": self.model_id, "scores": self.scores}))
        os.replace(tmp, self.path)
        self.seen, self.new = self.path.stat().st_mtime_ns, 0
        print(f"Reference cache: {len(self.scores)} pairs saved, {self.hits} read back, {self.misses} computed, largest relative difference on recheck {self.worst:.2e}")

    def __call__(self, inputs, compute):
        """(chosen, rejected) reference log probabilities of a batch of ONE pair; compute() is the trainer's own forward pass."""
        if inputs["prompt_input_ids"].shape[0] != 1:
            raise SystemExit("FATAL: the reference cache needs --per-device-batch 1 (scores of a pair depend on the padding of its batch)")
        h = hashlib.sha256()
        for k in KEYS:
            h.update(str(tuple(inputs[k].shape)).encode() + inputs[k].cpu().numpy().tobytes())
        key = h.hexdigest()[:32]
        if key not in self.scores and time.time() - self.looked > self.refresh_seconds:
            self.read()
        if key in self.scores:
            chosen, rejected, dtype = self.scores[key]
            out = tuple(torch.tensor([v], dtype=getattr(torch, dtype), device=inputs["prompt_input_ids"].device) for v in (chosen, rejected))
            self.hits += 1
            if self.hits % self.recheck_every == 1:                      # the first hit and every 64th are computed again
                error = max(float((a.double() - b.double()).abs() / b.double().abs().clamp(min=1.0)) for a, b in zip(out, compute()))
                self.worst = max(self.worst, error)
                if error > self.max_relative_error:
                    raise SystemExit(f"FATAL: cached and computed reference scores differ by {error:.3%}: the cache is not of this model")
            return out
        chosen, rejected = compute()
        self.scores[key] = [chosen.item(), rejected.item(), str(chosen.dtype).removeprefix("torch.")]
        self.misses += 1
        self.new += 1
        if self.new >= self.save_every:
            self.save()
        return chosen, rejected
