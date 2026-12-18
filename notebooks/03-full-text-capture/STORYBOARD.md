# Theme 3 dashboard storyboard · v2.1

Status: current v2.1 release; baseline under review. Updated 18 December 2026. Requirement source: Pascal Braak's proposal, internally updated9 December2026. The v1.1.1 review candidate is explicitly excluded. The default dashboard link redirects to v2.1; the versioned v1.1 dashboard and storyboard remain unchanged. The calculation changes and requirements mapping are documented in `docs/theme-3-v2-data-setup.md` and `docs/theme-3-v2-requirements-traceability.md`.

## Decisions and purpose

The user confirmed: count deduplicated scholarly publications (registered is different wording); retain exactly the institutional-PDF copy proxy and caveats from v1.1; reuse snapshot740; make the logic reusable and inspectable. Do not switch primary measures to raw source-record counts or reharvest.

Keep the original question: **How much of our research has an institutional copy?** This is an indicative proof of concept for DURF partners, not a verified national preservation inventory. The five stories remain baseline/gaps, redundancy, attached-file access, Taverne and publishers.

## Selection and evidence boundary

Start with represented DURF partners, as the proposal requests. The v1.1 all-source comparison is retained as historical audit evidence; D007 fixes the current reporting universe to partner repositories. The same source snapshot underlies both; a changed source selection is not a data refresh. Amsterdam UMC's AMC and VUmc endpoints form one institution for institutional analysis, while repository-location counts retain separate endpoints and their limitations.

Default years remain2021–2025. Institution, publication-type and year controls remain on the left with Select all, Clear and Reset. Added file-access and Taverne controls select publications meeting that evidence condition; they retain all selected records/files of those publications. A publication with both open and embargoed PDFs can therefore qualify for the open-file filter and still appear in the multiple-file-report group. This is explicit in the view definitions.

Snapshot740 and matching definition theme3-publications-v9 are unchanged. DOI-first matching, the title/year/full-surname-list fallback, incomplete-identity flags, original type exclusions and the institutional PDF host/MIME/extension rules are unchanged. A missing PDF link does not establish that no file exists. Main-text role, public download, permanent preservation and independence of repository systems are not verified. Other file formats stay supporting evidence; they do not enter the PDF-copy numerator.

Source harvest is reported asApril2026 in the proposal. Display that separately from the retained extraction date and the new calculation date. Source-record datestamps are not ingestion timestamps.

## Presentation contract

Reuse the shared DURF design system and existing blue/amber PDF evidence semantics. Do not implement the excluded v1.1.1 red/green, Sankey or copy-action-list proposals. Each section repeats scope and release version, with SQL and embed controls. Percentage bars share a0–100% scale, start at the same position, and retain counts and own-group denominators. Highlights use labels and weight, with no decorative outlines/circles. No findings or percentage thresholds are hardcoded.

Totals appear first; institution, type and year detail is progressively disclosed. Every section supports expandable institutional and publication-year analysis; those subgroup totals can overlap across shared publications. Avoid eagerly rendering thousands of hidden publisher rows/options. Global and local filters, source SQL and provenance must agree.

## 1. Baseline and gaps

Reader question: how many selected scholarly publications have an institutional PDF link?

Lead immediately below the page question with the missing-PDF percentage, before the explanatory text. Keep its missing-publication numerator and all-selected distinct-publication denominator unchanged; show the supporting n / N, active selection and compact evidence caveat. This restores v1.1’s opening emphasis without changing its math. Empty selections show a dash, never a manufactured zero.

Keep the gap-led title, overall PDF bar and directly labelled with/without counts and percentages in the main view. The complete three-figure reconciliation remains under the clearly labelled methods control. Keep the overall publication-year chart visible; highlight the year with the largest missing count while bar lengths show the cohort's missing percentage. Cohorts are not deposit-progress timelines; conflicting reported years can produce overlap.

Like-for-like all-source check:268,873 publications,180,527 with PDFs,88,346 without PDFs. Default partner selection:230,901 publications,154,395 with PDFs,76,506 without PDFs. These differences are entirely selection scope, not a changed harvest or deduplication rule.

Institution comparison deduplicates across that institution's selected endpoints. Source-record volume, metadata duplication and incomplete-DOI counts appear in the audit controls rather than replacing scholarly-publication headlines. A coverage control lists all18 project partners:11 represented,5 missing,2 not applicable. Missing partners includeLeiden,TU Delft,WUR,Saxion andRadboud; KB andSURF are not applicable, not zero-output institutions.

