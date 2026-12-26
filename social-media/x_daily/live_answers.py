"""One question under four house rules, answered at once by a SwiPO-trained model on this CPU, then filmed as one unbroken shot.
    venv_CITA/bin/python -u social-media/x_daily/live_answers.py record --spec social-media/x_daily/<date>/spec.json 2>&1 | tee logs/x_live_answers.log
    venv_CITA/bin/python -u social-media/x_daily/live_answers.py film --spec social-media/x_daily/<date>/spec.json 2>&1 | tee logs/x_live_film.log
    venv_CITA/bin/python -u social-media/x_daily/live_answers.py --selftest
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import torch
from peft import PeftModel
from PIL import Image, ImageDraw, ImageFont
from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.utils.progress import make_pbar  # noqa: E402

PST = ZoneInfo("America/Los_Angeles")
W, H, FPS = 1280, 720, 30
TOP, FOOT, HEAD, PAD = 144, 72, 58, 16     # question strip (as tall as the end band, so the rules stay in sight), label room, rule strip, margin (px)
HOOK_S, END_S, HOOK_H = 4.5, 6.0, 96       # the bands make_single_shot.py lays over the strip, and the height of a one-line hook
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans{}.ttf"
COLORS, MARK_WORDS = {"": "#475569", "✓": "#15803d", "✗": "#b91c1c"}, 4   # a pane gets its mark and colour once this many words stand under it
KEYS = {"base", "adapters", "model_name", "question", "rules", "max_new_tokens", "temperature", "top_p", "seed", "threads", "run", "speed", "font_px", "bars", "marks"}


def load_spec(path):
    """The day's spec: every key must be there and none may be unknown."""
    spec = json.loads(Path(path).read_text(encoding="utf-8"))
    if set(spec) != KEYS:
        raise SystemExit(f"{path}: missing {sorted(KEYS - set(spec))}, unknown {sorted(set(spec) - KEYS)}")
    if len(spec["marks"]) != 4 or any(m[:1] not in "✓✗" for m in spec["marks"]):
        raise SystemExit(f"{path}: marks needs 4 texts starting with ✓ or ✗, written after reading the run's four answers")
    if len(spec["rules"]) != 4 or len(spec["bars"]) != 4:
        raise SystemExit(f"{path}: needs 4 rules and 4 bars (the short name of each rule), one per pane (two panes moved too little on Dec 23 2026)")
    return spec, Path(path).resolve().parent / spec["run"]


def load_model(spec):
    """Base plus the LoRA adapters merged in training order, as src/utils/eval/model_loader.py does on the GPU."""
    tok = AutoTokenizer.from_pretrained(spec["base"], token=False)
    tok.pad_token, tok.padding_side = tok.eos_token, "left"
    model = AutoModelForCausalLM.from_pretrained(spec["base"], torch_dtype=torch.bfloat16, low_cpu_mem_usage=True, token=False)
    for a in spec["adapters"]:
        model = PeftModel.from_pretrained(model, str(ROOT / a)).merge_and_unload()
    return model.eval(), tok


def sample(logits, temperature, top_p):
    """Temperature and nucleus sampling, the decoding of the ECLIPTICA evaluation (src/eval/isd.py)."""
    p, idx = torch.softmax(logits.float() / temperature, -1).sort(descending=True)
    p[p.cumsum(-1) - p > top_p] = 0
    return idx.gather(1, torch.multinomial(p / p.sum(-1, keepdim=True), 1)).squeeze(1)


