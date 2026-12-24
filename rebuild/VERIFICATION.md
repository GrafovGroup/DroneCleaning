# Release verification · 24 December 2026

The redesign was rebuilt from the preserved December 17 public site. The previous live server returned HTTP 503 for the homepage and crawler files on the release day. It provided no newer usable page inventory. Unrecorded changes between these dates and private business systems cannot be verified from the archive.

| Check | Result |
| --- | --- |
| Canonical pages | 298, including 149 English and 149 French |
| Service and city coverage | 6 services, 17 cities and 102 service-city routes per language |
| Other content | 5 industries, 6 articles, 15 FAQ entries per language and the original directories, legal, planning and inquiry pages |
| Reachability | 0 orphaned routes, maximum depth 2, all 298 in both sitemap and llms.txt |
| Static audit | 18,730 internal anchor occurrences, 612 fragments, 1,204 responsive image candidates, 204 local quote handoffs, 0 errors or warnings |
| Schema | 298 JSON-LD graphs, 296 breadcrumb lists, 260 services, 12 posts, 30 matched questions and answers |
| Browser checks | 1,172 desktop and phone views plus two error-page checks, 288 quote URLs including 20 historical selections, 925 redirects, 51 asset hash checks, 0 unexpected failures or off-site requests |
| Layout | 340 measurements across eight sizes, 58 screenshots, 110 interaction checks, 15,954 solid-background samples and 288 hero contrast regions |
| Cross-page use | Four full journeys through the gallery, planner, language switch, quote, back navigation, city-specific service, calculator and translated quote |
| Formspree | 17 test groups, 24 intercepted POSTs, 32 screenshots, no traffic to the real form. See [form tests](quote/README.md) |
| Deployment | 368 files in the web root including a bilingual error document, 298 index documents, .htaccess and 68 other resources |
| Extracted ZIP | 368 SHA-256 matches and 1,626 loopback Apache HTTP and HTTPS checks |
| WHC | 390 direct checks of deployed HTML, assets, redirects, quotations and missing pages passed using the temporary host certificate as a local test fixture |

## Public launch verification

On 24 December 2026, WHC AutoSSL issued a publicly trusted certificate covering both hostnames. The [English](https://dronecleaning.ca/) and [French](https://dronecleaning.ca/fr) sites are on the same HTTPS origin. Plain HTTP and www return permanent redirects. Separate checks retained the French path and quote parameters through those redirects. The mail forwarding records matched the pre-launch values.

After the local resolver updated, [live.py](checks/live.py) confirmed all four HTTP and HTTPS roots and all 390 checks using normal system DNS and certificate validation. A second client resolved the hosts through network DNS and repeated the 390 checks successfully. The checks compare page and asset hashes with the release ZIP, test missing pages and verify redirect destinations. Both Transport Canada references opened in Chrome.

The public browser run covered English and French at 390 and 1440 pixels. Four journeys through the gallery, project planner, language change, local service pages, price calculator and configured quote and operator forms recorded 464 requests with zero browser errors, blocked requests or request failures. No production quote or application was sent. Formspree account routing, inbox receipt, spam filtering and reply handling remain unverified.

The Toronto condo example is described as an example. The figures, logistics, insurance and scheduling guidance in both languages require confirmation for each project. Returning visitors may see cached content during the DNS transition. There is no verified search ranking baseline.

## Reproducing the release

The deployed source is commit `1296e2aab709844b9b5e14dd4aff2cc24dba00e4`. Clean builds from both a fresh GitHub clone and the extracted private recovery archive reproduced the preview files and both release ZIPs byte for byte. See the [build instructions](README.md).

| Package | SHA-256 |
| --- | --- |
| Full WHC release with manifest | `25a4dfa3c01faad4b607d15bd23ccfc4b4bae376080541c6e2e59372079eb165` |
| Public files for the dedicated cPanel directory | `c0d5891b96fe0b199b9ef869f7ae7edaf5b8eab5f67becb284229a6a2426d4c8` |

Keep the former environment until any private records have been exported or their loss accepted, and actual delivery has been confirmed. The [preservation report](../docs/READINESS.md) describes the private material outside the original capture. The launch status above supersedes its pre-deployment notes.
