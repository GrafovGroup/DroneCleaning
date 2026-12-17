# Deletion readiness · 17 December 2026

**Public frontend recovery is supported. Permanent deletion of the original environment is premature.** The visible website can be edited, rebuilt and run without the former host. Quote delivery, private records, operational integrations and ownership of original sources are separate dependencies. Cancelling hosting before replacement and private exports could interrupt new leads and permanently destroy historical records.

## Recovered scope

| Material | Preserved coverage |
| --- | --- |
| Public URLs | 298 unique HTML pages, 149 per language. All 226 sitemap entries plus 72 additional service-city combinations. Twenty form query checks and 386 byte-matching www counterparts are counted separately |
| Page families | 2 homepages, 8 directory indexes, 12 service descriptions, 204 local services, 34 city profiles, 10 industry pages, 12 articles, 4 legal pages, 2 each of technology, compliance, cost calculator, operator directory, recruitment and quote |
| Public response archive | 1,453 URL and representation records. Includes 318 server component responses, 297 slash redirects, 2 HTTP root redirects, 30 HTTP 404s and 3 invalid paths with empty 200 shells. 319 separate rendered DOM snapshots include 20 query selections and the 404 example |
| Design assets | 96 primary asset representations, 95 distinct initial bodies. 33 full served WebPs, 2 icon URLs sharing one SVG, 32 scripts including 2 manifests and 3 third-party scripts, 3 CSS responses and 26 WOFF2 font files. Another valid WOFF2 revision appeared during comparison. 18,546 inline SVG uses yielded 107 distinct extracted snippets |
| Editorial archive | 298 page JSON and Markdown pairs, 336 JSON files in total across editorial and SEO folders, 20 CSVs, a searchable HTML index and 28 script data sets. Includes bilingual service rates, 17 cities, 5 industries, operator profiles, costs, earnings, FAQs, technology, specifications and article data. No separate product checkout or downloadable product catalogue was observed |
| Search | 2,995 headings, 6,258 meta elements, 300 JSON-LD blocks with 563 top-level objects, 30 FAQ entries, 408 image placements and 149 reciprocal translations. All 15,222 internal anchors resolve including 298 fragment links. Robots directives, sitemap and llms.txt are preserved |
| Visual references | 318 PNG files, 159 per screen size. 258 default views plus 60 interaction states. 278 full-page and 40 viewport captures. All major templates in both languages, 108 content paths, 20 query selections and the error template |
| Independent project | 975 editable project files including shared components and route data. Static output contains 298 pages and 58 supporting files. The preview runs from standard Python with local assets. All 13 runtime font subsets and 33 WebPs were matched to the archive |
| Other media | Zero linked PDFs, video or audio files, separate downloadable documents, HTML tables or responsive srcset variants were discovered. The published WebPs are the highest-resolution sources identified. Pre-conversion masters are unknown |

Exact lists are in [the catalogue](../content/index.html), [page data](../content/summary.json), [asset inventory](../archive/assets.csv), [inline graphics](../archive/inline-svg/inventory.csv), [comparison ledger](../verification/live.csv) and [gallery](../reference/index.html). [Verification](VERIFICATION.md) describes the tests and limitations. The private package includes a local snapshot of public DNS, TLS, hosting and mail observations. No private account settings or login secrets belong in the repository.

## What is different

- The editable copy uses a Python generator, the published visual styling, local assets and independent JavaScript. It omits Next.js hydration, speculative navigation, external tracking and experiment assignments. Normal links reload the page. The language switch goes directly to the translated page observed after hydration. Unknown routes return 404.
- The original form interface and messages are archived. Only local validation and an explicit simulation are active in the build. Real submission, storage, delivery, failure messages from a server and analytics need replacement.
- Small wrapping fixes keep narrow labels, earnings and prices visible. Twelve mobile screenshot heights or widths differ. The [design record](DESIGN.md) documents the measured differences. No content or branding redesign was undertaken.
- Seventy-six pages had no navigable path from either homepage in the original anchor graph, including four legal pages. Eleven of thirteen outbound destinations returned 404. All social cards advertised different image dimensions from the image files. These are preserved source issues. Review the [search audit](SEO.md) before correcting them on a new site.

## What could be lost

The server repository, build history, uncompiled components, private deployments, CMS or database if any, unpublished drafts, original artwork, uploaded attachments, leads, form-processing records, application logs, backups, analytics reports, experiments, secrets, delivery rules and mailbox contents were outside public access. Public data cannot prove whether any specific private store exists. Third-party availability, ownership, licences and historical rankings are unverified. The scan cannot guarantee coverage of unknown unlinked paths, time-dependent campaigns, unpublished subdomains, account pages or content visible only under a particular experiment. The domain, nameservers, DNS zone and email service must remain under owner control.

## Required before retiring the host

1. Verify a clean restore and keep both the private package and a second protected copy independent of the original host.
2. Export private repositories, databases, historic leads, mail, logs, analytics settings and media masters where available. Confirm with the owner what can be deliberately abandoned. Keep credentials in a separate secure store.
3. Deploy a separate staging replacement, implement quote processing and prove real delivery to an authorized test destination in both languages. Test failure handling, spam controls, consent and any operator routing. Preserve production mail and forwarding.
4. Validate both hosts, TLS, all retained paths, redirects, crawling rules, previews, mobile behavior and external links. Document the rollback and retain the old host during overlap.
5. Retire only when replacement leads, email, traffic and crawl monitoring demonstrate continuity, and any unexported private materials have been explicitly accepted as losses. No deletion, DNS change or deployment formed part of this project.