## 2. Redundancy

Reader question: how many selected publications have PDF evidence across0,1 or2+ repository endpoints?

Retain the v1.1 all-snapshot location scope for the selected publication population. Explain both the resilience motivation and the limits: locations are not verified identical files or independent preservation systems. Keep the selected-record versus full-snapshot bridge visible and inspectable.

All-source comparison:16,396 publications have2+ PDF locations;88,238 have none anywhere in the snapshot;108 lack a PDF in selected records but have PDF evidence outside the selected year/type/repository scope. Do not add institution counts into a national unique total.

## 3. Access on attached PDFs

Reader question from the proposal: what access is reported for the files attached to registered publications?

Use **file-level access**, never the publication record's access field as a substitute. Retain the publication field separately in the audit database. Every PDF-bearing scholarly publication is counted once by the exact combination of access reports across its selected institutional PDFs. Show Open access, Closed access, Embargoed, Restricted, Not reported, and Other/multiple reports as directly labelled horizontal bars in the main view. Expand the exact combinations and count table. Publication counts sum to PDF-bearing publications; source attachment-entry counts remain separately labelled diagnostics.

The main finding states the percentage of PDF-bearing publications with only Open access file labels. Outside the table, show how many selected publications have no PDF evidence and therefore no file access to assess. Missing files must never be inferred as Closed. Zero explicit Closed/Restricted file labels describes the supplied fields, not the real-world absence of such files.

All-source result:149,629 publications have only Open access PDF labels,28,010 only Embargoed labels,2,888 both. There are88,346 publications without a selected PDF; they are outside the file-access denominator. Default partner result:126,128 open-only,26,039 embargoed-only,2,228 mixed;76,506 without a PDF.

Optional licence view uses all reported licences of all qualifying PDFs. Show exclusive publication-level combinations of CC types, Taverne, unreported and other licence categories, plus exact source licence codes at clearly labelled PDF-entry grain. No licence and unspecified do not imply absence of rights or establish legal openness.

## 4. Taverne mechanism

Reader question: how many selected scholarly publications have an institutional PDF explicitly reported open under Taverne?

Require a Taverne marker and an explicit Open access report **on the same qualifying PDF**. Inspect all licences of all files. A marked embargoed PDF and a different unmarked open PDF must not satisfy this measure. Count each scholarly publication once; denominator is all selected scholarly publications.

All-source result:19,829 /268,873 =7.4% have a PDF with both reports.47,010 have a PDF carrying a Taverne marker regardless of access;27,181 have no marked PDF explicitly reported open. Default partner result:16,873 /230,901 =7.3%;42,026 marked PDFs regardless of access. Keep both counts available in the explicitly labelled Taverne methods control, with the possible stale/incomplete/inconsistent metadata explanation. The main chart retains the reported-evidence qualification. Neither proves actual closed access or non-use of Taverne.

Retain the v1.1 first-file/first-licence marker result as a labelled comparison, not the new headline. Neither reported file-level openness nor the licence marker is a live legal/access verification. Add institutional and publication-year detail.

## 5. Publishers

Keep overall unique-publication publisher gaps, followed by institutional detail. Rank overall by missing count; show each publisher's own missing percentage, direct missing/total counts and clear count-rank labels for leaders. Put leaders in publication-share/gap-share context. Use the whole selected population for those shares, including missing/conflicting attribution in the denominators.

Institutions deduplicate locally and order publisher detail by total publication volume. Publisher-year controls remain local to the view, with search, exact publisher/year selection, reset and50-row pagination. Changing the displayed page never changes denominators. Show all eligible publisher groups through the detail controls. Unassigned and conflicting publisher records remain in overall totals and are separately flagged; no substring-based parent inference.

## Reusable data setup and acceptance

The new pipeline attaches the unchanged baseline read-only. File licence tokens, file facts, record-to-file evidence, record facts, membership profiles and the PDF-entry cube are separate named stages. Raw source and matching projections are not copied again. Every stage retains SQL, row counts and hashes; materialised tables live in an inspectable run database. The metric registry supplies both local audit queries and complete DuckLake CTE queries.

Every run retains its source snapshot/run/hash, policy and partner-map versions, code snapshots, SQL, checks, metric numerators/denominators and output hashes. Failed attempts retain failed manifests. A resumed build must reject changed source, policy or fact SQL. Provenance exports include the exact current filters and result groups.

