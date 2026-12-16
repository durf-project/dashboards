# Theme 3 v2.0: what changed in the data setup

Local candidate, 15 December 2026. Implements Pascal's feedback proposal internally updated 9 December 2026. No new source data, source repairs, GitHub publication or change to the stable v1.1 link.

## Unchanged baseline

The candidate attaches snapshot **740**, baseline run **20261118T075724857675Z**, read-only. Source projections remain in their original location; they are not extracted or copied again. Matching remains **theme3-publications-v9**: DOI first; fallback title + year + full normalized author surname list. Existing type exclusions and institutional-host/PDF-format rules are unchanged. A source-record identity, a publication identity and an attachment entry remain separate units.

| All-source scope, 2021–2025 | v1.1 | v2.0 |
| --- | ---: | ---: |
| Distinct scholarly publications | 268,873 | 268,873 |
| Publications with an observed institutional PDF | 180,527 | 180,527 |
| Publications without an observed institutional PDF | 88,346 | 88,346 |
| Publications with PDF evidence in ≥2 repository endpoints | 16,396 | 16,396 |
| No PDF anywhere in the retained snapshot | 88,238 | 88,238 |
| No selected PDF, but PDF evidence outside the selected records | 108 | 108 |
| Distinct registered source records — diagnostic unit | 320,889 | 320,889 |

The new default selects represented DURF partners: **230,901 publications**, **154,395 with PDFs**, **76,506 without**. That is a selection change, not a changed harvest or identity algorithm. **All available sources (v1.1 scope)** restores the comparison above. The partner map explicitly represents 11 of 16 applicable project partners, via 12 endpoints; absent partners are not counted as zero-output institutions. AMC and VUmc merge for institution totals, not for the inherited endpoint-location measure.

## New evidence and measures

| Area | Previous interpretation | Candidate interpretation |
| --- | --- | --- |
| Access | Publication-record access reports | Access on each eligible institutional PDF; combine reports by distinct publication. Preserve record access separately. |
| Missing PDF | Reported as a gap | Same gap; excluded from the file-access denominator, never inferred Closed. |
| Taverne marker | Legacy first-file/first-licence marker | Inspect every licence of every eligible PDF. |
| Open under Taverne | Marker alone did not establish file openness | Taverne marker and explicit Open access must be on the same PDF. |
| Licences | Partial marker extraction | All licence tokens retained; exclusive publication combinations and separately labelled attachment-entry diagnostics. |
| Traceability | Retained v1 pipeline and audit material | Named file-to-record-to-publication stages, versioned policy, one metric SQL registry, code snapshots, independent source checks and UI/SQL agreement checks. |

All-source results: **149,629** publications have only Open access PDF labels, **28,010** only Embargoed labels and **2,888** both. These sum to **180,527 PDF-bearing publications**. The **88,346** publications without a selected PDF have no file access to assess. Explicit Closed/Restricted PDF labels are absent in this period; that describes the supplied fields, not actual access across Dutch research.

**47,010** publications have a Taverne-marked eligible PDF. **19,829 / 268,873 = 7.4%** have a PDF with both a Taverne marker and Open access reported on that file. The remaining **27,181** have no marked PDF explicitly reported open. This can reflect stale/inconsistent metadata and does not establish real-world closed access. The old marker rule yields **46,469**; it remains a labelled comparison. These three measures are deliberately different.

## Reusable stages

The pipeline is `notebooks/03-full-text-capture/v2/build.py`; policy is `v2/policy.json`; the explicit partner map is `v2/partners.json`; production SQL is `v2/stages.sql`.

| Named stage | Grain | Retained rows | Purpose |
| --- | --- | ---: | --- |
| v2_file_licences | Source record + attachment ordinal | 588,513 | All normalized licence tokens for each source attachment. |
| v2_file_facts | Attachment entry | 588,513 | Original URI/format/host, explicit access, full licence codes, unchanged PDF eligibility, source version label. |
| v2_record_file_facts | Source record | 2,110,712 | PDF evidence, exact access/licence combinations and same-file Taverne flags. |
| v2_record_facts | Source record | 2,110,712 | Existing publication identity + original record metadata + new attachment evidence + institution map. |
| v2_memberships | Publication/source profile | 2,101,766 | Reusable publication aggregation with distinct source-record diagnostics. |
| v2_file_cube | Publication + source/filter dimensions + file-evidence profile | 571,601 | Retains file-entry counts and exact licence codes while supporting publication-cohort filters. |

