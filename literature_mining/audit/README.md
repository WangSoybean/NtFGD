# Human validation of literature-mined gene–trait associations

Files here are the evidence behind the precision figure quoted in the
manuscript (**82.9%, 95% Wilson CI 77.4–87.4%**):

| File | Content |
|---|---|
| `audit_sample.csv` | the fixed random sample drawn from the deployed association set: main simple-random stratum n=250 (seed 20261125) from trait-labeled pairs, Nicotiana-specific oversample n=79, unlabeled-trait oversample n=50 (total 379); includes PMID, abstract text, extracted fields and the four judgment columns (`J_gene`, `J_assoc`, `J_trait`, `J_direction`; Y/N/U) |
| `audit_sample_annotated.csv` | the same sample after annotation, with per-record notes |
| `error_cases.csv` | all records judged incorrect (the failure taxonomy cited in Tables S8–S9) |
| `score_audit.py` | recomputes precision (pass = J_gene=Y ∧ J_assoc=Y ∧ J_trait=Y where applicable; U excluded from denominator) with Wilson intervals, per stratum / species group / confidence class |
| `build_supp.py` | regenerates the Supplementary Tables S8–S9 bookkeeping from the annotated sample |

Run:

```bash
python score_audit.py audit_sample_annotated.csv
```

A record counts as a true gene–trait association only if it passes all
applicable criteria (gene identity, association support, controlled-term
mapping, and regulation direction where stated); records inconclusive
from the abstract alone are excluded from the denominator.
