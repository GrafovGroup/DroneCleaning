# Preservation and verification record

Capture date 17 December 2026. Times in the inventories are UTC. The preserved source is [DroneCleaning.ca](https://dronecleaning.ca/). The build and local tests do not require the source. [Restoration instructions](RESTORE.md) · [Deletion decision](READINESS.md)

## Discovery and original bytes

1. Reviewed robots.txt, sitemap.xml and llms.txt, navigation, header, footer, metadata, anchors, script literals, hydration data, the public build and static-generation manifests, media paths, browser-rendered DOM and request logs. Public search results for the domain were cross-checked against recovered routes. No additional first-party web host was identified beyond the apex and www in the site references and certificate names. The historical Vercel name in a network data array returned a deployment-missing response. No exhaustive DNS zone or private inventory was available.
2. Expanded each of six service slugs in each language against all 17 published city slugs, beyond the eleven per service listed in the sitemap. Verified 204 genuine local service pages. Tested alternate language spellings, public discovery files, an invalid city and a sample of other route patterns. A 200 with an empty main and no page heading was distinguished from a valid page. [Additional discovery inputs](../tools/additional.tsv) supplement the [crawler](../tools/capture.py). No authenticated area, API under the disallowed prefix, checkout or form submission was visited. Only external asset dependencies were archived. The 13 partner landing pages and the retired self-link were checked without crawling or mirroring those sites.
3. Original response entity bytes are stored after HTTP transport decoding. No page, script or image rewriting was applied to the originals. The resource records supply URL, discovery sources, time, selected headers, status, redirect, final destination, MIME, local file, size and SHA-256. They deliberately omit cookies, credentials, transport framing and private infrastructure notes. Separate [browser observations](../reference/layouts.json) describe post-hydration DOM, including properties such as selected checkboxes that are not reliably serialized by HTML.

| Evidence | Count and interpretation |
| --- | --- |
| [Main responses](../archive/resources.json) | 838 rows. Includes 298 canonical content paths, 20 query responses, 386 www counterparts, 95 primary asset URLs, 3 crawler documents, 30 errors, 3 soft 404s and 3 redirects |
| [Slash variants](../archive/aliases.json) | 297 HTTP 308 responses, with /fr/ already present in the main responses |
| [Server components](../archive/flight.json) | 318 text/x-component responses from a read-only RSC header on each page and quote query. Normalized by path, without speculative cache keys |
| [Browser stylesheet](../archive/negotiated.json) | 1 extra representation of the Google Fonts CSS URL fetched by Chrome |
| [Combined lookup](../content/index.html) | 1,134 distinct request URLs, 1,453 distinct URL and representation combinations. Redirect, error and query records do not add to the page count |

## Three independent live reads

[Second read](../archive/recheck.jsonl) · [Third read](../archive/confirmation.jsonl) · [Consolidated comparison](../verification/live.csv) · [Changed responses](../archive/variants/)

The two verification passes started new HTTP sessions with cache bypass, requested uncompressed bytes and compared status, redirect target, entity SHA-256 and MIME. Both passes covered all 1,453 entries. The four build manifest entries added after the second pass started were explicitly reconciled. The third pass reversed traversal order. The live browser capture used a separate Chrome client.

* 1,453 statuses matched on both comparisons. All **1,422 first-party** entries matched on all four comparisons, including both hostnames and all server-component representations.
* Across all hosts, 1,451 bodies matched on all three reads. For the original Google stylesheet URL the two repeat responses equaled the separate Chrome stylesheet. One Inter font subset changed from 86,228 to 86,204 bytes. Both are readable fonts with 733 character mappings. Five additional font requests showed MIME-only changes on the third read. Some Google responses reported text/html even though the bytes are valid WOFF2. No replacement was silently applied to the baseline.
* 1,446 entries matched all compared fields across the three reads. These counts compare observed responses, not historic versions. The rendered page DOM and screenshots are separate browser evidence. The historical browser scripts are kept inert.
* The [asset audit](../verification/assets.json) decoded each WebP, opened all WOFF2 table directories and character maps including the extra revision, parsed SVG, and checked Chrome font URL substitution, discovery files, referenced media, CSS, hydration and server-component paths. It found no unresolved asset references. The live browser requested 64 distinct subresources, each with a matching archived hash. The original and browser font stylesheet variants both have complete archived resources. The [font notices](licenses/) come from the Inter and JetBrains Mono directories of [Google Fonts](https://github.com/google/fonts/tree/main/ofl). Source ownership and redistribution permissions for other material remain with their respective owners.

## Independent reconstruction

| Test | Result |
| --- | --- |
| [Original HTML comparison](../verification/parity.json) | 298 of 298 paths matched. Checked normalized body tree, copy, tags, links, inline graphics, headings, media, fields and parsed JSON-LD. Permitted transformations are recorded in the report |
| [Editorial evidence](../content/files.json) | Standard-library parser checked all source pages, exported texts, retrieval hashes, browser data sets and rebuilt pages. Fresh extraction matched all 655 editorial and SEO files including the manifest |
| [Offline Chrome](../verification/browser.json) | 638 navigations covering 298 paths, 20 query states and the 404 at 1440 × 960 and 390 × 844. 5,512 local requests including control tests. Zero unexpected failed responses, nonlocal attempts or JS errors. 32 interaction groups covering menus, all service choices, FAQs, carousel, savings, operator filters, locale switching and synthetic validation and simulation |
| [Responsive checks](../reference/breakpoints.json) | 3,874 route and width checks in Chrome, from 320px to 1536px, without detected clipping or root overflow. Tests emulate mobile sizes, not physical device-specific behavior |
| [Visual comparison](../reference/comparison.json) | 318 original versus offline views. No missing comparison. 306 exactly matching canvas sizes, 83 byte-identical PNGs, 99.3711% identical overlapping pixels. See [scope, measurements and differences](DESIGN.md) |
| [Export integrity](../verification/export.sha256) | 356 deterministic files. The HTTP verifier checks each exported file by digest and route, the 20 queries, versioned icon, 297 redirects and 33 negative paths. It expects real 404s instead of the three invalid 200 shells |

The export has a local-only content policy, no external asset requirements and no form delivery. Canonical, social and structured-data URLs remain absolute identifiers. Explicit clicks on the third-party network links may leave the site. No analytics, experiment scripts or production endpoints are required for local use.

## Repeatable checks

[Restoration](RESTORE.md) covers the Python-only drill. For optional deeper audits use a separate Python environment with [requirements](../tools/requirements.txt) and Chrome, Node, Playwright 1.62.1 and sharp 0.35.6 as described in [the design notes](DESIGN.md). These extra tools are for testing and provenance. The site builder never imports them.

```sh
python3 tools/build.py rebuilt
python3 tools/verify.py --export rebuilt
python3 tools/check_content.py --site rebuilt
python3 tools/extract.py --check
python3 tools/parity.py rebuilt parity-run.json
node tools/browser.cjs rebuilt browser-run.json
```

A full recovery drill starts in two empty locations, one from a verified ZIP and one from a fresh GitHub clone. Check the Git ref or package manifest, then run the above commands in each copy. Compare regenerated output by relative path and digest against verification/export.sha256. The export must be built to a fresh location. The private post-publication receipt records the specific repository commit, ZIP hash, drill outputs and results so it can identify those finished artifacts independently.

The optional acquisition tools use network access. Never run them over an existing archive. Use a disposable separate working directory with a copy of tools and an empty archive, and check current access policy before making a new read. The sequence for this snapshot was capture.py, representations.py, recheck.py and the live browser workflow in DESIGN.md. Script names, public build identifiers, sets of response URLs, font negotiations and expected counts can change after this date. Repeated capture tools preserve a dated snapshot, not a general-purpose scraper. The build and verification drill only require the files already supplied.
