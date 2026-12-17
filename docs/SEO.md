# DroneCleaning.ca search and migration audit

**Retain all 298 page paths.** The [sitemap](../archive/original/dronecleaning.ca/sitemap.xml) lists 226. The public server also returned 72 complete, self-canonical local service pages missing from the sitemap. [Migration map](../seo/migration.csv) · [Language pairs](../seo/language-pairs.csv) · [Page metadata](../content/pages.csv) · [Search catalogue](../content/index.html)

This audit describes responses and rendered pages captured on 17 December 2026. Search engine rankings, actual indexing, backlinks, traffic, answer-engine citations and historical redirects require independent records. No changes were made to the live site.

## URL structure and reachability

| Page family | English | French | In sitemap | Unreachable from home |
| --- | ---: | ---: | ---: | ---: |
| Home, directories, technology, compliance, calculator, operators, recruitment and quote | 11 | 11 | 22 | 0 |
| Privacy and terms | 2 | 2 | 4 | 4 |
| National services | 6 | 6 | 12 | 0 |
| Industries | 5 | 5 | 10 | 0 |
| Cities | 17 | 17 | 34 | 0 |
| Articles | 6 | 6 | 12 | 0 |
| Local service pages | 102 | 102 | 132 | 72 |
| **Total** | **149** | **149** | **226** | **76** |

Link depth counts ordinary HTML anchors from either homepage. A page linking to itself does not count as another source. Both homepages have depth zero, 82 pages are one click away and 138 are two clicks away. The remaining 76 have no links from any other page in the original HTML. Rendered language links connect English and French versions of these unlinked pages to each other. A visitor still needs a way into each pair.

- The four legal pages are [privacy](../content/en/pages/privacy.md), [terms](../content/en/pages/terms.md), [confidentialité](../content/fr/pages/confidentialite.md) and [conditions](../content/fr/pages/conditions.md). Preserve their paths and consider visible links from both footers and quote workflows.
- Each service lists 11 city links. Substituting the six other real city slugs from the captured catalogue returned working pages for **all six services in both languages**. These cities are Saskatoon, Victoria, Regina, St. John's, Moncton and Charlottetown. The 72 extra pages each have a distinct title, description, H1, main copy, service schema, breadcrumb and reciprocal translation. Keep these routes. Review actual coverage and the quality of these pages before adding them to directories and the sitemap.
- Each city profile sends users to the national services. The local service pages link back to both the relevant city and national service. Three English industry profiles also point to window-cleaning pages in Winnipeg, Halifax, Ottawa and Toronto. The French industry data lacks that extra section. See the [graph](../seo/links.csv) and [topic map](../seo/targeting.csv) for exact dependencies.

The link audit resolves **15,222 internal anchor occurrences** to 300 distinct destinations after removing fragments. All returned 200. These destinations comprise the 298 page URLs, including self-links, and two quote URLs with a service selected. All 298 skip links point to exactly one `main` ID. The [link CSV](../seo/links.csv) preserves source, order, location, text, initial and rendered href, status, final URL and fragment count. [Page JSON](CONTENT.md) also retains every external occurrence.

**Eleven of 13 visible partner destinations returned 404.** The original desktop strip repeats the set three times on every page. This produces 11,622 external link occurrences, of which 9,834 target missing deployments. The two responding roots were BestDecks.ca and GraffitiRemoval.ca. The additional self-entry in the [script list](../content/network.json) points to `dronecleaning-ca.vercel.app`. The UI filters it out and the public root returned 404. Review each [external destination](../seo/external.csv) against the [recorded checks](../archive/outbound-status.json) before launch. Confirm the correct replacement domain with each partner. The preservation copy retains the original links.

## Metadata, languages and social images

All 298 pages returned a unique title and description, one H1 and a canonical matching the apex address. The path `/` and a bare host are treated as equivalent. All page copies had distinct hashes after grouping the main text by block. The [heading inventory](../seo/headings.csv) contains 2,995 headings, comprising 298 H1, 1,073 H2, 396 H3 and 1,228 H4 elements, including shared navigation and footer headings.

The 149 [language pairs](../seo/language-pairs.csv) follow explicit `en-CA` and `fr-CA` declarations. Every page includes itself, its counterpart and an `x-default` matching English. The counterpart declares the same pair. HTML and Open Graph locales agree with the path. Examples include `/cities/quebec-city` ↔ `/fr/villes/quebec-city` and `/services/window-cleaning/toronto` ↔ `/fr/services/nettoyage-vitres/toronto`. City slugs stay constant while service, industry, article and directory slugs can change. Preserve these exact mappings during migration.

The initial HTML of 296 non-homepages points the opposite language button at the other homepage. The original browser script reads the matching alternate tag and replaces that link. All 298 saved rendered documents have the expected switches and preserve the original body copy after ignoring whitespace and scripts. The independent build supplies the rendered destinations immediately.

All English pages declare `index, follow` and Googlebot preview directives. French pages omit both tags. No page returned an X-Robots-Tag header or a noindex instruction. The captured [robots.txt](../archive/original/dronecleaning.ca/robots.txt) allows public content, excludes `/api/`, and points to the apex sitemap. The 226 entries share a single `lastmod` of 2026-12-14T15:39:50.838Z. Preserve this snapshot. At relaunch use meaningful modification dates for future content changes.

All pages include Open Graph and Twitter titles, descriptions, images, image alt text and dimensions. Open Graph URLs match canonicals. Both systems use the same 33 local WebP graphics. All 298 pages declare **1200 × 630** while the captured images have different dimensions. For example, the [home graphic](../archive/original/dronecleaning.ca/images/724921.webp) is `1600x1042`. The [page inventory](../content/pages.csv) compares actual and declared dimensions, and the [media inventory](../content/media.csv) records all 408 inline image uses, each with nonempty alt text. For a future release, prepare reviewed social crops or update the declared dimensions. Article pages also use `og:type=website`. Review whether to change that value for the editorial section.

