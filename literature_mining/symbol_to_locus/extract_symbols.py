#!/usr/bin/env python3
"""Step 1: extract distinct literature symbols + per-symbol record counts
from the gene-trait association table.

Usage:
  python3 extract_symbols.py NtFGD_gene_trait_associations.tsv.gz gene_column \
      symbols_lower.txt symbol_record_counts.tsv
"""
import csv, gzip, sys, collections

def opener(fn):
    return gzip.open(fn, "rt", encoding="utf-8") if fn.endswith(".gz") else open(fn, encoding="utf-8")

path, gene_col = sys.argv[1], sys.argv[2]
cnt = collections.Counter()
with opener(path) as f:
    for r in csv.DictReader(f, delimiter="\t"):
        s = (r.get(gene_col) or "").strip().lower()
        if s:
            cnt[s] += 1
with open(sys.argv[3], "w", encoding="utf-8") as f:
    f.write("\n".join(sorted(cnt)) + "\n")
with open(sys.argv[4], "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["symbol", "records"])
    for s, c in sorted(cnt.items()):
        w.writerow([s, c])
print("distinct symbols:", len(cnt), "| records:", sum(cnt.values()))
