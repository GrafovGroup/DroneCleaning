# DroneCleaning.ca website

This directory is the editable English and French rebuild for WHC. It uses static HTML, local WebP and SVG artwork, locally hosted Inter fonts and small JavaScript files. Formspree handles explicit quote requests and operator applications. The [archived version](../project/) and [public capture](../archive/) remain separate.

[Desktop and phone gallery](preview/README.md) · [Verification report](VERIFICATION.md)

## Open and edit locally

From the repository root with Python 3.9 or later, run

```sh
python3 rebuild/build.py
python3 rebuild/serve.py
```

Open [English](http://127.0.0.1:8173/), [French](http://127.0.0.1:8173/fr), [Toronto windows](http://127.0.0.1:8173/services/window-cleaning/toronto), [cost comparison](http://127.0.0.1:8173/cost-comparison) or [a quote](http://127.0.0.1:8173/get-a-quote). The server listens only on this computer. It excludes crawlers, blocks connections to other origins and simulates sending. Use sample data. The public email links open your own mail app if you choose them.

Make edits in the sources below and rerun the build. Reload the browser after each change. The builder replaces `work/public/`. Leave that folder for generated files only. Stop the server with Control-C. No node package installation, framework, CMS or internet connection is needed to build.

| What to change | Source |
| --- | --- |
| Logo, navigation, mobile menu and footer | [icon.svg](icon.svg), [layout.py](layout.py), [base.css](base.css), [base.js](base.js) |
| Homepage, photographs, planner and FAQ | [home.py](home.py), [home.css](home.css), [home.js](home.js), [questions.json](questions.json) |
| Service, city, industry and article copy, terms and privacy | [interior_data](interior_data/), [interior.py](interior.py), [interior.css](interior.css), [interior.js](interior.js) |
| Price examples and method comparison | [service records](../content/en/services.json), [French equivalents](../content/fr/services.json), [cost.py](cost.py), [cost.js](cost.js), [cost.css](cost.css) |
| Request fields and submission behaviour | [quote guide](quote/README.md), [options](quote/options.json), [form](quote/__init__.py), [review logic](quote/quote.js) |
| Image metadata, language pairs, canonical links and structured data | [build.py](build.py), [interior.py](interior.py), [pairs](../seo/language-pairs.csv) |
| Permanent corrections and hosting rules | [aliases.json](aliases.json), [whc.htaccess](whc.htaccess) |
| Media assets and icons | [media](media/), [shared icons](shared.py) |

Existing price ranges come from the preserved service records. Treat the archived source as a baseline. For future price changes, copy those ranges into an editable bilingual price table and update both the planner and service renderer together. Keep the illustrative baseline, sliders, default HTML and deployed copy consistent. Do not infer booking terms, coverage or savings from an example.

The route inventory comes from `project/routes.json`. Original image URLs still resolve from `project/assets/images/`. The new renderer reads the preserved city, sector, article and service records, `content/pages.csv`, the local Inter assets and the translation map. Keep these inputs together. A deliberate expansion of coverage should update both sides of the language map and the count assertion in the builder.

## Search and migration

All 298 page addresses remain extensionless. The 149 page pairs have reciprocal language links, self-canonicals, en-CA, fr-CA and x-default discovery links. The sitemap and llms.txt include every route. The two site languages have their own content and direct navigation. The 204 combinations of service and city have contextual links. Each indexable page is within two links of its own homepage.

The 14 targeted aliases repair previously unsuccessful or mislocalized paths. The site permanently redirects trailing slashes and explicit index documents to canonical paths and preserves query strings. The www host and plain HTTP consolidate to the HTTPS apex. Unknown content receives an actual 404. Previously missing touch and browser icons are included. Retired framework chunks, the partner carousel with unavailable destinations, heatmaps, experiment scripts and session replay are excluded.

Keep the approved [sitemap](https://dronecleaning.ca/sitemap.xml) and [robots rules](https://dronecleaning.ca/robots.txt) accessible. After trusted TLS is available, inspect representative English and French service and city pages in Search Console and compare indexing, impressions and queries against the previous baseline. Review 404 logs and investigate any high-value external links to unrecognized addresses. URL preservation reduces migration risk. It cannot guarantee a particular position. The new copy and search snippets differ from the original. No analytics tag or Search Console update is included. If analytics is introduced with suitable consent, track qualified enquiries per 100 eligible visits and review lead quality by device and language.

## Prepare and verify a WHC release

```sh
python3 rebuild/build.py --whc
python3 rebuild/cpanel.py
python3 rebuild/checks/metadata.py work/public work/release
python3 rebuild/checks/whc.py
```

The last check uses the built-in macOS Apache on temporary loopback ports. [Test instructions](checks/README.md) describe the optional browser suite. The package is deterministic. Extract `DroneCleaning-WHC.zip` into a clean private directory and run `shasum -a 256 -c SHA256SUMS` from that directory. Only the contents of the extracted `dronecleaning.ca/` directory belong in that site's web root. The generated `work/DroneCleaning-live-*.zip` contains the same public files at its root with explicit 0644 permissions. Verify the release date in [cpanel.py](cpanel.py) when preparing later releases. It controls HTTP Last-Modified timestamps.

Use WHC's [separate addon domain](https://help.whc.ca/en/articles/626190-how-do-i-add-another-domain-to-my-hosting-addon-domain-or-alias) with a dedicated document root. Keep other sites and the hosting account's primary root separate. Upload the delivery archive outside web-accessible directories. Retain an immediately restorable copy of the last working release. Extract into the dedicated directory only. Keep directories readable and traversable by the web server, preserve certificate validation files and confirm the hidden .htaccess was installed. Never upload the repository, recovery ZIP, original archive, staging material or SHA256SUMS to a public path.

The WHC build enables Formspree only on the canonical secure origin. No API keys, PHP, SMTP or backend storage are needed. The server rules allow certificate validation and direct HTTP requests to the canonical HTTPS URL. [WHC AutoSSL](https://help.whc.ca/en/articles/625774-troubleshoot-and-fix-cpanel-autossl-issues) relies on the domain pointing to WHC. Keep the existing [authoritative DNS zone](https://help.whc.ca/en/articles/618475-how-do-i-update-my-domain-s-dns-records) and email records intact.

```sh
python3 rebuild/checks/live.py --status
python3 rebuild/checks/live.py
```

These commands intentionally use the public network with normal certificate validation. The first requests just the four HTTP and HTTPS roots. The second stops if any root fails and otherwise tests 390 public responses against the exact WHC release. The calls are read-only. They never post to Formspree. The [release report](VERIFICATION.md) gives the checks performed and remaining validation needs.
