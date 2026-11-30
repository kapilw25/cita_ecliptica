#!/usr/bin/env python3
"""test_step_order.py: plan_action_gate.py refuses a helper brief for a later step of the owner's step order (Mon Nov 16 2026 ~12:53 AM PST).
    python3 test_step_order.py"""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
def run(prompt, cur, sub="builder"):
    f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False); json.dump({"current_step": cur, "names": {"1": "chores", "2": "benchmarks", "3": "ablations", "4": "paper"}}, f); f.close()
    p = subprocess.run([sys.executable, os.path.join(HERE, "plan_action_gate.py")], input=json.dumps({"tool_name": "Agent", "tool_input": {"prompt": prompt, "description": "x", "subagent_type": sub}}),
                       capture_output=True, text=True, env={**os.environ, "STEP_ORDER_FILE": f.name})
    os.unlink(f.name); return p.returncode, p.stderr
paper = "You are a no-GPU builder for the paper's text. Build with build_paper.sh and keep the main.tex layout. Rules R24, R25 in /workspace/dataset-bench-lab/.claude/standing_rules.json."
abl = "Queue the floor runs for the do-nothing agent on every proven chore. Rules R24 in /workspace/dataset-bench-lab/.claude/standing_rules.json."
chore = "Lead to builder: measure the tilt of the tool in the tray and report one line. Rules R24 in /workspace/dataset-bench-lab/.claude/standing_rules.json. Never start a benchmark walk."
cases = [("the real night: a paper-text helper while the order is at step 1 (chores)", run(paper, 1)[0], 2),
         ("an ablation-runs helper at step 1", run(abl, 1)[0], 2),
         ("an ablation-runs helper at step 2 (benchmarks)", run(abl, 2)[0], 2),
         ("a chore helper at step 1 passes this check", run(chore, 1)[0], 0),
         ("a paper helper once the order is at step 4", run(paper, 4)[0], 0),
         ("an ablation helper at step 3", run(abl, 3)[0], 0),
         ("an option auditor that reads the paper is not a later-step helper", run(paper, 1, "audit-goal")[0], 0)]
ok = 0
for name, got, want in cases:
    ok += got == want; print(f"{'ok  ' if got == want else 'FAIL'} {name}: exit {got} (want {want})")
print(f"test_step_order {ok}/{len(cases)}"); sys.exit(0 if ok == len(cases) else 1)
