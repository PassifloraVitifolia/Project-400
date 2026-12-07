# Findings

One entry per finding: what we observed, the evidence (notebook + numbers), and what it means for the benchmark. Newest entries at the bottom.

## 1a — CLIP-like VLMs

### F1. Prompt choice changes the CLIP vs. RemoteCLIP gap
- **Observation:** With the single template `"a satellite photo of {}."`, CLIP drops 6.7 points compared to the 18-template ensemble, while RemoteCLIP changes by only 0.8.
- **Evidence:** `1a_01`, RESISC45 test (6,300 images):

  | Model | Single template | 18 templates | Paper |
  |---|---|---|---|
  | CLIP ViT-B-32 | 52.65 | 59.32 | 60.92 |
  | RemoteCLIP ViT-B-32 | 68.54 | 69.37 | 70.33 |

- **Meaning:** The single template exaggerates RemoteCLIP's gain over CLIP (16 vs. 10 points). The benchmark fixes the prompt set for all models and reports both settings.

### F2. RemoteCLIP's stated protocol likely does not match its numbers
- **Observation:** The paper says "standard template-based prompting, e.g., 'a satellite photo of {class name}.'" Only the 18-template ensemble reproduces its CLIP number.
- **Evidence:** F1 table. The "e.g." suggests the stated template may be one of several.
- **Meaning:** Consistent with ensemble prompting, but cannot be confirmed without the authors' evaluation code.

### F3. RemoteCLIP is not better on every class
- **Observation:** CLIP is clearly better on golf course, mobile home park, sea ice, airport, stadium, island, and railway station. CLIP almost fails on medium residential (~4%) and terrace (~1%). Terrace, wetland, and palace are hard for both.
- **Evidence:** `1a_01`, section 3.3 (per-class plot, 18 templates).
- **Meaning:** A single accuracy number hides class-level differences. The benchmark reports per-class results.

## B0 — Naive baseline (CLIP / RemoteCLIP + mean embedding + MSP)
Setting for all entries: RESISC45 test split, 18-template prompts, 10 of 45 classes unknown (5 hard + 5 easy splits from the Million-AID hierarchy, `data/splits/resisc45_openset.csv`), pure ground-truth clusters (20 per class and size, `data/splits/resisc45_clusters.csv`). Numbers are means over 13 hard + 13 easy seeds, n = 1, 2, 5, 10, 20, 50, 140 (updated 8 Dec; the first 5-seed run gave the same conclusions with slightly better numbers). Notebook: `B0_setup`.

### F4. Hard splits are clearly harder than easy splits
- **Observation:** Keeping a sibling name in the vocabulary lowers AUROC and raises FPR95 for both models.
- **Evidence:** `B0_setup` 4.1, n = 10:

  | Model | Split | AUROC | FPR95 | Naming acc |
  |---|---|---|---|---|
  | CLIP | easy | 0.908 | 0.435 | 0.808 |
  | CLIP | hard | 0.799 | 0.775 | 0.814 |
  | RemoteCLIP | easy | 0.860 | 0.552 | 0.906 |
  | RemoteCLIP | hard | 0.822 | 0.666 | 0.906 |

- **Meaning:** The hierarchy-based split rule produces the intended difficulty. Hard splits are the main test case for the method.

### F5. Averaging helps up to about 5–10 images, then plateaus; FPR95 on hard splits stays high
- **Observation:** AUROC rises strongly from n = 1 to n = 5 and only slightly afterwards (CLIP hard: 0.694 → 0.730 (n = 2) → 0.784 (n = 5) → 0.810 (n = 50) → 0.813 (n = 140)). On hard splits FPR95 does not improve beyond n = 5 (CLIP 0.76–0.80, RemoteCLIP 0.65–0.69); at n = 140 it is even slightly worse.
- **Evidence:** `B0_setup` 4.1, plots over n = 1, 2, 5, 10, 20, 50, 140.
- **Meaning:** The mean embedding removes image noise, but larger clusters do not fix confident mix-ups with sibling classes. At a usable threshold most hard unknown clusters are still accepted. This is the weakness B1 and B2 target.

### F6. Better naming does not mean better rejection
- **Observation:** RemoteCLIP names known clusters much better (0.906 vs. 0.808 at n = 10, easy) and is more confident overall (mean image MSP 0.729 vs. 0.554). Its AUROC is lower than CLIP's on easy splits (0.860 vs. 0.908) and slightly higher on hard splits (0.822 vs. 0.799).
- **Evidence:** `B0_setup` 1.1 and 4.1.
- **Meaning:** Naming accuracy (argmax on known clusters) and rejection (score ranking of known vs. unknown) measure different things and must be reported separately. Whether the backbone helps rejection is a B4 question.