Validate independently against raw source fields, not only the derived output. Required cases include repeated records, multiple repositories, different file access, a second-file/second-licence Taverne marker, cross-file false-positive prevention, non-PDF/external exclusion, missing access, missing licences, explicit Closed/Restricted, same-publication duplicates and empty selections. Preserve the v1.1 all-source baseline totals exactly. File-access groups and licence groups must reconcile to their PDF-bearing publication denominator; open Taverne is a subset of marked PDFs, which is a subset of all observed PDFs.

The proposal's partner-feedback timeline is displayed as project context: review in earlyJanuary2027, presentation at endJanuary, feedback evaluation by endFebruary. Data-repair timing and BROCCOLI migration remain open project decisions. No migration or source refresh is implied by this release.

v2.1 denotes a new analysis contract and storyboard, not better source data. The versioned v1.1 page remains intact. The stable latest link now redirects to the version-pinned v2.1 page; this current storyboard and STORYBOARD-v2.1.md are aligned.

## Presentation revision · 18 December 2026

Restored the opening missing-PDF percentage in the v2.1 candidate. All-source selection remains 88,346 / 268,873 = 32.9%; partner default remains 76,506 / 230,901 = 33.1%. Source, matching, PDF eligibility and metric SQL are unchanged. The new build attempt retains the previous presentation and validation evidence. The user then chose a single-page story with all main charts visible, left-hand filters and expandable methods. The agreed layout is recorded in `docs/theme-3-v2-ux-options.md`.

## Agreed single-page layout · 18 December 2026

All main charts remain in the page: overall copy coverage, publication-year gaps, redundancy, attached-PDF access, Taverne and publisher gaps. No tab or institution-only mode replaces the overall story. The existing controls remain on the left; institution/type option panels are proper expandable filters.

Each section leads with its dynamic takeaway and directly labelled visual. Keep only the qualifications needed to interpret it: publication-year cohorts at one snapshot, full-snapshot repository-location scope, file-access denominator and unassessable no-PDF publications, same-file Taverne evidence, and publisher attribution gaps. Move long definitions, reconciliation, source diagnostics and SQL into each section’s clearly labelled “How counted … methods & SQL” control. Supporting institutional/year/type tables remain under “Explore…” controls. Full lineage and calculation downloads remain under the final full-methodology control.

Keep a prominent incomplete-data/work-in-progress banner above the charts. Always list the active selected institutions and missing DURF partners outside collapsed controls; update the selected list with filters. Show that 11 of 16 applicable partners are represented. Source dates, endpoint details and the full partner table can expand from that banner. Preserve the same banner and scope in embedded charts.

No snapshot, metric definition, matching, PDF eligibility, filter selection or denominator changes accompany this presentation revision.

## Metric governance and whitespace revision · 18 December 2026

The metric register is the source for method-panel definitions, units, numerators, denominators and decision status. The historical Taverne-marker share among PDF-bearing publications and the v2 reported-open Taverne share of all publications are separate metric IDs. The v2 Taverne replacement headline is explicitly provisional; technical checks are not user approval. Count definitions remain unchanged in this revision.

Data snapshot, rule/metric versions, active selection and dashboard release are retained independently in every governed build ledger. Refresh comparisons hold years, institutions and types fixed; changed coverage is listed separately. Four-cell replay distinguishes data effects and aggregation-rule effects only where the retained fact-building rules are compatible. Changed facts or missing source fields require an explicit rebuild or an unavailable comparison, never an invented delta.

On wider screens each section places the takeaway, scope and chart in the wider left column; Embed, Explore and method expansions occupy a quieter right column. Larger section gaps, chart-row spacing, line height and an unboxed methods area preserve whitespace. At narrower widths the detail column follows the chart; the global filters stay on the left until the mobile layout. All main charts and the prominent coverage/incomplete-data warning remain in one page.

## Filter-only institution/type navigation · 18 December 2026

The global filters remain in a sticky left rail for desktop and tablet layouts, with an explicit same-row grid placement beside the charts. On small screens they open in a left drawer from a clearly labelled Filters button, rather than becoming a long form above the story. Remove the separate “Explore by institution” and “Explore by publication type” overview tables; readers make those selections through the side filters. Keep methods/SQL on the right and the existing year/publisher evidence views. No metric, source, denominator or default selection changes.

## Directly selectable source access filters and report overlaps · 18 December 2026