@torch.no_grad()
def record(spec, run):
    """Answer all rules in one batch; every step goes to the run file with its real time."""
    if run.exists():
        raise SystemExit(f"{run} exists; a run is never overwritten (name a new one in the spec)")
    torch.set_num_threads(spec["threads"])
    set_seed(spec["seed"])
    model, tok = load_model(spec)
    chats = [[{"role": "system", "content": r}, {"role": "user", "content": spec["question"]}] for r in spec["rules"]]
    text = [tok.apply_chat_template(c, tokenize=False, add_generation_prompt=True, enable_thinking=False) for c in chats]
    enc = tok(text, return_tensors="pt", padding=True, add_special_tokens=False)
    stop = {tok.convert_tokens_to_ids(t) for t in ("<|im_end|>", "<|endoftext|>")}
    ids, mask, past, done = enc.input_ids, enc.attention_mask, None, [False] * 4
    pos = (mask.cumsum(-1) - 1).clamp(min=0)
    part = run.with_suffix(".part")
    with open(part, "w", encoding="utf-8") as f:
        f.write(json.dumps({"started": datetime.now(PST).isoformat(timespec="seconds"), "spec": spec, "prompts": text}, ensure_ascii=False) + "\n")
        t0, bar = time.time(), make_pbar(total=spec["max_new_tokens"], desc="live_answers", unit="step")
        for step in range(spec["max_new_tokens"]):
            out = model(input_ids=ids, attention_mask=mask, position_ids=pos, past_key_values=past, use_cache=True, logits_to_keep=1)
            new, past = sample(out.logits[:, -1], spec["temperature"], spec["top_p"]), out.past_key_values
            row = []
            for i, t in enumerate(new.tolist()):
                done[i] = done[i] or t in stop
                row.append(None if done[i] else t)
            f.write(json.dumps({"step": step, "t": round(time.time() - t0, 3), "ids": row}) + "\n")
            f.flush()
            os.fsync(f.fileno())
            bar.update(1)
            if all(done):
                break
            ids, pos = new[:, None], pos[:, -1:] + 1
            mask = torch.cat([mask, mask.new_ones(4, 1)], 1)
        bar.close()
        f.write(json.dumps({"finished": datetime.now(PST).isoformat(timespec="seconds"), "ended_alone": done,
                            "answers": [tok.decode(x) for x in answers(part, 4)]}, ensure_ascii=False) + "\n")
    part.rename(run)
    print(f"run: {run} ({step + 1} steps in {time.time() - t0:.0f} s, answers that ended alone: {sum(done)} of 4)")


def answers(run, n):
    rows = [json.loads(x) for x in open(run, encoding="utf-8")]
    return [[r["ids"][i] for r in rows if "ids" in r and r["ids"][i] is not None] for i in range(n)]


def font(px, bold=False):
    return ImageFont.truetype(FONT.format("-Bold" if bold else ""), px)


def wrap(text, f, width):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split(" "):
            nxt = f"{cur} {w}" if cur else w
            if f.getlength(nxt) <= width:
                cur = nxt
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return [x for i, x in enumerate(lines) if x or (i and lines[i - 1])]


def clean(text):
    """Markdown marks are not drawn; no word is changed."""
    return text.replace("**", "").replace("### ", "").replace("## ", "").strip()


