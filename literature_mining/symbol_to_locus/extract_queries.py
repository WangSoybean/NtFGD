#!/usr/bin/env python3
"""Step 4: extract TAIR proteins of all symbol-named genes as BLAST queries.

Headers MUST be ">AGI|SYMBOL" (no spaces): BLAST truncates qseqid at
the first whitespace. All symbol-named TAIR genes are queried (~13k);
RBH and assignment then proceed per query, and finalize keeps the best
class per literature symbol.

Usage:
  python3 extract_queries.py TAIR10.pep.all.fa tair_symbols.tsv queries_prot.fasta
"""
import re, sys

pep_fn, tairsym_fn, out_fn = sys.argv[1:4]
want = {}
for line in open(tairsym_fn, encoding="utf-8"):
    p = line.rstrip("\n").split("\t")
    if len(p) >= 2:
        want[p[1].upper()] = p[0].lower()  # AGI -> TAIR symbol

with open(out_fn, "w") as o:
    keep, cur, body, n = False, None, [], 0
    def flush():
        global n
        if keep and cur:
            agi = cur.split("|")[0].split(".")[0].upper()
            sym = want.get(agi)
            if sym:
                o.write(">%s|%s\n%s\n" % (agi, sym, "".join(body)))
                n += 1
    for line in open(pep_fn):
        if line.startswith(">"):
            flush()
            cur = line[1:].split()[0]
            keep = cur.split("|")[0].split(".")[0].upper() in want
            body = []
        elif keep:
            body.append(line.strip())
    flush()
print("queries:", n)
