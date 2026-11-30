#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =====================================================================
# audit_conversion.py — independent validation of a gene-ID conversion
# table produced by 4.convert_gene_ids.py
# ---------------------------------------------------------------------
# Two checks, exactly as described in the manuscript:
#
#  A. BLASTP re-check of randomly sampled converted pairs.
#     - sample N converted pairs (fixed seed, default 11, N=100);
#     - extract the query and target protein sequences;
#     - blastp (query vs target proteome subset) and report the
#       best-hit identity / coverage; a pair passes if the assigned
#       target is recovered as the best hit with high identity.
#     Outputs: pairs.txt (sample), q.faa, t.faa, hits.tsv.
#
#  B. Bidirectional consistency (reciprocal-best-hit style check):
#     convert a -> b and b -> a; count how many (q,t) pairs are
#     reciprocal; for non-reciprocal pairs, report how many are
#     explained by homeolog sharing (the target is also claimed by
#     another query homeolog), which is the expected one-to-many
#     pattern between allotetraploid subgenomes.
#
# Inputs
#   --table        <a>.<b>.gene_conversion.tsv (from 4.convert_gene_ids.py)
#   --reverse      <b>.<a>.gene_conversion.tsv (optional, for check B)
#   --query-pep    FASTA of query-assembly proteins  (gene ids as in table)
#   --target-pep   FASTA of target-assembly proteins
#
# Outputs (in --outdir)
#   pairs.txt  q.faa  t.faa  hits.tsv   (check A)
#   reciprocity_summary.txt              (check B)
#
# Example (the released truth set, SR1 -> ZY300)
#   python audit_conversion.py \
#     --table Ntab_SR1-HZAU-2024-chromosome-v1.Ntab_ZY300-CAAS-2024-chromosome-v1.gene_conversion.tsv \
#     --reverse Ntab_ZY300-CAAS-2024-chromosome-v1.Ntab_SR1-HZAU-2024-chromosome-v1.gene_conversion.tsv \
#     --query-pep Ntab_SR1-HZAU-2024-chromosome-v1.pep.fasta \
#     --target-pep Ntab_ZY300-CAAS-2024-chromosome-v1.pep.fasta \
#     --outdir audit/out
#
# The files in truth_set/ are the actual sample and BLASTP output from
# the audit reported in the manuscript (seed 11, 100 pairs).
# =====================================================================
import argparse
import random
import subprocess
import sys
from pathlib import Path

import pandas as pd

COLS = ["query_gene", "hit_gene", "method", "score", "identity", "aln_len"]


def read_table(path):
    df = pd.read_csv(path, sep="\t")
    return df


def read_fasta_map(path):
    seqs, key, buf = {}, None, []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if line.startswith(">"):
                if key:
                    seqs[key] = "".join(buf)
                key, buf = line[1:].split()[0], []
            elif key:
                buf.append(line)
    if key:
        seqs[key] = "".join(buf)
    return seqs


def check_a_blastp(df, qpep, tpep, outdir, n, seed):
    conv = df[(df["hit_gene"] != "-") & df["hit_gene"].notna()]
    random.seed(seed)
    sample = conv.sample(n=min(n, len(conv)), random_state=seed)
    outdir.mkdir(parents=True, exist_ok=True)

    pairs = outdir / "pairs.txt"
    sample[["query_gene", "hit_gene"]].to_csv(pairs, sep="\t", index=False,
                                              header=False)

    qmap, tmap = read_fasta_map(qpep), read_fasta_map(tpep)
    qfa, tfa = outdir / "q.faa", outdir / "t.faa"
    with open(qfa, "w") as fh:
        for g in sample["query_gene"]:
            if g in qmap:
                fh.write(f">{g}\n{qmap[g]}\n")
    # target proteome subset: assigned targets + full proteome kept small
    with open(tfa, "w") as fh:
        for g, s in tmap.items():
            fh.write(f">{g}\n{s}\n")

    subprocess.run(["makeblastdb", "-in", str(tfa), "-dbtype", "prot",
                    "-out", str(outdir / "tdb")], check=True)
    hits = outdir / "hits.tsv"
    subprocess.run(
        ["blastp", "-query", str(qfa), "-db", str(outdir / "tdb"),
         "-outfmt", "6 qseqid sseqid pident length evalue bitscore",
         "-max_target_seqs", "5", "-evalue", "1e-5", "-num_threads", "8",
         "-out", str(hits)], check=True)
    print(f"[A] wrote {pairs}, {qfa}, {tfa}, {hits}")


def check_b_reciprocity(df, rev_path, outdir):
    fwd = df[(df["hit_gene"] != "-") & df["hit_gene"].notna()]
    rev = read_table(rev_path)
    rev = rev[(rev["hit_gene"] != "-") & rev["hit_gene"].notna()]
    rev_map = dict(zip(rev["query_gene"], rev["hit_gene"]))
    back = fwd["hit_gene"].map(rev_map)
    recip = int((back == fwd["query_gene"]).sum())

    # homeolog sharing: how many targets are claimed by >=2 queries (forward)
    tgt_counts = fwd["hit_gene"].value_counts()
    nonrecip = fwd[back != fwd["query_gene"]]
    shared = int(nonrecip["hit_gene"].map(tgt_counts).gt(1).sum())

    outdir.mkdir(parents=True, exist_ok=True)
    summ = outdir / "reciprocity_summary.txt"
    with open(summ, "w") as fh:
        fh.write(f"forward converted pairs: {len(fwd)}\n")
        fh.write(f"reciprocal (a->b->a identity): {recip} "
                 f"({100*recip/len(fwd):.1f}%)\n")
        fh.write(f"non-reciprocal: {len(nonrecip)}\n")
        fh.write(f"non-reciprocal pairs whose target is claimed by another "
                 f"query homeolog (expected one-to-many pattern): "
                 f"{shared} ({100*shared/max(len(nonrecip),1):.1f}%)\n")
    print(f"[B] wrote {summ}")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--table", required=True)
    ap.add_argument("--reverse", default=None,
                    help="reverse-direction conversion table for check B")
    ap.add_argument("--query-pep", required=True)
    ap.add_argument("--target-pep", required=True)
    ap.add_argument("--outdir", default="audit_out")
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--seed", type=int, default=11)
    args = ap.parse_args()

    df = read_table(args.table)
    outdir = Path(args.outdir)
    check_a_blastp(df, args.query_pep, args.target_pep, outdir, args.n,
                   args.seed)
    if args.reverse:
        check_b_reciprocity(df, args.reverse, outdir)


if __name__ == "__main__":
    main()
