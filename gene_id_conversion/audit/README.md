# Independent audit of the gene-ID conversion tables

`audit_conversion.py` implements the two validation checks quoted in the
manuscript for the SR1 → ZY300 conversion table:

* **Check A — BLASTP re-check of sampled pairs.** 100 converted pairs are
  sampled with a fixed seed (11); query and target proteins are extracted
  and re-aligned with BLASTP. Manuscript result: 100/100 homologous hits
  detected, median protein identity 100%, 82% of pairs ≥ 95% identity.
* **Check B — bidirectional consistency.** The forward (SR1→ZY300) and
  reverse (ZY300→SR1) tables are compared. Manuscript result: 72.7% of
  pairs reciprocal; among non-reciprocal pairs, 97.4% have their target
  claimed by another SR1 homeolog — the expected one-to-many pattern
  between allotetraploid subgenomes, not a mis-conversion.

## `truth_set/` — the actual audit artifacts (as run, 2026-11-27)

| File | Content |
|---|---|
| `pairs.txt` | the 100 sampled (query, target) pairs, seed 11 |
| `q.faa` / `t.faa` | sampled query proteins / target proteome subset used for BLASTP |
| `hits.tsv` | per-pair BLASTP output (qseqid, sseqid, pident, length, evalue, bitscore) |

These files, not a re-run, are the evidence behind the audit sentences in
the Methods; re-running `audit_conversion.py` on the same inputs
reproduces them.

## Coverage accounting quoted in the manuscript

SR1 gene set (from the jcvi bed file): 81,774; converted with a unique
ZY300 target: 69,075 (84.5%) — 67,757 (98.1%) synteny-anchored, 1,318
(1.9%) LAST-only. Queries absent from the table are returned by the web
service as `hit_gene="-"` (`method="not_found"`), i.e. explicitly
unconverted rather than force-assigned.
