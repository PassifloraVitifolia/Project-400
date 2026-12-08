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
- **Data roles (8 Dec, FINDINGS P5):** `train` (420 per class) = development set: all exploration and choices (nothing is trained; zero-shot); `val` (140 per class) = confirmation, used once per B step for the frozen claims; `test` (140 per class) = locked until the final evaluation. Earlier B0–B2 results on test are exploratory only (`*_test` files).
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
  - [x] Entropy, max cosine, margin, energy, MCM with tuned τ (inline in `B2_scores`)
  - [x] Hubness correction, CSLS-style (own adaptation, inline in `B2_scores`)
  - [x] NegLabel with paper settings + RS prompt variant (inline in `B2_scores`; not yet checked against the official code)
  - [-] CLIPN: skipped (trained method; ViSTA-RS uses it as an RS baseline, cited only)
- **2b — Cluster naming**
  - [x] Mean embedding (needed by B0, B1; inline in `B0_setup`)
  - [ ] Majority vote + vote share as score (needed by B1; vote share from SCD, Han et al. 2304.02364, Eq. 2)
  - [ ] Confidence + margin voting, no confident vote → UNMAPPED (competitor candidate for B1; 2608.02469)
- **2c — Cluster naming + rejection**
  - [ ] Literature watch: no native method found so far (the project gap)

## B — Analysis
Each step answers one question and gives one design rule for C. Order: literature check → literature anchor (which published comparison we reproduce or extend, and what we add) → experiment (with one competitor of the same level, on our data) → design rule. Research reports are kept locally in `research/` (not in git). Notebooks: `B<step>_<topic>.ipynb`.

### B0 — Setup for all steps
- [ ] Re-run on train (development) and val (confirmation) after the protocol fix (P5)
- [x] Split rule: hierarchy from the 8 Million-AID top-level groups (our own class assignment; `cloud` is its own group). Hard = a sibling stays known, easy = whole groups unknown
- [x] Known/unknown class splits: 10 of 45 classes unknown, 13 hard + 13 easy seeds (easy = all 13 possible group combinations; 13 paired seeds allow significance tests); `data/splits/resisc45_openset.csv`
- [x] Ground-truth clusters: pure, n = 1, 2, 5, 10, 20, 50, 140, 20 per class and size (1 per class for n = 140); `data/splits/resisc45_clusters.csv` (impure clusters in B3)
- [x] AUROC, FPR95 and OSCR in `eval/metrics.py`; naming accuracy inline (AURC added when needed)
- [x] Naive baseline on all splits and sizes, with class-level diagnostics (`B0_setup`, FINDINGS F4–F10)

### B1 — Combining a cluster's images (explored on test, Dec 8; re-run on train + confirm on val pending, P5)
- **Needs from A:** MSP, max cosine, margin; mean embedding, majority vote.
- **Literature check (done, Dec 7):** no paper compares combination rules for rejecting a whole cluster. Closest: SCD and ClusterMine name clusters by vote but never reject; 2608.02469 rejects clusters with no confident vote, but without CLIP and without comparing rules; HOoD and CADet test groups but need labelled reference images.
- **Literature anchor:** COOkeD (Humblot-Renaux et al., ICCVW 2025): MSP of averaged probabilities vs. entropy vs. average of individual MSPs, across models (averaging MSPs is worst). Gated cluster voting of the AnimalCLEF 2026 pipeline (arXiv 2608.02469). Majority-vote naming of SCD (arXiv 2304.02364) and ClusterMine (WACV 2026). Detection vs. sample size curves of Failing Loudly (NeurIPS 2019). We add: the comparison moved from models to images in a cluster, vote share as a reject score, median/weighted prototypes (TraNFS), sweep over n.
- **Competitor:** confidence + margin voting (2608.02469), to be confirmed.
- **Question:** which way of combining the images of a given cluster best separates known from unknown clusters and names known clusters correctly?
- **Experiment:** per-image probabilities p_i are fixed (MSP / MCM); only the combination into one cluster score changes (p̄ = mean of p_i inside one cluster, H = entropy):
  - R1 mean of image MSPs (COOkeD)
  - R2 max p̄ (deep ensembles, COOkeD; own variant per cluster)
  - R3 −H(p̄) (Ovadia 2019, Depeweg 2018; own variant)
  - R4 −mean H(p_i) (Depeweg 2018; own variant)
  - R5 −[H(p̄) − mean H(p_i)], disagreement (BALD / Depeweg; own variant)
  - R6 vote share of the majority name (SCD, ClusterMine, AnimalCLEF)
  - R7 max / median / top-10% mean of image MSPs (medical slice-to-patient aggregation)
  - R8 mean embedding → MSP = B0 naive baseline (IJB-C AvePool, MCM; own variant)
  - competitor: confidence + margin gated voting (AnimalCLEF 2026), thresholds from `val` known clusters only

  Pure clusters with n = 1, 2, 5, 10, 20, 50, 140; 13 hard + 13 easy splits, same clusters for every rule (paired). Robustness: repeated with max cosine instead of MSP.
