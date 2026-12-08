# Baseline Protocol

Rules for adding a baseline (a model, a score or a method) to this repo, and the criteria for saying it has been reproduced.

## 1. Reproduce or cite?
- **Reproduce** what our experiments are built on: the VLMs, scores and naming strategies we run ourselves.
- **Cite** results we only compare against, if the paper used a protocol comparable to ours (same dataset, split type, metric and backbone). Name the source table in the results file.
- If the protocols differ, the numbers are not compared directly: the method is either reproduced or left out.

## 2. Before running, write down
1. **Target:** paper, table, model and backbone, dataset, metric and number. Example: RemoteCLIP Table III, ViT-B/32, RESISC45, top-1 = 70.33. Record it in `papers/README.md`, with the PDF and a crop of the table (see that file).
2. **Protocol:** split, preprocessing, prompts, class names and metric definition. Take them from the paper first, then from the official code. If neither states something, choose a default and record it.
3. **Data:** use the paper's split if it is given; otherwise use a stratified split with a fixed seed, saved under `data/splits/`.
4. **Tolerance:** decide it before the run. For accuracy, about ±2 standard errors, with SE = sqrt(p(1 − p) / N) (about ±1.2 points for p ≈ 0.7 and N = 6,300). The ranking between the compared models must also match.

## 3. Bias checks
- **Leakage:** check whether the test images are in the model's training data, and record the result.
- **Class balance:** report macro accuracy when the classes are unbalanced.
- **No test peeking:** all exploration and choices (rules, scores, thresholds, temperatures, hyperparameters such as CSLS k) are made on the development split `train` (used as development set; nothing is trained). Each B step's frozen claims are confirmed once on `val`. `test` is used only for the final evaluation (see FINDINGS P5).
- **Same inputs for all:** the same split, prompts and class names for every compared method.
- **Metric code:** use scikit-learn where possible; otherwise test the code on a toy example with a known answer.
- **Order:** embeddings, labels and predictions must share the same image order (always load data through `data/`).

## 4. "Reproduced" criteria
A baseline counts as reproduced when all three hold:
1. The number is within the tolerance set in 2.4.
2. A visual sanity check passes (e.g. the per-class plot is plausible; random guessing gives about 1/K).
3. Every difference from the paper is written in `FINDINGS.md`.

If the number is outside the tolerance, the gap is investigated (protocol differences first) before the baseline is used.

## 5. Comparing in our setting
- **Naive baseline:** CLIP + mean embedding + MSP of the mean embedding, with the threshold chosen on `val`.
- A full baseline = VLM + naming + confidence. A method fills only the parts it proposes; missing parts are filled with the naive defaults, the same for every method.
- Change one part at a time relative to the naive baseline (one-factor-at-a-time); do not run every combination.
- Mark in result tables which parts are the method's own and which are naive defaults.

## 6. Literature anchors
- Every B step names its **literature anchor** in `ROADMAP.md`: the published comparison we reproduce or extend, what that paper found, and what we add.
- Every component (score, aggregation rule, split rule, metric, competitor) comes from a paper and is cited.
- Anything that does not come from a paper is marked **own variant** in the notebook, the results table and `FINDINGS.md`, and is only added on top of a published base.
- Results taken from another setting (e.g. a model-ensemble finding applied to images in a cluster) are stated as our inference, not as the paper's result.
- Preprints and workshop papers are cited as such; claims not verified in the full text are checked before citing.

## 7. Where things go
- Code: `methods/` (VLMs, prompts), `scores/` (confidence scores), `eval/metrics.py` (metrics), `data/` (loaders and splits).
- One notebook per baseline or analysis step; numbers go to `results/*.csv`; observations go to `FINDINGS.md`.
