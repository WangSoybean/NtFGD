#!/usr/bin/env python3
"""Build supplementary materials for R3-M2 (Tables S8/S9/S6-addendum + Supplementary Data)."""
import csv, json, math, zipfile, os
from collections import defaultdict
from openpyxl import Workbook

BASE="/home/wangsb/.openclaw/workspace/2026-11-25-知识库精度验证"
OUT=os.path.join(BASE,"supp_out"); os.makedirs(OUT,exist_ok=True)

CMAP={
 'Loss-of-function mutant':['knockout','knock-out','mutation','mutant','mutant analyses','loss-of-function mutation','loss-of-function mutations','crispr/cas9 knockout','crispr/cas9-edited mutants','deletion','inactivation','functional disruption','genetic complementation','functional variation','mutant and overexpression analysis'],
 'Overexpression / ectopic expression':['overexpression','ectopic expression','overexpression and silencing system','transgenic arabidopsis','transgenic study'],
 'RNAi / VIGS knockdown':['knockdown','silencing','gene silencing','gene-silencing','virus-induced gene silencing','virus-induced silencing','vigs (knockdown)','vigs silencing','rna interference','rna interference suppression','rnai','rnai-mediated disruption','rnai-mediated knockdown','rnai silencing','antisense reduction','antisense suppression','suppression','down-regulation'],
 'Correlative / natural variation':['correlation','expression analysis','qrt-pcr analysis'],
 'Mechanistic / assay only':['assay','transgenic assay'],
 'Other / unclear':['epigenetic editing','genetic manipulations'],
}
V2C={v:c for c,vs in CMAP.items() for v in vs}
GCLS={}
for cls,ids in {
 'G1 gene fabrication / gene-abstract pairing error':[82,143,202,226,270,285,300,316,339],
 'G2 organism outside crop scope (fungal/bacterial/insect/human)':[21,33,41,44,54,81,112,147,153,206,224,242,332,333,342,343,361,365,371],
 'G3 species label error (host recorded instead of gene-source species)':[252,259,267,272,276,287,288,313,320],
 'G4 trait misassignment to controlled term':[7,69,76,111,129,166,234,245],
 'G5 regulation direction contradiction':[23],
 'G6 insufficient functional evidence':[134,157,293,335],
 'G8 other borderline judgement':[10,15,28,32,124,204],
}.items():
    for i in ids: GCLS[i]=cls
assert sum(1 for v in GCLS.values())==56

def wil(k,n):
    z=1.96;p=k/n;d=1+z*z/n;cc=(p+z*z/(2*n))/d
    h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return 100*p,100*(cc-h),100*(cc+h)

rows=list(csv.DictReader(open(os.path.join(BASE,'audit_sample_annotated.csv'))))
def state(r):
    G,A,T=(r['J_gene'].strip(),r['J_assoc'].strip(),r['J_trait'].strip())
    if 'N' in (G,A,T): return 'w'
    if 'U' in (G,A): return 'u'
    if T=='U': return 'a'
    return 'c'

wb=Workbook()

# ---------- Table S8 ----------
ws=wb.active; ws.title="Table S8"
def put(r,*v):
    for i,x in enumerate(v,1): ws.cell(row=r,column=i,value=x)
put(1,"Table S8. Manual validation of LLM-extracted gene-trait associations (audit design, headline results, precision by evidence class).")
put(3,"Audit design")
put(4,"Extraction corpus","151,029 PubMed publications with abstracts (173,134 records retrieved); 68,203 judged breeding-relevant")
put(5,"Extracted gene-trait pairs","87,979; of which 56,703 carry one of 64 controlled trait terms (the deployed association set); 31,254 carry no trait assertion; 22 carry off-list labels")
put(6,"Sample","seed 20261125; main simple-random n=250 from the 56,725 trait-labeled pairs; Nicotiana-specific oversample n=79 (80 drawn, 1 duplicate of main removed); unlabeled-trait oversample n=50; total 379")
put(7,"Judgement rule","correct only if gene identity = Y AND association support = Y AND controlled-term mapping = Y; any N = incorrect; gene/association U excluded from denominator; all abstracts taken from local PubMed mirror (100% coverage)")
put(8,"Curators","curator A rated all 379; curator B independently re-checked all 56 failed records + 100 random passing records; agreement 156/156 (Cohen's kappa = 1.0; verification design oversamples failures by construction)")
put(10,"Headline precision")
for i,(name,ok,un) in enumerate([
 ("Main random sample (n=250; 217 judgeable)",180,217),
 ("Nicotiana-specific strata combined (n=85; 75 judgeable)",61,75)]):
    p,lo,hi=wil(ok,un); put(11+i,name,round(p,1),f"{lo:.1f}-{hi:.1f}")
put(13,"Component accuracies","gene identity 345/354 (97.5%); association support 308/348 (88.5%); direction (where stated) 112/118 (94.9%); controlled-term mapping 284/295 (96.3%)")
put(15,"Precision by evidence class (main + Nicotiana strata; n excludes unjudgeable)")
put(16,"Evidence class","n","correct","wrong","ambiguous","unjudgeable","precision %","95% CI")
agg=defaultdict(lambda:{'c':0,'w':0,'a':0,'u':0})
for r in rows:
    if r['stratum'] not in ('main','tobacco_oversample'): continue
    agg[V2C[r['evidence'].strip().lower()]][state(r)]+=1
