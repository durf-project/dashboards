# Theme 3 dashboard storyboard · v1.1

Dashboard version: **v1.1**. Status: **release**. Updated: **30 November 2026**.

> Candidate for the next version, with review comments: [STORYBOARD-v1.1.1.md](STORYBOARD-v1.1.1.md).

This is the accepted storyboard for the v1.1 dashboard. Earlier proposals are superseded. The release keeps the existing data baseline and publication-matching definition; it corrects presentation and access-reporting aggregation and adds inspectable detail.

## Purpose and audience

Theme 3 leads and repository teams need Pascal's Activity 1 baseline: the proportion of publication metadata with institutional PDF evidence, by repository and publication year. The broader goals are digital resilience, Taverne and future TDM/AI use. The dashboard asks **How much of our research has an institutional copy?**

Start with the observed PDF gap, connect it to redundancy, explain access reporting, show the reported Taverne contribution, and place publishers last for follow-up. Every finding describes the available harvest. A PDF link is a custody proxy, not verified public retrieval, main-text content or long-term preservation.

## Shared presentation rules

Keep the shared DURF design system, Theme 3 accent, left-hand filters, light/dark behaviour, normal page scrolling, SQL inspection and chart embeds. Every section repeats the current publication-year, repository and type scope, observation date and dashboard version. Titles and highlights recalculate with filters. Empty groups show no data; zero denominators never become 0%.

Use direct counts alongside percentages, consistent 0–100% scales for percentage bars, and visible labels. Shared colours encode recorded PDFs and observed gaps; colour is never the only signal. Highlight without changing bar alignment or adding decorative outlines. Explain count-based ranking when bar length shows a percentage.

Start each section with the selection total. Institution and publication-year detail is available through explicit expansion controls; the overall publication-year chart remains visible. Labels such as Explore institution make interaction discoverable. Progressive detail keeps the page compact.

## 1. Institutional PDF coverage and publication-year cohorts

Reader question: where is institutional PDF evidence absent from the selected records?

Default headline: **88,346 selected publications have no institutional PDF observed**. The prominent missing share is **32.9%** of **268,873** selected distinct publications; **180,527** have a PDF recorded. Keep the available count and percentage alongside the gap.

Default cohort finding: **2021 has the largest observed PDF gap: 22,573 publications**. Its bar fills **39.2%**, calculated from 22,573 / 57,512, on the same 0–100% missing scale as every other year. Highlight the largest missing count, retaining rates and population sizes as context. Ties are explicit.

Years are publication cohorts observed in one snapshot, not historical deposit progress. Conflicting reported years can place a matched publication in several cohorts; yearly counts are not automatically additive. A genuine uptake/backlog trend requires comparable repeated observations.

Expand institutional comparison and publication-type detail. Use local PDF evidence for the selected institution; another institution's PDF does not fill its local gap. Shared publications can occur in several institutions, so institution totals must not be summed into a unique selection total.

## 2. Redundancy across the retained federation

Default headline: **6.1% have PDFs recorded in two or more repositories**, representing **16,396** selected distinct publications.

The filters select the publication population; location evidence spans the full retained snapshot, including records from other repositories and reported publication years. The 0 / 1 / 2+ distribution uses distinct repository endpoints, not verified independent preservation systems or identical file versions.

Default reconciliation: **88,346 (32.9%)** have no PDF on selected records; **88,238 (32.8%)** have no PDF location anywhere in the full snapshot. The remaining **108** have PDF evidence only on matched records outside the active selection. State this boundary explicitly and retain its reconciliation SQL. Reported years are not deposit dates.

## 3. Access reporting and PDF availability

Default headline: **32.6% of selected publications have no PDF recorded and are labelled Metadata only or Unknown**.

Numerator: **87,579**, consisting of **69,295** Unknown-only and **18,284** Metadata-only publications without selected-record PDF evidence. Denominator: **268,873**, all selected publications. This is a share of the entire selection, not a share of the missing-PDF subset.

Supporting statement: no institutional PDF is recorded for **0.3%** of publications consistently labelled Open access (**436 / 129,373**) and **0.5%** consistently labelled Embargoed (**122 / 26,672**). Calculate each rate from that group's own total; never hardcode a less-than-1% claim when filters can change the finding. Say recorded PDF rather than asserting verified full-text availability.

Source records have one access report, but matched publications can contain several records with different or missing reports. Count each publication once in the main view by its exact reporting pattern. Single-label sets retain the supplied label. Unknown means every selected record lacks a usable label. Different reports across records includes known-plus-missing and differing known reports; it is not automatically a conflict or a new access status. Do not select a winning label or infer Closed.

| Reporting pattern | Publications | PDF recorded | No PDF recorded |
| --- | ---: | ---: | ---: |
| Open access only | 129,373 | 128,937 | 436 |
| Embargoed only | 26,672 | 26,550 | 122 |
| Metadata only | 18,284 | 0 | 18,284 |
| Restricted only | 3 | 3 | 0 |
| Unknown on every matched record | 69,295 | 0 | 69,295 |
| Different reports across records | 25,246 | 25,037 | 209 |
| **All selected publications** | **268,873** | **180,527** | **88,346** |

Use the same publication-wide selected-record PDF evidence in the access table and overall KPI. Expand exact report combinations. Keep yearly and institutional detail on the same counting rules.

A separate warning-styled **Access data quality** button exposes overlapping source-label counts and both PDF evidence scopes. The former 34.5% Unknown represents **92,693** publications with at least one missing report; **23,398** also have known reports elsewhere. **23,193** have PDFs on another selected record. Different known labels occur for **2,652** publications. These diagnostic populations overlap.

