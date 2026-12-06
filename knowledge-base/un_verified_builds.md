# Unverified builds

3 waiting for the owner's check, one at a time on buttons (owner Thu Dec 3 2026 ~3:05 PM PST). Written by .claude/hooks/owner_verify.py from .claude/owner_verify.json; do not edit by hand.

## ⬜ V3: Ablation tracker: every SwiPO ablation and where Bench2Evidence, ACL and the submitted drafts show it

1. open https://github.com/kapilw25/cita_ecliptica/blob/main/knowledge-base/tracker_ablation.md

You should see: 65 rows; 4 finished results planned for Bench2Evidence but missing (severity tiers, error budget, G8 CoSAlign, G9 capability); 15 December results not yet in the Nov 30 ACL draft

## ⬜ V4: API cost gate: a closed-API model run (G11 API arm) is refused unless it is the 300-item pilot or you approved that model

1. open https://github.com/kapilw25/cita_ecliptica/blob/main/knowledge-base/decisions.md, section 'Paid API runs'
2. open https://github.com/kapilw25/cita_ecliptica/blob/main/knowledge-base/tables/api_approved.json

You should see: no model is approved yet; the gate's selftest lists a refused full run, an allowed pilot and an allowed approved model

## ⬜ V5: 15-minute knowledge-base sync from the devbox crontab (no Claude session, no Claude credits)

1. run: crontab -l | grep kb_cron
2. after 15 minutes, open logs/kb_cron.log in the repo on the devbox

You should see: one crontab line; each run ends with 'knowledge base PASS' or the FAIL rows, and pushes only knowledge-base/ files when they changed

## ✅ Verified

| ✅ Build | 🕒 Verified (UTC) |
|---|---|
| V1 SwiPO judge prompt for every open submission (Bench2Evidence | 2026-12-06T04:51:02Z |
| V2 knowledge-base/: one copy of every SwiPO table, figure and n | 2026-12-06T04:52:22Z |

ELI5: the top part is what still waits for you; the table is what you already checked.