- **Metrics:** AUROC, FPR95, OSCR (naming + rejection together) and naming accuracy on known clusters; paired Wilcoxon over seeds with Holm correction; flag AUROC < 0.5.
- **Distinguishes:** whether averaging removes noise (AUROC rises with n), or whether the disagreement between members carries the signal (vote share wins).
- **Design rule:** how the method should combine a cluster's images, and the cluster size it needs.

### B2 — Near-OOD and the choice of score
- **Status (8 Dec):** done on RESISC45 train (`B2_scores`, F16, F17); confirmation on AID (`Summary`) and val pending. Outcome: H1 partly (max cosine > MSP also for CLIP easy), H2 mixed (fails on CLIP, helps RemoteCLIP easy), H3 effect confirmed but not its mechanism, H4 mostly rejected.
- **Needs from A:** MSP, entropy, max cosine, margin, energy (from the image–name cosines); hubness correction; NegLabel; CLIPN (if weights fit).
- **Literature check (two rounds, Dec 7):** no RS study compares zero-shot scores on near-OOD; ViSTA-RS uses CLIPN and CLIPScope as RS baselines (image level, trained method).
- **Literature anchor:** MCM (Ming et al., NeurIPS 2022): softmax-scaled MSP vs. max cosine on the hard ImageNet-10/20 split. Level vs. sharpness (De la Jara et al., arXiv 2607.26582, preprint). NegLabel (Jiang et al., ICLR 2024); COOkeD reports NegLabel < MCM on satellite images. Hubness: CSLS (ICLR 2018), QB-Norm (CVPR 2022), prediction-level hubness in CLIP (EMNLP 2026). We add: RS sibling-controlled splits, cluster level (B1 rule), RemoteCLIP, hubness correction for classification (own adaptation).
- **Competitors:** NegLabel (zero-shot, extra WordNet names); CLIPN (trained "no" encoder; only as external reference if its backbone differs).
- **Question:** why does rejection fail when a sibling class stays in the vocabulary, and which score works best?
- **Fixed:** B1 rule (score each image, average over the cluster); n = 1 also reported for comparison with image-level papers. Same 13 + 13 splits and clusters; paired Wilcoxon + Holm.
- **Scores:**
  - MSP (= MCM, τ = 0.01), entropy, max cosine ("level"), margin (top1 − top2), energy (log-sum-exp of 100 · cosines)
  - hubness-corrected cosines (CSLS-style, own adaptation)
  - NegLabel
  - CLIPN (external reference)
- **Hypotheses (written before the experiment):**
  - H1: max cosine beats MSP for RemoteCLIP but not for CLIP (F9, level vs. sharpness).
  - H2: NegLabel does not help on RS, especially on hard splits (COOkeD).
  - H3: hubness correction reduces unknown clusters mapped to hub names (F10) and raises AUROC.
  - H4: on hard splits, unknown images are genuinely close to the sibling name (embedding problem), so no score closes the gap.
