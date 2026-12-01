#!/usr/bin/env python3
"""Step 8: finalise the per-symbol release table (Supplementary Data S2).

Maps assign_at.py output to the released column names/tiers, joins the
per-symbol association-record counts, and de-duplicates to one row per
literature symbol (best class wins: strict_1to1 > homoeolog_pair >
multi_family > best_hit_only; symbols without any locus are excluded).

class mapping: no_rbh -> best_hit_only; homoeolog_copies is split by
candidate-loci count: 2-4 loci -> homoeolog_pair, >=5 loci -> multi_family.

Usage:
  python3 finalize_release_table.py out/symbol_genome_assign.tsv \
      symbol_record_counts.tsv literature_symbol_to_genome_id.tsv
"""
import csv, sys

assign_fn, recs_fn, out_fn = sys.argv[1:4]

rec = {}
with open(recs_fn, encoding="utf-8") as f:
    for r in csv.DictReader(f, delimiter="\t"):
        rec[r["symbol"]] = int(r["records"])

RANK = {"strict_1to1": 0, "homoeolog_pair": 1, "multi_family": 2, "best_hit_only": 3}

def tier(row):
    cls = row["class"]
    if cls == "no_rbh":
        return "best_hit_only"
    if cls == "homoeolog_copies":
        n = max(len(row["ZY300_loci"].split(";")), len(row["SR1_loci"].split(";")))
        return "homoeolog_pair" if n <= 4 else "multi_family"
    return cls

best = {}
with open(assign_fn, encoding="utf-8") as f:
    for r in csv.DictReader(f, delimiter="\t"):
        t = tier(r)
        if t in ("no_hit",):
            continue
        sym = r["symbol"].lower()
        if sym not in best or RANK[t] < RANK[best[sym][0]]:
            best[sym] = (t, r)

cols = ["literature_symbol", "n_association_records", "class", "agi",
        "ZY300_primary", "ZY300_candidates", "SR1_primary", "SR1_candidates",
        "RBH", "cross_assembly_consistent", "pid_ZY300", "pid_SR1"]
with open(out_fn, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(cols)
    for sym in sorted(best):
        t, r = best[sym]
        w.writerow([sym, rec.get(sym, 0), t, r["agi"],
                    r["ZY300_primary"], r["ZY300_loci"],
                    r["SR1_primary"], r["SR1_loci"],
                    r["RBH"], r["cross_assembly"], r["pid_ZY"], r["pid_SR"]])
print("symbols released:", len(best))
