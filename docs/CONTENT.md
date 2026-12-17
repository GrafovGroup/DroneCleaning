# DroneCleaning.ca content guide

[Open the offline catalogue](../content/index.html) · [Page inventory](../content/pages.csv) · [English](../content/en/) · [Français](../content/fr/) · [Search and migration audit](SEO.md)

The 17 December 2026 snapshot includes **298 distinct pages in 149 English and French pairs**. Every page has a JSON record and Markdown copy. To change the working website, edit [project/pages](../project/pages/) and its shared [templates](../project/templates/). Files under [content](../content/) and [seo](../seo/) describe the preserved site. They can feed a new CMS or an editorial review independently of the static build.

## Browse and find a page

Open [index.html](../content/index.html) directly after cloning or unzipping. The catalogue searches local data without analytics, network requests or a server. Multiple words narrow the results. Spelling with or without accents works. Select a language and page type, or enable shared navigation and footer text. Each result includes the main copy, source path, JSON, Markdown and its translation. The **Local preview** links require `python3 tools/serve.py` on port 8000.

Choose **Responses** to search 1,453 records by source URL, file path, status, type or SHA-256. The index combines [resources](../archive/resources.json), [slash variants](../archive/aliases.json), [React server responses](../archive/flight.json) and [negotiated styles](../archive/negotiated.json). The repeated `/fr/` redirect is counted once. A single URL can have more than one representation. Inspect original script-bearing HTML as a text file. Use the independent local build for browsing.

The [inventory](../content/pages.csv) has one row per page. The `json` and `markdown` paths are relative to the repository root. Homepage records use `home`. Other records follow the route under `content/en/pages/` or `content/fr/pages/`, with the leading French language prefix removed. Examples include [Toronto window cleaning](../content/en/pages/services/window-cleaning/toronto.md) and [Nettoyage de vitres à Toronto](../content/fr/pages/services/nettoyage-vitres/toronto.json).

- `sections` preserves main content as an ordered array of tagged blocks. `sharedCopy` retains skip links, header, footer and the network strip. Markdown focuses on page content. Both normalize whitespace and decode HTML, keeping wording, punctuation and source errors.
- `seo` retains the title, language, all original meta and link attributes, external script URLs, heading levels and JSON-LD in source order. `anchors` lists the original href, the browser-rendered href and link text. `media` and `controls` retain image associations and form attributes.
- `original` and `originalSHA256` identify the archived response. Use its HTML for exact placement, inline styling, comments, SVG paths, script data and formatting. Query selections and the www mirror share their base pages' copy. [Quote parameters](../seo/quote-queries.csv) and the [migration map](../seo/migration.csv) retain those addresses separately.
- `stateMessages` records selected conditional messages from browser scripts. French articles also have `secondaryArticle`, a separate script object with the displayed introduction and four additional sections absent from the main article. Review those sections separately before using them.

## Reuse the catalogue

| Data | Coverage and use |
| --- | --- |
| [Services](../content/services.csv) | Six services per language with names, benefits, images, performance claims, prices and detail sections. The site offers services. No separate product checkout or SKU inventory was observed. |
| [Industries](../content/industries.csv) | Five profiles per language cover commercial buildings, high-rise residences, solar farms, warehouses and heritage buildings. Three English profiles have additional window-cleaning cross-links. |
| [Locations](../content/cities.csv) | 17 cities per language, including provinces, local descriptions, highlights, statistics and image references. The [targeting map](../seo/targeting.csv) joins all 204 local service pages to the relevant service and city. |
| [Articles](../content/articles.csv) | Six per language with category, tags, date, author, reading time, image, excerpt and body. The 42 English and 36 French body sections were matched to the pages. The six French introductions and 24 additional sections are preserved in the separate `content` field. |
| [FAQs](../content/questions.csv) | 15 per homepage. Each displayed disclosure matches the corresponding answer in the script and JSON-LD. |
| [Operators](../content/operators.csv) | Six cards per language, including city, certification label, job count, rating, specialties and quote link. Two cards are for Toronto. Four more cover Vancouver, Calgary, Ottawa and Montréal. No individual customer review records were found. |
| [Equipment](../content/equipment.csv) and [compliance](../content/compliance.csv) | Eight equipment specifications and six compliance statements per language. These are captured claims to review with the business. |
| [Operator earnings](../content/earnings.csv) | Four example jobs per language, with price per job, frequency and monthly estimate. See [English recruitment copy](../content/en/pages/for-operators.md) and [French recruitment copy](../content/fr/pages/pour-operateurs.md) for investment amounts and revenue statements. |
| [Media](../content/media.csv) | 408 image occurrences with alt text, source URLs, measured dimensions and original attributes. All 33 image files referenced here are present. The homepage video section says footage is coming soon. |

