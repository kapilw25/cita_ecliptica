#!/usr/bin/env python3
"""test_money_time.py: proposal_guard.money_time_refusal (Wed Nov 18 2026 ~1:30 PM PST, a money fact without its time read as a new emergency)."""
import proposal_guard as G
cases = [
    ("the real Nov 18 1:30 PM line is refused", ["Both answers are in. The six Sol/Terra walks really were cut off for money: their logs show OpenAI's `organization_spend_limit_exceeded` error."], [], True),
    ("time + no action passes", ["**Answer:** there is no new cut-off and nothing for you to do. It was this morning's 6:00 AM PST cut-off, which you fixed at 9:20 AM."], [], False),
    ("time but no action word is refused", ["OpenAI cut us off at 6:00 AM PST."], [], True),
    ("a turn with buttons passes", ["OpenAI cut us off."], ["AskUserQuestion"], False),
    ("a quiet sync line passes", ["Synced: 119 of 120 boxes, Day 0 page version 405, Overleaf 386c53b, playbook version 155."], [], False),
    ("money in a bullet with time and action passes", ["- **Cut-off:** OpenAI hit the spend limit at 6:00 AM PST; no action needed, you raised it at 9:20 AM."], [], False),
]
ok = 0
for name, texts, tools, want in cases:
    got = bool(G.money_time_refusal(texts, tools)); ok += got == want
    print("ok  " if got == want else "FAIL", name)
print(f"{ok}/{len(cases)}"); raise SystemExit(0 if ok == len(cases) else 1)
