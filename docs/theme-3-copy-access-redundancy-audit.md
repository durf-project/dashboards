# Theme 3: PDF copies, source access and redundancy audit

16 December 2026 · retained snapshot 740 · matching v9 · DURF partners · 2021–2025 · existing type exclusions. No new extraction or live URL verification.

## Copy evidence and access are different questions

The unchanged PDF proxy requires an institutional-hosted PDF URI. An embargoed or restricted file can satisfy it. “Missing PDF” means no qualifying link was observed; it does not mean inaccessible to the public.

| Source publication label | Distinct publications | Institutional PDF observed | No PDF observed |
| --- | ---: | ---: | ---: |
| Embargoed | 27,808 | 27,761 | 47 |
| Restricted | 3 | 3 | 0 |
| Combined selected cohort | 27,811 | 27,764 | 47 |

47 / 27,811 rounds to 0.2%. Counting only PDF evidence on records carrying those selected access labels also gives 47 missing; the result is not caused by evidence borrowed from Open access records. Only three Restricted publications are supplied, so this is not a representative count of all paywalled publications. Unknown and Metadata only must not be recoded as Closed.

Among all 76,506 selected publications without PDF evidence, exact supplied-label combinations are: Unknown only 61,080; Metadata only 15,000; Open access only 250; Metadata only + Unknown 120; Embargoed only 47; Open access + Unknown 8; Metadata only + Open access 1. These exclusive patterns reconcile to 76,506.

## Repository overlap and observed PDF copies

Raw records give 230,901 distinct selected publications. Of these, 30,222 appear as metadata in two or more partner repository endpoints. Only 10,268 have qualifying PDF evidence in at least two endpoints. The other 19,954 shared-record publications do not have a second observed PDF. This does not measure co-authorship. Multiple endpoints can belong to one institution (AMC/VUmc); 10,219 publications have PDF evidence across at least two mapped institutions. Current metric retains repository endpoints, as agreed.

The original 4.4% is 10,268 / 230,901. Independent reconstruction from raw attached-file URI, host and format gives zero per-publication mismatches with the curated location table. DOI identities contribute 10,116 of the multi-repository publications; fallback identities contribute 152. Matching failures or incomplete harvest can still hide copies; arithmetic validation does not establish source completeness.

D007 excludes non-partner repositories. A diagnostic including their PDF links raises the count to 16,262 among the same selected identities. This diagnostic is not part of the dashboard and does not change its partner-only scope.

## D008: show the distribution within the PDF-bearing cohort

Use exactly the same 154,395 PDF-bearing publications as the overview. Determine their locations across the retained partner snapshot. Do not include the 65 publications whose only PDF evidence is outside active selection records/year/type. All 65 have only one observed partner endpoint.

| PDF locations | Publications | Share of selected PDF-bearing publications |
| --- | ---: | ---: |
| One partner repository | 144,127 | 93.3% |
| Two or more partner repositories | 10,268 | 6.7% |
| Total | 154,395 | 100.0% |

No-PDF publications are absent from this view. The opening missing-PDF measure and overall distinct publication counts are unchanged. The new denominator is recorded in metric multi_repository_pdf_share 3.0.0, D008, register 1.3.0 and ruleset 2.3.0. Earlier locks remain intact.

## Inspection and repeatability

Run `v2/probe/audit_embargo_restricted.py` and `v2/probe/audit_redundancy.py` from the retained environment. Each creates a new timestamped audit under the current run's `verification/` directory, preserving SQL, complete result tables, source manifest hash, script hash, samples and scope. No source database is modified. The latter compares raw location counts with every selected publication in the curated table and separately reconstructs locations from raw attached files. Model/SQL checks also cover filters, empty selections and per-year/per-institution denominators.

Current retained run: `notebooks/03-full-text-capture/data/requirements-v2/runs/20261216T121130027741Z`. Latest detailed redundancy audit at writing: `verification/redundancy-audit/20261216T123556002716Z`; embargo audit: `verification/embargo-restricted-audit/20261216T122937276988Z`. Runs contain local data and stay outside Git; audit scripts, storyboard, metric definitions, decisions and dashboard are versioned in Git.

Publisher detail adds distinct publication counts per supplied access label, with publisher-total denominators. Repeated same-label reports collapse across institutions; different labels can overlap. This column is publication-record access, not inferred publisher openness or file access. Inspected SQL and embedded detail use the same local institution/search and active access choices.
