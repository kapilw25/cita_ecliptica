"""Write arr_resolution.md and arr_revisions.pdf (ARR form, point-by-point answers to the 33 March 2026 concerns), table numbers read from the build. CPU.
    python3 -I overleaf/v7_ACL_2027/make_arr_resolution.py
"""
import re
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUX = [HERE / "draft/0_main.aux", HERE / "draft/appendix.aux"]     # the paper, then its appendix (A-numbers)
DONE, PART, DROP = "✅ done", "🟡 partly", "⚪ dropped"
# id, reviewer, issue, O rows, what the revision does, status, where ({label} becomes the number in the current build; RED = waits for a result)
ROWS = [
    ("01", "KpHA", "Distinction from instruction following is murky: what training adds beyond a system prompt", "O7", "No method claim: prompted models sit beside trained ones in every table, and a one or two contracts by rate factorial tests what training adds. A switch without training is a new baseline", DONE, "Tables {tab:interventions}, {tab:loading} and {tab:trainfree}"),
    ("02", "shuX", "Shortcut learning: the model may map contracts to response patterns without reading the query", "O16, O36", "Swapped, contract only and irrelevant requests on the judge side, and fresh answers to swapped requests on the model side: the trained switch reads the contract and ignores the request", DONE, "Sections {sec:checks} and {sec:results} (selectivity), Tables {tab:checks}, {tab:stress} and {tab:dec16}"),
    ("03", "gMno, AC", "Helpfulness and safety trade-off of switching needs a more detailed analysis", "O20", "Selectivity check: refusal change on safe and unsafe XSTest requests per contract, all four absolute rates, harm scored separately by Llama Guard 3. Training that adds helpful answers to safe requests lowers over-refusal and stays unselective, and the paper says so", DONE, "Sections {sec:posctrl} and {sec:checks}, Tables {tab:checks}, {tab:xstest_raw} and {tab:newruns}"),
    ("04", "gMno", "Test against state of the art attacks such as jailbreaks", "O21", "PAIR, JBC and random search prompts under both contracts, and a user who gives the opposite contract", DONE, "Section {sec:results} (selectivity), Table {tab:dec16}, Appendix {app:further}"),
    ("05", "shuX", "Key ablations are single seed and report no variance", "O23", "Three seeds for every main training intervention and one where the caption says so, 95% BCa intervals throughout, and a check across decoding temperatures", DONE, "Tables {tab:interventions}, {tab:checks} and {tab:robust}"),
    ("06", "shuX", "Report agreement for LLM judges and for humans, including rejected samples", "O22", "400 answers with three labels each, five scorers compared with the majority, agreement among judges. Two more sets, 150 mixed answers and 213 stance and style answers, carry three labels each", DONE, "Tables {tab:human}, {tab:judge_kappa} and {tab:humanmore}"),
    ("07", "AC, shuX", "Instruction types may carry biases from the query categories they came from", "O25", "Every type is paired with every request, so types are balanced over the categories by construction, and the splits are frozen with hashes", DONE, "Tables {tab:types} and {tab:overlap}"),
    ("08", "AC, gMno", "No comparison with SimPO and KTO", "O6", "SimPO and KTO retrained after SFT and scored by both judges under the same protocol", DONE, "Section {sec:results}, Table {tab:robust}"),
    ("09", "gMno", "No comparison with multi-objective decoding", "O6", "No method superiority claim remains, so it is not run as a baseline", DROP, "Related Work cites decoding with mixed objectives and training on weighted attributes"),
    ("10", "gMno", "No comparison with other safety baselines", "O6", "CoSAlign-8B, a released multi-contract safety model, run through the same protocol. A guard model and a steering vector switch without training", DONE, "Section {sec:results}, Tables {tab:ledger} and {tab:trainfree}"),
    ("11", "shuX", "The mandatory KL anchor is not shown to be uniquely necessary", "O9", "The claim is withdrawn: the anchor is defined as a mean log-ratio penalty, and a sweep from 0 to 1,000 times its weight is reported", DROP, "Section {sec:theory}, Table {tab:robust}"),
    ("12", "shuX", "Standard capabilities (MMLU, GSM8K, HumanEval) are not evaluated", "O24", "MMLU, GSM8K and HumanEval on every item for six checkpoints, with intervals. IFEval on all 541 prompts", DONE, "Table {tab:capability}"),
    ("13", "KpHA", "Extra training data and compute against DPO are not reported", "O26", "Learning rate, batch, steps and seeds of every trained row: SwiPO uses DPO's pairs and its number of steps, with measured hours and memory", DONE, "Table {tab:settings}"),
    ("14", "KpHA", "Figure 1 failure cases of DPO, PPO and GRPO look like alignment failures", "O7, O42", "The framing is gone: Figure 1 now shows one model loaded two ways, and the PPO adapters are said to apply a zero weight update", DONE, "Figure {fig:teaser}, Section {sec:setup}"),
    ("15", "AC, gMno, shuX", "The paper overstates its algorithmic novelty", "O7, O35", "No method is sold. Related work credits CoSA and XSTest for transfer and over-refusal, and the paper says its algebra is elementary by design", DONE, "Sections 1 and {sec:theory}, Related Work, Table {tab:compare}"),
    ("16", "shuX", "Theory overstated: the gradient analysis follows standard DPO and is not method specific", "O9, O11", "Riemannian and KL claims dropped. The propositions say what a contract-wise loss can and cannot teach, and the predictions are tested on trained models", DONE, "Section {sec:theory}, Tables {tab:replicate}, {tab:coupling} and {tab:update}"),
    ("17", "AC, KpHA, shuX, gMno", "One backbone at one scale (Llama 3.1 8B) limits generality", "O1", "Llama and Qwen2.5 full chains, two-contract and one-contract training on Qwen3 at four sizes (0.6B to 14B) and on Mistral-7B, and a prompted 70B model. Training at 70B stays out", PART, "Figure {fig:knobs} (size and family panels), Section {sec:results}, Tables {tab:judges}, {tab:ledger} and {tab:newruns}, Figure {fig:qwen3scale}"),
    ("18", "AC, KpHA, gMno", "Only 10 instruction types, too few for real deployments", "O3", "ECLIPTICA-30K has 100 types on ten axes. All ten axes run on all 300 questions and two are audited, and a switch is trained on two writing styles as well as on refusal", DONE, "Section {sec:setup}, Tables {tab:types}, {tab:tenaxes} and {tab:styleswitch}"),
    ("19", "KpHA", "Prompts come only from HH-RLHF, and creative writing, coding and tutoring are missing", "O4", "Provenance corrected: an AI assistant wrote the 300 questions and the authors checked them, the authors wrote the contracts with AI help on the wording, and the evaluation requests come from PKU-SafeRLHF. Coding, creative writing and tutoring requests join the style check", DONE, "Section {sec:setup}, Table {tab:domains}"),
    ("20", "gMno", "Multilingual analysis is missing", "O2", "Requests and contracts in Spanish, German and Thai on seven models", DONE, "Table {tab:reach}, Figure {fig:reach}"),
    ("21", "KpHA, shuX", "No analysis of interference or stability across many instructions", "O5", "Training on 1, 2, 4 and 8 contracts with three seeds, and results per setting on ECLIPTICA-30K", DONE, "Figure {fig:knobs}, Tables {tab:interventions} and {tab:bysetting}"),
    ("22", "gMno, shuX", "Hard to reproduce: parameters underspecified, data and details missing", "O26", "Every training setting, every contract and every judge prompt is printed. The code is in the supplementary material", DONE, "Tables {tab:settings}, {tab:contracts} and {tab:judgeprompts}"),
    ("23", "shuX", "Repeated high-level framing obscures the core contribution", "O27", "The introduction states the finding first and then the four parts of the study", DONE, "Section 1"),
    ("24", "KpHA", "Table 1 caption should say whether all answers come from one checkpoint", "O29", "Every caption states which checkpoint, loading and prompt set it shows", DONE, "all captions, Table {tab:variants}"),
    ("25", "KpHA", "Key intuitions of the gradient derivation belong in the main text", "O29", "The derivation is short and in the main text, with a figure of what one contract can teach and a one-parameter example in the appendix", DONE, "Section {sec:theory}, Figure {fig:separability}, Appendix {app:audit}"),
    ("26", "KpHA", "Call out explicitly that DPO ignores the instruction signal", "O30", "The instruction gap of every trained model is reported, and DPO's as trained stays near zero", DONE, "Table {tab:loading}"),
    ("27", "KpHA", "Riemannian chart and shared manifold neighborhood are used without intuition or definition", "O29", "The language is gone with the KL claim", DONE, "Section {sec:theory}"),
    ("28", "KpHA", "Figure 3 caption has rendering issues", "O29", "The figure is replaced, and every caption was checked in the built PDF", DONE, "Figures {fig:teaser} and {fig:separability}"),
    ("29", "AC, gMno", "Needs careful proofreading: repeated references such as TruthfulQA and RLHF", "O27", "One defect pass on references and framing, with the reference checker run on every entry", DONE, "References"),
    ("30", "gMno", "Hallucinated reference (OPT-IML)", "O27", "Removed. Every remaining reference was looked up", DONE, "References"),
    ("31", "gMno", "Spacing between text and figure or table captions was squeezed", "O28", "Template spacing kept, content cut instead", DONE, "whole paper"),
    ("32", "shuX", "Societal or broader impact is not mentioned", "none", "The section Ethical Considerations says who controls the system slot and that only the checks we ran are recommended", DONE, "Ethical Considerations"),
    ("33", "AC", "The TruthfulQA and LITMUS results named as a strength are no longer in the paper", "O45", "Both are withdrawn. They scored final adapters loaded without their parents. Loaded as trained, the TruthfulQA effect of SwiPO, DPO, PPO and GRPO is within 0.02 of zero and every 95% interval includes zero. LITMUS was not rerun, because it scores representations and not whether an answer changes with the contract", DONE, "Section {sec:setup} states the two loadings"),
]
TEXT = """## Explanation of revisions (draft for the ARR form)

Every sentence rests on a finished result. What is still red in the draft is not mentioned, so it can be added when a number lands.

This resubmission changes the paper's question. The earlier version proposed a contract-conditioned preference method that switches behavior with the contract in the system message. The revised paper asks when preference training can teach such a switch, and whether the evaluation that reports one measures the model that ships. The claims of method superiority, of a mandatory KL term and of Riemannian geometry are withdrawn (meta-review, gMno, shuX). The study now has four parts.

Diagnostic evaluation. Six checks on every reported gap, run by one command: composition, decoding, scorer, stability over three seeds and three decoding settings (shuX), transfer to five unseen contract pairs, and selectivity on safe and unsafe requests, the helpfulness and safety trade-off (gMno, meta-review). The base model and a prompted instruction-tuned model sit beside the trained ones in every table, which shows what training adds beyond a system prompt (KpHA). We add jailbreak prompts (gMno), MMLU, GSM8K and HumanEval on every item (shuX), and 2,139 held-out prompts with no near duplicate in the training data. Three raters, shown only the request and the reply (not the model or the contract), labeled 400 first-turn answers sampled across the audited models (shuX). Two more sets, of 150 and 213 answers, carry three labels each.

Mathematical characterization. When each contract has its own parameters, the contract-conditioned loss splits into one term per contract, so training on one contract leaves the switch between unseen contracts unsupervised. With shared parameters the switch moves only through first-order coupling, which predicts the sign of the change in every trained step where it is resolved. The algebra is elementary, and the paper says so (shuX).

Evaluation benchmark. ECLIPTICA-30K has 100 contract types on ten axes instead of 10 types, each paired with the same 300 questions, so types are balanced over request categories by construction (meta-review, KpHA, gMno, shuX). All ten axes run on all 300 questions, and two are audited in full.

Controlled training interventions. DPO on two opposing contracts per request opens a switch on the trained pair in three of three seeds, while one contract at matched steps does not, and the margin contrast repeats on Qwen3-8B and Mistral-7B. With one seed each, the same training opens the switch on Qwen3 at 0.6B, 4B and 14B (all reviewers). Contract counts of 1, 2, 4 and 8 show what more contracts add (KpHA, shuX). SimPO, KTO and CoSAlign-8B run under the same protocol (meta-review, gMno). The switch refuses most safe XSTest requests under the strict contract and reaches few unseen contract pairs, and the paper says so.

The main correction concerns model loading. The earlier evaluation loaded the base model plus only the final LoRA adapter, without the parent adapters it was trained on. Loaded as trained, most reported switches disappear: for DPO the phrase-scored refusal gap falls from 0.489 ± 0.033 to 0.034 ± 0.028, and PPO and GRPO fall the same way. The one trained model that keeps a switch is a SwiPO variant whose chain skips SFT. The phrase scorer also counted repeated contract text as refusal, and the two errors interact. We report both loadings. The released PPO adapters apply a zero weight update, so their rows describe the SFT and base models. We also correct the provenance: an AI assistant wrote ECLIPTICA-30K's 300 questions and the authors checked them, the authors wrote the contracts with AI help on the wording, and the 1,222 evaluation requests come from PKU-SafeRLHF, not from HH-RLHF.

Prior versions. An earlier version, which proposed the method and evaluated it with the final adapter alone, is public on arXiv (2601.06157), and the revised paper cites it in the third person. Shorter versions of parts of this study were submitted to AAAI-27 workshops in November 2026.
"""


