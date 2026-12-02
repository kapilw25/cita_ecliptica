# Profile: audit-robotic-tone (cita_ecliptica, SwiPO)

Added Mon Nov 30 2026 for the research-skills plugin's /audit-robotic-tone. This repo still runs its own local copy; the lists below
reproduce that copy's engineering words on the plugin's default list. One known gap: the plugin also counts four hedges the local copy
does not ("cannot be checked", "not confirmed", "descriptive", "uncorrected"), so a sentence can gain a hedge signal after the switch.

| 🔑 Key | 🧾 Value |
|---|---|
| ➕ engineering_add | 🔹 adapter, lora, phrase gap, judge gap, chain, instrument, ... |
| ✂️ engineering_drop | 🔹 harness, registry, logged, cache, config, script, ... |

ELI5: the lab-notebook words of this project, so the shared checker flags the same lines as the local one.

```json
{
 "engineering_add": [
  "adapter",
  "as trained",
  "phrase gap",
  "phrase heuristic",
  "judge gap",
  "chain",
  "lora",
  "run-on",
  "parent",
  "strict-minus-permissive",
  "instrument",
  "replicate"
 ],
 "engineering_drop": [
  "registry",
  "harness",
  "logged",
  "log",
  "wrapper",
  "cache",
  "parity",
  "rerun",
  "re-run",
  "config",
  "script"
 ],
 "macro_roots": [
  ".",
  ".."
 ]
}
```
