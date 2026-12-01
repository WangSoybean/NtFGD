# Changelog

## v1.02 — 2026-11-28 (manuscript revision 2 release; cited as "release v1.02")

- Gene-ID conversion documentation reconciled with the manuscript: the
  Methods now describe the jcvi-anchored + LAST-fallback two-tier
  pipeline that actually produced the released tables; the previous
  "manuscript wording differs" note is removed
  (`gene_id_conversion/README.md`, `docs/workflows.md` §3).
- Added `gene_id_conversion/audit/`: independent conversion audit script
  (`audit_conversion.py`) plus the committed truth set — the 100 sampled
  pairs (seed 11), query/target FASTAs and per-pair BLASTP outputs
  behind the audit sentences in the Methods.
- Added `differential_expression/`: the production DE/enrichment script
  (`1.deseq2_de_enrichment.R`, the exact file called by the website's DE
  endpoint; DESeq2 v1.50.2, R 4.5.2) and a full worked example for
  PRJNA533932 (library 20190421: inputs, DEG tables, normalized counts,
  volcano/MA/PCA/heatmap, GO & KEGG enrichment).
- Added `literature_mining/associations/`: the bulk gene–trait
  association table (`NtFGD_gene_trait_associations.tsv.gz`, 87,979
  extracted records; 56,703 controlled-trait assertions), each record
  with supporting sentences, PMID/DOI links, evidence class and
  confidence, plus a column documenting how every evidence field was
  joined (addresses R1-M5).
- Added `literature_mining/audit/`: the fixed random audit sample
  (seed 20261125; main n=250 + Nicotiana n=79 + unlabeled n=50), the
  annotated sample, the full error taxonomy (`error_cases.csv`), and the
  precision-scoring script reproducing 82.9% (95% Wilson CI 77.4–87.4%).
- Added `docs/worked-examples.html`: the worked-examples page served by
  the live site (https://bis.zju.edu.cn/ntfgd/worked-examples.html),
  versioned here so the page backing the R3-M7 response is part of the
  release (its data archive: `ntfgd-worked-examples-data.tar.gz`, served
  alongside, content mirrored by `differential_expression/worked_example/`).
- `CITATION.cff` filled in; version set to the tagged release `v1.02`.
- Added `literature_mining/symbol_to_locus/`: the literature
  symbol-to-locus mapping pipeline (TAIR10 anchoring → two-stage BLASTP
  with reciprocal-best-hit confirmation against the full TAIR10
  proteome → four-tier primary-locus + candidate-loci assignment on
  ZY300 and SR1) plus the released mapping table
  (`NtFGD_symbol_locus_mapping.tsv.gz`, 4,217 symbols; Supplementary
  Data S2), addressing R3-M3. See its `README.md` for the exact
  thresholds and the tier definitions.
- RNA-seq pipeline scripts unchanged (fastp `-q 20 -u 40 -n 5 -l 50`;
  STAR v2.7.11b defaults; featureCounts `-p --countReadPairs --primary`).

## v1.0 (tag `NtFGD-code-v1.0`) — first public release

- Workflows for literature mining, assembly QC, annotation, gene-ID
  conversion, RNA-seq quantification, gene-model statistics and sgRNA
  design; ontology file renamed to the manuscript name; hard-coded API
  key removed (see SECURITY.md).
