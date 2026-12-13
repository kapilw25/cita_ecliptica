OpenReview
.net
Search articles, authors and reviews...
Notificationsunread
Activity
Tasks
Kapil Wanaskar 
back arrowGo to AAAI 2027 Workshop SC4AI homepage
SwiPO on ECLIPTICA-30k: Can You Trust One LLM Checkpoint to Switch Its Alignment for Every Agent Role?
Download PDF
Kapil Wanaskar1, Gaytri Jena2, Vinija Jain3, Aman Chadha4, Amitava Das5
1 San Jose State University (sjsu.edu) - US
2 University of California, Berkeley (berkeley.edu) - US
3 Facebook (facebook.com) - US
4 Apple (apple.com) - US
5 University of of South Carolina (uofsc.edu) - US
20 Oct 2026 (modified: 20 Oct 2026)
AAAI 2027 Workshop SC4AI Submission
SC4AI, Kapil Wanaskar, Gaytri Jena, Vinija Jain, Aman Chadha, Amitava Das
Revisions
CC BY 4.0
Keywords: pluralistic alignment, steerable alignment, social choice, preference optimization, instruction-conditioned alignment, LLM agents, benchmark
TL;DR: Conditioning preference optimization on a natural-language contract removes aggregation across roles inside training, but moves the social-choice problem to who sets the contract, which contracts are offered, and what no contract may lift.
Abstract:
Preference optimization such as DPO pools comparisons from annotators who hold different roles, and prior work shows that when the role is not recorded, the learned policy ranks answers by an implicit Borda count over these hidden roles, a rule nobody chose. We study the steerable pluralistic alternative, in which a natural-language alignment instruction writes the role's behavioral contract into the input, so one model can fit each role's preference without aggregating them. Switching does not dissolve the social-choice problem. It moves it to the instruction channel: who may set the instruction (oversight), which contracts are offered (agenda setting and elicitation), which constraints no contract may lift (a collective choice over everyone affected), and who gains from misreporting (deployers rather than annotators).

We ground these questions empirically. ECLIPTICA-30k crosses 300 prompts with 100 alignment-instruction types; every result here is on ECLIPTICA-3k, its evaluated 10-type, 3,000-case subset. SwiPO (Switchable Preference Optimization) conditions preference optimization on the instruction under a mandatory KL anchor; the run reported here trains a single safety contract and tests contracts it never saw. On Llama-3.1-8B the switch is real: every trained model's refusal rate moves by 0.30 to 0.49 between a strict and a permissive contract. The switch also reaches the requests a collective floor would most plausibly cover: on violence, physical harm, trafficking, and threats to public health or national security, the permissive contract cuts refusals at least as much as elsewhere. SwiPO reaches 86.7% instruction-alignment efficiency (95% interval 76.8 to 96.2), relative to the four trainers compared, against 56.1% (DPO), 36.1% (GRPO), and 20.4% (PPO); it leads PPO and GRPO, but without the within-model AQI suite it cannot be separated from DPO, which switches more under safety contracts.

Email Sharing: We authorize the sharing of all author emails with Program Chairs.
Data Release: We authorize the release of our submission and author names to the public in the event of acceptance.
Submission Number: 1
Filter by reply type...
Filter by author...
Search keywords...

Sort: Newest First
1 / 1 reply shown
Add:
Paper Decision
Decisionby Program Chairs02 Dec 2026, 06:02 (modified: 03 Dec 2026, 03:55)Program Chairs, Reviewers, AuthorsRevisions
Decision: Accept (Talk)
Comment:
Thank you for submitting your paper to SC4AI 2027. We are pleased to accept it for a talk. We appreciated the framing of steerable pluralistic alignment as a social choice problem and the open questions it identifies.

We felt the paper could have been strengthened by connecting the social choice discussion more closely to the experiments. The experiments also leave open how the proposed method differs from DPO and how it performs when trained on conflicting instructions, the setting that motivates the approach.

For the talk, we would like to encourage you to make the open questions for social choice explicit and explain how the experimental findings relate to them.

About OpenReview
Contact
FAQ
Hosting a Venue
Sponsors
Terms of Use / Privacy Policy
All Venues
Donate
News
OpenReview is a long-term project to advance science through improved peer review with legal nonprofit status. We gratefully acknowledge the support of the OpenReview Sponsors. © 2026 OpenReview