The retained harvest strongly associates access reports with file-record presence. Near-complete observed OA PDF coverage cannot demonstrate complete real-world archiving. Keep source limitations visible and preserve original source labels and record identities.

## 4. Reported Taverne contribution

Show the proportion of observed institutional-PDF publications carrying a reported Taverne marker: **46,392 / 180,527 = 25.7%** by default. Keep all marked selected publications (**46,469**) as context.

Follow the original extraction rule: the first licence of the first file says exactly taverne. Count each publication once. Missing markers do not establish non-use or ineligibility; marked publications without observed PDFs remain inspectable. Do not claim a causal effect of Taverne from these figures.

## 5. Publisher gaps in context

Default headline: **Elsevier and Springer Nature: 26.3% of publications, 22.0% of the observed PDF gap**.

Rank the overall chart by distinct missing-PDF count. Elsevier has **10,309** gaps and Springer Nature **9,125**, followed by Wiley at **4,322**. Label Elsevier **largest gap by publication count** and Springer Nature **second-largest gap by publication count**. Include ties at the highlight cutoff. These rank labels describe counts while bar widths show each publisher's missing percentage, on a shared 0–100% scale.

Every publisher has a visible bar, direct missing/total counts and its own missing rate. Highlight leaders with clear text, not extra outlines or shapes. The combined shares in the headline describe this selection, not the national publishing market. Use all selected publications as the volume-share denominator and all selected observed gaps as the gap-share denominator.

The explanatory combined-availability paragraph and highlighted-publisher summary table were removed because they repeated the view. Their underlying calculations remain inspectable in SQL and provenance.

Expand institutional detail: each institution has its own top three publishers by total publication volume, plus pooled Others. Its rate uses that institution/publisher's own distinct publication total. Others is pooled numerator / pooled denominator, never an average of percentages. Selecting an institution reveals all its publishers.

**Publisher gaps by publication year** has local Publisher and Publication year dropdowns, Reset this view and 50-row pagination. Local controls do not change the main selection or group denominators. SQL, provenance and publisher embeds preserve the local publisher/year scope; pagination changes display only.

Keep missing and conflicting attribution behind a distinct warning-styled **Publisher data quality** button. Show selection-wide publication counts separately from overlapping institution/publication-pair counts, with an institution breakdown and searchable raw-name mapping reference. The mapping reference covers the full snapshot and is explicitly independent of active filters.

Parent groups use inspectable exact aliases; do not guess from substrings. Explicit multiple publishers and conflicting assignments remain errors. Missing assignments are separate. Neither enters named-publisher rankings or Others; both remain in overall totals. Selection-wide publisher totals deduplicate across institutions and flag cross-institution conflicts.

## Counting, scope and audit contract

- Retained source: DuckLake snapshot **740**, run **20261118T075724857675Z**. This release does not reharvest or repair upstream metadata.
- Publication-matching definition: **theme3-publications-v9**. DOI first; otherwise title + publication year + the full normalised sorted author-surname list. Incomplete signatures remain separately keyed and flagged. Matching does not validate every supplied DOI or publication identity.
- Metric-registry revision: **dashboard-1.1-access-audit-1**. Dashboard release, data snapshot, calculation definition and build ID are separate identifiers.
- Default publication years: 2021–2025. Existing excluded type mappings and doctoral theses remain excluded before matching. Keep technical exclusions in methods/audit, not the main story.
- Institutional attachment URLs require PDF format evidence. Exclude publisher-only, DOI-resolver and unrecognised external links from institutional PDF measures. Non-PDF-only support counts exclude publications linked to a PDF elsewhere in the snapshot.
- Preserve source projections, record and publication identities, mappings, evidence, executed SQL, intermediate results, checksums and render provenance. Complete DuckLake queries must define their derived columns; local prepared-table queries are labelled separately.
- Test distinct-count invariants, subset numerators, own-group denominators, overlapping record reports, ties, empty selections and zero denominators. Compare exact values before rounding. Export and embed scope must agree with the page.
- Numerical/source audits and focused UI checks passed. All 33 interaction assertions passed in isolated workflow batches. A longer single-process simulator stress run exceeded its approximately 4 GB heap; this remains a documented limitation, not a claim about browser memory stability.

## Versioning and publication

The stable URL **https://durf-project.github.io/dashboards/03-full-text-capture.html** is the latest-release entry point. It redirects to the immutable **https://durf-project.github.io/dashboards/03-full-text-capture-v1.1.html** for this release. Preserve query parameters and fragments so filters, embeds and chart anchors survive the redirect. Version-pinned links and embeds remain on their chosen release.

The existing proof of concept remains at **https://durf-project.github.io/dashboards/03-full-text-capture-poc.html** because other project material embeds and cites it.

v1.0 is the retrospective upstream baseline at commit **1a628df1f7652591cc0dd124ea82d561f26b24e0**. v1.1 is this reviewed storytelling/access-reporting release on the same underlying evidence baseline. Keep its published page unchanged. Further compatible iterations receive v1.2, v1.3, etc.; narrow published fixes may use patch versions with affected figures disclosed. A substantially improved/replaced data baseline or material scope/matching/metric change starts v2.0 with a comparability note. Unpublished iterations stay on their candidate version until released.

For the next release, add its versioned dashboard file, update the latest redirect, and update this storyboard's version and findings in the same commit. The repository's existing static-page publishing convention supports versioned pages; no workflow change is needed. Audit data and local tooling are outside this publication commit.

The frozen release storyboard is [STORYBOARD-v1.1.md](STORYBOARD-v1.1.md). Update the current storyboard for future releases while preserving earlier versioned copies.
