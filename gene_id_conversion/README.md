# Gene-ID conversion (synteny + sequence alignment)

Because the manuscript compares gene sets annotated under different gene
naming schemes across several *Nicotiana* assemblies, a conversion table
is built for every assembly pair using two independent evidence sources:

1. **Synteny anchors** (jcvi/MCScan) — primary evidence.
2. **Sequence alignment** (LAST best hit) — fallback for genes not
   covered by an anchor.

## Files

| Script | Purpose | Output |
|---|---|---|
| `1.prepare_jcvi_inputs.sh` | GFF3 + CDS → `.bed` / `.cds` | `work/jcvi/<asm>.bed`, `.cds` |
| `2.run_jcvi_synteny.sh` | pairwise orthologs + anchor screening | `<a>.<b>.anchors[.simple]` |
| `3.run_last.sh` | LAST alignment → best hit per query | `<a>.<b>.last.filtered` |
| `4.convert_gene_ids.py` | build the conversion tables | `<a>.<b>.gene_conversion.tsv` |
| `5.plot_karyotype.sh` | synteny karyotype figure | `karyotype.pdf` |

## Conversion-table logic

For each ordered assembly pair `a → b`:
* every gene in `a` that has a synteny anchor in `b` is taken from
  `<a>.<b>.lifted.anchors` (columns: `query_gene, hit_gene, method, score,
  identity, aln_len`);
* remaining genes are filled from the best LAST hit
  (`identity × aln_len` as the ranking score);
* the result is written to `<a>.<b>.gene_conversion.tsv`.

## Running

```bash
bash 1.prepare_jcvi_inputs.sh
bash 2.run_jcvi_synteny.sh
bash 3.run_last.sh
python 4.convert_gene_ids.py --list name --workdir work/jcvi
bash 5.plot_karyotype.sh
```

## Notes

* `name` is a one-column file listing assembly names; jcvi and LAST are
  run for **all ordered pairs** (n × m).
* `3.run_last.sh` uses nucleotide CDS by default (`SEQTYPE=dna`); set
  `SEQTYPE=protein` for a more sensitive protein-level alignment. Hits
  can be filtered with `MIN_IDENTITY` / `MIN_ALN_LEN`, and only the
  highest bit-score hit per query is retained.

## Method as described in the manuscript (reconciled)

The manuscript describes this step as a two-tier procedure, matching the
pipeline that actually produced the released tables (see
`../docs/methods_notes_original.txt`):

1. **Synteny anchors** — `jcvi.compara.catalog ortholog` (LAST-based
   pairwise homology search on CDS, `--cscore 0.99`) followed by
   `jcvi.compara.synteny screen --minspan 30 --simple`.
2. **LAST fallback** — for query genes not covered by any anchor block,
   the best LAST hit (ranked by identity × alignment length).

Conversion is strictly one-to-one (anchors take precedence; each query
gets at most one target); the evidence tier is recorded in the `method`
column of every table row, and queries with no qualifying hit are
reported as unconverted. **BLASTP is not part of the conversion
pipeline**; it is used only as an independent audit of the released
tables — see [`audit/`](audit/) for the audit script, the sampled pairs
and the per-pair BLASTP output.
