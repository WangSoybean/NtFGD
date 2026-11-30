# Differential expression & enrichment (worked example)

`1.deseq2_de_enrichment.R` is the script invoked by the NtFGD
Expression-module DE endpoint on the production server (DESeq2 v1.50.2,
R 4.5.2; Wald test, results filtered at FDR < 0.05 and |log2FC| > 1;
low-expression pre-filter counts ≥ 10 in ≥ 2 samples; GO/KEGG enrichment
via clusterProfiler; volcano/MA/PCA/heatmap figures via ggplot2 /
pheatmap / enrichplot).

Usage (same call as the web service):

```bash
Rscript 1.deseq2_de_enrichment.R <counts.txt> <coldata.txt> \
    <control_group> <treatment_group> <padj_cutoff> <log2fc_cutoff> \
    <output_dir> <gene2go.tsv> <gene2ko.tsv> <go2name.tsv> <ko2name.tsv>
```

## Worked example — PRJNA533932 (reproduces the manuscript claim)

`worked_example/` contains the full outputs of one production call:

* LibraryID 20190421 — *N. tabacum* K326 leaf, PEG 24 h vs CK 0 h,
  3 vs 3 biological replicates (Xu et al., J Plant Growth Regul
  39:1346–1358, doi:10.1007/s00344-020-10074-8).
* Inputs: `sample_counts.txt` (featureCounts matrix, ZY300 mapping),
  `sample_info.txt` (group sheet).
* Results: 28,487 testable genes → **1,258 DEGs (524 up / 734 down)**;
  `out/DEG_filtered.txt`, `DEG_up.txt`, `DEG_down.txt`,
  `normalized_counts.txt`, volcano/MA/PCA/correlation/top50-heatmap
  figures, and complete GO & KEGG enrichment tables/figures.
* Drought-response program reproduced: GO_UP — response to wounding
  (FE 4.68), oxylipin biosynthetic process (FE 16.2), linoleate
  13S-lipoxygenase activity (FE 28.0); GO_ALL — cellular response to
  water deprivation (FE 3.92), cellular response to abscisic acid
  stimulus (FE 3.05), abscisic acid-activated signaling pathway
  (FE 3.05).
