#!/usr/bin/env python3
"""Step 3: anchor literature symbols to TAIR10 symbols.

Matching rule (Methods "Symbol-to-locus mapping"): lower-case the
literature symbol, strip genus prefixes (Nt-, At-, Os-, ...), then
require an exact match against a (lower-cased) TAIR10 gene Name.
Expected on the released corpus: 4,738 of 23,300 symbols anchored,
covering 32,138 association records (reproduces
sample_data/anchored_symbols.tsv).

Usage:
  python3 anchor_symbols.py symbols_lower.txt symbol_record_counts.tsv \
      tair_symbols.tsv anchored_symbols.tsv
"""
import csv, re, sys

syms_fn, recs_fn, tair_fn, out_fn = sys.argv[1:5]
prefix_re = re.compile(r"^(nt|at|os|bn|sm|mt|vvi|zmm|smed|glycine_max)-")

tair = {}
for line in open(tair_fn, encoding="utf-8"):
    name, agi = line.rstrip("\n").split("\t")[:2]
    tair.setdefault(name.lower(), []).append(agi)

rec = {}
with open(recs_fn, encoding="utf-8") as f:
    for r in csv.DictReader(f, delimiter="\t"):
        rec[r["symbol"]] = int(r["records"])

anch, n_sym, n_rec = [], 0, 0
for s in (l.strip() for l in open(syms_fn, encoding="utf-8") if l.strip()):
    n_sym += 1
    base = prefix_re.sub("", s)
    agis = tair.get(base) or tair.get(s)
    if agis:
        anch.append((s, base, ";".join(dict.fromkeys(agis)), rec.get(s, 0)))
        n_rec += rec.get(s, 0)
with open(out_fn, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["symbol", "at_symbol", "agi_list", "records"])
    w.writerows(anch)
print("symbols: %d | anchored: %d (%.1f%%) | records covered: %d"
      % (n_sym, len(anch), 100.0 * len(anch) / n_sym, n_rec))