### F7. On hard splits, unknown clusters are mostly mistaken for sibling classes
- **Observation:** 72% (CLIP) and 55% (RemoteCLIP) of unknown clusters get a name from their own hierarchy group.
- **Evidence:** `B0_setup` 4.2 (table and group heatmaps), n = 10.
- **Meaning:** The confusions are the semantically expected ones. Near-OOD failure comes from close classes, not from random errors.

### F8. The land-use hierarchy is not the same as visual similarity
- **Observation (heatmap numbers from the first 5-seed run):** On easy splits, unknown clusters escape to visually similar classes of other groups: cloud → unutilized (0.70 CLIP, 0.75 RemoteCLIP), agriculture → public service (0.47, CLIP), industrial → transportation (0.84, CLIP), unutilized → agriculture (0.75, RemoteCLIP). On hard splits, RemoteCLIP sends unknown industrial clusters to agriculture (0.95): at class level these are industrial classes going to `terrace` (13-seed run: storage tank 95%, thermal power station 69% of their clusters), see F10.
- **Evidence:** `B0_setup` 4.2 heatmaps; class-level names and a visual check in 4.3.
- **Sanity check:** with all 45 names in the vocabulary most unknown classes get their own name (accuracy 1.0 for most classes), so the mix-ups are model behaviour, not a label bug. Exceptions match F3 (CLIP: medium residential, terrace, chaparral ≈ 0).
- **Meaning:** "Easy" means no land-use sibling remains, not that no look-alike remains. Easy splits are easier (F4) but not trivially easy. A split rule based on visual similarity would be a useful cross-check.

### F9. For CLIP, MSP separates known from unknown better than max cosine
- **Observation:** Unknown clusters lose much MSP but little max cosine (CLIP easy: MSP 0.639 → 0.268, max cosine 0.363 → 0.329). All CLIP image–text cosines lie in a narrow band (about 0.30–0.37). RemoteCLIP shows a larger max cosine gap (0.348 → 0.309) and keeps a high MSP on unknown clusters (0.493).
- **Evidence:** `B0_setup` 4.2 table, n = 10.
- **Meaning:** Our hypothesis that "MSP hides an absolute drop in similarity" does not hold for CLIP: the absolute similarity barely moves, and the useful signal is the relative gap that softmax amplifies. For RemoteCLIP max cosine may work better. The choice of score is tested in B2.

### F10. Some class names act as "attractors" for unknown clusters
- **Observation:** A few known names collect unknown clusters from many unrelated classes. RemoteCLIP: `terrace` is the top name for mountain (easy: 0.80 of its clusters, MSP 0.77), snowberg, thermal power station, desert, lake, dense residential, storage tank, palace, industrial area, church, chaparral and airplane. CLIP: `terrace` (palace, stadium, church), `parking lot` and `mobile home park` play the same role. RemoteCLIP itself names terrace clusters correctly only 5% of the time (n = 10, all 45 names).
- **Evidence:** `B0_setup` 4.3 (class-level table, n = 10) and its visual check.
- **Visual check:** thermal power station and terrace are semantically unrelated (industrial site vs. farmed slopes), but both look like regular, organized structures. Terrace images are also highly varied (curved strips, colours from green to yellow to brown), which may let them match many textured scenes.
- **Meaning:** Besides sibling mix-ups (F7), a second failure type exists: names whose text embedding lies close to many images (known in retrieval as hubness). A per-name correction of the score could help; to be examined in B2.

## B1 — Combining a cluster's images
Setting: as B0; rules R1–R8 (`ROADMAP.md`), competitor = gated cluster voting (AnimalCLEF 2026). AUROC per split; comparisons are paired over the 13 splits (Wilcoxon signed-rank, Holm correction within each model × setting × n). Notebook: `B1_aggregation`; numbers in `results/b1_metrics.csv`, `results/b1_competitor.csv`.

### F11. Averaging per-image scores beats the mean embedding (B0)
- **Observation:** R4 (mean of image entropies) is significantly better than R8 (B0) on CLIP easy, RemoteCLIP easy and RemoteCLIP hard at every n ≥ 2. At n = 10: AUROC 0.957 vs. 0.908 (CLIP easy, 12/13 splits), 0.922 vs. 0.860 (RemoteCLIP easy, 13/13), 0.861 vs. 0.822 (RemoteCLIP hard, 13/13). FPR95 drops from 0.435 to 0.308, 0.552 to 0.316 and 0.666 to 0.521.
- **Evidence:** `B1_aggregation` 4.1, 4.2.
- **Meaning:** a training-free change of the combination rule removes about a third of the falsely accepted unknown clusters on these settings.