ri=17; tot={'c':0,'w':0,'a':0,'u':0}
for c in sorted(agg):
    d=agg[c]; n=d['c']+d['w']+d['a']; p,lo,hi=wil(d['c'],n)
    put(ri,c,n,d['c'],d['w'],d['a'],d['u'],round(p,1),f"{lo:.1f}-{hi:.1f}"); ri+=1
    for k in tot: tot[k]+=d[k]
n=tot['c']+tot['w']+tot['a']; p,lo,hi=wil(tot['c'],n)
put(ri,"TOTAL (main + Nicotiana strata)",n,tot['c'],tot['w'],tot['a'],tot['u'],round(p,1),f"{lo:.1f}-{hi:.1f}")
put(ri+2,"Note","Evidence class is taken from the extraction output field 'evidence'; the value-to-class dictionary is published in score_audit.py (Supplementary Data) so this table is exactly reproducible.")

# ---------- Table S9 ----------
ws9=wb.create_sheet("Table S9")
def put9(r,*v):
    for i,x in enumerate(v,1): ws9.cell(row=r,column=i,value=x)
put9(1,"Table S9. Error taxonomy of the 56 incorrect associations identified in the manual audit.")
put9(3,"Category","n")
order=["G1 gene fabrication / gene-abstract pairing error","G2 organism outside crop scope (fungal/bacterial/insect/human)","G3 species label error (host recorded instead of gene-source species)","G4 trait misassignment to controlled term","G5 regulation direction contradiction","G6 insufficient functional evidence","G8 other borderline judgement"]
cnt=defaultdict(int)
for c in GCLS.values(): cnt[c]+=1
r0=4
for i,cls in enumerate(order): put9(r0+i,cls,cnt[cls])
put9(r0+len(order),"TOTAL",56)
hdr=["class","sample_id","stratum","pmid","pubmed_url","gene_raw","gene_normalized","species","evidence","direction","phenotype","StandardTraits","J_gene","J_assoc","J_direction","J_trait","curator note"]
r1=r0+len(order)+3
put9(r1,"Detail records"); r1+=1
put9(r1,*hdr); r1+=1
notes_fix={361:"non-plant organism (fungal) out of crop scope",365:"non-plant organism (bacterial) out of crop scope",371:"non-plant organism (bacterial) out of crop scope"}
bad=[r for r in rows if 'N' in (r['J_gene'].strip(),r['J_assoc'].strip(),r['J_trait'].strip())]
bad.sort(key=lambda r:(order.index(GCLS[int(r['sample_id'])]),int(r['sample_id'])))
for r in bad:
    sid=int(r['sample_id'])
    put9(r1,GCLS[sid],sid,r['stratum'],r['pmid'],r['pubmed_url'],r['gene_raw'],r['gene_normalized'],r['species'],r['evidence'],r['regulation_direction'],r['phenotype'],r['StandardTraits'],r['J_gene'],r['J_assoc'],r['J_direction'],r['J_trait'],(r['notes'] or '').strip() or notes_fix.get(sid,''))
    r1+=1

# ---------- Table S6 addendum ----------
ws6=wb.create_sheet("Table S6 addendum")
def put6(r,*v):
    for i,x in enumerate(v,1): ws6.cell(row=r,column=i,value=x)
pt=json.load(open(os.path.join(BASE,'_per_trait.json')))
# edges per trait (lowercase gene dedup)
edges=defaultdict(set)
for r in csv.DictReader(open(os.path.join(BASE,'gene_trait_pairs.tiered.csv'))):
    tr=r['StandardTraits'].strip()
    if tr in pt and 'production' in r['tier'].strip().lower():
        edges[tr].add(r['gene_normalized'].strip().lower())
put6(1,"Table S6 addendum. Counts of the literature-derived layer in the deployed resource, with validation tiers per trait.")
put6(3,"Total extracted pairs",87979)
put6(4,"Pairs carrying one of the 64 controlled trait terms (deployed association set)",56703)
put6(5,"Pairs without trait assertion (UNKNOWN)",31254)
put6(6,"Pairs with off-list trait labels (excluded from the resource)",22)
put6(7,"Validated (production) tier pairs (cross-pass consistency)",41996)
put6(8,"Candidate tier pairs (labeled; explicitly flagged in the interface)",14707)
put6(9,"Non-redundant validated gene-trait edges (case-insensitive gene dedup)",25926)
put6(10,"- direction consistent",23016)
put6(11,"- direction conflicting (flagged, not used for directional claims)",2910)
put6(12,"Publications with at least one association",32471)
put6(14,"Trait","labeled pairs","production pairs","candidate pairs","validated edges (unique genes)")
r6=15
for tr in sorted(pt,key=lambda x:-(pt[x]['prod'])):
    put6(r6,tr,pt[tr]['prod']+pt[tr]['cand'],pt[tr]['prod'],pt[tr]['cand'],len(edges[tr])); r6+=1

xlsx=os.path.join(OUT,"Supplementary Table S8-S9-S6add-20261125.xlsx")
wb.save(xlsx); print("xlsx:",xlsx)

# ---------- Supplementary Data ----------
SD=os.path.join(OUT,"Supplementary-Data-R3M2"); os.makedirs(SD,exist_ok=True)
cols=rows[0].keys()
pub_cols=[c for c in cols if c!='abstract']
with open(os.path.join(SD,"audit_sample_annotated.csv"),'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=pub_cols+['error_class'],extrasaction='ignore')
    w.writeheader()
    for r in rows:
        d=dict(r); d['error_class']=GCLS.get(int(r['sample_id']),'')
        w.writerow(d)
print("published annotated csv written")
