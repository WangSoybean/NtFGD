#!/usr/bin/env python3
"""Step 9: build the released dataset + website downloads from
literature_symbol_to_genome_id.tsv.

- writes NtFGD_symbol_locus_mapping.tsv.gz (Supplementary Data S2)
- (optional, --site-dir) writes the website-side datasets used by the
  NtFGD "KB locus" integration: symbol_locus_map.json and IDConversion
  preload files.

Usage:
  python3 build_symbol_locus_table.py literature_symbol_to_genome_id.tsv \
      [--gzip-out NtFGD_symbol_locus_mapping.tsv.gz] [--site-dir DIR]
"""
import csv, json, gzip, os, argparse

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("--gzip-out", default="NtFGD_symbol_locus_mapping.tsv.gz")
ap.add_argument("--site-dir", default=None,
                help="NtExpAtlas/data dir; writes PubMed/symbol_locus_map.json and "
                     "IDConversion/LiteratureSymbols.* preload files")
args = ap.parse_args()

ZG = "Ntab_ZY300-CAAS-2024-chromosome-v1"
SG = "Ntab_SR1-HZAU-2024-chromosome-v1"
TIER_METHOD = {"strict_1to1": "RBH 1:1 ortholog", "homoeolog_pair": "RBH homeolog group",
               "multi_family": "RBH gene family (top5)", "best_hit_only": "best-hit candidate (RBH failed)"}

rows = list(csv.DictReader(open(args.src), delimiter="\t"))
smap = {}
for r in rows:
    smap[r["literature_symbol"]] = {
        "t": r["class"], "a": r["agi"],
        "z": r["ZY300_primary"], "zc": [x for x in r["ZY300_candidates"].split(";") if x],
        "s": r["SR1_primary"], "sc": [x for x in r["SR1_candidates"].split(";") if x],
        "r": r["RBH"], "x": r["cross_assembly_consistent"],
        "p": [r["pid_ZY300"], r["pid_SR1"]],
    }

# Supplementary Data S2
with open(args.src, "rb") as fin, gzip.open(args.gzip_out, "wb") as fout:
    fin_data = fin.read()
    fout.write(fin_data)

if args.site_dir:
    PUB = os.path.join(args.site_dir, "PubMed")
    IDC = os.path.join(args.site_dir, "IDConversion")
    os.makedirs(PUB, exist_ok=True)
    os.makedirs(IDC, exist_ok=True)
    with open(os.path.join(PUB, "symbol_locus_map.json"), "w", encoding="utf-8") as f:
        json.dump(smap, f, ensure_ascii=False)
    with open(os.path.join(PUB, os.path.basename(args.gzip_out)), "wb") as f:
        f.write(fin_data)
    with open(os.path.join(IDC, "LiteratureSymbols.cds"), "w") as f:
        for sym in smap:
            f.write(">%s\nACGT\n" % sym)
    with open(os.path.join(IDC, "LiteratureSymbols.bed"), "w") as f:
        for i, sym in enumerate(sorted(smap)):
            f.write("chrUn\t0\t1\t%s\n" % sym)
    for src, col_asm in ((ZG, "z"), (SG, "s")):
        fn = os.path.join(IDC, "LiteratureSymbols.%s.gene_conversion.tsv" % src)
        with open(fn, "w") as f:
            f.write("query_gene\thit_gene\tmethod\tscore\tidentity\taln_len\n")
            for sym, m in smap.items():
                hit = m[col_asm] or "-"
                pid = m["p"][0 if col_asm == "z" else 1] or "-"
                f.write("%s\t%s\t%s\t-\t%s\t-\n" % (sym, hit, TIER_METHOD[m["t"]], pid))

print("symbols:", len(smap))
print("with ZY300 primary:", sum(1 for m in smap.values() if m["z"]))
print("with SR1 primary:", sum(1 for m in smap.values() if m["s"]))
