#!/usr/bin/env python3
"""R3-M3 TAIR-symbol route: BLASTP outputs -> symbol -> ZY300/SR1 locus
assignment + RBH confirmation + cross-assembly consistency + coverage stats.

This is the production assignment script (paths parameterised via env/argv
instead of the original hard-coded working directory).

Usage:
  W=/path/to/workdir python3 assign_at.py [symbol_record_counts.tsv]
Inputs (under $W):
  out/at_vs_ZY300.tsv, out/at_vs_SR1.tsv   forward BLASTP (11-col outfmt)
  out/rev_vs_tair10.tsv                    reverse BLASTP vs full TAIR10
  db/*ZY300*.gene_conversion.tsv, db/*SR1*.gene_conversion.tsv
Output:
  out/symbol_genome_assign.tsv
"""
import csv, collections, sys, os

WD = os.environ.get("W", os.getcwd())
RECS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(WD, "symbol_record_counts.tsv")

FILTER_EVAL, MIN_COV, CAND_FRAC, CAND_MAX = 1e-20, 0.8, 0.9, 6

# ---------- conversion maps ----------
conv_z2s, conv_s2z = {}, {}
fn = os.path.join(WD, "db", "Ntab_ZY300-CAAS-2024-chromosome-v1.Ntab_SR1-HZAU-2024-chromosome-v1.gene_conversion.tsv")
with open(fn) as f:
    head = f.readline()
    for line in f:
        p = line.rstrip("\n").split("\t")
        if len(p) >= 2 and p[0] and p[1] and p[1] != "NA":
            conv_z2s.setdefault(p[0], []).append(p[1])
fn2 = os.path.join(WD, "db", "Ntab_SR1-HZAU-2024-chromosome-v1.Ntab_ZY300-CAAS-2024-chromosome-v1.gene_conversion.tsv")
with open(fn2) as f:
    f.readline()
    for line in f:
        p = line.rstrip("\n").split("\t")
        if len(p) >= 2 and p[0] and p[1] and p[1] != "NA":
            conv_s2z.setdefault(p[0], []).append(p[1])

# ---------- forward hits ----------
def load_hits(path, assembly):
    hits = collections.defaultdict(list)
    with open(path) as f:
        for line in f:
            q, s, pid, ln, qs, qe, qlen, slen, ev, bs = line.rstrip("\n").split("\t")
            qlen, slen, ln = int(qlen), int(slen), int(ln)
            ev, bs = float(ev), float(bs)
            if ev > FILTER_EVAL: continue
            if qlen == 0 or slen == 0: continue
            if ln / qlen < MIN_COV or ln / slen < MIN_COV: continue
            hits[q].append((s, float(pid), bs))
    return hits

def pick(hits):
    """per query: best + candidates within 10% bitscore"""
    res = {}
    for q, hs in hits.items():
        hs.sort(key=lambda x: -x[2])
        best = hs[0]
        cands = [h for h in hs if h[2] >= CAND_FRAC * best[2]]
        res[q] = (best, cands[:CAND_MAX])
    return res

zy = pick(load_hits(os.path.join(WD, "out/at_vs_ZY300.tsv"), "ZY300"))
sr = pick(load_hits(os.path.join(WD, "out/at_vs_SR1.tsv"), "SR1"))

# ---------- RBH (best hit of subject vs tair10) ----------
rbh = {}
rev_fn = os.path.join(WD, "out/rev_vs_tair10.tsv")
if os.path.exists(rev_fn):
    best = {}
    with open(rev_fn) as f:
        for line in f:
            p = line.rstrip("\n").split("\t")
            s, t, pid, ln, ev, bs = p[0], p[1], float(p[2]), int(p[3]), float(p[4]), float(p[5])
            if ev > 1e-5: continue
            if bs > best.get(s, (0,))[0]:
                best[s] = (bs, t)
    for s, (bs, t) in best.items():
        rbh[s] = t.split(".")[0]  # AT3G12345

# ---------- assemble ----------
allq = set(zy) | set(sr)
out_rows = []
stats = collections.Counter()
for q in sorted(allq):
    agi, sym = q.split("|", 1)
    bz, cz = zy.get(q, (None, []))
    bs_, cs = sr.get(q, (None, []))
    zy_id = bz[0] if bz else None
    sr_id = bs_[0] if bs_ else None
    zy_loci = [c[0] for c in cz]
    sr_loci = [c[0] for c in cs]
    rbh_ok = None
    if zy_id:
        rbh_ok = (rbh.get(zy_id) == agi)
        if sr_id and rbh.get(sr_id) is not None:
            rbh_ok = rbh_ok and (rbh.get(sr_id) == agi)
    # cross-assembly consistency
    cons = "NA"
    if zy_id and sr_id:
        tset = set(conv_z2s.get(zy_id, []))
        cons = "yes" if sr_id in tset else ("no" if tset else "unmapped")
    elif zy_id:
        cons = "zy_only" if conv_z2s.get(zy_id) == [] else "zy_unmapped"
    elif sr_id:
        cons = "sr_only"
    if not bz and not bs_:
        cls = "no_hit"
    elif rbh_ok is False:
        cls = "no_rbh"
    elif len(zy_loci) > 1 or len(sr_loci) > 1:
        cls = "homoeolog_copies"
    else:
        cls = "strict_1to1"
    stats[cls] += 1
    out_rows.append([sym, agi, cls,
                     zy_id or "", ";".join(zy_loci),
                     sr_id or "", ";".join(sr_loci),
                     str(rbh_ok), cons,
                     "%.1f" % bz[1] if bz else "", "%.1f" % bs_[1] if bs_ else ""])

with open(os.path.join(WD, "out/symbol_genome_assign.tsv"), "w", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["symbol", "agi", "class", "ZY300_primary", "ZY300_loci", "SR1_primary", "SR1_loci", "RBH", "cross_assembly", "pid_ZY", "pid_SR"])
    w.writerows(out_rows)

# ---------- coverage vs association records ----------
rc = {}
with open(RECS) as f:
    for line in f:
        p = line.rstrip("\n").split("\t")
        if len(p) == 2 and p[0] != "symbol": rc[p[0]] = int(p[1])
cov = collections.Counter()
for r in out_rows:
    if r[2] in ("strict_1to1", "homoeolog_copies"):
        cov["rec_any_anchor"] += rc.get(r[0].lower(), 0)
    if r[2] == "strict_1to1":
        cov["rec_strict"] += rc.get(r[0].lower(), 0)
print("queries:", len(allq), dict(stats), flush=True)
print("records covered (any class w/ locus):", cov["rec_any_anchor"], flush=True)
print("records covered strict 1:1:", cov["rec_strict"], flush=True)
