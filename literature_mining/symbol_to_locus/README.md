# Symbol-to-locus mapping (R3-M3, released as Supplementary Data S2)

Maps the literature-mined gene symbols in the NtFGD gene–trait
association table (`../associations/NtFGD_gene_trait_associations.tsv.gz`,
87,979 records / 23,300 distinct symbols) to actual loci in the two
reference genomes used by NtFGD — **ZY300**
(`Ntab_ZY300-CAAS-2024-chromosome-v1`) and **SR1**
(`Ntab_SR1-HZAU-2024-chromosome-v1`) — via *Arabidopsis thaliana*
anchoring and two-stage (forward + reverse) BLASTP with
reciprocal-best-hit (RBH) confirmation.

This directory accompanies the new Methods subsection
*"Symbol-to-locus mapping"* and releases the full mapping table as
**`NtFGD_symbol_locus_mapping.tsv.gz`** (Supplementary Data S2;
4,217 data rows).

## Headline numbers (as cited in the response letter / Methods)

| Quantity | Value |
|---|---|
| Distinct literature symbols in the association table | 23,300 |
| Symbols anchored to a TAIR10 symbol (exact, after lower-casing + genus-prefix stripping) | 4,738 (20.3% of symbols; 32,138 records) |
| Anchored symbols that received ≥1 locus in ZY300 and/or SR1 | **4,217** (91% of the anchored set) |
| Association records covered by a locus-bearing symbol | **29,171 / 87,979 (33.2%)** |

Four transparency tiers (per symbol, best class kept after
de-duplication):

| Tier (`class` column) | Meaning | Symbols | Associations |
|---|---|---|---|
| `strict_1to1` | RBH confirmed, unique locus in each assembly | 130 | 981 |
| `homoeolog_pair` | RBH confirmed, 2–4 homoeologous loci (expected in allotetraploid tobacco) | 1,464 | 10,851 |
| `multi_family` | RBH confirmed, ≥5 family loci; candidate set reported | 1,088 | 8,524 |
| `best_hit_only` | Reciprocal test inconsistent (paralog interference); reported as candidate only | 1,535 | 8,815 |

## Pipeline

Inputs (not bundled; paths are parameters):

- TAIR10/Araport11 GFF + protein FASTA (`Arabidopsis_thaliana.TAIR10.pep.all.fa`)
- ZY300 / SR1 protein FASTAs and the ZY300↔SR1 `*gene_conversion*.tsv`
  tables (same files as `../../gene_id_conversion/`)
- Association-table symbol list (see `sample_data/symbol_record_counts.tsv`)

```
1. extract_symbols.py        association TSV -> symbols_lower.txt + symbol_record_counts.tsv
2. extract_tair_symbols.py   TAIR GFF -> tair_symbols.tsv (12,817 Name= symbols)
3. anchor_symbols.py         literature symbols -> TAIR symbols (prefix-strip, exact match)
4. extract_queries.py        TAIR proteins of anchored symbols -> queries.fasta (">AGI|SYMBOL")
5. run_blastp_forward.sh     BLASTP vs ZY300.db / SR1.db          -> at_vs_ZY300.tsv / at_vs_SR1.tsv
6. run_blastp_reverse.sh     BLASTP of all subject proteins vs TAIR10.db -> rev_vs_tair10.tsv
7. assign_at.py              hits + RBH + conversion tables -> out/symbol_genome_assign.tsv
8. finalize_release_table.py -> literature_symbol_to_genome_id.tsv (per-symbol dedup, class tiers)
9. build_symbol_locus_table.py -> NtFGD_symbol_locus_mapping.tsv.gz (+ website datasets)
```

`sample_data/` holds small truth/validation files from the actual run:
`tair_symbols.tsv` (TAIR symbol→AGI table used as the anchor set),
`anchored_symbols.tsv` (4,738 anchored literature symbols with AGI and
record counts) and `symbol_record_counts.tsv` (symbol→record-count
lookup). Re-running steps 1–4 with the same inputs must reproduce these
files.

## Exact parameters (BLASTP v2.12.0+, 24 threads)

- Forward: `-max_target_seqs 15 -evalue 1e-15`; retained hits require
  **e-value ≤ 1e-20** and **≥80% query and subject alignment coverage**
  (applied in `assign_at.py`).
- Best hit per query = highest bitscore; the candidate set = all hits
  with bitscore ≥ 0.9 × best, capped at 6 entries (primary first).
- Reverse (competitive RBH): every surviving subject protein BLASTed
  against the **full TAIR10 proteome**; RBH passes when the reverse
  best hit (e ≤ 1e-5) maps back to the original query AGI (`.1`
  transcript suffix stripped).

The pipeline is deterministic — no random sampling, so there is no
seed. (Random seeds used elsewhere: association-table audit sample
seed 20261125 in `../audit/`; conversion-audit 100-pair sample seed 11
in `../../gene_id_conversion/audit/`.)

## Columns of `NtFGD_symbol_locus_mapping.tsv.gz`

| Column | Meaning |
|---|---|
| `literature_symbol` | symbol as normalised (lower-case, genus prefixes stripped) |
| `n_association_records` | number of association records carrying this symbol |
| `class` | one of the four tiers above |
| `agi` | anchoring TAIR10 AGI locus |
| `ZY300_primary` / `SR1_primary` | best-hit locus per assembly (empty = no hit) |
| `ZY300_candidates` / `SR1_candidates` | candidate-loci set (`;`-separated, primary first, bitscore ≥ 0.9 × best, ≤6 entries) |
| `RBH` | reciprocal BLASTP against the full TAIR10 proteome confirmed the primary locus (`True`/`False`) |
| `cross_assembly_consistent` | is the ZY300 primary linked to the SR1 primary in the ZY300↔SR1 gene-conversion table? (`yes` / `no` / `unmapped` / `zy_only` / `sr_only`) |
| `pid_ZY300` / `pid_SR1` | % identity of the best hit per assembly |

## Symbols without a locus

Symbols that anchor to no TAIR gene (publication-specific allele names,
numbered EST-style names, or names from species outside the anchoring
set) are deliberately *not* force-assigned; this limitation is stated
in the Discussion. Swiss-Prot `Nicotiana` entries were mapped by the
same procedure as an independent cross-check and introduced no symbol
absent from the TAIR-anchored mapping.