### F12. Both the aggregation and the score type matter (2 × 2 design)
- **Observation:** with the score fixed, averaging per-image scores beats scoring the mean distribution (R1 − R2, R4 − R3: +0.015 to +0.039 at n = 10, significant on easy splits; the gap grows with n). With the aggregation fixed, entropy beats MSP (R4 − R1, R3 − R2: +0.024 to +0.045, significant on easy splits and RemoteCLIP hard; largest at small n).
- **Evidence:** `B1_aggregation` 4.3.
- **Meaning:** R4's advantage is part B1 (how to combine) and part B2 (which score). The score part is passed on to B2.

### F13. Disagreement and voting are poor reject scores here (contrary to the literature's intuition)
- **Observation:** R5 (disagreement, the ensemble-based idea behind COOkeD) and R6 (vote share, as in SCD / ClusterMine / AnimalCLEF) are significantly worse than B0 in every panel and at every n (n = 10: R5 −0.11 to −0.40, R6 −0.06 to −0.13). R5 has AUROC < 0.5 on 6/13 CLIP easy splits. R2 (max of the mean distribution) equals B0 within ±0.02.
- **Evidence:** `B1_aggregation` 3.2 histograms, 4.1, 4.2.
- **Meaning:** in COOkeD several models look at one image; here one model looks at different images, and known clusters also disagree often (CLIP is only 59% correct per image). Our hypothesis: hub names (F10) collect unknown images, so unknown clusters appear to agree. To be tested in B2.

### F14. "Most confident image" rules get worse with cluster size
- **Observation:** R7a (max MSP) and R7c (top-10% mean) are significantly worse than B0, and the gap grows with n (RemoteCLIP hard R7a: −0.04 at n = 2, −0.17 at n = 140).
- **Evidence:** `B1_aggregation` 4.1, 4.2.
- **Meaning:** the larger the cluster, the more likely it contains one confidently wrong image; the maximum cannot be used for rejection.

### F15. The published cluster-voting competitor does not beat the baseline; no rule fixes CLIP hard
- **Observation:** gated voting with label-free thresholds is below B0 on 51/52 splits at n = 10 (e.g. RemoteCLIP easy 0.837 vs. 0.860); with oracle thresholds chosen on test labels it reaches about B0 (0.868) and stays below R4 (0.922). On CLIP hard all rules and the competitor lie between 0.77 and 0.80 with no significant gain over B0.
- **Evidence:** `B1_aggregation` 4.4, 4.2.
- **Meaning:** aggregation is not the bottleneck for near-OOD with CLIP; the sibling problem must be addressed by the score (B2).

## Protocol

### P1. Classification splits are under-reported
- **Observation:** CLIP reports RESISC45 split sizes (3,150 train / 25,200 test) but not the exact images. RemoteCLIP does not report its classification split at all. The `timm/resisc45` test split is not stratified (115–169 images per class).
- **Evidence:** CLIP paper Table 9; RemoteCLIP Section IV; `1a_01` section 1.2.
- **Meaning:** We use and publish our own stratified split (`data/splits/resisc45_seed0.csv`, seed 0).
### P2. Easy splits are limited by the hierarchy
- **Observation:** Easy splits remove whole Million-AID groups that add up to 10 classes. Only 13 such combinations exist. `cloud` (its own group) is unknown in 4 of 5 easy splits; `transportation` (13 classes) is never unknown in an easy split.
- **Evidence:** `B0_setup`, section 2.2.
- **Meaning:** Easy results may be slightly optimistic, because cloud images match no class name. Kept as is; reported together with the results.

### P3. FPR95 depends strongly on which classes are unknown
- **Observation:** On easy splits the standard deviation of FPR95 over seeds is large (CLIP: error bars span roughly 0.1–0.6 at n ≥ 10), much larger than for AUROC.
- **Evidence:** `B0_setup` 4.1 plots.
- **Meaning:** Single-split FPR95 numbers are unreliable. We always report mean and spread over the 5 seeds, and per-seed results when comparing methods.

### P4. Large clusters share images
- **Observation:** each class has 140 test images; for n ≥ 50 its 20 clusters overlap strongly, and n = 140 gives one cluster per class (45 clusters per split).
- **Evidence:** `B0_setup` 3.1.
- **Meaning:** results at n ≥ 50 are less independent; main conclusions are read at n = 5–20. Using the train split for evaluation (zero-shot, nothing is trained) would allow more independent clusters; kept as an option.
