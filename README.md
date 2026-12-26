# SAVGS systematic review — reproducibility package

**Manuscript:** *Series active variable geometry suspension (SAVGS): a systematic review of mechanical architectures, modeling, actuation, control, optimization, and experimental validation*  
**Target journal:** PLOS ONE · **Package revision:** 26 December 2026  
**Authors:** Alireza Gandomi (corresponding), Masoud Masih-Tehrani, Pooria Makrooni, Sahand Bakhtiarani  
**Citation metadata:** [`CITATION.cff`](CITATION.cff) · **Licences:** [`LICENSE`](LICENSE) (code, CC BY 4.0), [`LICENSE-DATA`](LICENSE-DATA) (data, CC0 1.0)

This repository holds the reproducibility materials for a systematic review of series active variable geometry suspension (SAVGS) and related road-vehicle geometry-actuation systems, reported following PRISMA 2020, PRISMA-S, and SWiM. It contains the search and screening records, the extraction and appraisal datasets, the reassessment of the previously unretrieved reports, the analysis and validation scripts, the figure sources, and the validation outputs.

## Final flow at a glance

```
6,470 identified  (6,225 database/search-interface + 245 other methods)
  − 3,435 duplicates − 4 metadata-less  =  3,031 unique records
  → Stage-A automation triage: 77 kept, 2,895 flagged
      27 recovered by the targeted gap audit
       3 recovered by the December 2026 keyword re-scan
       2,865 never individually screened (disclosed limitation)
  → 59 SUP-02 records ingested after Stage A and screened directly
  → 166 records screened by the four-author panel
  →  81 excluded at title/abstract  →  85 reports sought
  →  55 not retrieved (per-report reasons documented)
  →  30 assessed for eligibility  →  2 excluded at full text
  →  28 studies included (19 SAVGS-lineage + 9 contextual; 23 T1 / 3 T2 / 3 T3)
```

## Repository layout

| Path | Contents |
|---|---|
| `data/` | Canonical flow counts, reference verification ledger, automation-gap audit sheet, keyword re-scan of excluded titles, SUP-02 ingestion audit, and the reassessment of the 15 previously unretrieved reports |
| `supplementary/` | S4 extraction dataset (28 studies × 23 fields), S5 appraisal codebook and aggregates, and the S1–S10 supporting-information descriptions |
| `figures/` | Editable TikZ and matplotlib figure sources, figure data, and the figure build script |
| `scripts/` | Flow reconciliation, Stage-A gate reconstruction and re-scan, dated update search, S5 table generation, and the two validators |
| `audit/` | Final adjudication log, the 15-report reassessment record, S5 aggregates, Stage-A reconstruction report, and validation outputs |
| `protocol/` | Historical protocol documents with resolution notes and the amendment log (AM-01..AM-06) |
| `submission/` | Cover letter, author declarations, data availability, and the submission checklist |
| `docs/` | Reproducibility notes and the final validation and audit report |

## How to reproduce the checks

Requires Python 3.9+ (standard library only for the validators). For rebuilding figures and the supporting-information PDFs, a LaTeX engine is needed (`tectonic` or `pdflatex`) plus matplotlib for the maturity chart.

```sh
python3 scripts/validate_counts_vFinal.py                      # 111/111 checks (proof mode)
python3 scripts/validate_counts_vFinal.py --mode submission   # 114/114 checks
python3 scripts/validate_audit_additions.py                   # bibliography / ledger / dataset checks
python3 scripts/rebuild_S5_table.py                            # regenerate the S5 LaTeX table from the CSV
sh figures/build_figures.sh                                    # TENGINE=tectonic if pdflatex is unavailable
```

Latest results: **111/111** (proof), **114/114** (submission), and all audit-addition checks pass — see `audit/VALIDATION_2026-12-26_FINAL.txt`.

## What is here and what is in the archival deposit

This repository carries the analysis code, the figure sources, the documentation, and the compact datasets. Some record-level ledgers are too large for comfortable version control and are deposited in full in the archival package (`REPRODUCIBILITY_PACKAGE_deposit.zip`; the Zenodo DOI is assigned at deposit):

| Dataset | Here | In the deposit |
|---|---|---|
| Record-level disposition ledger (3,031 rows) | aggregate counts, audit sheets | full 3,031-row CSV |
| Master record database (3,031 rows) | — | full CSV |
| S5 row-level appraisal dataset (140 rows) | codebook + aggregates | full CSV and typeset table |
| Automation re-scan dispositions (545 hits) | — | full CSV |
| Raw search exports (Crossref/arXiv payloads) | update-search report | full payloads |
| Typeset supporting information (S1–S10) | — | PDFs |

The compact files here are complete for their scope: the automation-gap audit sheet lists all 27 recovered records with their decisions, and the remaining 2,865 automation-excluded records share the single disposition `automation_excluded_not_reviewer_screened` (aggregate counts in `data/flow_counts_vFinal.json`).

## Screening personnel and AI assistance

All four authors screened, extracted, and appraised collaboratively. Each record was prepared as a candidate decision record with AI assistance and then reviewed and decided by the panel against the documented eligibility criteria, with an explicit reason code per decision. AI assistance supported record preparation and drafting only; it made no eligibility, extraction, appraisal, or scientific decision, and no decision was accepted without human verification. Because M. Masih-Tehrani is a co-author of five included studies, of the 2026 competing review, and of two unretrieved reports, the records for which he is a co-author were assessed and adjudicated by A. Gandomi under a declared conflict-of-interest recusal.

The panel did not conduct independent duplicate screening in which two reviewers screen the same records separately, so no inter-rater agreement statistic is reported.

## Data provenance and attribution

- Search dates: 2–3 November 2026 (original), 20 December 2026 (dated update search). Historical search dates and study dates are unchanged by later revisions.
- Source exports retain their original Crossref/arXiv query identifiers and dates; each derived file names the script that generated it.
- Bibliographic records were verified against Crossref DOI records and a second independent index (OpenAlex, Semantic Scholar, or DOAJ); see `data/reference_ledger.csv`.
- Copyrighted full-text articles are **not** included and must not be redistributed. DOIs are provided so that readers can obtain the articles through their institutions.

## Citation

If you use this repository, please cite it using the metadata in `CITATION.cff` and cite the published article. The archival DOI is added to `CITATION.cff` when Zenodo mints it; no DOI is claimed before it exists.

## Licence

- Scripts, figure sources, and documentation: **CC BY 4.0** (`LICENSE`).
- Data files (CSV, JSON, Markdown records): **CC0 1.0** (`LICENSE-DATA`).
- Copyrighted publisher content: not included, not covered by either licence.
