# Roadmap

`[x]` done · `[ ]` to do

## Approach
The project has three parts:
- **A — Components:** the building blocks, grouped by type (1a–2c). Only the components needed by the analysis are built; other results are cited from the literature (see `BASELINES.md`).
- **B — Analysis:** a few questions, each ending with a design rule for the method. Every step starts from the naive baseline and changes one part.
- **C — Method (ENS 492):** a cluster-level naming and rejection method that targets the weaknesses found in B. Frozen until ENS 492.

**A and B are built together:** A starts minimal. When a B step needs a component, it is added to A with the tag `(needed by Bx)`.

## Shared protocol
- **Data:** RESISC45 with our stratified split `data/splits/resisc45_seed0.csv` (420 / 140 / 140 images per class).
- **Backbone:** ViT-B-32 wherever available.
- **Prompts:** `SINGLE` and `CLIP_RESISC45` (`methods/prompts.py`).
- **Tuning:** thresholds and hyperparameters are chosen on `val` only, never on `test`.
- **Naive baseline:** CLIP + mean embedding + MSP (see `BASELINES.md`).
- **Clusters are given:** we never run clustering. Clusters are built from ground-truth labels; the question is how to combine their images.

## 0 — Setup
- [x] Environment and model loading (`00_model_check`)
- [x] Shared code: `data/resisc45.py`, `methods/vlm.py`, `methods/prompts.py`, `eval/metrics.py`
- [x] `FINDINGS.md`, `BASELINES.md`

## A — Components
Types: **1a** image VLMs · **1b** pixel VLMs · **2a** image-level scores · **2b** cluster naming · **2c** cluster naming + rejection.

- **1a — Image VLMs**
  - [x] CLIP, RemoteCLIP: RemoteCLIP Table III reproduced on RESISC45 (`1a_01`)
  - [ ] One more RS VLM (GeoRSCLIP / SkyCLIP / GRAFT) (needed by B4, optional)
- **1b — Pixel VLMs**
  - [ ] SegEarth-OV, SkySense-O (optional, ENS 492)
- **2a — Image-level scores** (in `scores/`)
  - [x] MSP (needed by B0, B1; inline in `B0_setup`)
  - [ ] Max cosine, margin (needed by B1 robustness check, B2)
  - [ ] Energy: checked on a toy example (needed by B2)
  - [ ] MCM, NegLabel: checked against the official code on a small input (needed by B2)
- **2b — Cluster naming**
  - [x] Mean embedding (needed by B0, B1; inline in `B0_setup`)
  - [ ] Majority vote + vote share as score (needed by B1; vote share from SCD, Han et al. 2304.02364, Eq. 2)
  - [ ] Confidence + margin voting, no confident vote → UNMAPPED (competitor candidate for B1; 2608.02469)
- **2c — Cluster naming + rejection**
  - [ ] Literature watch: no native method found so far (the project gap)

## B — Analysis
Each step answers one question and gives one design rule for C. Order: literature check → experiment (with one competitor of the same level, on our data) → design rule. Notebooks: `B<step>_<topic>.ipynb`.

### B0 — Setup for all steps
- [x] Split rule: hierarchy from the 8 Million-AID top-level groups (our own class assignment; `cloud` is its own group). Hard = a sibling stays known, easy = whole groups unknown
- [x] Known/unknown class splits: 10 of 45 classes unknown, 5 hard + 5 easy seeds; `data/splits/resisc45_openset.csv`
- [x] Ground-truth clusters: pure, n = 1, 5, 10, 20, 50, 20 per class and size; `data/splits/resisc45_clusters.csv` (impure clusters in B3)
- [x] AUROC and FPR95 in `eval/metrics.py`; naming accuracy inline (AURC added when needed)
- [x] Naive baseline on all splits and sizes, with class-level diagnostics (`B0_setup`, FINDINGS F4–F10)