Institutions and publication types use always-visible checkbox lists with Select all and Clear, rather than expandable filter summaries. Source presets use visible radio choices. Access types use the actual supplied publication-record labels: Open access, Embargoed, Restricted, Metadata only and Unknown. Year controls stay unchanged. Remove the PDF-access and Taverne filter controls. Do not invent Closed/Hybrid labels or treat differing reports as Hybrid.

Access selections choose publications having any checked source access report; PDF counts retain their records within the selected institution/year/type scope. The access breakdown counts distinct publication/access-type pairs, merging identical reports across and within institutions. Distinct access types count separately. Show the percentage of distinct selected publications appearing in multiple checked access categories, the percentage with different access-type sets across institutions, and the percentage with multiple types within an institution. The last two flags can overlap. Repeated identical multi-label sets across institutions are not an additional cross-institution difference. Institution identity, including AMC/VUmc merging, is unchanged.

Keep overall publication/PDF totals deduplicated and retain the separate attached-PDF access view. Access-category shares use distinct selected publications as denominator and may sum above 100%; the overlap explanation stays visible. Selecting only one access category gives no multiple-category counts in that breakdown. The rule and decision are recorded as source-access-filter 1.0.0, D006 and ruleset 2.1.1, with new source-access metrics in register 1.1.1. Snapshot 740 and all default headline values are unchanged.

## Partner-only universe and resizable reading panels · 18 December 2026

D007 removes the Source selection control. Current filters, counts, SQL and embeds use only DURF partner records. Stable publication identities retain the original v9 matching lineage; non-partner records do not contribute to reporting. Copy-location and supporting cross-record PDF evidence are now recomputed within partner repositories across the retained snapshot. The current default remains 230,901 publications, 154,395 with selected PDF evidence and 76,506 without. Partner-only all-snapshot locations give 76,441 with zero locations, 144,192 with one and 10,268 (4.4%) with two or more; 65 publications have PDF evidence only outside the selected partner records/year/type. Historical all-source figures earlier in this storyboard are comparison evidence, not an available dashboard preset. The redundancy metric is version 2.0.0 under ruleset 2.2.0.

Each main chart has SQL and Embed above its visual. Expanded right-hand views have their own SQL and view-specific embed controls, preserving global filters and any local publisher/year selection. Documentation/table openings widen the right panel and show a resize cue. A keyboard-accessible draggable divider adjusts each chart/detail split independently; double-click resets it. On narrow screens details stack below the chart. Scope and incomplete-harvest caveats remain in embeds. None of these layout changes affects a metric numerator or denominator.

## Separate redundancy detail tables · 18 December 2026

Split the combined institution/year redundancy table into two independently expandable views: “Explore redundancy by institution” and “Explore redundancy by year.” Each has its own correctly scoped SQL and table-specific embed control. Both use the same existing group totals and denominators; the reporting universe, matching, PDF rules and headline numbers are unchanged.

## PDF-bearing redundancy and publisher access detail · 18 December 2026

D008 supersedes the all-publication redundancy denominator described earlier. Keep the opening PDF coverage unchanged. The redundancy section then follows the same 154,395 publications with selected institutional PDF evidence: 144,127 (93.3%) have evidence at one partner endpoint and 10,268 (6.7%) at two or more, across the retained partner snapshot. Remove the no-PDF category from this chart and both detail tables. State the PDF-bearing denominator visibly; the two categories sum to that cohort. Empty PDF cohorts show a dash, not 0%. The historical 4.4% used all 230,901 publications; its arithmetic was valid but answered a different question. Rule history retains it. Metric version 3.0.0, register 1.3.0, ruleset 2.3.0; source snapshot and matching stay unchanged.

Call section 03 “Access status.” Keep publication source labels distinct from attached-file labels. The publisher/institution detail table adds an Access status column with source-label counts and shares of that publisher's distinct publications. Identical reports count once; different labels may overlap, following D006. Active access choices control displayed categories. SQL and embedded detail retain the same counts, institution and search. Do not infer Closed or Hybrid.

Keep the copy/access distinction visible: an embargoed/restricted publication can have a deposited PDF. The raw snapshot gives 47 missing PDFs among 27,811 publications reported Embargoed or Restricted; restricting PDF evidence to those same labelled records gives the identical result. Only three Restricted publications are supplied. This is incomplete source coverage, not a basis to generalise about all paywalled research. The PDF proxy and incomplete-harvest caveats remain.