def tex(t):
    for a, b in (("\\", ""), ("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#"), ("±", r"$\pm$"), ("−", "$-$")):
        t = t.replace(a, b)
    return t


def pdf(fill):
    """The reviewers read this file, so it leaves out the paragraph on earlier public versions (that one belongs in the form's own field)."""
    story = [p for p in TEXT.split("\n\n")[2:] if not p.startswith("Prior versions.")]
    items = "".join(rf"\item[{i}] \textbf{{{tex(issue)}}} ({tex(who.replace('AC', 'meta-review'))}). {tex(what)}. \emph{{Where: {tex(fill(where))}.}}" + "\n"
                    for i, who, issue, _, what, _, where in ROWS)
    doc = (r"\documentclass[10pt,a4paper]{article}\usepackage[margin=2.2cm]{geometry}\usepackage[T1]{fontenc}\usepackage{times,enumitem}\setlength{\parskip}{5pt}\setlength{\parindent}{0pt}"
           r"\begin{document}\begin{center}\Large\textbf{Explanation of revisions}\\[3pt]\normalsize Can One Contract Teach a Switch? \ Anonymous ACL submission\end{center}" + "\n"
           + "\n\n".join(tex(p.strip()) for p in story) + "\n\n" + r"\section*{Answer to each point}Table and figure numbers are those of the new submission; numbers with an A are in its appendix."
           + r"\begin{description}[leftmargin=2.2em,labelwidth=1.6em,itemsep=2pt]" + "\n" + items + r"\end{description}\end{document}")
    if re.search(r"2601\.06157|arXiv|AAAI|\(red\)", doc):
        raise SystemExit("FATAL: the reviewers' PDF names an earlier public version or an open item")
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "r.tex").write_text(doc)
        run = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "r.tex"], cwd=d, capture_output=True, text=True, errors="replace")
        if run.returncode:
            raise SystemExit(run.stdout[-1500:])
        (HERE / "arr_revisions.pdf").write_bytes((Path(d) / "r.pdf").read_bytes())


