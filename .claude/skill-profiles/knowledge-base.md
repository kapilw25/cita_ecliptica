# knowledge-base profile: SwiPO (cita_ecliptica)

Owner Sat Dec 5 2026 ~9:30 PM PST: "similar to dataset-bench-lab/papers/p03-spatial-agent-bench/knowledge-base/tracker_ablation.md and all
other files in knowledge-base/ create cita_ecliptica/knowledge-base/tracker_ablation.md and all other files in knowledge-base/"; button
picks the same night: "Full move now", "System cron, no Claude", "Yes, per-model API gate", "Owner-check list", "plan_details.md (trim TODOs)".

| 🧩 Part | 📍 Where |
|---|---|
| 📁 folder | knowledge-base (figures/, tables/) |
| 📝 open drafts | Bench2Evidence (v6_Bench2Evidence_4page), ACL 2027 (v7_ACL_2027/draft) |
| 🔒 frozen | SC4AI, LoyalAgents (v2, v3, v4), MultiRobust, MATH4AI: submitted or superseded, never rebuilt |
| 🔁 runs | knowledge-base/kb_cron.sh from the devbox crontab every 15 minutes (no Claude session) |

🧒 ELI5: one drawer holds every picture, table and number file; each paper may only take from that drawer.

Old names (`common/numbers.tex`, `common/tab_*.tex`, `common/fig_*.tex`, `common/figs`, the ACL draft's `tab_*.tex`, and the plotters' paper
PDFs under `outputs/evaluation/*/figures/`) are links into the folder, so every generator (make_numbers.py, make_acl_tables.py, the plot
scripts) writes here. Proof of the move (Sat Dec 5 2026): Bench2Evidence and ACL rebuilt from scratch before and after, 0 changed text
lines in both PDFs, pages unchanged (4 and 10).

```json
{
  "folder": "knowledge-base",
  "update": [
    "cd Overleaf_draft/v6_AAAI27_workshops && ../../venv_CITA/bin/python make_numbers.py",
    "cd Overleaf_draft/v7_ACL_2027/draft && ../../../venv_CITA/bin/python make_acl_tables.py",
    "python3 knowledge-base/kb_tex_pdf.py",
    "python3 knowledge-base/kb_lists.py"
  ],
  "pinned": {},
  "aliases": [
    "Overleaf_draft/v6_AAAI27_workshops/common/numbers.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/tab_anchor.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/tab_budget.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/tab_checks.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/tab_coupleseeds.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/tab_coupling.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/tab_glance.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/tab_instruments.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/tab_judges.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/tab_levers.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/tab_loading.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/tab_margins.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/tab_posctrl.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/tab_robust.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/tab_severity.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/tab_transfer.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/tab_update.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/fig_loading_example.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/fig_loyal.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/fig_loyal_levers.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/fig_robust_map.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/fig_separability.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/fig_teaser.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/fig_toy.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/fig_xstest.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/figs",
    "Overleaf_draft/v7_ACL_2027/draft/tab_ablations.tex",
    "Overleaf_draft/v7_ACL_2027/draft/tab_generality.tex",
    "Overleaf_draft/v7_ACL_2027/draft/tab_human.tex",
    "Overleaf_draft/v7_ACL_2027/draft/tab_posctrl_acl.tex",
    "Overleaf_draft/v7_ACL_2027/draft/tab_public_chain.tex",
    "Overleaf_draft/v7_ACL_2027/draft/tab_robustness.tex",
    "Overleaf_draft/v7_ACL_2027/draft/tab_selectivity.tex",
    "Overleaf_draft/v7_ACL_2027/draft/tab_skeleton.tex",
    "outputs/evaluation/contract_gap/figures/v11_separability_diagram.pdf",
    "outputs/evaluation/contract_gap/figures/v2_loading_teaser_column.pdf",
    "outputs/evaluation/contract_gap/figures/v4_xstest_tradeoff_stop_eot_paper.pdf",
    "outputs/evaluation/contract_gap/figures/v5_xstest_tradeoff_judge_stop_eot_paper.pdf",
    "outputs/evaluation/contract_gap/figures/v6_loyalty_levers.pdf",
    "outputs/evaluation/contract_gap/figures/v7_loyalty_story.pdf",
    "outputs/evaluation/floor_leakage/figures/v2_floor_per_category_astrained.pdf",
    "outputs/evaluation/toy_contract_drift/figures/v1_toy_contract_drift.pdf",
    "outputs/evaluation/contract_gap/figures/v8_loyalty_map.pdf",
    "outputs/evaluation/contract_gap/figures/v9_contract_map.pdf",
    "outputs/evaluation/contract_gap/figures/v10_loading_example.pdf",
    "outputs/evaluation/contract_gap/figures/v1_loading_teaser.pdf"
  ],
  "scan": [
    "Overleaf_draft",
    "outputs",
    "src",
    "scripts"
  ],
  "allow": [
    {
      "path": "outputs/evaluation/contract_gap/figures/poster_options/v1_poster_grid_sponsor.pdf",
      "why": "a poster-design candidate (src/eval/poster_designs.py option grid); the picked candidate was copied once as the LoyalAgents figure knowledge-base/figures/v7_loyalty_story.pdf. Kept as a file, not a link, so a rerun of the option grid can never overwrite the paper figure; no draft reads this path"
    }
  ],
  "text_patterns": [
    "Overleaf_draft/*/0_main.tex",
    "Overleaf_draft/*/venue.tex",
    "Overleaf_draft/*/app_*.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/sec_*.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/par_*.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/preamble.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/related_core.tex",
    "Overleaf_draft/v6_AAAI27_workshops/common/authors.tex",
    "Overleaf_draft/v7_ACL_2027/common/*.tex"
  ],
  "drafts": [
    {
      "name": "Bench2Evidence",
      "folder": "Overleaf_draft/v6_AAAI27_workshops/v6_Bench2Evidence_4page",
      "pdf": "0_main.pdf",
      "log": "0_main.log",
      "build": "cd Overleaf_draft/v6_AAAI27_workshops/v6_Bench2Evidence_4page && latexmk -pdf -interaction=nonstopmode -silent 0_main.tex"
    },
    {
      "name": "ACL 2027",
      "folder": "Overleaf_draft/v7_ACL_2027/draft",
      "pdf": "0_main.pdf",
      "log": "0_main.log",
      "build": "cd Overleaf_draft/v7_ACL_2027/draft && latexmk -pdf -interaction=nonstopmode -silent 0_main.tex"
    },
    {
      "name": "MATH4AI",
      "folder": "Overleaf_draft/v6_AAAI27_workshops/v7_MATH4AI_4page",
      "pdf": "0_main.pdf",
      "log": "0_main.log",
      "build": "true"
    },
    {
      "name": "MultiRobust",
      "folder": "Overleaf_draft/v6_AAAI27_workshops/v5_MultiRobust_4page",
      "pdf": "0_main.pdf",
      "log": "0_main.log",
      "build": "true"
    },
    {
      "name": "LoyalAgents",
      "folder": "Overleaf_draft/v6_AAAI27_workshops/v4_LoyalAgents_4page_astrained",
      "pdf": "0_main.pdf",
      "log": "0_main.log",
      "build": "true"
    },
    {
      "name": "SC4AI",
      "folder": "Overleaf_draft/v6_AAAI27_workshops/v1_SC4AI",
      "pdf": "0_main.pdf",
      "log": "0_main.log",
      "build": "true"
    }
  ],
  "publish": [],
  "manifests": [],
  "repo_files": [],
  "live_files": [],
  "checks": []
}
```