### B1 — Combining a cluster's images
- **Needs from A:** MSP, max cosine, margin; mean embedding, majority vote.
- **Literature check (done, Dec 7):** no paper compares combination rules for rejecting a whole cluster. Closest: SCD and ClusterMine name clusters by vote but never reject; 2608.02469 rejects clusters with no confident vote, but without CLIP and without comparing rules; HOoD and CADet test groups but need labelled reference images.
- **Competitor:** confidence + margin voting (2608.02469), to be confirmed.
- **Question:** which way of combining the images of a given cluster best separates known from unknown clusters and names known clusters correctly?
- **Experiment:** the score is fixed (MSP) and only the combination changes:
  - mean embedding → MSP
  - mean of the image MSPs
  - vote share of the majority name
  - competitor
  
  Pure clusters with n = 1, 5, 10, 20, 50. Repeated with max cosine and margin: the ranking of the combinations should not change.
- **Metrics:** AUROC and FPR95 (threshold-free, so no rejection rule is needed yet); naming accuracy on known clusters.
- **Distinguishes:** whether averaging removes noise (AUROC rises with n), or whether the disagreement between members carries the signal (vote share wins).
- **Design rule:** how the method should combine a cluster's images, and the cluster size it needs.

### B2 — Near-OOD
- **Needs from A:** max cosine, margin, energy, MCM, NegLabel.
- **Literature check:** is this question already answered? If yes, cite it and shorten the step.
- **Competitor:** one method of this level, run on our data (chosen after the literature check).
- **Question:** why does rejection fail when a similar ("sibling") class stays in the vocabulary?
- **Experiment:** best setting of B1 on the easy vs. hard splits; where the unrejected unknown clusters are mapped; relative score (MSP) vs. absolute score (max cosine) vs. margin.
- **Distinguishes:** whether the problem lies in the embedding space (the images are really close) or in the scoring (softmax hides absolute similarity).
- **Design rule:** a better score, or extra information beyond the embedding.

### B2.5 — Second dataset
- [ ] Confirm the main findings of B1–B2 on a second dataset (candidate: AID, after a leakage check)

### B3 — Impure clusters
- **Needs from A:** the aggregations of B1.
- **Literature check:** is this question already answered? If yes, cite it and shorten the step.
- **Competitor:** one method of this level, run on our data (chosen after the literature check).
- **Question:** how do naming and confidence degrade when clusters are mixed?
- **Experiment:** purity 100 / 80 / 60%; the three aggregations of B1; naming accuracy and AUROC.
- **Distinguishes:** whether the mean embedding drifts to a wrong but confident name while voting stays robust, and whether confidence drops with impurity.
- **Design rule:** whether a robust aggregation is needed, and whether impure clusters should also be UNMAPPED.

### B4 — Prompt and backbone
- **Needs from A:** both prompt sets; optionally one more RS VLM.
- **Literature check:** is this question already answered? If yes, cite it and shorten the step.
- **Competitor:** one method of this level, run on our data (chosen after the literature check).
- **Question:** does confidence depend on the prompt set and on the VLM?
- **Experiment:** best setting of B1–B3 with `SINGLE` vs. `CLIP_RESISC45` and CLIP vs. RemoteCLIP; agreement across prompts as a score.
- **Distinguishes:** whether confident errors change with the prompt while correct answers stay stable, and whether better naming (RemoteCLIP) also means better rejection.
- **Design rule:** candidate signal (prompt agreement) and choice of backbone.

## C — Method (ENS 492)
Frozen until ENS 492: no tasks here yet.

**Notes from B** (one line per design rule, added when a B step is done):
- B0 (observation, not yet a rule): some names attract many unknown clusters (`terrace`, `parking lot`); the method may need per-name calibration (F10).

## Adding a new paper
1. Read it: weights, output type, reported numbers and protocol, training data (leakage check).
2. Place it in a component type (1a–2c) and decide whether to reproduce or cite it (`BASELINES.md`).
3. Add it only if it answers a B question or is a needed baseline for C.

## Findings
See `FINDINGS.md`.