These are SQL views and materialized tables in the audit database. Row counts are intermediate table sizes across the full retained source, not publication statistics for 2021–2025. Query `v2_file_facts` for individual attachment evidence; join its `record_key` through `v2_record_facts` to a `publication_key`/`publication_id`.

## Inspecting a number

The latest local analysis is named by `notebooks/03-full-text-capture/data/requirements-v2/latest.json`. Its run directory contains:

- `metrics.duckdb`: inspectable facts, profiles and views; `open_audit.sql` attaches the unchanged baseline read-only.
- `sql/`: every stage and institution mapping; local/complete DuckLake metric definitions.
- `reports/`: exact SQL and JSON outputs for both partner-default and all-source comparisons.
- `inputs/<build-attempt>/`: code, policy, partner-map and storyboard snapshots, identified by SHA-256 hashes in `manifest.json`.
- `verification/`: independent raw-field reference queries/results, semantic fixtures, exact UI-generated SQL cases/results and DOM interaction checks.
- `dashboard.json.gz` and `dashboard.html`: retained computation payload and rendered candidate; output checksum in the manifest.

From the dashboard repository root, open the run's `metrics.duckdb`, then execute its `open_audit.sql`. The named views then resolve without requiring the live DuckLake. The source projection paths already point to the original local files.

Every dashboard SQL control can show the local metric query or its complete physical-source DuckLake definitions against `lake.cris.publications` at snapshot 740. The complete query is syntax-checked; it was not re-executed against a changing live source. `v2/metric-definitions.json` is generated from `v2/make_registry.py`, which supplies retained reports and query panels.

Download controls retain the active selection, numerators, denominators, exact access/licence groups, year/institution/publisher results, code hashes and stage checks. Publication-indicator exports identify rows by the retained numeric publication ID, resolvable in the audit database. Publisher-year controls have their own recorded scope. No intermediate metric is an undocumented hardcoded number.

## Rebuilding and verifying

Use Python with `duckdb`, Node.js and the local Happy DOM installation. Run from the `dashboards` repository root:

```sh
python3 notebooks/03-full-text-capture/v2/build.py
python3 notebooks/03-full-text-capture/v2/probe/verify.py
node notebooks/03-full-text-capture/v2/probe/test_model.mjs
python3 notebooks/03-full-text-capture/v2/probe/verify_client_sql.py
node notebooks/03-full-text-capture/v2/probe/test_ui.mjs
```

A normal build creates a new run. `--resume-run <run-path>` can rebuild presentation from retained facts only when the parent database hash, fact SQL, policy and partner map are unchanged. Each attempt keeps its code snapshot and prior manifest. A failed build keeps a failed manifest; it is not promoted to the latest successful run. The original source has its own snapshot manifest and projection checksums; the candidate references that lineage rather than duplicating raw data.

The completed candidate passes 23 retained input checksum checks, seven build invariants, seven independent raw-source selection checks, eight semantic fixtures, 144 client/SQL metric comparisons and DOM interaction checks (current check count in `verification/validation-manifest.json`). All 18 complete physical-source queries parse successfully; they were not run against live DuckLake.

Verification covers source integrity, unchanged headline counts, same-file Taverne linkage, second licence entries, non-PDF/external exclusion, missing access, no-file versus Closed, Metadata-only source labels, empty populations, deduplicated file-access groups, filtered denominators, publisher attribution and client/SQL agreement. DOM checks exercise actual filters, Select all/Clear/Reset, publisher controls, embeds, SQL dialogs and audit download actions without opening a browser. Layout has not been visually checked in a browser.

## Evidence limits and release

A qualifying institutional PDF URL remains a proxy. No download, main-text role, permanent preservation, independent storage, live legal openness or upstream completeness has been established. File version labels are retained without introducing a new eligibility rule. Source harvest is reported as April 2026 by the proposal; extraction and calculation dates are separate. Publication-year cohorts at one snapshot are not a deposit-progress time series.

