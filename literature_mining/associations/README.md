# Bulk gene–trait association records (`NtFGD_gene_trait_associations.tsv.gz`)

The complete, inspectable backing records behind the 56,703 deployed
gene–trait associations (Table S6 is only the per-trait summary).
One row = one extracted gene–trait record from the literature-mining
output, joined to its knowledgebase entry. Uncompressed 87,979 data rows
+ header (87,979 = the full extracted set: 56,703 rows carry one of the
64 controlled trait terms — the deployed association set, identical to
the count reported on the website home page — and the remaining 31,276
rows carry a normalized trait claim that does not map onto the 64-term
ontology and are retained as unasserted evidence. (The current
manuscript says "31,254 pairs make no trait assertion"; the correct
figure from this file is 31,276 — the manuscript number should be
updated to 31,276, see the R1-M5 revision note.)

## Columns

| Column | Meaning |
|---|---|
| `assoc_id` | row number in this file |
| `gene_reported` / `gene_normalized` | gene symbol as reported / normalized |
| `controlled_trait_term` | assigned controlled term (empty for unasserted records) |
| `primary_category` / `secondary_category` | ontology path of the term |
| `asserted` | yes = carries a controlled-term assertion (the 56,703 set) |
| `relation_type`, `regulation_direction`, `phenotype_reported` | extracted assertion fields |
| `evidence_class` | Direct / Indirect / Suggestive (per the Methods definition) |
| `model_confidence` | High / Moderate / Low |
| `study_species`, `tobacco_validation` | species context and tobacco-validation status |
| `supporting_sentences` | supporting sentences quoted from the source abstract |
| `join_method` | how the evidence fields were joined from the knowledgebase (see below) |
| `pmid`, `doi`, `pubmed_link`, `publish_date`, `journal`, `title` | source links |

## `join_method` transparency

| Method | Rows | Meaning |
|---|---|---|
| `trait_exact` | 43,282 | knowledgebase record for the same PMID and same trait term |
| `gene_unique_class` | 36,080 | knowledgebase record matching the gene for the same PMID, and every candidate shares the same evidence class + confidence (unambiguous) |
| `pmid_uniform_class` / `pmid_single_record` | 5,220 / 2,067 | PMID-level join, unambiguous |
| `ambiguous` | 1,330 | multiple candidate records disagree; evidence/confidence/sentences fields left empty rather than guessed. Only 351 of these (0.6% of the 56,703 asserted records) are in the asserted set. |

Regenerate with the mining pipeline in the parent directory; join logic
is reproducible from the columns above.
