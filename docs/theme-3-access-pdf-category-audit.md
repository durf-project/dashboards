# Publication access crossed with institutional PDF evidence · v2.1

Decision D009 · 18 December 2026 · retained snapshot 740 · existing partner scope, 2021–2025 and matching v9. No new extraction or PDF retrieval.

## Definition

The category comes from the source publication-record access field, never the attached-file access field. Within each category, group by publication_key and OR only the institutional PDF evidence of records that carry that category. Count one publication/category once across all selected institutions. Distinct categories may overlap. Ten identical Open access records for one VU publication count once. An Open access PDF at VU does not provide PDF evidence for an Embargoed Maastricht record unless an Embargoed record itself has qualifying PDF evidence.

Overall publication/PDF measures remain distinct publication_key counts under the existing whole-publication selection policy. Category-specific missing PDF counts therefore do not reconcile additively to the overall missing-publication total: a publication may lack PDF evidence in one category but have evidence in another.

## Default counts

| Source publication access | Distinct publications | With PDF in this category | No PDF on records in this category |
| --- | ---: | ---: | ---: |
| Open access | 128,630 | 128,369 | 261 |
| Embargoed | 27,808 | 27,761 | 47 |
| Restricted | 3 | 3 | 0 |
| Metadata only | 15,306 | 0 | 15,306 |
| Unknown | 80,826 | 0 | 80,826 |

Paired bars compare each category's publication share (denominator 230,901) and its share of PDF-bearing publications (denominator 154,395). Open access is 55.7% of all selected publications and 83.1% of those with PDFs. The within-category PDF coverage is a separate ratio: 128,369 / 128,630 = 99.8%. Its 261 missing publications differ from the 259 in a whole-publication Open access cohort because two publications have PDF evidence only on records with another label.

Unknown and Metadata only are supplied publication-record labels. They are not inferred Closed access and a category-specific lack of PDF evidence is not a claim that the publication has no copy anywhere.

## Registered and inspectable

Metrics source_access_pdf_coverage 1.0.0 (within-category PDF coverage) and source_access_pdf_share 1.0.0 (share of the selected PDF-bearing population) are separate, alongside source_access_distribution for publication shares. Register 1.4.0, ruleset 2.4.0 and D009 preserve previous locks.

The shared query registry contains source_access_pdf and its institution/year variants. Each UI/table SQL inspection uses its actual filters. Calculation downloads store category counts and all three numerator/denominator pairs. File-level labels remain a separately named diagnostic behind methods.

Independent checks reconstruct category PDF evidence from raw source access URIs and attached-file host, format and URI; retained queries/results are in the current run's verification/source-reference.json and per-scope SQL/JSON files. Deliberate fixtures cover ten repeated same-category records, two institutions sharing the same category, different access labels within an institution, an institution with another access type but no PDF, and an empty category selection. Model/SQL comparisons cover active category filters and institution/year scopes.

v2.0 HTML and its versioned storyboard are preserved. v2.1 receives its own HTML/storyboard and advances the stable latest pointer. The source snapshot, overview, publisher, Taverne and redundancy definitions remain unchanged.
