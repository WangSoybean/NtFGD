# Release checklist (tying the code to the manuscript)

Reviewer comment #3 asks for a release tied to the manuscript's counts
and analyses. Work through this list before submitting the revision.

- [x] **Literature-mining scripts** — the four scripts and `config/` are
      now in `literature_mining/` (normalised; `2.merge_pubmed.py`
      re-encoded GBK → UTF-8).
- [ ] **Revoke & rotate the previously hard-coded API key** — the old
      key was committed publicly; see `SECURITY.md`. Required before the
      release.
- [x] **Set the ontology filename** — the repository file was renamed to
      `StructuredTobaccoBreedingTraitOntology.json`, exactly as cited in
      the Methods (`docs/ontology_note.md`). Nothing left to edit unless
      you prefer to change the manuscript instead.
- [x] **Fill the version table** in `docs/workflows.md` — done, using the
      versions stated in the manuscript Methods (Manuscript-v7).
- [ ] **Reconcile the remaining manuscript-side items** in
      `docs/workflows.md` (all now require *manuscript* edits, the code
      is authoritative):
  - [ ] gene-ID conversion: ✅ resolved — the Methods now describe the
        jcvi/LAST two-tier pipeline that was actually run; audit script
        and truth sets are committed (`gene_id_conversion/audit/`).
  - [ ] InterProScan version: working notes show `5.76-107.0`; the
        manuscript says v5.77 — change the manuscript to the version
        actually run.
  - [ ] QUAST `--large` / BUSCO run against **both** `embryophyta_odb12`
        and `eudicotyledons_odb12` (+ transcriptome mode on CDS): state
        the parameters actually used in the manuscript.
  - [ ] name GuideScan and LAST in the manuscript Methods.
- [x] **DE workflow + worked example committed** —
      `differential_expression/` (production script + PRJNA533932
      example outputs).
- [x] **ID-conversion audit artifacts committed** —
      `gene_id_conversion/audit/` (script, sampled pairs, FASTAs,
      per-pair BLASTP hits).
- [x] **Literature-audit sample + scoring script committed** —
      `literature_mining/audit/`.
- [x] **A `CHANGELOG.md`** describing this release.
- [ ] **Tag the release**: `git tag -a v1.02 -m "manuscript release v1.02"`
      and `git push origin v1.02`. The tag must be exactly **`v1.02`** —
      the manuscript cites "release v1.02" (the old tag `NtFGD-code-v1.0`
      predates these additions).
- [ ] **Archive on Zenodo** to mint a DOI and add it to `CITATION.cff`.
- [ ] **Data availability statement**: list the accessions / repositories
      for raw reads, assemblies and annotation resources (done in the
      manuscript; keep in sync).
- [x] **Update `CITATION.cff`**: repository URL and version set; the
      author list still needs the full manuscript author list.
- [ ] **Cite the tag in the manuscript** ("release v1.02") — done in the
      Availability statement.

## Suggested Zenodo / data deposition

| Item | Where |
|---|---|
| Code | this GitHub repo (tagged) + Zenodo DOI |
| Raw RNA-seq reads | SRA/ENA (BioProject accession) |
| Genome / CDS / protein FASTA, GFF3 | Zenodo or a genome portal |
| Annotation databases (eggNOG, InterPro) | public releases; record versions |

Record every accession in the manuscript's Data Availability section and
in `docs/workflows.md`.
