# Profile: ask-user-question (cita_ecliptica, SwiPO)

Added Mon Nov 30 2026 for the research-skills plugin's /ask-user-question. This repo still uses its own local skill and hooks; this
profile only prepares a later switch. Goal quoted from this repo's CLAUDE.md (GOAL OVERRIDE).

| 🔑 Key | 🧾 Value |
|---|---|
| 🎯 goal | 🔹 adapted beats frozen on all metrics |
| ⏲️ timeout | 🔹 5 minutes |
| 🙋 presence | 🔹 15 minutes, or an afk message |

ELI5: what "best option" means here, and how long a question waits.

```json
{
 "goal": "Maximize the probability of adapted outperforming frozen on ALL metrics; never filter recommendations by implementation effort (CLAUDE.md GOAL OVERRIDE).",
 "constraints": [],
 "option_lenses": [],
 "timeout_minutes": 5,
 "presence_minutes": 15,
 "away_mode": "buttons",
 "never_ask": []
}
```
