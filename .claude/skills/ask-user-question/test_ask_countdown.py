#!/usr/bin/env python3
"""Tests for ask_countdown.py (2026-11-09). Runs the real script on throwaway ids and removes their rows afterwards.
T1: no answer -> TIMEOUT line, `open` exits 1; after `ran`, `open` exits 0.  T2: answer arrives mid-countdown -> ANSWERED, `open` exits 0."""
import os, subprocess, sys, time
Q = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ask_countdown.py"); LOG = "/workspace/dataset-bench-lab/logs/handover/questions.jsonl"
run = lambda *a: subprocess.run([sys.executable, Q, *a], capture_output=True, text=True)
ok = []
r = run("ask", "TEST1", "--option1", "opt one", "--action", "do X", "--seconds", "3")
ok.append(("T1 timeout line", "TIMEOUT TEST1" in r.stdout and "RUN OPTION 1 NOW: do X" in r.stdout))
time.sleep(61)                                                     # `open` flags a question 60 s past its deadline
ok.append(("T1 open flags it", run("open").returncode == 1))
run("ran", "TEST1", "did X"); ok.append(("T1 open clear after ran", "TEST1" not in run("open").stdout))
p = subprocess.Popen([sys.executable, Q, "ask", "TEST2", "--option1", "opt one", "--action", "do Y", "--seconds", "20"], stdout=subprocess.PIPE, text=True)
time.sleep(3); run("answer", "TEST2", "2"); out = p.communicate()[0]
ok.append(("T2 answered", "ANSWERED TEST2: 2" in out and "TIMEOUT" not in out))
ok.append(("T2 not flagged", "TEST2" not in run("open").stdout))
run("answer", "TEST4", "2"); r4 = run("ask", "TEST4", "--option1", "opt one", "--action", "do Z", "--seconds", "5")   # real case TEST3, Mon Nov 16 2026 9:51 AM PST: the answer row lands before the ask's own row
ok.append(("T4 an answer recorded just before the ask's own row still counts (no 'RUN OPTION 1 NOW')", "ANSWERED TEST4: 2" in r4.stdout and "TIMEOUT" not in r4.stdout))
r5 = run("ask", "TEST5", "--option1", "opt one", "--action", "do W", "--seconds", "2", "--needs-agreement")   # real case Q244: the ASKED line said 'runs option 1' for a question with no default
ok.append(("T5 a question that needs agreement says NO DEFAULT when asked and at the timeout", r5.stdout.count("NO DEFAULT") == 2 and "runs option 1" not in r5.stdout and "RUN OPTION 1 NOW" not in r5.stdout))
L = [l for l in open(LOG) if '"TEST' not in l]; open(LOG, "w").writelines(L)
for n, v in ok: print(("ok  " if v else "FAIL"), n)
sys.exit(0 if all(v for _, v in ok) else 1)
