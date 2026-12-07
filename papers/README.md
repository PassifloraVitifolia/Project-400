# Papers

Source of every number we reproduce or cite. PDFs and table crops are kept locally only (`papers/pdf/`, `papers/tables/` are in `.gitignore`).

| Paper | Link | Local files | Target | Our result | Notebook | Status |
|---|---|---|---|---|---|---|
| RemoteCLIP (Liu et al., TGRS 2024) | [arXiv 2306.11029](https://arxiv.org/abs/2306.11029) | [pdf](pdf/2306.11029_remoteclip.pdf) · [Table III](tables/remoteclip_table3.png) | Table III, ViT-B-32, RESISC45: CLIP 60.92, RemoteCLIP 70.33 | 59.32 / 69.37 (18 templates) | `1a_01` | reproduced |
| CLIP (Radford et al., ICML 2021) | [arXiv 2103.00020](https://arxiv.org/abs/2103.00020) | [pdf](pdf/2103.00020_clip.pdf) · [Table 11](tables/clip_table11.png) | Table 11, ViT-B/32, RESISC45: 60.3 | 59.32 (18 templates) | `1a_01` | cross-check |

## Adding a paper
1. Save the PDF as `pdf/<arXiv id>_<short name>.pdf`.
2. Save a crop of the target table as `tables/<short name>_<table>.png`.
3. Add a row above; update "Our result" and "Status" when the notebook is done.
