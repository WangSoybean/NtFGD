#!/usr/bin/env python3
"""Step 2: build the TAIR10/Araport11 symbol -> AGI anchor table from the GFF.

A gene feature is "symbol-named" when its Name= attribute exists and is
not the AGI locus id itself. Expected output on TAIR10/Araport11:
~12,817 symbols (reproduces sample_data/tair_symbols.tsv).

Usage:
  python3 extract_tair_symbols.py Araport11_GFF3.gff tair_symbols.tsv
"""
import gzip, re, sys

def opener(fn):
    return gzip.open(fn, "rt", encoding="utf-8") if fn.endswith(".gz") else open(fn, encoding="utf-8")

gff, out = sys.argv[1], sys.argv[2]
agi_re = re.compile(r"^[Aa][Tt]\dG\d{5}$")
rows = []
with opener(gff) as f:
    for line in f:
        if line.startswith("#"):
            continue
        p = line.rstrip("\n").split("\t")
        if len(p) < 9 or p[2] != "gene":
            continue
        m = re.search(r"(?:^|;)Name=([^;]+)", p[8])
        if not m:
            continue
        name = m.group(1)
        mid = re.search(r"(?:^|;)ID=gene:((?:A?T\dG\d{5}))", p[8])
        if not mid:
            continue
        agi = mid.group(1).upper()
        if agi_re.match(name.upper()):
            continue  # Name == locus id, not a real symbol
        rows.append((name, agi))
with open(out, "w", encoding="utf-8") as f:
    for name, agi in rows:
        f.write("%s\t%s\n" % (name, agi))
print("TAIR symbol-named genes:", len(rows))
