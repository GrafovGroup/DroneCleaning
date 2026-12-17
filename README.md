# DroneCleaning.ca · public website recovery

Captured 17 December 2026 in Toronto. **298 distinct pages in 149 English–French pairs** can be rebuilt without the original host. The public site had 72 working pages absent from the sitemap. All 298 pages opened offline at both desktop and phone sizes.

**Keep the original service until quote delivery, private data and mail continuity are secured.** The local quote flow is a simulation. This repository contains public browser responses and an independent editable reconstruction. It cannot restore private accounts, leads, the original developer project or a functioning quote endpoint.

[Recovery decision](docs/READINESS.md) · [Restore](docs/RESTORE.md) · [Edit](docs/EDITING.md) · [Verify](docs/VERIFICATION.md) · [Search and migration](docs/SEO.md) · [Forms and analytics](docs/FUNCTIONALITY.md)

## Start locally

From a fresh clone or the extracted ZIP, use Python 3.9 or later. No packages, credentials or network are needed.

```sh
python3 tools/verify.py
python3 tools/build.py
python3 tools/serve.py
```

Open [English](http://127.0.0.1:8000/), [Français](http://127.0.0.1:8000/fr) or [Toronto window cleaning](http://127.0.0.1:8000/services/window-cleaning/toronto). Press Control-C to stop. Open the two HTML indexes from disk after downloading the repository. GitHub's file viewer shows HTML source.

| Goal | Starting point |
| --- | --- |
| Edit a page, template, interaction or shared navigation | [Editable project](project/) · [Route list](project/routes.json) · [Authoring guide](docs/EDITING.md) |
| Browse the 356-file offline export | [Static output](site/) via the local server |
| Find text, prices, FAQs, articles or media | [Search 298 pages and 1,453 responses](content/index.html) · [Inventory CSV](content/pages.csv) · [Content guide](docs/CONTENT.md) |
| See the original design and interactions | [318-image gallery](reference/index.html) · [Design and breakpoints](docs/DESIGN.md) |
| Plan cutover | [1,104 URL rows](seo/migration.csv) · [Language pairs](seo/language-pairs.csv) · [Issues](seo/issues.csv) |
| Inspect original material | [Response index](archive/resources.json) · [Original bytes](archive/original/) · [Hydrated DOM](archive/rendered/) · [Server components](archive/flight.json) · [Assets](archive/assets.csv) |
| Audit recovery | [Three reads](verification/live.csv) · [Page parity](verification/parity.json) · [Browser tests](verification/browser.json) · [SHA-256](SHA256SUMS) |

Treat archived responses as source material. They can contain live scripts, form actions and tracking. **Serve only the generated export.** Keep the private recovery package and DNS notes separate from this public repository.