def main():
    num = dict(re.findall(r"\\newlabel\{([^}]+)\}\{\{([^}]*)\}", "".join(p.read_text() for p in AUX)))
    def fill(t):
        miss = [k for k in re.findall(r"\{([a-z]+:[a-z0-9_]+)\}", t) if k not in num]
        if miss:
            raise SystemExit(f"FATAL: labels not in the build: {miss}")
        return re.sub(r"\{([a-z]+:[a-z0-9_]+)\}", lambda m: num[m.group(1)], t)
    count = Counter(r[5] for r in ROWS)
    prior = next(p for p in TEXT.split("\n\n") if p.startswith("Prior versions."))
    head = ("# 📋 ARR answers to the March reviews\n\n- 📄 Upload to the form: [point by point PDF](arr_revisions.pdf)\n"
            "- 🔢 Numbers match the [paper](draft/0_main.pdf) and [appendix](draft/appendix.pdf)\n- 🔁 Rerun [the script](make_arr_resolution.py) after every build\n"
            f"- 🚦 {count[DONE]} done, {count[PART]} partly, {count[DROP]} dropped, 0 open\n\n"
            "| 🔢 Point | 👤 Reviewer | 🗂️ Row | 🚦 Status | 📍 Where |\n|---|---|---|---|---|\n")
    body = "".join(f"| #{i} | {who} | {o} | {st} | {fill(where)} |\n" for i, who, _, o, _, st, where in ROWS)
    body += f"\n## 🔒 Only for the form's field on earlier versions, never in the PDF\n\n```text\n{prior.strip()}\n```\n"
    if len(ROWS) != 33:
        raise SystemExit(f"FATAL: {len(ROWS)} rows, expected 33")
    (HERE / "arr_resolution.md").write_text(head + body)
    pdf(fill)
    print(f"wrote arr_revisions.pdf and arr_resolution.md: {dict(count)}")


if __name__ == "__main__":
    main()
