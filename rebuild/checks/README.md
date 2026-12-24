# Check the private redesign

These checks are separate from the archived site's recovery tools. Run them from the repository root after a fresh build. Use the private preview with demo forms, local files and the `X-Robots-Tag: noindex, nofollow` response header. Do not use the production delivery configuration.

## Repeat the checks

The source audit uses Python 3.9+ with the standard library. The browser checks require Node 20+, Playwright and Google Chrome. This run used Node 24 and Playwright 1.62.1.

```sh
python3 rebuild/build.py
python3 rebuild/checks/metadata.py work/public work/qa
python3 rebuild/serve.py
```

Keep the preview running on port 8173. In another terminal, if Playwright is already installed in an external module directory, set `NODE_PATH` to that directory. Otherwise install the dependency in the ignored test area while online.

```sh
npm install --prefix work/qa/deps playwright@1.62.1
export NODE_PATH="$PWD/work/qa/deps/node_modules"
```

Run both checks against the same build used for the source audit. Once dependencies are installed, the checks need only the local project and preview.

```sh
node rebuild/checks/browser.cjs http://127.0.0.1:8173 work/qa
node rebuild/checks/screens.cjs http://127.0.0.1:8173 work/qa
```

An optional check samples photo-backed hero text through all three slides in both languages. This run used Node 24 with Sharp 0.35.5 alongside Playwright. Skip the install if both are already available.

```sh
npm install --prefix work/qa/deps playwright@1.62.1 sharp@0.35.5
export NODE_PATH="$PWD/work/qa/deps/node_modules"
node rebuild/checks/contrast.cjs http://127.0.0.1:8173 work/qa
```

The browser scripts only accept an HTTP loopback address. They block service workers, WebSockets, requests outside that origin, API paths and methods other than GET. Redirect checks request only the original loopback path and inspect the redirect without following it. These tools never submit the quote form. Tests of form behaviour are maintained separately under `rebuild/quote/`.

Use a different output directory to keep multiple runs. For a smaller development check, add `sample` to the browser command or `quick` to the screenshots command. Full runs omit those arguments. A failed assertion returns a nonzero status. Also read the warnings and items for review.

## Evidence in the output directory

| File | What to inspect |
| --- | --- |
| `metadata.json` | Required paths from the old route manifest, XML sitemap, llms.txt and 149 reciprocal language pairs. Checks title, description, H1, main text, canonical, en-CA, fr-CA and x-default, social fields, declared image sizes, srcset widths, JSON-LD including nested entities, FAQ visibility in source, label references and fragment destinations. Includes main text word counts, titles and revisions, schema types, asset digests and links to quote choices. |
| `browser.json` | Desktop and mobile page views across routes and quote selections. Checks slash redirects, explicit index documents and route aliases with and without queries. Also checks the SHA-256 of each referenced file served over HTTP, the preview indexing guard, runtime language links, local fonts, image decoding, visible headings, widths, text clipping, missing labels, network failures and console exceptions. |
| `screens.json` | Template sampling across eight widths with reduced motion, keyboard checks of the header and FAQ, city filtering and reset in both languages, and a subset with scripting disabled. The 720 × 480 CSS viewport at 2× device scale approximates the layout space of a 1440 × 960 display at 200% zoom. It does not change actual browser zoom settings. |
| `contrast.json` | Seven widths from 320 to 1920 pixels. Compares normal hero screenshots to a second capture with transparent text and samples the background under the glyphs. Reports regions with pixels under the estimated 3 or 4.5 contrast threshold for review. Very faint edges and areas with little change between captures can be missed. |
| `compare.html` | Local side-by-side first screens from the archived captures and the private rebuild. Follow an image to see the source file at full size. Keep this file in the output directory so relative links resolve. |
| `screens/` | Current desktop, narrow-phone, mobile and tablet PNGs, including homepage full-page views and keyboard menu states. |

Depth counts follow crawlable HTML anchors separately from each language homepage. An English link to the French homepage cannot make an otherwise isolated French page reachable for this test. Social width and height checks apply to declarations on PNG, WebP and JPEG files. The schema check parses JSON-LD and inspects selected fields and page text. It cannot confirm search engine eligibility, rankings or indexing. The link check lists third-party destinations without contacting them.

The solid-colour contrast scan estimates ratios from computed text and background colours. It skips gradients, background images, overlays it cannot resolve, hidden text and native form widgets. Text ranges are checked against the viewport and clipping ancestors, excluding deliberately scrollable containers. Inspect screenshots for image contrast, obscured text and spacing. Responsive and accessibility checks use one Chrome engine. They do not certify accessibility, physical touch devices or other browsers.

## Baseline

The archived search inventory contains 298 HTML routes in English and French. Its sitemap contained 226 entries. The other 72 paths were local service combinations. Of the 298, 76 were unreachable by links from the old homepages, including four legal pages. All original routes are checked, including paths previously absent from the sitemap. The old quote selection list contains 20 URL variants.

On December 24, 2026, read-only checks of the public homepage, sitemap and robots file returned HTTP 503. The two discovery files still failed on retry. Their matching error pages supplied no usable current URL list. The source of record for this audit is the December 17 recovery, including [the sitemap](../../archive/original/dronecleaning.ca/sitemap.xml), [language pairs](../../seo/language-pairs.csv), [quote selections](../../seo/quote-queries.csv) and [archived page metadata](../../content/pages.csv). No changes to the live site or DNS were made.

## Additional release checks

Run these after the static export, local server and metadata audit. The first uses the output path from the audit. The next uses the WHC ZIP in the project root and synthetic data with interception enabled.

```sh
node rebuild/checks/journeys.cjs http://127.0.0.1:8173 work/qa
node rebuild/quote/tests/browser.cjs work/public work/qa/form-screens
python3 rebuild/checks/whc.py
```

The default browser and PHP-free deployment tests run offline. The separate optional `python3 rebuild/checks/live.py` command contacts the public domain over the network using trusted TLS. It only requests public GETs and does not submit an enquiry.