`static-v2.0.html`, `exports/DURF_Theme3_Dashboard_v2.0.html` and `STORYBOARD-v2.0.md` are local candidates. v2.0 denotes an updated analysis/story contract, not better data. The existing v1.1 page, storyboard and latest redirect remain unchanged. The excluded v1.1.1 review candidate contributes no requirements to this release.

## Presentation revision — 16 December 2026

All primary visuals now stay on one page, with the existing side filters. Detailed definitions, reconciliation, attachment diagnostics and SQL expand from clearly labelled per-section methods controls. Institution/year/type supporting tables expand separately. Attached-PDF access has a directly labelled bar chart using the unchanged exclusive category counts; its table remains inspectable.

The opening missing-PDF percentage remains prominent. A visible incomplete-data/work-in-progress banner lists selected institutions and missing DURF partners and remains visible in embeds. Source-coverage details expand from that banner. This revision changes presentation only; the same fact tables, metric registry, model, source snapshot and policies are reused. The storyboard and calculation history follow the same v2.0 candidate.

## Metric governance and wider panels — 16 December 2026

Versioned contracts and their decision log are now in `v2/governance/`. The dashboard reads registered definitions, denominators and decision statuses directly. Generated readable views are `docs/theme-3-metric-register.md` and `docs/theme-3-metric-change-report.md`; the workflow is in `docs/theme-3-metric-governance.md`. Each successful build retains a separate governed ledger and comparison, with data, rules, selection and release identities kept distinct. Changed meanings require a new metric ID/version; technical validation is separate from business agreement. Current v2 Taverne definitions remain explicitly provisional.

Chart and takeaway content occupies the wider left side of each panel, with exploration/method controls on the right at desktop widths. The layout uses larger gaps and stacks tools below charts on narrower screens. The opening missing-PDF percentage and coverage warning remain visible. These presentation and governance additions preserve the current metric values.

## Access-type filter and overlap counts — 16 December 2026

The sidebar now uses visible checkbox lists for institutions, publication types and supplied source access labels. Source presets use radio choices; year controls remain unchanged. PDF-access and Taverne sidebar controls have been removed. Missing Closed/Hybrid labels are not invented.

Access selections retain whole matched publications and their records in the other active filters. The new source-access breakdown deduplicates publication/access pairs; repeated reports of the same access type do not add counts. Percentages of distinct publications appearing in multiple categories, differing across institutions, or having multiple reports within an institution are retained separately. The cross/within groups may overlap; primary publication and PDF totals stay deduplicated. New ruleset 2.1.1 and register 1.1.1 retain the previous semantic locks. Independent raw-field references and six deliberately repeated-report fixtures check this behavior.

## Partner-only reporting and panel interactions — 16 December 2026

D007 supersedes the earlier all-source preset described above: the current dashboard has no source-selection control and uses only partner records. `v2_partner_publication_evidence` materializes partner-only all-snapshot PDF location/supporting-file evidence; `v2_record_facts` enforces the partner universe. The original master snapshot remains read-only. Main counts stay 230,901 publications and 154,395 with PDF evidence. The revised redundancy scope gives 10,268 publications in two or more partner endpoints and 65 with PDF evidence outside the selected partner records/year/type. This is a declared scope change, not new source data.

Main-chart actions sit above the chart. Expanded tables and methods have specific SQL and embed controls. Table embeds retain their selected institution/publisher/year context. The divider between the chart and its details is adjustable by pointer and keyboard; opening a view automatically gives it reading room and reveals the resize cue.

## PDF-bearing redundancy and publisher access detail · 16 December 2026

D008 keeps the overview PDF cohort unchanged and uses it as the redundancy denominator: 154,395 publications, split into 144,127 at one partner endpoint and 10,268 at two or more. No-PDF publications are excluded from this view. The chart, institution/year tables, SQL, metric register and downloadable calculation audit use this same PDF-bearing cohort. Locations still span the retained partner snapshot. See multi_repository_pdf_share 3.0.0, register 1.3.0, ruleset 2.3.0 and docs/theme-3-copy-access-redundancy-audit.md. Snapshot 740 and matching v9 are unchanged.

Publisher detail includes source Access status counts and publisher-total shares. Source publication access and attached-file access remain separate. Different source labels can overlap; identical reports are counted once. Main section 03 is labelled Access status.