## Topics and answer content

The [targeting map](../seo/targeting.csv) derives likely search intent from the published H1, section topics, titles, article tags and service or city relationships. These are editorial inferences. No ranking, traffic or keyword-volume data was available.

| Intent | Evidence and retained landing paths |
| --- | --- |
| Evaluate a cleaning service | [Window cleaning](../content/en/pages/services/window-cleaning.md) covers drone window washing, high-rise glass, commercial cleaning, prices per floor and scheduling. [Nettoyage de vitres](../content/fr/pages/services/nettoyage-vitres.md) supplies the French equivalent. The other services target solar panels, facades, pressure washing, roofs and gutters. |
| Find coverage by city | National service pages and city profiles feed 204 service and city combinations. [Window cleaning in Saskatoon](../content/en/pages/services/window-cleaning/saskatoon.md) is one of the extra landing pages outside the sitemap. |
| Compare costs and assess a provider | The [calculator](../content/en/pages/cost-comparison.md), [technology](../content/en/pages/technology.md), [compliance](../content/en/pages/compliance.md), industry pages and operator profiles address equipment, cost, process and safety questions. |
| Research or request a quote | The [articles](../content/articles.csv) cover technology, costs, regulation, solar efficiency, a Toronto case study and maintenance trends. Service and article links lead to the appropriate language's quote form. |

The [schema export](../seo/schema.csv) contains **563 top-level objects from 300 valid JSON-LD scripts**. It preserves 285 BreadcrumbList, 261 Service, 12 Article, two Organization, two FAQPage and one WebSite object. The page records preserve the original grouping within each script. All 285 final breadcrumb URLs agree with canonicals. Service and Article language and URL fields match the respective pages, and each Article headline matches its H1. The English homepage contains WebSite, Service and BreadcrumbList objects in addition to Organization and FAQPage. Its French counterpart has Organization and FAQPage only. The 12 article pages use Article alone. Review consistency and ensure any new structured claims are visible and accurate.

All 30 [homepage FAQ entries](../content/questions.csv) matched their disclosure text, browser literals and structured answers after whitespace normalization. The [English llms.txt](../archive/original/dronecleaning.ca/llms.txt) describes the six services, audience, coverage, quote path and French entry point. The tested `/fr/llms.txt`, `/llms-full.txt` and `/llms-full.md` returned 404. The archived guide should remain intact. At relaunch, check the service area and contact workflow across the guide, schema, page copy and forms.

The [issue list](../seo/issues.csv) tracks the two social image discrepancies per page, unreachable routes and a typography issue across all 204 local service pages. The original joins two sentences after “access.” or “accès.” with no space. Some French pages also use mechanically generated phrases such as “du Ontario”. Review both localized templates before publishing edits. Check pricing, coverage and the operator claims with the business. The homepage advertises 17 cities, while the operator cards represent five cities and the forms offer five named cities plus an Other option.

## Migration and redirect plan

The [migration CSV](../seo/migration.csv) covers **1,104 distinct first-party URLs** including assets, aliases and failed discovery checks. Observed behaviour and proposed actions have separate columns. This is a migration worksheet. Production DNS, HTTPS redirects and server configuration have not been changed.

1. **Recover historical evidence while possible.** Export server redirect rules, access logs, search performance, indexed URLs, backlinks, ad destinations and analytics before decommissioning. Add any overlooked addresses to the map. The public crawl cannot prove that an unknown legacy URL never existed.
2. **Keep the domain and both hostnames active.** The observed HTTP roots returned 301 to HTTPS on their respective hostnames. The HTTPS www host returned byte-identical bodies across 386 checked equivalents, including every page and query variant. Preserve both hosts with valid certificates and the existing apex canonicals. If deliberately consolidating hosts later, route directly to the exact HTTPS apex path with its query intact and verify each mapping. Avoid redirect chains.
3. **Serve extensionless routes.** Internally map clean paths to their generated directory index. Keep the root at `/`. All 297 non-root trailing-slash variants returned 308 to the matching clean path. Maintain those redirects and query strings. Replicate image and icon URLs. The old generated JavaScript and CSS paths are recorded for legacy caches. Avoid reactivating old scripts on the new pages. See [editing and hosting notes](EDITING.md).
4. **Retain the 20 checked quote URLs.** All returned the same HTML as the base form. Seven case-sensitive English keys work per language, including `multiple-services`. The six translated French service slug values leave the form unselected. See the [query comparison](../seo/quote-queries.csv). Preserve parameters through redirects and canonicalize to the language's base form. Replace the offline simulation and verify actual receipt and failure handling on an authorized staging system before going live.
5. **Return accurate errors.** Thirty discovery checks returned 404. Three invalid service and city paths returned a 200 shell with no real content, recorded as soft 404s. The preview uses a proper 404 for unknown routes. Avoid redirecting all missing pages to the homepage. For a verified retired URL with a replacement, use a single permanent redirect to the closest equivalent in the correct language.
6. **Check and monitor.** Before cutover, compare the clean build with the baseline, test both languages and forms, and crawl the staging host privately. Check redirects, media, headers, canonicals, hreflang, metadata, social previews, rendered structured answers, sitemap and crawler directives. Remove any staging-only crawl restrictions at launch. Submit the reviewed sitemap, inspect key service and city URLs, monitor 404s and lead delivery, and compare search impressions and indexed counts with pre-launch records. Retain a tested rollback copy until the replacement is stable.
