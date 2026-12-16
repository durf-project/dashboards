# Theme 3 v2.0 — proposal to implementation

Requirement source: `Theme3_Activity1_Dashboard_proposal_PB_v2_02-10-2026.pdf`, internally updated **9 December 2026**. The user confirmed that “registered publications” means deduplicated scholarly publications, the existing PDF-copy proxy remains, and snapshot 740 is reused. v1.1.1 is excluded.

| Requirement / agreed feedback | Implementation | Evidence / limitation |
| --- | --- | --- |
| Indicative public proof of concept; known source issues | Prominent incomplete-harvest notice, repeated embed context, quality controls | Local candidate; not yet published. Missing evidence does not establish a missing real-world copy. |
| Prioritize DURF partners | Partner-default preset and full coverage roster | 11 represented of 16 applicable; 5 absent; KB/SURF N/A. All-source comparison remains available. |
| Total scholarly publications | DOI-first distinct publication counts | All-source counts reproduce v1.1 exactly. Registered-record volume remains diagnostic. |
| Institution, year and document-type filtering | Left-hand controls with searchable checkboxes, select all, clear, reset | AMC/VUmc grouped explicitly. Existing document-type exclusions remain. |
| Publications with/without an archived file | Existing institutional-PDF proxy | Same eligibility and math. Does not verify permanent archiving or main-text role. |
| File access: Open, Closed, Embargoed, Restricted | Explicit access of eligible attachments; exact publication-level combinations | No inferred Closed. File-access denominator is PDF-bearing publications. Explicit zero labels flagged as source limitations. |
| File made open through Taverne | Open access and Taverne marker on the same eligible PDF | All licence tokens inspected; marked-only comparison remains visible. Reported evidence, not live verification. |
| Optional licences | CC/Taverne/unreported/other combinations plus exact source codes | Distinct publications first; attachment-entry diagnostics separately labelled. |
| Optional publisher analysis | Overall publisher gaps with share context, expandable institutional and publisher/year views | Publisher-specific denominators; missing/errors retained in overall selection, excluded from named rankings. |
| Optional duplication/redundancy | Zero/one/two-or-more full-snapshot PDF endpoint locations | Retained v1 scope, with selected-record/full-snapshot bridge and storage-independence caveat. |
| Clear story and intentional highlights | Takeaway titles; shared DURF design; existing blue/amber evidence colors | Counts rank cohorts/publishers; percentage bars retain their own-group denominators and a shared zero origin. |
| Total first, then institution/year details | Five main sections with expandable institution/year detail | Totals deduplicate across institutions; local groups must not be summed into unique totals. |
| Selection overview and embeddable charts | Scope/version line in each section, selection-preserving embed links | Local links require publication before external embedding; warnings retained. |
| Source freshness | April 2026 reported harvest, retained extraction date and build date separated | No reharvest or inferred ingestion date. |
| Reusable, inspectable math | Named SQL stages, versioned policy/roster, retained code/results/checksums, SQL controls and provenance downloads | Independent source references and client/SQL reconciliation; no claim that structural checks fix source quality. |
| Dec POC / Jan partner review / Feb evaluation | Project context in methods and storyboard | Future review dates are context; data-repair and BROCCOLI timing remain undecided. |
| Aligned software/storyboard versioning | v2.0 candidate page + frozen v2.0 storyboard | v1.1 and latest redirect unchanged; no GitHub push. |

The full calculation path and before/after numbers are in [theme-3-v2-data-setup.md](theme-3-v2-data-setup.md). The story and evidence contract are in `notebooks/03-full-text-capture/STORYBOARD-v2.0.md`.
