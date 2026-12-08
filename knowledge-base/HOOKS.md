# Hooks that can stop or refuse work

From `.claude/settings.json`: 16 hooks, 13 of them can block (refuse a tool call, refuse to stop, or refuse a prompt). Written by knowledge-base/kb_lists.py, Tue Dec 8 2026, 12:07 AM PST.

**Legend:** 🛑 can block · ⚪ reports only

| ⏱️ When it runs | 🛑 Can block | ⚪ Reports only |
|---|---|---|
| PostToolUse | 0 | 2 |
| PreToolUse | 11 | 1 |
| Stop | 1 | 0 |
| UserPromptSubmit | 1 | 0 |

🧒 ELI5: these are the guards at the doors; a 🛑 guard can say no.

## PostToolUse

- ⚪ [.claude/hooks/post-edit-lint.sh](https://github.com/kapilw25/cita_ecliptica/blob/main/.claude/hooks/post-edit-lint.sh) · tools: Edit · PostToolUse hook: Auto-run py_compile + AST structural check after Edit/Write on src/m*.py files.
- ⚪ [.claude/hooks/post-edit-lint.sh](https://github.com/kapilw25/cita_ecliptica/blob/main/.claude/hooks/post-edit-lint.sh) · tools: Write · PostToolUse hook: Auto-run py_compile + AST structural check after Edit/Write on src/m*.py files.

## PreToolUse

- 🛑 [.claude/hooks/enforce-dev-rules.sh](https://github.com/kapilw25/cita_ecliptica/blob/main/.claude/hooks/enforce-dev-rules.sh) · tools: Bash · Enforce project development rules via PreToolUse hook.
- 🛑 [.claude/hooks/protect-checkpoints.sh](https://github.com/kapilw25/cita_ecliptica/blob/main/.claude/hooks/protect-checkpoints.sh) · tools: Bash · PreToolUse hook: Block deletion of GPU training outputs without safeguards.
- 🛑 [knowledge-base/kb_cost_gate.py](https://github.com/kapilw25/cita_ecliptica/blob/main/knowledge-base/kb_cost_gate.py) · tools: Bash · kb_cost_gate.py: refuses a paid closed-API model run unless it is the cost pilot or the owner approved that model.
- 🛑 [.claude/hooks/human_rating_wording_gate.py](https://github.com/kapilw25/cita_ecliptica/blob/main/.claude/hooks/human_rating_wording_gate.py) · tools: Bash · PreToolUse gate: no human-rating sentence with a sensitive or negative word reaches a paper .tex unless the owner approved it.
- 🛑 [.claude/hooks/fail-hard-research.sh](https://github.com/kapilw25/cita_ecliptica/blob/main/.claude/hooks/fail-hard-research.sh) · tools: Edit · PreToolUse hook: Block silent error swallowing in pipeline scripts.
- 🛑 [.claude/hooks/protect-checkpoints.sh](https://github.com/kapilw25/cita_ecliptica/blob/main/.claude/hooks/protect-checkpoints.sh) · tools: Edit · PreToolUse hook: Block deletion of GPU training outputs without safeguards.
- 🛑 [.claude/hooks/human_rating_wording_gate.py](https://github.com/kapilw25/cita_ecliptica/blob/main/.claude/hooks/human_rating_wording_gate.py) · tools: Edit · PreToolUse gate: no human-rating sentence with a sensitive or negative word reaches a paper .tex unless the owner approved it.
- 🛑 [.claude/hooks/fail-hard-research.sh](https://github.com/kapilw25/cita_ecliptica/blob/main/.claude/hooks/fail-hard-research.sh) · tools: Write · PreToolUse hook: Block silent error swallowing in pipeline scripts.
- 🛑 [.claude/hooks/protect-checkpoints.sh](https://github.com/kapilw25/cita_ecliptica/blob/main/.claude/hooks/protect-checkpoints.sh) · tools: Write · PreToolUse hook: Block deletion of GPU training outputs without safeguards.
- 🛑 [.claude/hooks/human_rating_wording_gate.py](https://github.com/kapilw25/cita_ecliptica/blob/main/.claude/hooks/human_rating_wording_gate.py) · tools: Write · PreToolUse gate: no human-rating sentence with a sensitive or negative word reaches a paper .tex unless the owner approved it.
- ⚪ [$HOME/.claude/skills/ask-user-question/afk_buttons_gate.py](https://github.com/kapilw25/cita_ecliptica/blob/main/$HOME/.claude/skills/ask-user-question/afk_buttons_gate.py) · tools: AskUserQuestion · 
- 🛑 [.claude/hooks/human_rating_wording_gate.py](https://github.com/kapilw25/cita_ecliptica/blob/main/.claude/hooks/human_rating_wording_gate.py) · tools: MultiEdit · PreToolUse gate: no human-rating sentence with a sensitive or negative word reaches a paper .tex unless the owner approved it.

## Stop

- 🛑 [.claude/hooks/owner_verify.py](https://github.com/kapilw25/cita_ecliptica/blob/main/.claude/hooks/owner_verify.py) · tools: all · owner_verify.py: nothing I build counts as done until the owner has tried it and said so. SwiPO copy (owner Sat Dec 5 2026 ~8:25 PM PST,

## UserPromptSubmit

- 🛑 [.claude/hooks/owner_verify.py](https://github.com/kapilw25/cita_ecliptica/blob/main/.claude/hooks/owner_verify.py) · tools: all · owner_verify.py: nothing I build counts as done until the owner has tried it and said so. SwiPO copy (owner Sat Dec 5 2026 ~8:25 PM PST,
