# Theme 3 v2.1

The primary unit is a deduplicated scholarly publication. Snapshot 740, publication matching and the institutional-PDF proxy stay unchanged. File access and Taverne use individual attachment evidence. The stable dashboard link redirects to v2.1; the versioned v1.1 release remains unchanged.

Open `../../../exports/DURF_Theme3_Dashboard_v2.0.html` for the standalone dashboard, or `../static-v2.0.html` for the page using shared online DURF assets. Storyboard: `../STORYBOARD-v2.0.md`. Full setup and before/after comparison: `../../../docs/theme-3-v2-data-setup.md`. Requirement mapping: `../../../docs/theme-3-v2-requirements-traceability.md`.

Run all commands from the dashboard repository root. Python needs `duckdb`; Node needs Happy DOM for the DOM checks. The DOM harness uses the existing workspace installation, or the module path supplied in `THEME3_HAPPY_DOM_MODULE`.

```sh
python3 notebooks/03-full-text-capture/v2/build.py
python3 notebooks/03-full-text-capture/v2/probe/verify.py
node notebooks/03-full-text-capture/v2/probe/test_model.mjs
python3 notebooks/03-full-text-capture/v2/probe/verify_client_sql.py
node notebooks/03-full-text-capture/v2/probe/test_ui.mjs
python3 notebooks/03-full-text-capture/v2/probe/seal_validation.py
```

A normal build creates a new run under `data/requirements-v2/runs/`. The parent source is attached read-only and its recorded input checksums are verified. Named tables/views, SQL, metric reports, code/policy/storyboard snapshots and checks remain inspectable. `data/requirements-v2/latest.json` identifies the successful build, not a validation approval. `verification/validation-manifest.json` seals the passing verification artifacts for the exact built HTML and code.

To regenerate presentation from unchanged derived facts, use `build.py --resume-run <run-path>`. Changed fact SQL, policy, partner map or parent database requires a new run. Earlier build-attempt manifests and input snapshots remain retained. Builds regenerate the versioned v2 page; release promotion separately updates the stable redirect and current storyboard. Keep the versioned v1.1 page and storyboard unchanged.

`make_registry.py` is the authoritative metric SQL registry; `metric-definitions.json` is generated. `model.js` computes the same metrics for active filters. The independent raw-field references do not use the new evidence flags; deliberate fixtures check semantic false positives. `verify_client_sql.py` runs the exact queries exposed by the UI and compares every metric against the client calculations, including publication-cohort filters.

Passing checks demonstrate consistency of the implementation with these definitions. They do not prove source completeness, live availability, permanent archiving or legal access.

## Metric governance

See `../../../docs/theme-3-metric-governance.md` for the register, decisions, refresh workflow and limits of causal comparisons. The generated `theme-3-metric-register.md` and `theme-3-metric-change-report.md` are the readable review views. Per-section dashboard methods use the register directly.

Install pinned Python dependencies from `v2/requirements.txt`; UI checks can use `npm install --prefix notebooks/03-full-text-capture/v2` or `THEME3_HAPPY_DOM_MODULE`. No package install is needed when using the existing workspace environments.

```sh
python3 notebooks/03-full-text-capture/v2/governance.py validate
python3 notebooks/03-full-text-capture/v2/probe/test_governance.py <run>/verification/governance-verification.json
```

Run the governance check before sealing validation. After a registered semantic change, `governance.py lock` adds only new ID/version entries and rejects changes to existing locks. Future retained source runs can be supplied explicitly with `build.py --baseline-run <source-run>`; matching-definition compatibility and source checksums are checked. The latest governed pointer spans run directories. Every successful build retains a new ledger and automatic comparison.

## Source access and repeated reports

Source access checkboxes select publication cohorts by any selected supplied report. Overall publication/PDF measures stay deduplicated; only the source-access breakdown counts distinct publication/access pairs. See D006 and `governance/source-access-filter.json`. Repeated same-access reports count once across and within institutions. The visible overlap note reports multiple categories, cross-institution differences and within-institution differences separately.

After building, verify the new filter and breakdown before sealing:

```sh
python3 notebooks/03-full-text-capture/v2/probe/verify_source_access.py
node notebooks/03-full-text-capture/v2/probe/test_source_access.mjs
```

The raw-field reference covers both source presets and five access selections. Fixtures cover identical repeats, different access labels within/across institutions, identical multi-label sets across institutions and merged AMC/VUmc endpoints.

## Current partner-only scope and detail panels

D007 fixes every reporting view to DURF partners. There is no source preset switch. The curated record-facts view excludes non-partner records and the partner-publication evidence table recalculates all-snapshot locations within partner repositories. Historical master data and the earlier derived run remain retained for audit. Matching identities stay on v9 and the source snapshot stays 740. The partner-only location metric is a declared scope change (metric 2.0.0, ruleset 2.2.0).

Main chart actions appear above the chart. Detail panels have view-specific SQL and embeds; publisher detail SQL preserves its institution/search and publisher-year SQL preserves its local controls. Exact licence-code SQL counts attachment entries. Drag the separator or use arrow keys and Home/End; double-click resets it. Opened disclosures automatically get more reading space.

Additional UI checks before SQL verification/sealing:

    node notebooks/03-full-text-capture/v2/probe/test_detail_embed.mjs publisher
    node notebooks/03-full-text-capture/v2/probe/test_detail_embed.mjs licences

## Copy/access audit and PDF-bearing redundancy (D008)

The redundancy chart and its separate institution/year tables use the overview PDF cohort only. No-PDF publications are removed; one-repository and multi-repository shares sum to that PDF cohort. Repository locations still use the full retained partner snapshot. The former 4.4% all-publication measure is historical. See metric 3.0.0 and D008. Publisher detail includes source Access status counts; different labels can overlap. Section 03 is labelled Access status.

Read-only reproducible diagnostics:

    python3 notebooks/03-full-text-capture/v2/probe/audit_embargo_restricted.py
    python3 notebooks/03-full-text-capture/v2/probe/audit_redundancy.py

See docs/theme-3-copy-access-redundancy-audit.md for counts and limits. These diagnostics preserve exact SQL/results in the run verification folder.

Taverne annual detail has an institution-name search and an explicit year column, with one distinct-publication row per institution/year. Local search is preserved in SQL, embeds and calculation downloads; global filters still determine the available population. Verify the detail embed with `node notebooks/03-full-text-capture/v2/probe/test_detail_embed.mjs taverne` before executing SQL reconciliation and sealing. Source references independently reconstruct annual institution counts from same-file raw Taverne/access evidence.

## Stable latest-version link

`static.html` is the mutable latest-release redirect, published as `03-full-text-capture.html`. It points to the pinned v2.1 page, preserving query parameters and fragments. The current STORYBOARD.md matches STORYBOARD-v2.1.md. Test redirect routing, fallbacks and storyboard alignment with `node notebooks/03-full-text-capture/v2/probe/test_latest_redirect.mjs`; run that check before sealing release validation. Future release promotions must update this pointer and current storyboard together, while retaining historical versioned files.

## v2.1: publication access crossed with PDF presence

The main access chart now uses distinct publication/access-category counts with same-category record PDF linkage. Repeated records collapse; cross-category reports can overlap. Attached-file access labels are separate diagnostics behind methods. Headline totals and all other metrics are unchanged. D009, metric source_access_pdf_coverage 1.0.0, register 1.4.0, ruleset 2.4.0. Raw attached-file references and deliberate ten-duplicate/cross-label fixtures verify the relationship. v2.0 artifacts remain frozen.
