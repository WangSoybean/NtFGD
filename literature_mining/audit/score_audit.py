#!/usr/bin/env python3
"""Score hand-validated precision from audit_sample.csv (filled J_* columns).

Judgment code per column:
  Y = correct, N = wrong, U = unjudgeable (abstract unavailable/inconclusive)
  (blank = not yet annotated; excluded)

Association precision (the number the reviewer wants):
  A pair is TRUE only if J_gene=Y and J_assoc=Y (and J_trait=Y for main strata).
Outputs overall precision + 95% Wilson CI, per-stratum, per-species-group,
per-confidence fields, and an error breakdown.
"""
import csv, sys, math
from collections import Counter, defaultdict

path = sys.argv[1] if len(sys.argv) > 1 else 'audit_sample.csv'
rows = list(csv.DictReader(open(path)))

def norm(v):
    v = (v or '').strip().upper()
    return v if v in ('Y', 'N', 'U') else None

def wilson(k, n, z=1.96):
    if n == 0: return (0, 0, 0)
    p = k / n
    d = 1 + z*z/n
    c = (p + z*z/(2*n)) / d
    h = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return p*100, (c-h)*100, (c+h)*100

def group_of(r):
    sp = r['species'].strip()
    if sp.startswith('Nicotiana'): return 'tobacco'
    if sp == '': return 'species_unlabeled'
    return 'cross_species'

done, skip = [], []
for r in rows:
    jg, ja, jd, jt, jo = (norm(r.get(k)) for k in ('J_gene','J_assoc','J_direction','J_trait','J_overall'))
    if ja is None and jo is None:
        skip.append(r); continue
    done.append(r)

print(f"Annotated: {len(done)} | Pending: {len(skip)}\n")

def report(name, subset, require_trait=True):
    judged = []
    for r in subset:
        jg, ja = norm(r['J_gene']), norm(r['J_assoc'])
        jt = norm(r['J_trait'])
        if ja is None: continue
        if jg is None: jg = ja  # fallback if only overall judged
        ok = (jg == 'Y' and ja == 'Y' and (jt == 'Y' or not require_trait or jt is None))
        unj = 'U' in (jg, ja) or (require_trait and jt == 'U')
        judged.append((r, ok, unj))
    n = sum(1 for _, _, u in judged if not u)
    k = sum(1 for _, ok, u in judged if ok and not u)
    u = sum(1 for _, _, x in judged if x)
    if n:
        p, lo, hi = wilson(k, n)
        print(f"{name:38s} n={n:4d} correct={k:4d} unjudgeable={u:2d}  precision={p:5.1f}% (95% CI {lo:.1f}-{hi:.1f}%)")
    else:
        print(f"{name:38s} (no judged rows)")

main = [r for r in done if r['stratum'] == 'main']
report('MAIN sample - overall (headline)', main)
for g in ('tobacco', 'cross_species', 'species_unlabeled'):
    report(f'  by species: {g}', [r for r in main if group_of(r) == g])
report('TOBACCO oversample', [r for r in done if r['stratum'] == 'tobacco_oversample'])

# component-level error rates
for col, label in (('J_gene','gene identity correct'), ('J_assoc','gene-trait association supported'),
                   ('J_direction','regulation direction correct'), ('J_trait','trait mapped to controlled term')):
    c = Counter(norm(r.get(col)) for r in done)
    n = c['Y'] + c['N']
    if n: print(f"\n{label}: {c['Y']}/{n} = {100*c['Y']/n:.1f}%  (U={c['U']})")

# error reasons for wrong rows
bad = [r for r in done if norm(r['J_assoc']) == 'N' or norm(r['J_gene']) == 'N']
if bad:
    print(f"\nWrong pairs ({len(bad)}), notes breakdown:")
    nc = Counter((r.get('notes') or '').strip().lower() for r in bad)
    for k2, v in nc.most_common(15):
        print(f"  {v:3d}  {k2 or '(no note)'}")
    with open('error_cases.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=bad[0].keys(), extrasaction='ignore')
        w.writeheader(); w.writerows(bad)
    print("  -> written to error_cases.csv")
