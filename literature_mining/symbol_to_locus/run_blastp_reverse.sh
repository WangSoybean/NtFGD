#!/usr/bin/env bash
# Step 6: reverse (competitive) BLASTP for RBH confirmation.
# Every protein that survived filtering as a forward hit in either
# assembly is BLASTed against the FULL TAIR10 proteome (tair10.db);
# RBH passes when the reverse best hit is the original query gene
# (AGI compared after stripping the transcript .N suffix; see assign_at.py).
#
# Usage: W=/path/to/workdir ./run_blastp_reverse.sh
# Input:  $W/out/subjects_filtered.fasta  (subject proteins of retained forward hits;
#         extract with e.g. blastdbcmd -entry_batch, one -entry per hit subject id)
# Output: $W/out/rev_vs_tair10.tsv  (sseqid-first 6-col outfmt)
set -euo pipefail
W=${W:?set W to the pipeline working directory}
cd "$W"
mkdir -p db out

if [ ! -f db/tair10.db.phr ]; then
  # P: TAIR10/Araport11 full protein FASTA
  P=${TAIR10_PEP:?set TAIR10_PEP to TAIR10.pep.all.fa}
  makeblastdb -in "$P" -dbtype prot -out db/tair10.db -title tair10
fi

blastp -query out/subjects_filtered.fasta -db db/tair10.db \
  -outfmt "6 qseqid sseqid pident length evalue bitscore" \
  -max_target_seqs 5 -evalue 1e-5 -num_threads ${NT:-24} \
  -out out/rev_vs_tair10.tsv
wc -l out/rev_vs_tair10.tsv
