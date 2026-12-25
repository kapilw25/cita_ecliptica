# Prompt for the factorJEPA and hospital-bench sessions

You are in the FactorJEPA repo or the Hospital-Bench repo. Work only in your own repo. Every path below is the same in both.
Do parts 1, 2 and 3 in order, in this turn. Follow your own rules for commits, pictures and buttons.

**FactorJEPA only, before anything else:** the Human-Centric paper is due Fri Dec 25, 8:59 PM PST. If the owner has not submitted it yet,
tell them in one line what is left for them to do, then start part 1.

## 1. Is each paper really relevant to ours?

Read `overleaf/official_review/other_papers/accept_reject.md` (31 papers in FactorJEPA, 30 in Hospital-Bench).

- The first audit read only titles and abstracts. This one reads the papers.
- Copy the saved PDFs into a scratch folder and name each file by its OpenReview id. The auditor must not see the `accept/` and `reject/`
  folder names.
- Run Step 3 of /research-skills:accept-reject-papers again: `find_papers.py blind`, then one new `research-skills:relevance-auditor` agent,
  never a fork. Give it our current draft PDF, `audit_input.json`, the scratch folder of PDFs, and the path of the audit file to write.
- Tell it to read the introduction, method and main results of each paper before its verdict. Its `their_quote` still comes from the
  abstract, because the check script looks for it there.
- Do not show it the first audit, the "Why it is close" column, the scores or the decisions.
- `yes` and `partly` stay. For each `no`: a new `paper-finder` agent picks a replacement for that group and side, a new auditor judges it,
  and `get_reviews.py` saves its PDF and reviews. Move the refused paper's files out of the group folders and remove its quotes and counts
  from `other_papers/TODOs.md`.
- Finish with `find_papers.py check --paper <our draft PDF>`. It must pass.

## 2. Read every file in `overleaf/official_review/other_papers/` again

- Every file means each review page (`.md`), each paper (`.pdf`), `accept_reject.md`, `TODOs.md` and the four pictures.
- Start one fresh agent per group folder (four in all). Each reads all the papers and reviews of its group and reports, with exact quotes:
  1. points that two or more rejected papers were told and that no L row holds yet;
  2. L rows whose count, quote or meaning is wrong;
  3. what the accepted papers in the group did about the same point.
- Check every "our draft" sentence in the L rows against today's draft PDF, not against memory. Correct what is no longer true.
- A script must find every quote word for word in its review file. Then run `todo_status.py` so the dots and pictures are current.

## 3. Next steps from both lists

Use both lists together: `overleaf/official_review/TODOs.md` (our own reviews, O rows) and
`overleaf/official_review/other_papers/TODOs.md` (other people's reviews, L rows).
SwiPO's two lists show the finished format:
[ours](https://github.com/kapilw25/cita_ecliptica/blob/main/overleaf/official_review/TODOs.md),
[other papers](https://github.com/kapilw25/cita_ecliptica/blob/main/overleaf/official_review/other_papers/TODOs.md).

- When an O row and an L row name the same problem, make it one task, not two.
- Give every "no task yet" row a task id in `overleaf/TODOs.md`, because the dots are read from there. Do not move or rename any list.
- Order the tasks: first what both our reviewers and the rejected papers' reviewers named, then what most rejected papers were told.
  Leave out what cannot be finished before the ICML paper is due (Sat Jan 23, 3:59 AM PST; abstract Fri Jan 15, 3:59 AM PST).
- Start the writing and CPU tasks now, without asking. Build the draft, run its gates, then commit and push.
- Ask the owner on buttons, with a picture first, only for: money (GPU box, paid API), people (raters, hospital workers), releases, and
  any change to what the paper claims.

Rows that needed only writing on Thu Dec 24 2026 (check them again after part 2):

| Repo | Start with | Then |
|---|---|---|
| FactorJEPA | L1 and L2: the abstract says more than the numbers show | L13 (advice for the reader), L4 (missing citations), L8 and L15 (settings table) |
| Hospital-Bench | L2: cite the five closest papers | L14 (Tables 6, 7 and 9 are never mentioned), L7 (say that no real robot ran) |

L1 and L2 of FactorJEPA change the abstract, so show the owner the new sentences on buttons before they go in.

## When you are done

Reply in at most 5 short bullets: papers kept and replaced, L rows changed, tasks finished, what waits for the owner, and the GitHub links.
