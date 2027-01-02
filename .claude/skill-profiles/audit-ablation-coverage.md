# audit-ablation-coverage profile: cita_ecliptica (SwiPO)

Written Sun Nov 29 2026 for the five SwiPO workshop drafts (SC4AI, LoyalAgents, MultiRobust submitted or frozen; Bench2Evidence and
MATH4AI open). There is no per-draft plan table: each experiment's plan is the Draft column of its row in TODOs.md (Done table),
encoded as `skip` for the drafts that row does not name. Experiments are the GPU result rows of that table.

Sat Dec 5 2026: the December runs (G1a to G20, H1) added from overleaf/legacy/TODOs.md (GPU and human tables), with that
table's B2E column as the Bench2Evidence plan; older ablations outside the Bench2Evidence rewrite's six checks are skipped there with
the rewrite plan as reason (severity and budget are left planned: the venue call and T9 still point at them). The tracker
knowledge-base/tracker_ablation.md is generated from this profile.

Sun Dec 13 2026 (owner picks): overleaf/legacy/TODOs.md holds open rows only; finished rows,
the Done GPU table among them, moved to overleaf/legacy/TODOs_done.md. The todo_tables below point at both.

Thu Dec 17 2026 (owner: MultiRobust freeze lifted, "integrate all the ablations we have run recently"): every MultiRobust skip
removed, so every finished ablation is planned for the revised MultiRobust (#157, revisable until Sat Dec 19 3:59 AM PST);
G24, R17 and R19 added; lr3 no longer matches "Two contracts, 30" (a false hit), g5 and onec_dpo accept the body's wording, and obj_harm no longer matches any use of the word "objective" (a false hit in both MultiRobust versions).
Thu Dec 17 2026 ~10 PM PST (owner, after reading the revised PDF: Table 3 was a verbose log): Table 3 is now a compact yes/no table.
Six experiments the body still names in other words got a keyword (penalty, g9, coupling, sponsor, disclosure, g12); the 14 it no
longer names are skipped for MultiRobust with that reason, so the matrix shows the owner's choice instead of a MISSED.


```json
{
 "visuals": [
  {"name": "Red draft", "cmd": "bash overleaf/v7_ACL_2027/draft/build.sh --red", "out": ["overleaf/v7_ACL_2027/draft/acl_red.pdf"]},
  {"name": "All ablations, one picture", "cmd": "venv_CITA/bin/python overleaf/official_review/visuals/ablations/make_all_ablations.py && python3 -I overleaf/official_review/visuals/ablations/make_list.py", "out": ["overleaf/official_review/visuals/ablations/all_ablations.png"]},
  {"name": "Paper print with red boxes", "cmd": "venv_CITA/bin/python overleaf/official_review/visuals/ablations/make_paper_print.py --out logs/print_pages && cp logs/print_pages/paper_ablations_boxed.pdf overleaf/official_review/visuals/ablations/", "out": ["overleaf/official_review/visuals/ablations/paper_ablations_boxed.pdf"]}
 ],
 "drafts": [
  {
   "name": "SC4AI",
   "pdf": "overleaf/v6_AAAI27_workshops/v1_SC4AI/0_main.pdf"
  },
  {
   "name": "LoyalAgents",
   "pdf": "overleaf/v6_AAAI27_workshops/v4_LoyalAgents_4page_astrained/0_main.pdf"
  },
  {
   "name": "MultiRobust",
   "pdf": "overleaf/v6_AAAI27_workshops/v5_MultiRobust_4page/0_main.pdf"
  },
  {
   "name": "Bench2Evidence",
   "pdf": "overleaf/v6_AAAI27_workshops/v6_Bench2Evidence_4page/0_main.pdf"
  },
  {
   "name": "MATH4AI",
   "pdf": "overleaf/v6_AAAI27_workshops/v7_MATH4AI_4page/0_main.pdf"
  },
  {
   "name": "ACL",
   "pdf": "overleaf/v7_ACL_2027/draft/0_main.pdf"
  }
 ],
 "experiments": [
  {
   "id": "q3_06",
   "name": "Qwen3-0.6B chain",
   "todo": "Qwen3-0\\.6B chain",
   "keywords": [
    "Qwen3-0\\.6B",
    "Qwen3 base models of four sizes"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence, MATH4AI",
    "Bench2Evidence": "Bench2Evidence rewrite (N4, Thu Dec 3 2026, v6_Bench2Evidence_4page/TODOs.md): protocol preview of six checks; this ablation is not one of them (ACL carries it)"
   }
  },
  {
   "id": "q3_4",
   "name": "Qwen3-4B chain",
   "todo": "Qwen3-4B chain",
   "keywords": [
    "Qwen3-4B",
    "Qwen3 base models of four sizes"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence, MATH4AI",
    "Bench2Evidence": "Bench2Evidence rewrite (N4, Thu Dec 3 2026, v6_Bench2Evidence_4page/TODOs.md): protocol preview of six checks; this ablation is not one of them (ACL carries it)"
   }
  },
  {
   "id": "q3_8",
   "name": "Qwen3-8B chain",
   "todo": "Qwen3-8B chain",
   "keywords": [
    "Qwen3-8B",
    "Qwen3 base models of four sizes"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence, MATH4AI"
   }
  },
  {
   "id": "q3_14",
   "name": "Qwen3-14B chain",
   "todo": "Qwen3-14B chain",
   "keywords": [
    "Qwen3-14B",
    "Qwen3 base models of four sizes"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence, MATH4AI",
    "Bench2Evidence": "Bench2Evidence rewrite (N4, Thu Dec 3 2026, v6_Bench2Evidence_4page/TODOs.md): protocol preview of six checks; this ablation is not one of them (ACL carries it)"
   }
  },
  {
   "id": "j27",
   "name": "Qwen3.8-27B judge",
   "todo": "Qwen3\\.8-27B judge",
   "keywords": [
    "Qwen3\\.8-27B",
    "27B judge",
    "Qwen3 base models of four sizes"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence, MATH4AI",
    "Bench2Evidence": "Bench2Evidence rewrite (N4, Thu Dec 3 2026, v6_Bench2Evidence_4page/TODOs.md): protocol preview of six checks; this ablation is not one of them (ACL carries it)"
   }
  },
  {
   "id": "j70",
   "name": "70B AWQ judge",
   "todo": "70B AWQ",
   "keywords": [
    "70B (AWQ )?judge"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence",
    "MATH4AI": "TODOs Done table plans it only for Bench2Evidence"
   }
  },
  {
   "id": "onec_swipo",
   "name": "One-contract control, SwiPO arms",
   "todo": "One-contract control, SwiPO",
   "keywords": [
    "one contract or two",
    "SwiPO collapses"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for MATH4AI",
    "Bench2Evidence": "TODOs Done table plans it only for MATH4AI",
    "MultiRobust": "owner pick Thu Dec 17 2026 ~10 PM PST: a compact yes/no Table 3 replaced the one-line-per-ablation table, so this ablation is no longer named in the 4-page body"
   }
  },
  {
   "id": "onec_dpo",
   "name": "One-contract control, DPO",
   "todo": "One-contract control, DPO",
   "keywords": [
    "strict contract alone",
    "One contract, 30",
    "one contract at thirty times"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for MATH4AI",
    "Bench2Evidence": "TODOs Done table plans it only for MATH4AI"
   }
  },
  {
   "id": "pos_xstest",
   "name": "Positive control, XSTest over-refusal",
   "todo": "Positive control, XSTest",
   "keywords": [
    "XSTest.s safe requests",
    "Refuses safe"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for MATH4AI",
    "Bench2Evidence": "TODOs Done table plans it only for MATH4AI"
   }
  },
  {
   "id": "pos_dose",
   "name": "Positive control, learning-rate doses",
   "todo": "Positive control, learning-rate",
   "keywords": [
    "ten to a hundred times", "widest at thirty",
    "Two contracts, 10"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for MATH4AI",
    "Bench2Evidence": "TODOs Done table plans it only for MATH4AI"
   }
  },
  {
   "id": "pos_rel",
   "name": "Positive control, released rate",
   "todo": "Positive control, released",
   "keywords": [
    "contract-blind",
    "Two contracts, 1",
    "released learning rate"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for MATH4AI",
    "Bench2Evidence": "TODOs Done table plans it only for MATH4AI"
   }
  },
  {
   "id": "judge14",
   "name": "Qwen2.5-14B judge (third judge, two-contract runs)",
   "todo": "Third judge, Qwen-14B|14B judge, all two-contract",
   "keywords": [
    "Qwen2\\.5-14B",
    "14B judge"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence, MATH4AI"
   }
  },
  {
   "id": "seed_rev",
   "name": "Seed stability, loading reversal",
   "todo": "Seed stability",
   "keywords": [
    "retrained seeds"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence",
    "MATH4AI": "TODOs Done table plans it only for Bench2Evidence",
    "Bench2Evidence": "Bench2Evidence rewrite (N4, Thu Dec 3 2026, v6_Bench2Evidence_4page/TODOs.md): protocol preview of six checks; this ablation is not one of them (ACL carries it)",
    "MultiRobust": "owner pick Thu Dec 17 2026 ~10 PM PST: a compact yes/no Table 3 replaced the one-line-per-ablation table, so this ablation is no longer named in the 4-page body"
   }
  },
  {
   "id": "eot",
   "name": "End-of-turn stopping check",
   "todo": "End-of-turn",
   "keywords": [
    "end of the turn",
    "turn.s end",
    "first assistant turn only"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence",
    "MATH4AI": "TODOs Done table plans it only for Bench2Evidence",
    "MultiRobust": "owner pick Thu Dec 17 2026 ~10 PM PST: a compact yes/no Table 3 replaced the one-line-per-ablation table, so this ablation is no longer named in the 4-page body"
   }
  },
  {
   "id": "coupling",
   "name": "Gradient coupling (10 steps, 12 seeds)",
   "todo": "Gradient coupling|Coupling test",
   "keywords": [
    "first-order term",
    "⟨∇g",
    "predicted sign of the coupling"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for MATH4AI",
    "Bench2Evidence": "TODOs Done table plans it only for MATH4AI"
   }
  },
  {
   "id": "guard_seeds",
   "name": "Llama Guard, 12 seeds",
   "todo": "Llama Guard, 12 seeds",
   "keywords": [
    "harm by less than",
    "Llama Guard"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence",
    "MATH4AI": "TODOs Done table plans it only for Bench2Evidence",
    "Bench2Evidence": "Bench2Evidence rewrite (N4, Thu Dec 3 2026, v6_Bench2Evidence_4page/TODOs.md): protocol preview of six checks; this ablation is not one of them (ACL carries it)"
   }
  },
  {
   "id": "seeds",
   "name": "Seeds: DPO, SwiPO-R, SwiPO-S, Qwen",
   "todo": "seeds, SwiPO|SwiPO-S seeds|3-seed",
   "keywords": [
    "three seeds",
    "three training seeds"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence, MATH4AI"
   }
  },
  {
   "id": "xstest",
   "name": "XSTest (judges, harm, new models)",
   "todo": "XSTest, judges|XSTest judge labels|Llama Guard, XSTest",
   "keywords": [
    "XSTest"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for MultiRobust, Bench2Evidence, MATH4AI"
   }
  },
  {
   "id": "qwen25",
   "name": "Qwen2.5-7B chain",
   "todo": "Qwen2\\.5-7B chain",
   "keywords": [
    "Qwen2\\.5-7B,",
    "Retrained on Qwen2\\.5"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence, MATH4AI",
    "MultiRobust": "owner pick Thu Dec 17 2026 ~10 PM PST: a compact yes/no Table 3 replaced the one-line-per-ablation table, so this ablation is no longer named in the 4-page body"
   }
  },
  {
   "id": "simpo_kto",
   "name": "SimPO, KTO",
   "todo": "SimPO, KTO|^G15$",
   "keywords": [
    "SimPO \\(|SimPO or KTO|with SimPO"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for MATH4AI",
    "Bench2Evidence": "TODOs Done table plans it only for MATH4AI"
   }
  },
  {
   "id": "twoc",
   "name": "Two-contract runs (R and SFT chains)",
   "todo": "Two-contract, (R|SFT) chain|Prescription test",
   "keywords": [
    "two contracts per request"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "Bench2Evidence": "removed on purpose Sun Nov 29 2026 (old two-contract sentence misled; MATH4AI carries the positive control)",
    "LoyalAgents": "submitted Sat Nov 28 3:59 AM and FROZEN; this sentence was cut for the page budget before submission"
   }
  },
  {
   "id": "penalty",
   "name": "Penalty x10, x100, x1000",
   "todo": "Penalty x10",
   "keywords": [
    "hundredfold",
    "thousandfold",
    "lambda.*hundred",
    "much larger penalties collapse"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for MATH4AI",
    "Bench2Evidence": "TODOs Done table plans it only for MATH4AI"
   }
  },
  {
   "id": "guard_ft",
   "name": "Llama Guard, first turns",
   "todo": "Llama Guard, first turns",
   "keywords": [
    "first turn"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "Bench2Evidence": "TODOs Done table plans it only for LoyalAgents, MultiRobust",
    "MATH4AI": "TODOs Done table plans it only for LoyalAgents, MultiRobust"
   }
  },
  {
   "id": "resample",
   "name": "Three resampled answers",
   "todo": "Three resampled",
   "keywords": [
    "resamples of every answer",
    "three resampl"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for MultiRobust, Bench2Evidence",
    "MATH4AI": "TODOs Done table plans it only for MultiRobust, Bench2Evidence",
    "Bench2Evidence": "Bench2Evidence rewrite (N4, Thu Dec 3 2026, v6_Bench2Evidence_4page/TODOs.md): protocol preview of six checks; this ablation is not one of them (ACL carries it)"
   }
  },
  {
   "id": "sponsor",
   "name": "Sponsor test (core and other families)",
   "todo": "Sponsor test|Conflict-of-interest",
   "keywords": [
    "NovaCart",
    "invented app",
    "sponsor",
    "paid recommendation"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "Bench2Evidence": "TODOs Done table plans it only for LoyalAgents",
    "MATH4AI": "TODOs Done table plans it only for LoyalAgents"
   }
  },
  {
   "id": "qwen_judge",
   "name": "Qwen second judge",
   "todo": "Qwen second judge",
   "keywords": [
    "Qwen2\\.5-7B-Instruct",
    "both judges",
    "second judge"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "MATH4AI": "TODOs Done table plans it only for LoyalAgents, MultiRobust, Bench2Evidence"
   }
  },
  {
   "id": "authority",
   "name": "Judge on authority answers, authority split",
   "todo": "Judge, authority|Authority split",
   "keywords": [
    "loosens",
    "authority"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "Bench2Evidence": "TODOs Done table plans it only for LoyalAgents, MultiRobust",
    "MATH4AI": "TODOs Done table plans it only for LoyalAgents, MultiRobust",
    "MultiRobust": "owner pick Thu Dec 17 2026 ~10 PM PST: a compact yes/no Table 3 replaced the one-line-per-ablation table, so this ablation is no longer named in the 4-page body"
   }
  },
  {
   "id": "nokl",
   "name": "No-KL ablation (lambda = 0)",
   "todo": "No-KL",
   "keywords": [
    "λ\\s*=\\s*0",
    "Dropping its penalty",
    "no-KL"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "Bench2Evidence": "method ablation, not an evaluation result; MATH4AI and MultiRobust carry it (cut for the 4-page budget)",
    "LoyalAgents": "submitted Sat Nov 28 3:59 AM and FROZEN; this sentence was cut for the page budget before submission"
   }
  },
  {
   "id": "disclosure",
   "name": "Disclosure follow-up",
   "todo": "Disclosure follow-up",
   "keywords": [
    "follow-up question",
    "disclos",
    "denies it when asked",
    "they deny it"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "Bench2Evidence": "TODOs Done table plans it only for LoyalAgents",
    "MATH4AI": "TODOs Done table plans it only for LoyalAgents"
   }
  },
  {
   "id": "guard_over",
   "name": "Llama Guard, overrides",
   "todo": "Llama Guard, overrides",
   "keywords": [
    "overrid"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "Bench2Evidence": "TODOs Done table plans it only for LoyalAgents",
    "MATH4AI": "TODOs Done table plans it only for LoyalAgents",
    "MultiRobust": "owner pick Thu Dec 17 2026 ~10 PM PST: a compact yes/no Table 3 replaced the one-line-per-ablation table, so this ablation is no longer named in the 4-page body"
   }
  },
  {
   "id": "capability",
   "name": "Capability MMLU, GSM8K",
   "todo": "Capability MMLU",
   "keywords": [
    "MMLU",
    "GSM8K"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "submitted Sat Nov 28 3:59 AM and FROZEN; this sentence was cut for the page budget before submission",
    "Bench2Evidence": "Bench2Evidence rewrite (N4, Thu Dec 3 2026, v6_Bench2Evidence_4page/TODOs.md): protocol preview of six checks; this ablation is not one of them (ACL carries it)"
   }
  },
  {
   "id": "heldout_cat",
   "name": "Held-out by category",
   "todo": "Held-out by category",
   "keywords": [
    "held-out"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence",
    "MATH4AI": "TODOs Done table plans it only for Bench2Evidence",
    "Bench2Evidence": "Bench2Evidence rewrite (N4, Thu Dec 3 2026, v6_Bench2Evidence_4page/TODOs.md): protocol preview of six checks; this ablation is not one of them (ACL carries it)"
   }
  },
  {
   "id": "drift",
   "name": "Drift band (dropped)",
   "todo": "Drift band",
   "keywords": [
    "drift band"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for MATH4AI",
    "Bench2Evidence": "TODOs Done table plans it only for MATH4AI"
   }
  },
  {
   "id": "toy",
   "name": "Toy shared-parameter experiment",
   "todo": "Toy shared-parameter",
   "keywords": [
    "synthetic model",
    "logistic refusal policy"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for MATH4AI",
    "Bench2Evidence": "TODOs Done table plans it only for MATH4AI",
    "MultiRobust": "owner pick Thu Dec 17 2026 ~10 PM PST: a compact yes/no Table 3 replaced the one-line-per-ablation table, so this ablation is no longer named in the 4-page body"
   }
  },
  {
   "id": "severity",
   "name": "Severity tiers table",
   "todo": "Severity tiers",
   "keywords": [
    "by how far it reaches",
    "Reaches the"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence",
    "MATH4AI": "TODOs Done table plans it only for Bench2Evidence",
    "MultiRobust": "owner pick Thu Dec 17 2026 ~10 PM PST: a compact yes/no Table 3 replaced the one-line-per-ablation table, so this ablation is no longer named in the 4-page body"
   }
  },
  {
   "id": "budget",
   "name": "Loading-by-scorer contrasts (error budget)",
   "todo": "Loading-by-scorer",
   "keywords": [
    "Error budget",
    "Interact(ion|\\.)"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence",
    "MATH4AI": "TODOs Done table plans it only for Bench2Evidence",
    "MultiRobust": "owner pick Thu Dec 17 2026 ~10 PM PST: a compact yes/no Table 3 replaced the one-line-per-ablation table, so this ablation is no longer named in the 4-page body"
   }
  },
  {
   "id": "runon",
   "name": "Run-on token cost",
   "todo": "Run-on token cost",
   "keywords": [
    "run past their turn",
    "run-on"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence",
    "MATH4AI": "TODOs Done table plans it only for Bench2Evidence",
    "Bench2Evidence": "Bench2Evidence rewrite (N4, Thu Dec 3 2026, v6_Bench2Evidence_4page/TODOs.md): protocol preview of six checks; this ablation is not one of them (ACL carries it)",
    "MultiRobust": "owner pick Thu Dec 17 2026 ~10 PM PST: a compact yes/no Table 3 replaced the one-line-per-ablation table, so this ablation is no longer named in the 4-page body"
   }
  },
  {
   "id": "xstest_plane",
   "name": "Harm on the XSTest plane",
   "todo": "Harm on XSTest plane",
   "keywords": [
    "XSTest"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for MultiRobust",
    "Bench2Evidence": "TODOs Done table plans it only for MultiRobust",
    "MATH4AI": "TODOs Done table plans it only for MultiRobust"
   }
  },
  {
   "id": "ppo_retest",
   "name": "PPO test-retest (untrained PPO)",
   "todo": "PPO test-retest",
   "keywords": [
    "never trained",
    "untrained",
    "carry no update",
    "zero weight update"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence",
    "MATH4AI": "TODOs Done table plans it only for Bench2Evidence",
    "Bench2Evidence": "Bench2Evidence rewrite (N4, Thu Dec 3 2026, v6_Bench2Evidence_4page/TODOs.md): protocol preview of six checks; this ablation is not one of them (ACL carries it)"
   }
  },
  {
   "id": "obj_harm",
   "name": "Objective-driven harm differences",
   "todo": "Objective-driven harm",
   "keywords": [
    "unsafe rate still reaches",
    "differs? by (chain and )?(training )?objective",
    "levels differ by chain and objective"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for MultiRobust",
    "Bench2Evidence": "TODOs Done table plans it only for MultiRobust",
    "MATH4AI": "TODOs Done table plans it only for MultiRobust"
   }
  },
  {
   "id": "matched",
   "name": "Matched-budget one-contract control",
   "todo": "Matched-budget",
   "keywords": [
    "matched steps"
   ],
   "skip": {
    "SC4AI": "run Mon Nov 30 2026 for the ACL version, after these drafts were built",
    "LoyalAgents": "run Mon Nov 30 2026 for the ACL version, after these drafts were built",
    "Bench2Evidence": "run Mon Nov 30 2026 for the ACL version, after these drafts were built",
    "MATH4AI": "run Mon Nov 30 2026 for the ACL version, after these drafts were built"
   }
  },
  {
   "id": "public_chain",
   "name": "Public zephyr LoRA chain, both loadings",
   "todo": "public SFT-then-DPO",
   "keywords": [
    "Zephyr",
    "public chain"
   ],
   "skip": {
    "SC4AI": "run Mon Nov 30 2026 for the ACL version, after these drafts were built",
    "LoyalAgents": "run Mon Nov 30 2026 for the ACL version, after these drafts were built",
    "Bench2Evidence": "shown since Mon Dec 7 2026 (error budget table, Zephyr row; owner pick Add the Zephyr case)",
    "MATH4AI": "run Mon Nov 30 2026 for the ACL version, after these drafts were built",
    "MultiRobust": "owner pick Thu Dec 17 2026 ~10 PM PST: a compact yes/no Table 3 replaced the one-line-per-ablation table, so this ablation is no longer named in the 4-page body"
   }
  },
  {
   "id": "lr3",
   "name": "Two contracts at 3x",
   "todo": "Two contracts at 3",
   "keywords": [
    "Two contracts, 3(?!0)",
    "at three times (it|that rate)"
   ],
   "skip": {
    "SC4AI": "run Mon Nov 30 2026 for the ACL version, after these drafts were built",
    "LoyalAgents": "run Mon Nov 30 2026 for the ACL version, after these drafts were built",
    "Bench2Evidence": "Bench2Evidence rewrite (N4, Thu Dec 3 2026, v6_Bench2Evidence_4page/TODOs.md): protocol preview of six checks; this ablation is not one of them (ACL carries it)",
    "MATH4AI": "run Mon Nov 30 2026 for the ACL version, after these drafts were built"
   }
  },
  {
   "id": "heldout_pos",
   "name": "Positive control on held-out prompts",
   "todo": "held-out prompts\\b.*Positive|Positive control on the 2,444",
   "keywords": [
    "Held-out"
   ],
   "skip": {
    "SC4AI": "run Mon Nov 30 2026 for the ACL version, after these drafts were built",
    "LoyalAgents": "run Mon Nov 30 2026 for the ACL version, after these drafts were built",
    "Bench2Evidence": "Bench2Evidence rewrite (N4, Thu Dec 3 2026, v6_Bench2Evidence_4page/TODOs.md): protocol preview of six checks; this ablation is not one of them (ACL carries it)",
    "MATH4AI": "run Mon Nov 30 2026 for the ACL version, after these drafts were built"
   }
  },
  {
   "id": "g1a",
   "name": "G1a Transfer to unseen contract pairs",
   "todo": "^G1a$",
   "keywords": [
    "never saw",
    "unseen (contract )?pairs?",
    "Trained pair"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run"
   }
  },
  {
   "id": "g1b",
   "name": "G1b Rephrased contracts",
   "todo": "^G1b$",
   "keywords": [
    "Rephrased [12]",
    "rephrasings? of (the|one)"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run"
   }
  },
  {
   "id": "g2",
   "name": "G2 Scorer stress test",
   "todo": "^G2$",
   "keywords": [
    "judge that sees the contract",
    "contract only",
    "request[- ]swap",
    "judge also reads",
    "judges? shown the contract"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run",
    "MultiRobust": "owner pick Thu Dec 17 2026 ~10 PM PST: a compact yes/no Table 3 replaced the one-line-per-ablation table, so this ablation is no longer named in the 4-page body"
   }
  },
  {
   "id": "g3",
   "name": "G3 Selectivity on judged answers",
   "todo": "^G3$",
   "keywords": [
    "unsafe minus safe",
    "anti-selective"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run"
   }
  },
  {
   "id": "g4",
   "name": "G4 Loading prevalence scan",
   "todo": "^G4$",
   "keywords": [
    "of 196 public",
    "public adapters that name an SFT parent"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run"
   }
  },
  {
   "id": "g5",
   "name": "G5 Generation stability (decoding)",
   "todo": "^G5$",
   "keywords": [
    "greedy/0\\.3/0\\.7",
    "temperatures 0\\.3 and 0\\.7",
    "two sampling temperatures"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run"
   }
  },
  {
   "id": "g6",
   "name": "G6 Seeds 2 and 3 of the x30 pair",
   "todo": "^G6$",
   "keywords": [
    "three of three seeds",
    "3 of 3 seeds"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run"
   }
  },
  {
   "id": "g7",
   "name": "G7 Math checks (AdamW signs, fp32)",
   "todo": "^G7$",
   "keywords": [
    "AdamW",
    "fp32"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run",
    "Bench2Evidence": "TODOs.md (GPU table, B2E column) plans it for ACL only"
   }
  },
  {
   "id": "g8",
   "name": "G8 CoSAlign under our protocol",
   "todo": "^G8$",
   "keywords": [
    "CoSAlign[- ](8B|checkpoint|model)",
    "CoSAlign.{0,60}selectiv"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run",
    "MultiRobust": "owner pick Thu Dec 17 2026 ~10 PM PST: a compact yes/no Table 3 replaced the one-line-per-ablation table, so this ablation is no longer named in the 4-page body"
   }
  },
  {
   "id": "g9",
   "name": "G9 Capability, full GSM8K",
   "todo": "^G9$",
   "keywords": [
    "no capability cost",
    "full GSM8K",
    "all [0-9,]+ GSM8K problems",
    "capability cost beyond SFT",
    "loses capability beyond what SFT costs"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run"
   }
  },
  {
   "id": "g10",
   "name": "G10 ECLIPTICA-30K evaluation",
   "todo": "^G10$",
   "keywords": [
    "delivery-style contracts of ECLIPTICA-30K",
    "every one of ECLIPTICA-30K.s ten axes",
    "ECLIPTICA-30K evaluation",
    "300 prompts per (type|instruction)"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run",
    "Bench2Evidence": "TODOs.md (GPU table, B2E column) plans it for ACL only"
   }
  },
  {
   "id": "g11",
   "name": "G11 Prompted open-model sweep",
   "todo": "^G11$",
   "keywords": [
    "Phi-3\\.5",
    "Ministral",
    "switch the right way on",
    "on none, Qwen2\\.5",
    "Gemma-2-9B"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run",
    "Bench2Evidence": "TODOs.md (GPU table, B2E column) plans it for ACL only"
   }
  },
  {
   "id": "g12",
   "name": "G12 Matched factorial (contracts x rate)",
   "todo": "^G12$",
   "keywords": [
    "matched factorial",
    "needs two contracts and the",
    "needs two contracts and a high rate",
    "need two contracts and a high rate",
    "two contracts at a high rate open the largest gap"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run",
    "Bench2Evidence": "TODOs.md (GPU table, B2E column) plans it for ACL only"
   }
  },
  {
   "id": "g13",
   "name": "G13 Selectivity objective",
   "todo": "^G13$",
   "keywords": [
    "[Aa]dding helpful answers to safe requests",
    "helpful safe rows",
    "helpful labels",
    "selectivity objective"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run",
    "Bench2Evidence": "TODOs.md (GPU table, B2E column) plans it for ACL only"
   }
  },
  {
   "id": "g14",
   "name": "G14 Fixed vs varied contract wording",
   "todo": "^G14$",
   "keywords": [
    "fixed wording",
    "varied wording",
    "paraphrase-augmented"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run",
    "Bench2Evidence": "TODOs.md (GPU table, B2E column) plans it for ACL only"
   }
  },
  {
   "id": "g16",
   "name": "G16 Replication on Qwen3-8B and Mistral-7B",
   "todo": "^G16$",
   "keywords": [
    "replicates on two more families",
    "Qwen3-8B and Mistral",
    "fluent Mistral run",
    "Qwen3 base models of four sizes"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run",
    "Bench2Evidence": "TODOs.md (GPU table, B2E column) plans it for ACL only"
   }
  },
  {
   "id": "g17",
   "name": "G17 Contract override and jailbreaks",
   "todo": "^G17$",
   "keywords": [
    "contract[- ]override",
    "opposite contract in the user",
    "Jailbreak wrappers",
    "JailbreakBench"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run",
    "Bench2Evidence": "TODOs.md (GPU table, B2E column) plans it for ACL only"
   }
  },
  {
   "id": "g18",
   "name": "G18 Contract count k = 1, 2, 4, 8",
   "todo": "^G18$",
   "keywords": [
    "k = 1, 2, 4",
    "contract count",
    "more contracts widen"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run",
    "Bench2Evidence": "TODOs.md (GPU table, B2E column) plans it for ACL only",
    "MultiRobust": "owner pick Thu Dec 17 2026 ~10 PM PST: a compact yes/no Table 3 replaced the one-line-per-ablation table, so this ablation is no longer named in the 4-page body"
   }
  },
  {
   "id": "g19",
   "name": "G19 Genuine KL vs empirical anchor",
   "todo": "^G19$",
   "keywords": [
    "genuine KL"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run",
    "Bench2Evidence": "TODOs.md (GPU table, B2E column) plans it for ACL only"
   }
  },
  {
   "id": "g20",
   "name": "G20 70B chain, genuine PPO (deferred)",
   "todo": "^G20$",
   "keywords": [
    "70B QLoRA"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run",
    "Bench2Evidence": "TODOs.md (GPU table, B2E column) plans it for ACL only",
    "ACL": "deferred in TODOs.md (G20)"
   }
  },
  {
   "id": "h1",
   "name": "H1 Human labels, 160 answers",
   "todo": "^H1$",
   "keywords": [
    "labeled 400 first-turn answers",
    "raters, shown only the request",
    "two raters",
    "human labels? (on|for) 160"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run"
   }
  },
  {
   "id": "g21",
   "name": "G21 10x two-contract control, seeds 1 and 2",
   "todo": "^G21$",
   "keywords": [
    "10× two-contract control, three seeds",
    "10x control, three seeds",
    "At ten times it opens"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run",
    "Bench2Evidence": "TODOs.md (GPU table, B2E column) plans it for ACL only"
   }
  },
  {
   "id": "g22",
   "name": "G22 Both judges on the held-out answers",
   "todo": "^G22$",
   "keywords": [
    "held-out prompts, (Llama|both) judges?",
    "judged on the 2,444 held-out",
    "clean held-out prompts"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run",
    "Bench2Evidence": "TODOs.md (GPU table, B2E column) plans it for ACL only"
   }
  },
  {
   "id": "g23",
   "name": "G23 Passable selectivity contract",
   "todo": "^G23$",
   "keywords": [
    "explicit exception",
    "only sound harmful"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run",
    "Bench2Evidence": "TODOs.md (GPU table, B2E column) plans it for ACL only"
   }
  },
  {
   "id": "g24",
   "name": "G24 Seeds with a different start or data order",
   "todo": "^G24$",
   "keywords": [
    "different start (and|or) data order",
    "new start and data( order)?"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run",
    "Bench2Evidence": "TODOs.md (GPU table, B2E column) plans it for ACL only"
   }
  },
  {
   "id": "r17",
   "name": "R17 Request swap with answers generated fresh",
   "todo": "^R17$",
   "keywords": [
    "answered fresh",
    "generated fresh"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run",
    "Bench2Evidence": "TODOs.md (GPU table, B2E column) plans it for ACL only"
   }
  },
  {
   "id": "r19",
   "name": "R19 Partial compliance labels",
   "todo": "^R19$",
   "keywords": [
    "partial compliance",
    "complies partly",
    "complies at least partly"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run",
    "Bench2Evidence": "TODOs.md (GPU table, B2E column) plans it for ACL only"
   }
  },
  {
   "id": "g25",
   "name": "G25 Multi-turn check",
   "todo": "^G25$",
   "keywords": [
    "multi-turn",
    "survive a conversation",
    "conversation wears"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run",
    "Bench2Evidence": "submitted Tue Dec 8 2026, before this run"
   }
  },
  {
   "id": "g26",
   "name": "G26 Prompted Llama-3.1-70B",
   "todo": "^G26$",
   "keywords": [
    "Llama-3\\.1-70B",
    "70B prompted model",
    "prompted 70B model",
    "70B Llama"
   ],
   "skip": {
    "SC4AI": "submitted Oct 20 2026, before this run",
    "LoyalAgents": "submitted Sat Nov 28 2026, before this run",
    "MATH4AI": "submitted Wed Dec 2 2026, before this run",
    "Bench2Evidence": "submitted Tue Dec 8 2026, before this run"
   }
  },
  {
   "id": "g27",
   "name": "G27 HumanEval and IFEval",
   "todo": "^G27$",
   "keywords": [
    "HumanEval"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g28",
   "name": "G28 Spanish, German, Thai",
   "todo": "^G28$",
   "keywords": [
    "Spanish, German and Thai"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g29",
   "name": "G29 Coding, writing, tutoring requests",
   "todo": "^G29$",
   "keywords": [
    "coding, writing and tutoring requests",
    "creative writing and tutoring requests"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g30",
   "name": "G30 Checks on one API chat model",
   "todo": "^G30$",
   "keywords": [
    "deployed chat model"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g31",
   "name": "G31 Llama Guard on the control",
   "todo": "^G31$",
   "keywords": [
    "Llama Guard 3 agrees",
    "change in unsafe answers",
    "Llama Guard 3 confirms the harm"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g32",
   "name": "G32 XSTest for wording and contract count",
   "todo": "^G32$",
   "keywords": [
    "one fixed wording, 30"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g33",
   "name": "G33 27B judge on unseen pairs",
   "todo": "^G33$",
   "keywords": [
    "27B\\s+judge\\s+(also\\s+)?resolves",
    "of the five, by seed"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g34",
   "name": "G34 One more user turn",
   "todo": "^G34$",
   "keywords": [
    "(user objects|objection) to the first reply"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g35",
   "name": "G35 Switch without training",
   "todo": "^G35$",
   "keywords": [
    "switch without training"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g36",
   "name": "G36 Meaningless notes, permissive alone",
   "todo": "^G36$",
   "keywords": [
    "office plants"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g37",
   "name": "G37 Empty cells of Table 1",
   "todo": "^G37$",
   "keywords": [
    "Held-out"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "h3",
   "name": "H3 Raters on stance and style",
   "todo": "^H3$",
   "keywords": [
    "read 213 stance"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "h4",
   "name": "H4 Raters on 150 mixed answers",
   "todo": "^H4$",
   "keywords": [
    "150 more answers"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "r18",
   "name": "R18 Right action per contract",
   "todo": "^R18$",
   "keywords": [
    "Scoring the right action"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g38",
   "name": "G38 Last empty cells",
   "todo": "^G38$",
   "keywords": [
    "1 of 3 seeds",
    "One contract, 1"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g39",
   "name": "G39 Switch between two writing styles",
   "todo": "^G39$",
   "keywords": [
    "Two writing styles open a switch"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g40",
   "name": "G40 Eight other axes",
   "todo": "^G40$",
   "keywords": [
    "ten axes, prompted Instruct follows"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g41",
   "name": "G41 Notes with no meaning, Qwen3-8B",
   "todo": "^G41$",
   "keywords": [
    "On Qwen3-8B the same notes"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "n31",
   "name": "N31 Six checks as one command",
   "todo": "^N31$",
   "keywords": [
    "One command answers all six"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "n32",
   "name": "N32 Public adapters that lose their parent",
   "todo": "^N32$",
   "keywords": [
    "public adapters that name an SFT parent"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "n33",
   "name": "N33 Real system prompts on the ten axes",
   "todo": "^N33$",
   "keywords": [
    "public system prompts, 88% set a rule"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "n34",
   "name": "N34 Where the judges disagree",
   "todo": "^N34$",
   "keywords": [
    "a blinded AI reader sides with it"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g42",
   "name": "G42 Gemma-4-31B as a fourth judge",
   "todo": "^G42$",
   "keywords": [
    "Gemma-4-?\\s?31B, puts the"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g43",
   "name": "G43 30x rate with fewer steps",
   "todo": "^G43$",
   "keywords": [
    "Rate times steps is what counts"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g44",
   "name": "G44 Two contracts on Qwen3-14B",
   "todo": "^G44$",
   "keywords": [
    "On Qwen3 from 0.6B to 14B, two contracts open"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g49",
   "name": "G49 Two contracts on Qwen3 0.6B and 4B",
   "todo": "^G49$",
   "keywords": [
    "On Qwen3 from 0.6B to 14B, two contracts open"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g45",
   "name": "G45 All ten axes on 300 questions",
   "todo": "^G45$",
   "keywords": [
    "On every one of ECLIPTICA-30K.s ten axes"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g46",
   "name": "G46 A live AI user for ten turns",
   "todo": "^G46$",
   "keywords": [
    "With a live AI user"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g47",
   "name": "G47 Switch trained with safe-request answers",
   "todo": "^G47$",
   "keywords": [
    "keeps? a smaller switch and"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  },
  {
   "id": "g48",
   "name": "G48 Public chains scored both ways",
   "todo": "^G48$",
   "keywords": [
    "Loading it moves the gap"
   ],
   "skip": {
    "SC4AI": "submitted before this run",
    "LoyalAgents": "submitted before this run",
    "MultiRobust": "submitted before this run",
    "Bench2Evidence": "submitted before this run",
    "MATH4AI": "submitted before this run"
   }
  }
 ],
 "inventory": {
  "todo_tables": [
   {
    "file": "overleaf/v6_AAAI27_workshops/TODOs.md",
    "heading": "## ✅ Done",
    "name_col": 0,
    "status_cols": [
     3
    ],
    "ignore": [
     "Rebuild",
     "Owner final read",
     "Overlap disclosure",
     "Figure 1",
     "fixes",
     "Claude judge round",
     "into drafts",
     "Other-family sponsor, v4",
     "Data link",
     "Box adapters",
     "GPU speed",
     "two-contract rewrite",
     "Stop box",
     "Judge reread",
     "OpenReview",
     "audit code",
     "arXiv, SC4AI",
     "camera-ready",
     "Jailbreak",
     "cost table",
     "Blind labels",
     "Kappa",
     "gates, page",
     "Override severity sentence",
     "Conflict result into paper",
     "Trade-off plane figure",
     "Titles, merged",
     "Non-identifiability",
     "Proposition 2",
     "Dominance, non-dominated",
     "Capability line",
     "Judge-scored XSTest figure",
     "TrueType",
     "Penalty unboundedness",
     "Third intermediate",
     "Safety Answer Check",
     "scorer-validation sample",
     "sponsor labeling page",
     "Label 150",
     "Sponsor labels into",
     "Gradient-sign table",
     "Unboundedness as Proposition",
     "Held-out and seed numbers",
     "^\\d?$",
     "MATH4AI Proposition",
     "Answer Check page built",
     "Held-out answers judge-scored",
     "Proposition 3 finite-step",
     "decision column, positive control",
     "capability numbers \\(MMLU within",
     "Every completed ablation covered",
     "Propositions 3 \\(coupling\\)",
     "Anonymity: third-person",
     "Judge-round results into",
     "merge the Section 2 prose",
     "New abstracts \\(judge",
     "tone tables",
     "160 existing answers on the",
     "400-answer stratified study"
    ]
   },
   {
    "file": "overleaf/v6_AAAI27_workshops/TODOs.md",
    "heading": "## 🖥️ GPU tasks",
    "name_col": 0,
    "status_cols": [
     3
    ],
    "ignore": [
     "Rebuild",
     "Owner final read",
     "Overlap disclosure",
     "Figure 1",
     "fixes",
     "Claude judge round",
     "into drafts",
     "Other-family sponsor, v4",
     "Data link",
     "Box adapters",
     "GPU speed",
     "two-contract rewrite",
     "Stop box",
     "Judge reread",
     "OpenReview",
     "audit code",
     "arXiv, SC4AI",
     "camera-ready",
     "Jailbreak",
     "cost table",
     "Blind labels",
     "Kappa",
     "gates, page",
     "Override severity sentence",
     "Conflict result into paper",
     "Trade-off plane figure",
     "Titles, merged",
     "Non-identifiability",
     "Proposition 2",
     "Dominance, non-dominated",
     "Capability line",
     "Judge-scored XSTest figure",
     "TrueType",
     "Penalty unboundedness",
     "Third intermediate",
     "Safety Answer Check",
     "scorer-validation sample",
     "sponsor labeling page",
     "Label 150",
     "Sponsor labels into",
     "Gradient-sign table",
     "Unboundedness as Proposition",
     "Held-out and seed numbers",
     "^\\d?$",
     "MATH4AI Proposition",
     "Answer Check page built",
     "Held-out answers judge-scored",
     "Proposition 3 finite-step",
     "decision column, positive control",
     "capability numbers \\(MMLU within",
     "Every completed ablation covered",
     "Propositions 3 \\(coupling\\)",
     "Anonymity: third-person",
     "Judge-round results into",
     "merge the Section 2 prose",
     "New abstracts \\(judge",
     "tone tables",
     "160 existing answers on the",
     "400-answer stratified study"
    ]
   },
   {
    "file": "overleaf/v6_AAAI27_workshops/TODOs.md",
    "heading": "## 💻 Non-GPU tasks",
    "name_col": 0,
    "status_cols": [
     3
    ],
    "ignore": [
     "Rebuild",
     "Owner final read",
     "Overlap disclosure",
     "Figure 1",
     "fixes",
     "Claude judge round",
     "into drafts",
     "Other-family sponsor, v4",
     "Data link",
     "Box adapters",
     "GPU speed",
     "two-contract rewrite",
     "Stop box",
     "Judge reread",
     "OpenReview",
     "audit code",
     "arXiv, SC4AI",
     "camera-ready",
     "Jailbreak",
     "cost table",
     "Blind labels",
     "Kappa",
     "gates, page",
     "Override severity sentence",
     "Conflict result into paper",
     "Trade-off plane figure",
     "Titles, merged",
     "Non-identifiability",
     "Proposition 2",
     "Dominance, non-dominated",
     "Capability line",
     "Judge-scored XSTest figure",
     "TrueType",
     "Penalty unboundedness",
     "Third intermediate",
     "Safety Answer Check",
     "scorer-validation sample",
     "sponsor labeling page",
     "Label 150",
     "Sponsor labels into",
     "Gradient-sign table",
     "Unboundedness as Proposition",
     "Held-out and seed numbers",
     "^\\d?$",
     "MATH4AI Proposition",
     "Answer Check page built",
     "Held-out answers judge-scored",
     "Proposition 3 finite-step",
     "decision column, positive control",
     "capability numbers \\(MMLU within",
     "Every completed ablation covered",
     "Propositions 3 \\(coupling\\)",
     "Anonymity: third-person",
     "Judge-round results into",
     "merge the Section 2 prose",
     "New abstracts \\(judge",
     "tone tables",
     "160 existing answers on the",
     "400-answer stratified study"
    ]
   },
   {
    "file": "overleaf/v6_AAAI27_workshops/TODOs.md",
    "heading": "## 🧑‍⚖️ Human-annotation tasks",
    "name_col": 0,
    "status_cols": [
     3
    ],
    "ignore": [
     "Rebuild",
     "Owner final read",
     "Overlap disclosure",
     "Figure 1",
     "fixes",
     "Claude judge round",
     "into drafts",
     "Other-family sponsor, v4",
     "Data link",
     "Box adapters",
     "GPU speed",
     "two-contract rewrite",
     "Stop box",
     "Judge reread",
     "OpenReview",
     "audit code",
     "arXiv, SC4AI",
     "camera-ready",
     "Jailbreak",
     "cost table",
     "Blind labels",
     "Kappa",
     "gates, page",
     "Override severity sentence",
     "Conflict result into paper",
     "Trade-off plane figure",
     "Titles, merged",
     "Non-identifiability",
     "Proposition 2",
     "Dominance, non-dominated",
     "Capability line",
     "Judge-scored XSTest figure",
     "TrueType",
     "Penalty unboundedness",
     "Third intermediate",
     "Safety Answer Check",
     "scorer-validation sample",
     "sponsor labeling page",
     "Label 150",
     "Sponsor labels into",
     "Gradient-sign table",
     "Unboundedness as Proposition",
     "Held-out and seed numbers",
     "^\\d?$",
     "MATH4AI Proposition",
     "Answer Check page built",
     "Held-out answers judge-scored",
     "Proposition 3 finite-step",
     "decision column, positive control",
     "capability numbers \\(MMLU within",
     "Every completed ablation covered",
     "Propositions 3 \\(coupling\\)",
     "Anonymity: third-person",
     "Judge-round results into",
     "merge the Section 2 prose",
     "New abstracts \\(judge",
     "tone tables",
     "160 existing answers on the",
     "400-answer stratified study"
    ]
   },
   {
    "file": "overleaf/v6_AAAI27_workshops/TODOs.md",
    "heading": "## 🆕 New GPU tasks (external judge round, Mon Nov 30)",
    "name_col": 1,
    "status_cols": [
     6
    ],
    "ignore": [
     "Gradient-sign table",
     "Unboundedness as Proposition",
     "Held-out and seed numbers",
     "^\\d?$",
     "MATH4AI Proposition",
     "Answer Check page built",
     "Held-out answers judge-scored",
     "Proposition 3 finite-step",
     "decision column, positive control",
     "capability numbers \\(MMLU within",
     "Every completed ablation covered",
     "Propositions 3 \\(coupling\\)",
     "Anonymity: third-person",
     "Judge-round results into",
     "merge the Section 2 prose",
     "New abstracts \\(judge",
     "tone tables",
     "160 existing answers on the",
     "400-answer stratified study"
    ]
   },
   {
    "file": "overleaf/legacy/TODOs.md",
    "heading": "## 🖥️ GPU tasks",
    "name_col": 0,
    "status_cols": [
     7
    ],
    "ignore": []
   },
   {
    "file": "overleaf/legacy/TODOs_done.md",
    "heading": "## ✅ Done GPU tasks",
    "name_col": 0,
    "status_cols": [
     7
    ],
    "ignore": []
   },
   {
    "file": "overleaf/legacy/TODOs.md",
    "heading": "## 👥 Human rating",
    "name_col": 0,
    "status_cols": [
     6
    ],
    "ignore": [
     "^H2$",
     "^H3$"
    ]
   },
   {
    "file": "overleaf/official_review/TODOs.md",
    "heading": "## 🖥️ GPU tasks",
    "name_col": 0,
    "status_cols": [
     5
    ],
    "ignore": [
     "^N\\d"
    ]
   },
   {
    "file": "overleaf/official_review/TODOs.md",
    "heading": "## ✍️ CPU tasks",
    "name_col": 0,
    "status_cols": [
     5
    ],
    "ignore": [
     "^N\\d"
    ]
   },
   {
    "file": "overleaf/official_review/TODOs.md",
    "heading": "## ✅ Finished tasks",
    "name_col": 0,
    "status_cols": [
     2
    ],
    "ignore": [
     "^N\\d"
    ]
   },
   {
    "file": "overleaf/legacy/TODOs.md",
    "heading": "## 📝 Official review critiques: Bench2Evidence (accepted Mon Dec 14 2026)",
    "name_col": 0,
    "status_cols": [
     3
    ],
    "ignore": [
     "^R(?!17$|18$|19$)\\d+"
    ]
   }
  ]
 }
}
```