- **Diagnosis:** for unknown clusters on hard splits, compare their similarity to the sibling name with that of known clusters of the sibling class (H4); hub mapping rate before and after correction (H3).
- **Design rule:** which score the method uses, and whether information beyond the image–name similarity is needed.

### B2.5 — Second dataset
- [x] Dataset chosen: AID (30 classes, 10,000 images; `AID_setup`, own group mapping, 9 unknown classes per split)
- [ ] Run the frozen B0–B2 methods on AID and check the findings (`Summary` section 7)
- [ ] Leakage check: is AID in RemoteCLIP's training data?

### B3 — Impure clusters
- **Needs from A:** the aggregations of B1.
- **Literature check (first round, Dec 7):** no GCD/open-world paper reports naming or novelty detection vs. injected impurity.
- **Literature anchor:** TraNFS (Liang et al., CVPR 2022): mean vs. geometric median vs. weighted prototypes under symmetric, paired and outlier contamination (0–60%). VisDiff (Dunlap et al., CVPR 2024): purity sweep for naming image sets. We add: given RS clusters at 100/80/60% purity, majority vote as competitor, effect on cluster-level AUROC/FPR95, sibling vs. random contaminants.
- **Competitor:** one method of this level, run on our data (chosen after the literature check).
- **Question:** how do naming and confidence degrade when clusters are mixed?
- **Experiment:** purity 100 / 80 / 60%; the three aggregations of B1; naming accuracy and AUROC.
- **Distinguishes:** whether the mean embedding drifts to a wrong but confident name while voting stays robust, and whether confidence drops with impurity.
- **Design rule:** whether a robust aggregation is needed, and whether impure clusters should also be UNMAPPED.

### B4 — Prompt and backbone
- **Needs from A:** both prompt sets; optionally one more RS VLM.
- **Literature check (first round, Dec 7):** RS VLM papers report zero-shot accuracy only; no confidence/OOD comparison across RS VLMs found. No peer-reviewed paper uses prompt disagreement as an OOD score.
- **Literature anchor:** Vaze et al. (ICLR 2022): closed-set accuracy vs. AUROC correlation (ρ = 0.95); Miller et al. (arXiv 2403.16528) for VLMs. Ming & Li (IJCV 2024): adaptation changes the best OOD score. Reference accuracies: RS-TransCLIP (arXiv 2409.00698). We add: the test at cluster level on RS (B0 already shows RemoteCLIP names better without rejecting better); prompt disagreement as a score (own variant of MCM/TAG prompt ensembling).
- **Competitor:** one method of this level, run on our data (chosen after the literature check).
- **Question:** does confidence depend on the prompt set and on the VLM?
- **Experiment:** best setting of B1–B3 with `SINGLE` vs. `CLIP_RESISC45` and CLIP vs. RemoteCLIP; agreement across prompts as a score.
- **Distinguishes:** whether confident errors change with the prompt while correct answers stay stable, and whether better naming (RemoteCLIP) also means better rejection.
- **Design rule:** candidate signal (prompt agreement) and choice of backbone.

## C — Method (ENS 492)
Frozen until ENS 492: no tasks here yet.

**Notes from B** (one line per design rule, added when a B step is done):
- B0 (observation, not yet a rule): some names attract many unknown clusters (`terrace`, `parking lot`); the method may need per-name calibration (F10).
- B1 (provisional, from the test-split exploration; to be confirmed on train/val): score each image, then average (entropy-based, R4); do not use voting or disagreement alone as the reject score; the sibling (near-OOD) problem is not solved by aggregation and must be handled by the score (B2).
- B2 (RESISC45 train, to be confirmed): score each image with max cosine, correct the level of each name (CSLS now, per-name calibration as the direction; F17), average over the cluster; check what negative labels cover before using them on RS (F16).

## Adding a new paper
1. Read it: weights, output type, reported numbers and protocol, training data (leakage check).
2. Place it in a component type (1a–2c) and decide whether to reproduce or cite it (`BASELINES.md`).
3. Add it only if it answers a B question or is a needed baseline for C.

## Findings
See `FINDINGS.md`.
