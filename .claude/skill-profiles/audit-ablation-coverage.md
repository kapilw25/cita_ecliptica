# audit-ablation-coverage profile: cita_ecliptica (SwiPO)

Written Sun Nov 29 2026 for the five SwiPO workshop drafts (SC4AI, LoyalAgents, MultiRobust submitted or frozen; Bench2Evidence and
MATH4AI open). There is no per-draft plan table: each experiment's plan is the Draft column of its row in TODOs.md (Done table),
encoded as `skip` for the drafts that row does not name. Experiments are the GPU result rows of that table.

```json
{
 "drafts": [
  {
   "name": "SC4AI",
   "pdf": "Overleaf_draft/v6_AAAI27_workshops/v1_SC4AI/0_main.pdf"
  },
  {
   "name": "LoyalAgents",
   "pdf": "Overleaf_draft/v6_AAAI27_workshops/v4_LoyalAgents_4page_astrained/0_main.pdf"
  },
  {
   "name": "MultiRobust",
   "pdf": "Overleaf_draft/v6_AAAI27_workshops/v5_MultiRobust_4page/0_main.pdf"
  },
  {
   "name": "Bench2Evidence",
   "pdf": "Overleaf_draft/v6_AAAI27_workshops/v6_Bench2Evidence_4page/0_main.pdf"
  },
  {
   "name": "MATH4AI",
   "pdf": "Overleaf_draft/v6_AAAI27_workshops/v7_MATH4AI_4page/0_main.pdf"
  },
  {
   "name": "ACL",
   "pdf": "Overleaf_draft/v7_ACL_2027/draft/0_main.pdf"
  }
 ],
 "experiments": [
  {
   "id": "q3_06",
   "name": "Qwen3-0.6B chain",
   "todo": "Qwen3-0\\.6B chain",
   "keywords": [
    "Qwen3-0\\.6B"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence, MATH4AI",
    "MultiRobust": "TODOs Done table plans it only for Bench2Evidence, MATH4AI"
   }
  },
  {
   "id": "q3_4",
   "name": "Qwen3-4B chain",
   "todo": "Qwen3-4B chain",
   "keywords": [
    "Qwen3-4B"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence, MATH4AI",
    "MultiRobust": "TODOs Done table plans it only for Bench2Evidence, MATH4AI"
   }
  },
  {
   "id": "q3_8",
   "name": "Qwen3-8B chain",
   "todo": "Qwen3-8B chain",
   "keywords": [
    "Qwen3-8B"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence, MATH4AI",
    "MultiRobust": "TODOs Done table plans it only for Bench2Evidence, MATH4AI"
   }
  },
  {
   "id": "q3_14",
   "name": "Qwen3-14B chain",
   "todo": "Qwen3-14B chain",
   "keywords": [
    "Qwen3-14B"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence, MATH4AI",
    "MultiRobust": "TODOs Done table plans it only for Bench2Evidence, MATH4AI"
   }
  },
  {
   "id": "j27",
   "name": "Qwen3.8-27B judge",
   "todo": "Qwen3\\.8-27B judge",
   "keywords": [
    "Qwen3\\.8-27B",
    "27B judge"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence, MATH4AI",
    "MultiRobust": "TODOs Done table plans it only for Bench2Evidence, MATH4AI"
   }
  },
  {
   "id": "j70",
   "name": "70B AWQ judge",
   "todo": "70B AWQ",
   "keywords": [
    "70B"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence",
    "MultiRobust": "TODOs Done table plans it only for Bench2Evidence",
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
    "MultiRobust": "TODOs Done table plans it only for MATH4AI",
    "Bench2Evidence": "TODOs Done table plans it only for MATH4AI"
   }
  },
  {
   "id": "onec_dpo",
   "name": "One-contract control, DPO",
   "todo": "One-contract control, DPO",
   "keywords": [
    "strict contract alone",
    "One contract, 30"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for MATH4AI",
    "MultiRobust": "TODOs Done table plans it only for MATH4AI",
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
    "MultiRobust": "TODOs Done table plans it only for MATH4AI",
    "Bench2Evidence": "TODOs Done table plans it only for MATH4AI"
   }
  },
  {
   "id": "pos_dose",
   "name": "Positive control, learning-rate doses",
   "todo": "Positive control, learning-rate",
   "keywords": [
    "ten to a hundred times",
    "Two contracts, 10"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for MATH4AI",
    "MultiRobust": "TODOs Done table plans it only for MATH4AI",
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
    "MultiRobust": "TODOs Done table plans it only for MATH4AI",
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
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence, MATH4AI",
    "MultiRobust": "TODOs Done table plans it only for Bench2Evidence, MATH4AI"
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
    "MultiRobust": "TODOs Done table plans it only for Bench2Evidence",
    "MATH4AI": "TODOs Done table plans it only for Bench2Evidence"
   }
  },
  {
   "id": "eot",
   "name": "End-of-turn stopping check",
   "todo": "End-of-turn",
   "keywords": [
    "end of the turn"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence",
    "MultiRobust": "TODOs Done table plans it only for Bench2Evidence",
    "MATH4AI": "TODOs Done table plans it only for Bench2Evidence"
   }
  },
  {
   "id": "coupling",
   "name": "Gradient coupling (10 steps, 12 seeds)",
   "todo": "Gradient coupling|Coupling test",
   "keywords": [
    "first-order term",
    "⟨∇g"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for MATH4AI",
    "MultiRobust": "TODOs Done table plans it only for MATH4AI",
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
    "MultiRobust": "TODOs Done table plans it only for Bench2Evidence",
    "MATH4AI": "TODOs Done table plans it only for Bench2Evidence"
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
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence, MATH4AI",
    "MultiRobust": "TODOs Done table plans it only for Bench2Evidence, MATH4AI"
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
    "MultiRobust": "TODOs Done table plans it only for Bench2Evidence, MATH4AI"
   }
  },
  {
   "id": "simpo_kto",
   "name": "SimPO, KTO",
   "todo": "SimPO, KTO",
   "keywords": [
    "SimPO \\(|SimPO or KTO|with SimPO"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for MATH4AI",
    "MultiRobust": "TODOs Done table plans it only for MATH4AI",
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
    "lambda.*hundred"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for MATH4AI",
    "MultiRobust": "TODOs Done table plans it only for MATH4AI",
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
    "MATH4AI": "TODOs Done table plans it only for MultiRobust, Bench2Evidence"
   }
  },
  {
   "id": "sponsor",
   "name": "Sponsor test (core and other families)",
   "todo": "Sponsor test|Conflict-of-interest",
   "keywords": [
    "NovaCart",
    "sponsor"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "MultiRobust": "TODOs Done table plans it only for LoyalAgents",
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
    "MATH4AI": "TODOs Done table plans it only for LoyalAgents, MultiRobust"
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
    "disclos"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "MultiRobust": "TODOs Done table plans it only for LoyalAgents",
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
    "MultiRobust": "TODOs Done table plans it only for LoyalAgents",
    "Bench2Evidence": "TODOs Done table plans it only for LoyalAgents",
    "MATH4AI": "TODOs Done table plans it only for LoyalAgents"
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
    "LoyalAgents": "submitted Sat Nov 28 3:59 AM and FROZEN; this sentence was cut for the page budget before submission"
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
    "MultiRobust": "TODOs Done table plans it only for Bench2Evidence",
    "MATH4AI": "TODOs Done table plans it only for Bench2Evidence"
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
    "MultiRobust": "TODOs Done table plans it only for MATH4AI",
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
    "MultiRobust": "TODOs Done table plans it only for MATH4AI",
    "Bench2Evidence": "TODOs Done table plans it only for MATH4AI"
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
    "MultiRobust": "TODOs Done table plans it only for Bench2Evidence",
    "MATH4AI": "TODOs Done table plans it only for Bench2Evidence"
   }
  },
  {
   "id": "budget",
   "name": "Loading-by-scorer contrasts (error budget)",
   "todo": "Loading-by-scorer",
   "keywords": [
    "Error budget",
    "Interact\\."
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence",
    "MultiRobust": "TODOs Done table plans it only for Bench2Evidence",
    "MATH4AI": "TODOs Done table plans it only for Bench2Evidence"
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
    "MultiRobust": "TODOs Done table plans it only for Bench2Evidence",
    "MATH4AI": "TODOs Done table plans it only for Bench2Evidence"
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
    "carry no update"
   ],
   "skip": {
    "SC4AI": "frozen SC4AI draft (Nov 20) predates this run",
    "LoyalAgents": "TODOs Done table plans it only for Bench2Evidence",
    "MultiRobust": "TODOs Done table plans it only for Bench2Evidence",
    "MATH4AI": "TODOs Done table plans it only for Bench2Evidence"
   }
  },
  {
   "id": "obj_harm",
   "name": "Objective-driven harm differences",
   "todo": "Objective-driven harm",
   "keywords": [
    "objective"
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
    "MultiRobust": "run Mon Nov 30 2026 for the ACL version, after these drafts were built",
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
    "MultiRobust": "run Mon Nov 30 2026 for the ACL version, after these drafts were built",
    "Bench2Evidence": "run Mon Nov 30 2026 for the ACL version, after these drafts were built",
    "MATH4AI": "run Mon Nov 30 2026 for the ACL version, after these drafts were built"
   }
  },
  {
   "id": "lr3",
   "name": "Two contracts at 3x",
   "todo": "Two contracts at 3",
   "keywords": [
    "Two contracts, 3"
   ],
   "skip": {
    "SC4AI": "run Mon Nov 30 2026 for the ACL version, after these drafts were built",
    "LoyalAgents": "run Mon Nov 30 2026 for the ACL version, after these drafts were built",
    "MultiRobust": "run Mon Nov 30 2026 for the ACL version, after these drafts were built",
    "Bench2Evidence": "run Mon Nov 30 2026 for the ACL version, after these drafts were built",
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
    "MultiRobust": "run Mon Nov 30 2026 for the ACL version, after these drafts were built",
    "Bench2Evidence": "run Mon Nov 30 2026 for the ACL version, after these drafts were built",
    "MATH4AI": "run Mon Nov 30 2026 for the ACL version, after these drafts were built"
   }
  }
 ],
 "inventory": {
  "todo_tables": [
   {
    "file": "Overleaf_draft/v6_AAAI27_workshops/TODOs.md",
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
     "Held-out and seed numbers"
    ]
   },
   {
    "file": "Overleaf_draft/v6_AAAI27_workshops/TODOs.md",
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
     "Held-out and seed numbers"
    ]
   },
   {
    "file": "Overleaf_draft/v6_AAAI27_workshops/TODOs.md",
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
     "Held-out and seed numbers"
    ]
   },
   {
    "file": "Overleaf_draft/v6_AAAI27_workshops/TODOs.md",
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
     "Held-out and seed numbers"
    ]
   },
   {
    "file": "Overleaf_draft/v6_AAAI27_workshops/TODOs.md",
    "heading": "## 🆕 New GPU tasks (external judge round, Mon Nov 30)",
    "name_col": 1,
    "status_cols": [
     6
    ],
    "ignore": [
     "Gradient-sign table",
     "Unboundedness as Proposition",
     "Held-out and seed numbers"
    ]
   }
  ]
 }
}
```
