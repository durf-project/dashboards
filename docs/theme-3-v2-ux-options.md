# Theme 3 dashboard: options for reducing text and visual clutter

16 December 2026. The user selected option 1, with all main charts visible on one page, filters on the left and expandable methods. That layout is implemented in the local v2.0 candidate. Options 2 and 3 remain unimplemented alternatives. The opening missing-PDF percentage has been restored in the v2.0 candidate, with its existing calculation unchanged. Matching, snapshot 740, PDF eligibility and metric SQL remain unchanged.

## 1. One-page story with details on request — recommended

Keep the current five-part order and left-hand filters. Each section shows one dynamic takeaway, one principal visual and one short explanatory sentence. Supporting counts and relevant denominators remain in direct labels. Institution/year breakdowns sit behind clearly labelled “Explore…” controls.

Replace repeated methodology paragraphs with one shared “How these figures are counted” panel. Group source limitations, provenance, SQL and downloads inside clearly named controls; keep a compact incomplete-harvest / PDF-proxy notice in the reading flow. Important local limitations remain beside affected charts: file-access percentages describe PDF-bearing publications; no PDF does not imply Closed; Taverne is reported evidence.

Opening hierarchy: original page question → large missing-PDF percentage → supporting n / N and selection → year/institution comparison → deeper themes. One focal point per section; existing amber for gaps and blue for PDF evidence. Use whitespace and alignment instead of more bordered cards. Retain the meaning of the shared design-system colours.

Benefit: strongest continuity with the existing dashboard and agreed story; fewer competing text blocks. Tradeoff: detailed methods require one deliberate click. Label controls with their destination; do not make institution names or unexplained icons the only way to discover drilldowns.

## 2. Short overview with an Explore area

First screen contains the missing-PDF percentage, supporting publication counts and the main year or institution comparison. Put secondary analyses behind clearly named tabs or navigation: Copies, Access & Taverne, Publishers. Global filters and selection remain consistent across them. Each destination retains its own denominator, compact quality context and SQL access. Methods live in a shared panel.

Benefit: lowest initial information load, suitable for a quick project-level review. Tradeoff: related evidence is split across views and secondary analyses are less discoverable. Explicit navigation and descriptive links from the overview are essential. Do not build a grid of five miniature dashboards to fit everything above the fold.

## 3. Overview followed by an institution workspace

Begin with the national/selected-source story, then offer a conspicuous “Explore an institution” control. The institution view asks three questions: where are its PDF gaps; what access and Taverne evidence is supplied; which publishers account for the gaps? Carry the scope and return navigation into the detail view. Preserve a whole-selection comparison where it is meaningful.

Benefit: useful for repository staff investigating their institution. Tradeoff: more navigation and less immediate cross-institution comparison; less suitable as the only view for national policy discussions. It must not turn source observations into claims about an institution’s actual deposit performance.

## Evidence that stays visible in every option

- Say “no institutional PDF observed,” rather than asserting no copy exists.
- Keep the selected years/institutions/types and compact source date visible. Repeat this context in embeds.
- Keep a concise incomplete-harvest / PDF-link-proxy notice. Move long technical explanations, not essential qualifications.
- Show n / N, counting unit and the relevant denominator. The opening rate remains missing-PDF publications / all selected distinct publications.
- Keep chart-specific qualifications beside the affected chart. Missing data, absent file evidence and explicit zero observations remain distinguishable.
- Recompute takeaway titles from filters; do not hardcode a national story into an institutional or empty selection.
- Use colour sparingly and consistently; retain direct labels and accessible click/tap controls. Smaller grey text and hover-only explanations do not solve the information hierarchy.

## Recommendation

Implemented option 1 following the user’s explicit choice. It preserves the agreed story, left-hand filters, chart continuity and inspectability while removing repeated prose from the default reading path. Option 2 is a stronger alternative if quick project-level reading is the primary task; option 3 is best if institutional investigation becomes the primary task.

References consulted: [Storytelling with Data: from dashboard to story](https://www.storytellingwithdata.com/blog/from-dashboard-to-story), particularly audience, whitespace, clutter and purposeful words/colour; [Nielsen Norman Group: Progressive Disclosure](https://www.nngroup.com/articles/progressive-disclosure/), particularly clear access to secondary detail and retaining frequently needed information in the initial view.
