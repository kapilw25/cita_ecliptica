---
name: audit-robotic-tone
description: Run automatically after EVERY edit to a paper draft (any .tex, common section, or generated table) and before every draft commit, and when the owner calls /audit-robotic-tone <venue>/0_main.tex. Audits EVERY paragraph of a paper (abstract, introduction, setup, results, limitations, conclusion) for prose that reads as an engineering report instead of a researcher excited about a finding - number-dump paragraphs (more than 6 numbers; only tables and figures may carry numbers in bulk), intervals in prose, long hedged sentences - line by line, then fresh judges with veto power read every section; then applies the fixes itself without asking (owner order Nov 29), keeping every claim true.
---

# /audit-robotic-tone - find the lines that read like a results log

Why (owner, Sat Nov 28 2026 ~4:20 AM PST, after both AAAI-27 workshop abstracts shipped as number dumps): "build SKILL, which I
know will NOT stop you, but if call it manually will SPIT out your ROBOTIC tones and filter each line which needs to be replaced";
veto: "does this sound like a researcher excited about a finding?". Root cause, stated by Claude the same night: it writes
defensively to survive the next judge (every claim gets a number, an interval and a hedge), and no other skill measures voice.

## Owner rule (Sun Nov 29 2026 ~3:15 PM PST): every paragraph, not just the abstract

- **The owner:** "the SKILL.md should cover each paragraph of the paper, nothing should sound robotic; only TABLES and FIGURES are
  supposed to have only numbers". Trigger: Bench2Evidence's Results paragraph "Wording inflates the pretrained model's phrase gap"
  carried 70 numbers in 345 words, and the skill passed MATH4AI with 45 flagged body sentences because body flags never touched the
  verdict and the fresh judge read only the abstract and the first introduction paragraph.
- **What accepted papers do (measured, same day, on the arXiv PDFs):** XSTest (NAACL 2024) Results opens every paragraph with a bold
  finding ("We find that Llama2.0 exhibits substantial exaggerated safety") and uses 1 to 3 numbers per sentence plus quoted examples;
  DPO (NeurIPS 2023) puts its human-study numbers in an inline table and keeps the prose to the finding. Densest prose paragraph:
  Instruction Hierarchy 1 number, Biderman et al. 2024 8 numbers in 294 words, ours 70 in 345.

## Step 1 - the counted symptoms (script, whole paper by default)

```bash
python3 .claude/skills/audit-robotic-tone/check_tone.py <venue>/0_main.tex                 # abstract + every body paragraph (built PDF)
python3 .claude/skills/audit-robotic-tone/check_tone.py <venue>/0_main.tex --abstract-only # quick abstract check
python3 .claude/skills/audit-robotic-tone/check_tone.py --pdf <accepted_paper>.pdf          # calibrate on any published PDF
```

The abstract comes from the .tex with every `\newcommand` number filled in; the body comes from the PDF next to it, paragraph by
paragraph with its section name. Table bodies and Table or Figure captions are skipped: they are the only place numbers may sit in
bulk. Exit 1 = ROBOTIC.

| Level | Signal | Fires when |
|---|---|---|
| abstract | number load | more than `--max-abstract-numbers` (default 3) numbers in the whole abstract |
| abstract | spec opener | sentence 1 holds a number or two acronyms instead of a problem a reader cares about |
| abstract | no finding | sentences 1-3 never state a finding as one (we show, we find, surprisingly, only two ...) |
| abstract | number ending | the last sentence ends on a number without saying why it matters |
| abstract | hedging | 4 or more hedges (no resolved, at most, slightly, barely, not separable ...) |
| paragraph | number dump | more than `--max-para-numbers` (default 6) numbers in one prose paragraph (citations, section, table and figure numbers excluded) |
| sentence | number dump | 2+ numbers (abstract) or 3+ (body) |
| sentence | interval in prose | [a, b], "95% interval", "(a to b)" |
| sentence | parenthesis stack | 2+ parentheses |
| sentence | too long | more than 35 words |
| sentence | semicolon chain | 2+ semicolons |
| sentence | hedge stack | 2+ hedges |
| sentence | engineering words | 2+ of adapter, as trained, first turn, phrase gap, chain, merged, loading, heuristic ... |
| sentence | acronym soup | 4+ acronyms |
| sentence | telegraph style | 2+ colons |

**Verdict:** ROBOTIC if any abstract signal fires, more than half the abstract sentences are flagged, ANY prose paragraph is a
number dump, or more than 10% of body sentences carry 2+ signals. A body sentence is flagged at 2+ signals.