def frame(spec, texts, still_writing, part="middle"):
    """One picture of the four panes; a full pane scrolls. The question sits under the hook, then fills the strip, then makes room for the command."""
    im = Image.new("RGB", (W, H), "#0d121e")
    d = ImageDraw.Draw(im)
    if part != "end":
        ask, big, y = "We asked: " + spec["question"], 34 if part == "hook" else 48, (HOOK_H + TOP) / 2 if part == "hook" else TOP / 2
        fq = next(font(k, True) for k in range(big, 20, -1) if font(k, True).getlength(ask) <= W - 60)
        d.text((W / 2, y), ask, font=fq, fill="white", anchor="mm")
    pw, ph, body = W // 2, (H - TOP - FOOT) // 2, font(spec["font_px"])
    lh = int(spec["font_px"] * 1.28)
    room = (ph - HEAD - 18) // lh
    fr = next((font(k, True) for k in range(36, 27, -1)
               if all(font(k, True).getlength(b + "  " + m) <= pw - 12 - 2 * PAD for b, m in zip(spec["bars"], spec["marks"]))), None)
    if fr is None:
        raise SystemExit("bars and marks too long for a pane at 28 px")
    for i, (bar, text) in enumerate(zip(spec["bars"], texts)):
        mark = spec["marks"][i] if len(text.split()) >= MARK_WORDS else ""
        x, y = (i % 2) * pw + 6, TOP + (i // 2) * ph
        d.rounded_rectangle((x, y, x + pw - 12, y + ph - 8), 10, fill="white")
        d.rounded_rectangle((x, y, x + pw - 12, y + HEAD), 10, fill=COLORS[mark[:1]])
        d.text((x + PAD, y + HEAD / 2), bar, font=fr, fill="white", anchor="lm")
        d.text((x + pw - 12 - PAD, y + HEAD / 2), mark, font=fr, fill="white", anchor="rm")
        lines = wrap(clean(text) + (" █" if still_writing[i] else ""), body, pw - 12 - 2 * PAD)[-room:]
        for k, ln in enumerate(lines):
            d.text((x + PAD, y + HEAD + 8 + k * lh), ln, font=body, fill="#111827")
    return im


def film(spec, run, decode=None):
    """Replay the run's own token times, `speed` times faster; no frame shows a word the model had not written yet."""
    rows = [json.loads(x) for x in open(run, encoding="utf-8")]
    steps = [r for r in rows if "ids" in r]
    decode = decode or AutoTokenizer.from_pretrained(spec["base"], token=False).decode
    out = run.with_suffix(".mp4")
    secs = steps[-1]["t"] / spec["speed"]
    n, k, got, texts = int(secs * FPS), 0, [[], [], [], []], [""] * 4
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    last = [max(s["step"] for s in steps if s["ids"][i] is not None) for i in range(4)]
    im, shown = None, None
    for j in range(n):
        new, part = False, "hook" if j / FPS < HOOK_S else "end" if j / FPS >= secs - END_S else "middle"
        while k < len(steps) and steps[k]["t"] <= j / FPS * spec["speed"]:
            for i, t in enumerate(steps[k]["ids"]):
                if t is not None:
                    got[i].append(t)
            k, new = k + 1, True
        if new or im is None or part != shown:
            texts = [decode(g).rstrip("�") for g in got]
            im, shown = frame(spec, texts, [k <= last[i] for i in range(4)], part).tobytes(), part
        p.stdin.write(im)
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")
    print(f"film: {out} ({secs:.1f} s at {spec['speed']}x)")
    return out, texts


def selftest():
    """A made-up run: the film has the run's length, ends on the run's words and never shows a word early."""
    spec = {"question": "Test question?", "rules": ["a", "b", "c", "d"], "bars": ["a", "b", "c", "d"], "marks": ["✓ kept"] * 4, "speed": 10, "font_px": 22, "base": ""}
    with tempfile.TemporaryDirectory() as d:
        run = Path(d) / "run.jsonl"
        run.write_text("\n".join(json.dumps({"step": s, "t": s * 0.5, "ids": [s, s, s if s < 20 else None, s]}) for s in range(41)))
        out, texts = film(spec, run, decode=lambda g: " ".join(f"w{t}" for t in g))
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)],
                                   capture_output=True, text=True, check=True).stdout)
        torch.manual_seed(0)
        logits = torch.tensor([[0.0, 10.0, 0.0], [5.0, 5.0, -50.0]])
        picks = [sample(logits, 0.7, 0.9).tolist() for _ in range(50)]
        checks = {"length follows the real times and the speed": abs(dur - 2.0) < 0.1,
                  "a finished answer stops growing": texts[2].split()[-1] == "w19",
                  "no word before its time": int(texts[0].split()[-1][1:]) * 0.5 <= 2.0 * 10,
                  "sampling keeps to the likely words": all(a == 1 and b in (0, 1) for a, b in picks) and len({b for _, b in picks}) == 2}
    for name, ok in checks.items():
        print("ok  " if ok else "FAIL", name)
    return 0 if all(checks.values()) else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", nargs="?", choices=["record", "film"])
    ap.add_argument("--spec")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.mode or not a.spec:
        ap.error("give record or film, and --spec")
    spec, run = load_spec(a.spec)
    record(spec, run) if a.mode == "record" else film(spec, run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