Independent raw-record and attachment audits are retained per run with exact queries, results, source/code hashes and publication examples. Shared metadata is not evidence of duplicate stored PDFs; repository endpoints are not proof of independent storage. See docs/theme-3-copy-access-redundancy-audit.md.

## Searchable annual Taverne detail · 18 December 2026

The Taverne detail table has an institution-name search and a separate Publication year column. Within the active global filters, display one row per institution and publication year, with distinct publication total, same-file Open access Taverne PDF count and share of that institution/year total. Choosing one institution through the side filters, or finding it in this table's search, yields annual counts. Do not mix institution-total rows and whole-selection year rows. Search affects this detail only; SQL, embed and downloadable detail provenance retain it. AMC/VUmc endpoints merge under Amsterdam UMC before grouping. Institution/year rows are not additive to global totals when publications are shared. Taverne definitions, denominators, source snapshot and headline counts are unchanged.

## Discoverable publication-type choices · 18 December 2026

Remove the publication-type search. Show the first four checkbox choices and a clearly labelled “More · show all 9 publication types” control (the number follows the data). Expanding displays every type without an internal list scrollbar; a “Show fewer” control collapses it again. Keep Select all, Clear and the selected-count summary. Disclosure does not change selection or any calculation. Embedded subsets containing later types open the full list automatically. Institution search and year controls are unchanged.

## Discoverable institution choices · 18 December 2026

Replace the institution list's internal scrollbar with the same More/Show fewer disclosure used for publication types. Initially display four institution checkboxes and “More · show all 11 institutions” (number follows the data). Keep institution search; searching reveals every matching choice without a hidden internal scroll or a further disclosure step. Expanding/collapsing/searching does not itself change selection or metrics. Select all, Clear and selection summary remain. The sidebar itself can scroll naturally when expanded lists exceed screen height.

## Current-release deployment · 18 December 2026

Use the existing static-page deployment convention: `static-v2.1.html` publishes as `03-full-text-capture-v2.1.html`, and `static.html` publishes as the stable `03-full-text-capture.html` redirect. Its latest-release marker, script, no-JavaScript fallback and manual link all target v2.1. Redirects preserve query parameters and fragments so saved filter selections and embeds keep working. Local `static.html` redirects to the sibling `static-v2.1.html`.

STORYBOARD.md is the current storyboard and matches STORYBOARD-v2.1.md. Keep static-v1.1.html and STORYBOARD-v1.1.md unchanged at their versioned paths. A deployment promotion changes the latest pointer and release labels, not snapshot 740, metric definitions, deduplication, denominators or source-quality caveats. Technical release status does not resolve the separately recorded provisional Taverne definition.

## Publication access crossed with PDF presence · D009 · 18 December 2026

Replace the two prominent, differently labelled access charts with one source-publication-access view. For each category, show paired bars: its share of all selected publications and its share of selected publications with an institutional PDF. Both bars use the same source publication-access category and display their distinct-publication numerator and denominator. Also state PDF coverage within the category, with missing counts. File-level access-label charts remain separate diagnostics behind methods.

Count each publication once per source access category. One publication reported Open access at VU and Embargoed at Maastricht can contribute to both categories. Repeating the same VU record or PDF ten times within Open access contributes once. A PDF counts only in categories supported by records that carry both that category and institutional PDF evidence. Never borrow VU Open access PDF evidence for a Maastricht Embargoed record without its own PDF evidence. Across different institutions with the same category, merge evidence and count that publication/category once. The existing DOI-first matching, fallback identity, partner scope and type exclusions stay unchanged.

Overall publication/PDF totals, Taverne, publishers and redundancy retain their existing deduplication and denominators. Source snapshot 740 is reused. New metric source_access_pdf_coverage 1.0.0 is a separately registered ratio, under register 1.4.0 and ruleset 2.4.0. Preserve v2.0 artifacts; current storyboard and default redirect advance to v2.1.

The PDF-share bars use all selected PDF-bearing publications as denominator; overlapping categories may sum above 100%. Register the separate ratio source_access_pdf_share 1.0.0 alongside source_access_pdf_coverage 1.0.0. At default selection, Open access has 128,630 publications (55.7% of 230,901) and same-category PDF evidence for 128,369 (83.1% of 154,395 PDF-bearing publications). Within Open access, 261 lack PDF evidence on Open access records. These 261 differ from the 259 overall missing PDFs among the Open access cohort because two publications have PDF evidence only on records with another category. Preserve both definitions rather than borrowing that evidence for the Open access category.
