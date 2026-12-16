# Theme 3: governing metrics and future data refreshes

Implemented locally, 16 December 2026. Data, rules, selections and dashboard releases have separate identities. Technical validation does not imply approval of a business definition.

## What is tracked

| Component | Authoritative file / record |
| --- | --- |
| Metric ID, semantic version, meaning, unit, numerator, denominator, missing values, scope and limitations | `notebooks/03-full-text-capture/v2/governance/metric-register.json` |
| Agreement, requirement interpretation, historical reconstruction and unresolved decisions | `v2/governance/decisions.json` |
| Matching/PDF rule references and default selection version | `v2/governance/ruleset.json` |
| Semantic fingerprints keyed by metric ID + version | `v2/governance/metric-lock.json` |
| Exact extraction, source artifact checksums and runtime | Build manifest, referencing the retained baseline manifest and source files |
| SQL, registered contract, code hashes, data/rule fingerprints, preset populations and numerators/denominators | Immutable `governance-history/<build-attempt>/ledger.json` inside each local run |
| Current reproducible computation | `make_registry.py`, `stages.sql`, the matching baseline and the complete generated physical-source SQL reference |
| Readable review documents | `docs/theme-3-metric-register.md` and `docs/theme-3-metric-change-report.md` |

The dashboard reads its per-section method definitions from the register. Its register/decision download preserves the contract, while calculation exports preserve the active filters and observed counts. The source snapshot is displayed from the run manifest rather than a hardcoded snapshot number. Bootstrap source references in the older policy file do not bind future source snapshots.

## Changes to definitions

A changed numerator, denominator, unit, scope, missing-value interpretation or referenced SQL requires a new metric version or distinct ID. `governance.py validate` rejects an unversioned change. `governance.py lock` can add a new semantic lock; it refuses to replace an existing ID/version fingerprint. The companion `rules-lock.json` also guards fact SQL, client aggregation/filter logic, the PDF policy and institutional mapping under the ruleset version. Git review records legitimate changes. These are engineering guards against silent edits, not tamper-proof storage.

Related but different questions should have distinct IDs. The register keeps the legacy v1.1 Taverne share among PDF-bearing publications, the all-file-marker share among PDF-bearing publications, and the explicitly-open Taverne shares with either denominator separately named. The v2 Taverne measures remain provisional because no explicit approval of the replacement headline/denominator was recorded. Current displayed values were not changed while adding governance.

Confirmed decisions have recorded conversation evidence. Requirement-derived definitions identify their source. A named metric steward has not been assigned; the register records the Theme 3 product-owner role without inventing a person or approval.

## Future data refresh

1. Retain the new source/matching run and its checksum manifest. The same matching definition is required unless its rule change is registered explicitly. Preserve the source extracts used for releases; do not rely solely on indefinitely available remote snapshots.
2. Build with `python3 notebooks/03-full-text-capture/v2/build.py --baseline-run <retained-baseline-run>`. This produces a new run without changing rule versions merely because the data snapshot changed. A new matching definition is rejected until the rule contract is updated.
3. Run source, semantic, client/SQL, UI and governance checks using the commands in the v2 README. Tests use independent reference results for the current snapshot, rather than assuming every future source reproduces snapshot 740's totals.
4. Review the automatic change report. The global local pointer `data/requirements-v2/latest-governance.json` supplies the previous governed build across run directories. Each new ledger is retained in its own build-attempt folder; failed builds do not advance the pointer.
5. Agree any new definition separately from technical validation, then align the storyboard and release. A data correction, added institution or expanded year range is not automatically evidence of actual deposit progress.

## How comparisons work

For each source preset the comparison holds the intersection of repository endpoints, publication types and publication years fixed, and lists added/removed coverage separately. It evaluates old data/old aggregation rules, new data/old aggregation rules, old data/new aggregation rules, and new data/new aggregation rules.

Those replays are valid only when matching and fact-building fingerprints are compatible. If the underlying fact transformations changed, both retained snapshots need explicit old/new fact rebuilds; the report marks the attribution unavailable. Missing fields are recorded as unavailable cells. Empty denominators remain null. Runtime versions are retained; changed runtimes require review because replays run in the current engine.

The first ledger initializes governed history and reconstructs the historical v1.1 Taverne measure for context. It does not pretend that previous dashboards already used this register. Readable reports are generated, not manually edited. Full intermediate/query evidence remains in the retained run; Git contains the contracts, executable logic, tests, readable reports and candidate dashboard, rather than multi-GB source extracts or local database files.

To compare specific retained ledgers:

```sh
python3 notebooks/03-full-text-capture/v2/governance.py compare \
  --before <old-ledger.json> --after <new-ledger.json> --output <comparison.json>
```

This also writes a Markdown comparison. Snapshot 740's current all-source baseline remains 268,873 publications, 180,527 with PDF evidence and 88,346 without.

## Source access selections — 16 December 2026

D006 records the user's source-label and overlap-count decisions. Register 1.1.1 adds four source-access metrics; ruleset 2.1.1 adds the publication-cohort filter. Each publication/access pair counts once across the selected institutions. Identical reports collapse, while different access types count separately only in the access breakdown. Headline totals remain distinct publications. Cross-institution differences compare each institution's set of selected access labels; within-institution differences detect multiple selected labels in an institution. Both percentages use distinct selected publications and can overlap. The `source-access-filter.json` file is included in the semantic rule lock.

The filter selects a whole publication if any selected source report matches, preserving its other selected records for PDF evidence. Checkbox choices and embeds/SQL/calculation exports retain that selection. Raw source audit queries and deliberate repeated-report fixtures verify the implementation independently. Missing/unknown access is never inferred to mean Closed; Hybrid is not synthesized from conflicting reports. The source chart and the attached-PDF chart are distinct dimensions.

## Fixed partner reporting universe — D007

The dashboard now ignores non-partner records in every reporting view and restricts all-snapshot PDF locations to partner repositories. The original source snapshot and v9 publication identity lineage remain retained. A fresh derived run is required because the fact SQL changed. Data-version fingerprints stay unchanged; the fact-rule fingerprint changes. The redundancy metric advances to 2.0.0 and the ruleset to 2.2.0, recording a scope break rather than implying deposit progress. Default publication/PDF totals remain 230,901 / 154,395. Partner-only two-or-more location counts are 10,268 (4.4%); outside-selection partner PDF evidence is 65.

## PDF-bearing redundancy denominator — D008

D008 supersedes the all-publication redundancy denominator above. Metric 3.0.0 divides the selected PDF-bearing publications at two or more partner endpoints by all selected PDF-bearing publications, exactly the overview PDF cohort. The no-PDF category is removed from this chart and both detail tables. At default selection: 10,268 / 154,395 = 6.7%; the remaining 144,127 / 154,395 = 93.3% have one partner endpoint. Source snapshot, matching, PDF proxy, overall totals and location evidence are unchanged. Register 1.3.0 and ruleset 2.3.0 record the change. Previous locks and per-build ledgers remain intact; downloads, SQL and displayed charts share the revised denominator.