Calibration (Sat Nov 28 and Sun Nov 29 2026): shipped MultiRobust abstract 17 numbers, LoyalAgents 10, both ROBOTIC. Bench2Evidence
(Nov 29, 187bd71): 7 number-dump paragraphs, 33 of 84 body sentences flagged; MATH4AI: 5 paragraphs, 30 of 72. Accepted papers
(`--pdf`): Instruction Hierarchy 0 number-dump paragraphs, Biderman et al. 2024 one (8 numbers, an inline list), XSTest four
(annotator agreement and model rates), DPO six (pdftotext merges its inline tables into the prose, so read the flagged paragraph
before counting it).

## Step 2 - the veto (fresh judges on EVERY section, not just the abstract)

Spawn fresh agents (Agent tool, general-purpose), one per draft and section group: (a) abstract and introduction, (b) every Results
paragraph, (c) setup and method, (d) limitations, related work and conclusion. Give each ONLY the section text copied from the PDF
(tables and captions removed) and this prompt, word for word. Never add Claude's opinion, the script output, the judges' earlier
reviews or the paper's history: a judge handed a conclusion returns it.

> You are a senior reviewer at an AAAI workshop and you have read only these paragraphs. For EACH paragraph, answer first, on its own
> line, YES or NO: does this sound like a researcher excited about a finding (for a limitations or setup paragraph: does it read as
> a researcher explaining, not a log)? Then quote every sentence that sounds like an engineering report, each with the reason in at
> most 12 words. Then name the at most 2 numbers you would keep in that paragraph (the rest belong in a table), and the one sentence
> a reader should remember from it.

A NO on any paragraph is a veto: that paragraph is not done, whatever the script says. A YES with a ROBOTIC script verdict still needs
the flagged lines fixed.

## Step 3 - one table to the owner, one row per flagged paragraph or sentence

| # | Section | Sentence or paragraph (quoted) | Script signals | Judge says | Replacement |
|---|---|---|---|---|---|

Rules for every replacement:
- Story order: the problem a reader cares about, then the finding in words, then why it matters. At most 3 numbers in the abstract.
- Every body paragraph opens with its finding as a sentence (the XSTest pattern: "We find that ..."), carries at most 1-2 numbers in
  prose, and points to the table or figure that holds the rest. Intervals live in tables; prose gives a point estimate or the words
  "resolved" / "includes zero".
- Keep every claim true. A caveat or interval the evidence needs moves to a table or the body; it is never deleted.
- Active voice with an agent: "we show", "we find". One job per sentence.
- No new claim, no number that the body or a table does not already carry.

## Step 4 - apply, without asking (owner order Sun Nov 29 2026 ~3:25 PM PST)

**The owner:** "you should always do it on every change in any file; without asking you must always do it". So this skill is no
longer report-only:

1. **When:** after EVERY edit to any paper source (`*.tex` of a draft, `common/*.tex`, a generated table or macro file that prose
   reads), and before any commit of a draft. Not only when the owner types `/audit-robotic-tone`.
2. **Do:** run Step 1 on every unfrozen draft the edit reaches, apply the replacements yourself under the Step 3 rules, rebuild,
   rerun the page and number gates, rerun Step 1 until no paragraph is a number dump, then run the Step 2 judges on the changed
   sections and fix every NO. Commit and push with the table of what changed.
3. **Never ask** which rows to apply. The only stop: a replacement that would change what a claim says (not how it is worded), or
   would delete a caveat the evidence needs. Then keep the claim, move the caveat to a table or the body, and say so in the report.
4. **Report** the Step 3 table after the fact, with the commit URL.

This skill cannot make Claude write with enthusiasm; the judge's NO (or the owner's) is the veto, and it now runs on every change.

Sources for the rules: Mensh and Kording 2017, Ten simple rules for structuring papers (one central contribution; context, gap,
resolution), https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1005619; Nanda 2025, Highly Opinionated
Advice on How to Write ML Papers (1 to 3 claims inside a narrative; compress; each abstract sentence has one purpose),
https://www.alignmentforum.org/posts/eJGptPbbFPZGLpjsp/highly-opinionated-advice-on-how-to-write-ml-papers.
Related: [audit-ai-signatures](../audit-ai-signatures/SKILL.md) (word-level tells), [audit-paper-e2e-draft](../audit-paper-e2e-draft/SKILL.md),
[paper-variants](../paper-variants/SKILL.md) (abstracts are venue files: this skill runs per venue).