The source uses cards, lists and grids for comparisons and pricing. It contains no HTML tables on these pages. The CSVs preserve the data in rows. Nested arrays and objects in CSV cells use JSON. Treat quoted claims, reviews, certification labels, equipment limits, costs and savings as historical website content requiring business approval before republication.

### Prices shown in the service data

| Service | English | French |
| --- | --- | --- |
| Window cleaning | $200-$500/floor | 200 $-500 $/étage |
| Solar panel cleaning | $3-$8/panel | 3 $-8 $/panneau |
| Building facade cleaning | $2,000-$15,000 | 2 000 $-15 000 $ |
| Pressure washing | $3,000-$10,000 | 3 000 $-10 000 $ |
| Roof cleaning | $300-$800 | 300 $-800 $ |
| Gutter cleaning | $150-$400 | 150 $-400 $ |

These strings are copied from the [English](../content/en/services.json) and [French](../content/fr/services.json) catalogues. The [homepage comparison](../content/en/cost-examples.json), [calculator multipliers](../content/en/methods.json), [before-and-after examples](../content/en/before-after.json), [claims](../content/en/stats.json) and [process](../content/en/process.json) are separate datasets with matching files in [French](../content/fr/). For example, the English homepage shows 58% savings in its headline, 73% in one comparison and the [calculator](../content/en/pages/cost-comparison.md) shows 62% against scaffolding. Keep the contexts distinct when reviewing offers.

### Contact and business continuity

The public contact channels are the [English](../content/en/quote-contact.json) and [French](../content/fr/quote-contact.json) quote forms. The recruitment links also lead to those forms. No business phone or destination email appeared in the extracted page copy or links. The email examples in input placeholders are sample values. A delivery inbox, saved leads and customer records cannot be established from the forms. The [privacy page](../content/en/pages/privacy.md) directs data requests to the same quote workflow. Replacing delivery is a launch requirement.

The [quote widget](../content/quote-widget.json) retains the bilingual labels and query keys. [English](../content/en/messages.json) and [French](../content/fr/messages.json) messages come from the public scripts, including delivery errors and confirmation wording. Their presence cannot establish that delivery was working. The [network list](../content/network.json) includes the site's own filtered-out entry. The [external link audit](../seo/external.csv) distinguishes visible destinations.

## Integrity and reuse

The two export folders contain **336 JSON files, 298 Markdown files, 20 CSVs and one offline HTML index**. The [file inventory](../content/files.json) lists the size and SHA-256 of the other 654 files. See [summary.json](../content/summary.json) for counts. The [literal inventory](../content/literals.json) gives source URLs, zero-based character offsets, exclusive end positions and UTF-8 hashes for the 28 data sets parsed from browser chunks. The extractor decodes data without running JavaScript. It expands the shared city array in English industry records and retains icon references as identifiers.

Run from the repository root with Python 3.9 or newer. These checks require only the Python standard library. Use the second check after building the pristine site.

```sh
python3 tools/check_content.py
python3 tools/check_content.py --site site
```

The [independent checker](../tools/check_content.py) parses the originals using Python's HTMLParser and compares non-whitespace characters, metadata, schema, links, headings and images. It checks Markdown, JSON, catalogue entries, manifest hashes and all indexed response bodies. When given a build, it checks that copy too, allowing the added preview security policy and comparing the language links with their browser-rendered targets.

For a fresh editorial export or exact byte comparison, the optional [extractor](../tools/extract.py) needs lxml and Pillow. The recorded extraction used Python 3.12, lxml 6.2.1 and Pillow 13.0.0. Rebuilding the website itself needs neither package. The following optional setup downloads those tools once. The extractor runs locally without a network.

```sh
python3.12 -m venv ../drone-content-env
../drone-content-env/bin/python -m pip install lxml==6.2.1 Pillow==13.0.0
../drone-content-env/bin/python tools/extract.py --check
../drone-content-env/bin/python tools/extract.py --output ../drone-editorial-copy
```

Use a new output directory to avoid overwriting edits. The extractor reads the capture, rendered HTML, outbound status snapshot and [catalogue template](../tools/catalogue.html). Its selectors and checks are specific to this December 2026 site.
