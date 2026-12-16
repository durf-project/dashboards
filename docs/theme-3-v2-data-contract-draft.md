# Theme 3 v2.0 data contract — confirmed

Updated 15 December 2026. The filename is retained so earlier links still work. This document supersedes the pending-decision draft.

The user confirmed three decisions: primary measures count deduplicated scholarly publications; the institutional-PDF copy proxy and its limitations stay as in v1.1; the source is the retained snapshot 740, without a new extraction. “Registered publications” in the proposal does not change the counting unit to repository records.

| Decision | Implemented contract |
| --- | --- |
| Scholarly publication identity | Existing theme3-publications-v9: DOI first; otherwise title + year + complete normalized surname list. Incomplete identities remain separate and flagged. |
| Institutional copy | Existing institutional-host, PDF-format and non-null URI rule. Publisher-only/DOI links excluded by the retained upstream policy. No new attachment-role or format policy. |
| Source | Snapshot 740; baseline run 20261118T075724857675Z; no refresh or repairs. |
| File access | Each eligible PDF's own source access field. Missing attachment is not Closed access. Publication-record access is retained separately. |
| Taverne opened file | A Taverne licence marker and explicit Open access on the same eligible PDF. All licence entries inspected. Count publication once. |
| Default selection | Represented DURF partners, 2021–2025; DURF partners are the fixed reporting universe; historical all-source results remain audit evidence. |
| Institution identity | Explicit partner roster. AMC/VUmc endpoints form Amsterdam UMC for institutional analysis; repository-location diagnostics retain the old endpoint logic. |
| Limitations | No live retrieval, legal verification, main-text role verification, permanent preservation verification, or source-quality repair. |

Separate facts retain source records, attachment entries, deduplicated scholarly publications and publisher attribution. Record counts and PDF-entry counts are diagnostic units; they never replace primary publication counts.

See [theme-3-v2-data-setup.md](theme-3-v2-data-setup.md) for before/after numbers, lineage and execution instructions; [theme-3-v2-requirements-traceability.md](theme-3-v2-requirements-traceability.md) for requirements; and `notebooks/03-full-text-capture/v2/policy.json` for the machine-readable contract. Published v1.1, the stable latest redirect and the excluded v1.1.1 candidate remain untouched.
