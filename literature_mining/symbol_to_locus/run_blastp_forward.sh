#!/usr/bin/env bash
# Step 5: forward BLASTP of TAIR queries vs ZY300 and SR1 proteomes.
# Exact parameters used for the release (Methods "Symbol-to-locus mapping"):
#   BLASTP 2.12.0+, -max_target_seqs 15 -evalue 1e-15, 24 threads.
# (Stricter e-value/coverage filtering is applied in assign_at.py.)
#
# Usage: W=/path/to/workdir ./run_blastp_forward.sh
# Expected: $W/db/ZY300.db, $W/db/SR1.db made from the assembly proteomes;
#           $W/queries_prot.fasta from extract_queries.py.
# Outputs:  $W/out/at_vs_ZY300.tsv, $W/out/at_vs_SR1.tsv
set -euo pipefail
W=${W:?set W to the pipeline working directory}
cd "$W"
mkdir -p db out

for A in ZY300 SR1; do
  if [ ! -f db/${A}.db.phr ]; then
    P=$(ls db/*${A}*pep*.fasta | head -1)  # place proteome FASTAs under db/
    makeblastdb -in "$P" -dbtype prot -out db/${A}.db -title ${A} -parse_seqids
  fi
  blastp -query queries_prot.fasta -db db/${A}.db \
    -outfmt "6 qseqid sseqid pident length qstart qend qlen slen evalue bitscore" \
    -max_target_seqs 15 -evalue 1e-15 -num_threads ${NT:-24} \
    -out out/at_vs_${A}.tsv
done
wc -l out/at_vs_ZY300.tsv out/at_vs_SR1.tsv
