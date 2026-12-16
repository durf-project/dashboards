# Theme 3 metric register

Generated from the machine-readable register. Definitions marked provisional have no separately recorded user approval.

| Metric ID / version | Meaning | Numerator | Denominator | Decision |
| --- | --- | --- | --- | --- |
| scholarly_publications / 1.0.0 | Number of selected deduplicated scholarly publications. | All selected distinct scholarly publications | Count; no denominator | confirmed (D001) |
| institutional_pdf_coverage / 1.0.0 | Share of selected publications with an observed institutional PDF. | Distinct selected scholarly publications with institutional PDF evidence | All selected distinct scholarly publications | confirmed (D001) |
| institutional_pdf_gap / 1.0.0 | Share of selected publications without an observed institutional PDF. | Distinct selected publications without selected institutional PDF evidence | All selected distinct scholarly publications | confirmed (D001) |
| multi_repository_pdf_share / 1.0.0 | Share of selected publications with PDF evidence at two or more endpoints in the full snapshot. | Selected publications with two or more full-snapshot PDF locations | All selected distinct scholarly publications | requirement-derived (D002) |
| taverne_marker_share_legacy_pdf / 1.0.0 | The v1.1 measure: legacy first-file/first-licence marker plus any selected PDF on the matched publication. | Distinct publications with the legacy marker and any selected PDF | Distinct selected scholarly publications with institutional PDF evidence | historical (D003) |
| taverne_marker_share_pdf / 1.0.0 | Share of PDF-bearing publications with a Taverne marker on any eligible PDF, inspecting all licence entries. | Distinct publications with an eligible Taverne-marked PDF | Distinct selected scholarly publications with institutional PDF evidence | provisional (D004) |
| open_taverne_share_all / 1.0.0 | Share of all selected publications with Taverne and Open access reported on the same eligible PDF. | Distinct publications with a same-file Taverne marker and explicit Open access | All selected distinct scholarly publications | provisional (D004) |
| open_taverne_share_pdf / 1.0.0 | The same explicitly-open Taverne numerator with a PDF-bearing publication denominator. | Distinct publications with a same-file Taverne marker and explicit Open access | Distinct selected scholarly publications with institutional PDF evidence | provisional (D004) |
| file_access_distribution / 1.0.0 | Exclusive publication groups by the combination of their eligible PDF access reports. | Distinct PDF-bearing publications per exact nonzero access mask | Distinct selected scholarly publications with institutional PDF evidence | requirement-derived (D002) |
| pdf_licence_distribution / 1.0.0 | Exclusive publication groups by all eligible PDF licence categories. | Distinct PDF-bearing publications per licence combination | Distinct selected scholarly publications with institutional PDF evidence | requirement-derived (D002) |
| publisher_pdf_gap / 1.0.0 | Share without PDF evidence within each valid, uniquely attributed publisher group. | Distinct publications without PDF evidence in the publisher group | All valid uniquely attributed publications in that publisher group | requirement-derived (D002) |
| registered_source_records / 1.0.0 | Diagnostic source volume, separate from scholarly-publication counts. | Distinct selected source-record identities | Count; no denominator | requirement-derived (D002) |
| institutional_pdf_entries / 1.0.0 | Diagnostic attachment-entry counts by source access label. | Distinct eligible attachment entries per access label | Count; no denominator | requirement-derived (D002) |
