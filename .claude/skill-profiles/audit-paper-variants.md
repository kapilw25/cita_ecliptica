# Profile: audit-paper-variants (cita_ecliptica, SwiPO)

Read by people and by the research-skills plugin's /audit-paper-variants (no script reads it).

| Key | Holds |
|---|---|
| workshop_dir | [workshops](../../overleaf/v6_AAAI27_workshops) |
| venues_file | [venues](../../overleaf/v6_AAAI27_workshops/venues.md) |
| builder | [builder](../../overleaf/v6_AAAI27_workshops/build_all.py), after the numbers script |
| gates | inside the builder: page limit, typed numbers, stale copies, pasted paragraphs |
| frozen_marker | `FROZEN` |

- Builder: `build_all.py`, after `make_numbers.py`.
- Venue folders: `v4_LoyalAgents_4page_astrained`, `v5_MultiRobust_4page`, `v6_Bench2Evidence_4page`, `v7_MATH4AI_4page`; `v1` to `v3` are FROZEN.
- Switches: `\ifanon` and `\ifvenueLoyal`, `Robust`, `Bench`, `Math` in `common/preamble.tex`.
- Review mode: each `venue.tex` records it from the venue's OpenReview submission invitation (`authors.readers` restricted to the venue means
  double-blind), never guessed.
- Numbers: `make_numbers.py` writes `common/numbers.tex`, and `build_all.py` fails a venue file that types a decimal.

ELI5: where our venue drafts live and which command rebuilds them.
