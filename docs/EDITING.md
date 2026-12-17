# Editing DroneCleaning.ca

## Start the local site

Run these commands from the repository root with Python 3.9 or later. The build and preview use the Python standard library. They work without an internet connection.

```sh
python3 tools/build.py
python3 tools/serve.py
```

Open [the English homepage](http://127.0.0.1:8000/) or [the French homepage](http://127.0.0.1:8000/fr). Press Control-C to stop the loopback server. Root-relative assets and clean URLs require an HTTP preview. Opening an HTML file directly from disk bypasses that routing.

The editable source lives in [project/](../project/). It contains the complete set of local assets. An isolated copy needs this directory plus [tools/build.py](../tools/build.py) and [tools/serve.py](../tools/serve.py), with the same directory structure. The old host, Next.js, Tailwind, Node, Google Fonts servers and the historical archive are unnecessary to build or view the site.

**Use synthetic data only.** Both quote forms validate input and show an explicitly simulated local result. They do not save leads, send email or call a server. External partner links intentionally retain their published destinations. Clicking one requires internet access.

## Make a change

1. Locate the public path in [routes.json](../project/routes.json). Its `source` value is the file stem below `project/pages/`. The two homepages use `en/home` and `fr/home`.
2. Edit the corresponding body, head and structured data as needed. Use UTF-8. Keep any leading and trailing spaces around inline text when replacing a fragment.
3. Check the translation, navigation and all places where the same price, claim or contact information appears. The archived content exports and the original capture are historical records. They do not drive the builder.
4. Run `python3 tools/build.py` again and reload the page. The preview reads from disk on each request. Never rely on direct edits to generated files in `site/`.
5. For a release candidate, build into a new empty path and test that directory. The default build updates files in place and does not delete obsolete outputs.

```sh
python3 tools/build.py ../dronecleaning-review
python3 tools/serve.py ../dronecleaning-review --port 8090
```

### Example for a Toronto service page

| Editable file | Purpose |
| --- | --- |
| [English page data](../project/pages/en/services/window-cleaning/toronto.json) | Change the text, image path, alt description and links for `/services/window-cleaning/toronto`. Values are plain strings escaped by the builder. |
| [Shared English template](../project/templates/service-city-en.html) | Locate `{{p_1}}` or `{{h1_1}}` to see the surrounding markup. A change here affects all 102 English service and city combinations. |
| [Head metadata](../project/pages/en/services/window-cleaning/toronto.head.html) | Title, descriptions, canonical, alternate languages, social metadata, icon and image hints. |
| [Structured data](../project/pages/en/services/window-cleaning/toronto.schema.json) | An outer array contains one entry per JSON-LD script. Each entry may itself be an array. Update schema values alongside the visible copy. |
| [French page data](../project/pages/fr/services/nettoyage-vitres/toronto.json) | Review separately for the paired French route. Its own head and schema files are alongside it. |

The 204 service and city pages, 34 city profiles and 12 articles use six shared language-specific body templates. Their JSON fields follow document order. For example, `href_1` supplies the first link destination and `icon_label_1` identifies text after an icon. The builder reports missing or unused fields. The other 48 pages use editable body HTML, including the [English homepage](../project/pages/en/home.html), [French homepage](../project/pages/fr/home.html), service overviews, industry pages, legal pages, tools and forms. All 298 pages have their own .head.html and .schema.json files. The placeholders `{{schema1}}` and, where present, `{{schema2}}` keep structured data in the published locations.

## Modify shared elements

| Component | Where to edit |
| --- | --- |
| Page shell | [layout.html](../project/layout.html) includes stylesheet references, offline content security policy, global layout, header, footer and the local interface script. |
| Header and footer | [templates/](../project/templates/) contains English and French fragments. Keep the double-braced language tokens. The builder derives both paths from each page's `hrefLang="en-CA" href="…"` and `fr-CA` links, mirroring the production client after hydration. Use this attribute order when adding pages. |
| Service dropdown and mobile menu | [ui/](../project/ui/) holds menu HTML captured from the published browser interface in both languages. Keep these links in sync with the desktop header. The local script copies page-specific language links into the drawer. |
| Network strip | [network.html](../project/templates/network.html) has three repeated sets of 13 links to support looping. Edit all three copies together. The mobile renderer adapts these links, labels and SVGs into the original one-card view. |
| Homepage prices | [English](../project/ui/prices-en.json) and [French](../project/ui/prices-fr.json) map service keys to their displayed price ranges. Keep the same key order as the hero buttons and quote checkboxes. Also change the initial price in both home bodies and update affected cards, prose and schema. |
| Browser interactions | [interface.js](../project/ui/interface.js) implements service choice, quote preselection, validation, calculator, city filtering, menus and network scrolling. The builder bundles localized HTML fragments as inert strings with these controls. FAQs use native details and summary elements. |
| Styles | [original.css](../project/assets/original.css) is the public compiled stylesheet. Add overrides to [local.css](../project/ui/local.css). Newly invented utility classes are not generated automatically. |
| Images and fonts | [assets/](../project/assets/) contains the public image tree, SVG icon, local CSS and 13 Chrome WOFF2 subsets with OFL notices. Font filenames use the first 24 characters of their SHA-256. Keep related image preload hints, social URLs and alternative text synchronized. |

### Add or move a route

Copy a pair with the same layout and create both route entries, body data, metadata and schemas. Update canonical URLs, reciprocal language links, x-default, breadcrumbs, social URLs, links from other pages and the sitemap. The builder accepts extensionless paths containing lowercase letters, digits and hyphens. It rejects absent translation targets. [redirects.json](../project/redirects.json) allows exact path rules in the form `"/old": [301, "/new"]` inside `paths`. The preview preserves query strings. Replicate those rules at the actual host before launch.

## Fidelity and boundaries

- The preview serves prebuilt HTML and performs ordinary full-page navigations. The archived framework, speculative prefetching, streaming, attribution storage, visitor tracking and network submission code are absent from the runtime. The original metadata still names the intended public domain. Those strings do not fetch assets.
- The preview serves each clean path from its directory index, redirects an extra trailing slash on a known route with HTTP 308 and uses the captured 404 layout for unknown paths. Explicit `/index.html` returns 404 as observed. Invalid service slugs which returned soft errors on production now get a real 404. HTTP to HTTPS, www, TLS and DNS are hosting concerns outside this loopback server. A future static host must internally resolve clean paths to directory indexes without adding a slash. Serve only the built export at the domain root.
- The archive retains the 226-entry sitemap. The export also builds 72 valid service and city combinations outside that sitemap. Publishing changes to the sitemap is a separate migration decision.
- The English operator page filters locally. The French page links directly to city pages. Both quote pages recognize the same six English service keys and `multiple-services`. Published French-language slugs passed as service values do not select a checkbox. English uses custom required-field feedback. French uses native browser validation. Both normalize valid phone numbers when provided. The local forms use a dialog method plus a restrictive policy to prevent delivery even without the preview handler.
- At narrow widths the original earnings rows could put amounts off screen. The preview wraps these rows, keeps long prices and a safety statistic inside their columns, and allows long radio labels to break at slashes. The desktop dropdown has a transparent hover bridge over its original gap. Escape closes the menus. Decorative graphics and animations retain the original styling. Font rendering, animation phases, scroll positions and browser-native controls can vary.
- The original success and failure copy remains in the archived bundles. The offline success view keeps the layout and identifies the simulation. Before public use, replace that simulation with a secure, tested backend and adjust the form method and security policy deliberately. Verify real lead receipt, failure handling and privacy requirements on an authorized staging system first.

## Optional provenance checks

The archive comparison requires Python with lxml. Run it against an untouched build. It is expected to flag later editorial changes. The JSON report describes the narrow differences allowed when comparing the published and rebuilt DOM.

```sh
python3 tools/parity.py site ../dronecleaning-parity.json
```

[import_project.py](../tools/import_project.py) is an optional forensic importer for this capture. It reads the reviewed page inventory, original HTML, stylesheets, browser font variants and font licenses. It also needs the hand-written layout, UI and redirect rules in the preserved project. It never executes archived scripts. The importer requires a new directory. It can regenerate the baseline sources for comparison without changing an edited project.

```sh
python3 tools/import_project.py ../dronecleaning-import
diff -rq project ../dronecleaning-import
```

The original framework sources, server environment and database were unavailable. Editable files represent the observed public output and reconstructed interactions.
