# Visual record of DroneCleaning.ca

[Open the local gallery](../reference/index.html) · [Image index](../reference/screens.json) · [Layout measurements](../reference/layouts.json) · [Responsive checks](../reference/breakpoints.json) · [Visual comparison](../reference/comparison.json)

After cloning or extracting, open `reference/index.html` directly. Search in English or French, filter by screen width, section and capture type, then select a preview. Use the arrow keys to move between results, **1:1** to see actual pixels, **PNG** for the source file or Escape to close. Thumbnails show the top of a page. The linked PNGs contain the original unscaled captures. No server, external library or account is needed for the gallery.

## Coverage on December 17, 2026

The reference set contains **318 PNG files** from the original public website. The 159 desktop and 159 mobile views use Chrome 159.0.8154.107, a scale factor of 1, browser locale en-CA and the Toronto time zone. Desktop uses a 1440 × 960 viewport. Mobile uses 390 × 844 with touch and mobile viewport emulation. A physical phone and other browser engines may render differently.

| Subject | Distinct paths or selections | PNG files |
| --- | ---: | ---: |
| All pages other than service-by-city combinations | 94 | 188 |
| Service-by-city examples, all six services in both languages for Toronto, plus window cleaning in both languages for Victoria | 14 | 28 |
| Quote URLs with a service parameter | 20 | 40 |
| Original 404 template, no language attribute | 1 | 2 |
| Services dropdown and mobile drawer | 4 | 4 |
| Other hero service choices, on top of the default window-cleaning view | 10 | 20 |
| Open FAQ, footer and network strip after advancing | 6 | 12 |
| Calculator at minimum, intermediate and maximum inputs in each language | 6 | 12 |
| Toronto filter and empty results on the English operator list | 2 | 4 |
| Synthetic quote data and an incomplete email after blur in each language | 4 | 8 |

There are **258 full-page reference views and 60 additional interaction views**. Of all files, 278 cover an entire page and 40 show just the active viewport. The English and French sites each contribute 54 content routes to the full-page set, before the quote query cases. [Desktop homepage](../reference/desktop/home.png) · [French mobile homepage](../reference/mobile/fr.png) · [Mobile drawer](../reference/mobile/home__menu.png) · [Services dropdown](../reference/desktop/fr__dropdown.png) · [Calculator](../reference/desktop/cost-comparison__calculator-example.png) · [Quote fields](../reference/mobile/fr--soumission__filled.png)

For exact origins, times, dimensions, state names and SHA-256 see [screens.json](../reference/screens.json). Desktop browser DOM serializations cover all [298 page paths](../archive/rendered/), [20 quote URL variants](../archive/rendered-queries/) and [one 404](../archive/rendered-error/). The layout index records paths, hashes, controls, header destinations, visible font faces and selected form choices. It also contains computed styles for the visual sample. A DOM serialization can omit live properties such as checkbox state. Use the recorded `checked` arrays and screenshots alongside it. Treat archived HTML as historical source text. Use the separate local preview for browsing.

## What sets the layout

The [original CSS](../archive/original/dronecleaning.ca/_next/static/chunks/46f3bff73c1bd474.css) provides the design values. [The Chrome font stylesheet](../archive/original/fonts.googleapis.com/browser.css) includes Inter weights 300 through 900 and JetBrains Mono weights 400 through 700. The original body uses Inter, 16px with a 24px line box, white on carbon. Several key figures explicitly use JetBrains Mono. Utility class `.font-mono` also appears with the system monospace stack. Inline vector icons include the rocket brand, navigation chevrons and category symbols.

| Component | Desktop sample | Mobile sample |
| --- | --- | --- |
| Fixed header with 1px border | 73px, 1280px centered wrapper with 32px side padding | 65px, 16px side padding, 44 × 44px menu target |
| Homepage H1 | 96px, weight 900, line 91.2px, tracking −2.4px | 36px, weight 900, line 34.2px, tracking −0.9px |
| Homepage introductory text | 24px on 39px | 18px on 29.25px |
| First service tile on homepage | 384 × 379.5px | 358 × 363.25px |
| First FAQ question | 830px wide, 20px vertical and 24px horizontal padding | 356px wide with the same padding |
| Toronto city H1 | 60px on 75px | 36px on 45px |
| Window cleaning in Toronto H1 | 60px on 60px | 36px on 40px |
| First English article H1 | 48px on 60px | 30px on 37.5px |
| Quote form | 832px wide with 40px padding | 358px wide with 32px padding |
| Email input | 363 × 50px | 292 × 50px |
| Homepage footer before network bar | 798px high | 1667.5px high |

The spacing scale starts at 0.25rem. The homepage hero uses 90vh minimum on phones and 100vh from 640px. Body copy and cards sit in centered wrappers up to 80rem, with narrower 56rem article and form containers. Quote fields have 12px corners and 12px by 16px padding. Panels use 16px corners, while most action links are pills. The header remains fixed over a 64px main offset. Preserve natural wrapping in French. The homepage heights were 11,238px in English and 11,549px in French on desktop, and 21,096px and 21,868px on phones.

| Minimum viewport | Homepage title | Horizontal gutter | Service selector | Navigation |
| --- | --- | --- | --- | --- |
| Base | 36px | 16px | 2 columns | Drawer |
| 40rem / 640px | 48px | 24px | 2 columns | Drawer plus visible language and quote links |
| 48rem / 768px | 60px | 24px | 2 columns | Drawer |
| 64rem / 1024px | 72px | 32px | 6 columns | Drawer |
| 80rem / 1280px | 96px | 32px | 6 columns | Horizontal nav and services dropdown |
| 96rem / 1536px | 96px | 32px | 6 columns | Header wrapper still capped at 1280px |

The stylesheet has separate hover-capability conditions. The services panel opens by pointer or focus. The right-hand phone drawer is 320px wide. Below 640px the partner strip shows one brand at a time, with previous and next controls. On wider screens it advances in 300px increments through repeating groups.

| Role | Original values |
| --- | --- |
| Background | Carbon dark `#0f0f1e`, carbon `#1a1a2e`, carbon light `#2a2a40` |
| Action and heading accents | Electric `#0a84ff`, glow `#3da5ff`, dim `#0660cc` |
| Text and neutral | White `#ffffff`, slate `#8892a0`, clean dim `#f0f4f8` |
| Supporting colours | Eco `#10b981`, gold `#fbbf24`, signal `#f97316`, Canadian red `#ef4444` |

The hero gradient runs at 135° through dark, carbon at 40% and dark again. The grid repeats every 60px. Glass panels use `#1a1a2e99` and a 1px `#0a84ff26` border. The light treatment uses `#ffffff0d` and `#ffffff1a`. The 0.7s upward entrance, 2s glow, 4s grid pulse and 6s floating illustration remain in the stylesheet. Cards rise 6px on hover over 0.3s. Stills finish finite animations and pause repeating motion. They do not convey timing on their own.

## Capture and interpretation

The [main session](../reference/capture.json) used two concurrent workers and a shared asset cache. Chrome loaded fonts, decoded the images and ran the public page scripts before capture. The [request inventory](../reference/network.json) identifies sources, cache reuse, statuses and body hashes for 64 distinct loaded assets. These matched the original responses including the browser-specific font stylesheet. The 319 document URLs include the intentional 404. The [calculator session](../reference/calculator-capture.json) added twelve slider views, with [its own requests](../reference/calculator-network.json). Its initial desktop DOM hashes matched the main session on both pages.

Service workers, speculative fetches, API access, non-GET traffic and tracking were blocked. Chrome attempted to load both tracking scripts on each of 446 successful main-session page loads and four calculator loads. No operator application, quote or other form was submitted. The invalid-email view shows the field after blur, before any submit-time validation. Test values are synthetic. English operators use in-page filters. The French chips link to city pages. English service keys preselect a box on both quote forms, while the six French service-slug tests did not preselect a box.

The 15 dimension warnings in the main session are preserved. Chrome's full-page screenshot includes the body's overflow area when wider than the 390px root. Fourteen of those images extend to 430px or 495px because a decorative blurred circle exceeds the viewport on industry details, blog indexes and technology pages. The original English operator recruitment page also pushes monthly amounts beyond the right edge, to 408px. The original PNGs retain these widths. [Local CSS](../project/ui/local.css) addresses clipping of earnings, prices and long labels and bridges the hover gap below the services link.

### Responsive review

[Breakpoint checks](../reference/breakpoints.json) cover 298 reconstructed routes at 13 widths, for 3,874 measurements. Tests included 320px and 390px, both sides of every 640, 768, 1024, 1280 and 1536px threshold, and 1440px. No JavaScript exceptions, nonlocal requests, root-width discrepancies, incorrect navigation modes or detected horizontal text clipping occurred. The test checks text ranges in the header, main and footer against the viewport and clipping ancestors. It skips native option rendering, screen-reader-only labels and intentionally scrollable areas. It cannot rule out every overlap or device-specific rendering issue.

### Pixel review

The [comparison report](../reference/comparison.json) stores one record per reference file. The same Chrome engine repeated the screenshot steps against the standalone export with outside networking blocked. Images were decoded as RGB without resizing. For differently sized pages only the shared top-left area is compared, and both dimensions remain in the report. `changed` counts pixels with any channel difference. `over16` counts pixels with a difference greater than 16 on a channel from 0 to 255. `boundsOver16` is the bounding box of those pixels. The checker also saves changed PNGs in the chosen local test folder for inspection.

The local run rendered **318 of 318 comparisons** with no blocked requests or rendering failures. Of those, 306 had identical dimensions and 83 were byte-identical PNGs. Across 1,028,677,270 overlapping pixels, 6,469,175 differed on at least one channel and 2,836,176 differed by more than 16 on any channel. That gives 99.3711% exactly matching pixels, weighted by image size. This figure includes repeated elements and quote variations. It is not a measure of correctness for a particular page or control.

All 12 changes to overall dimensions were on mobile and corresponded to legibility fixes.

| Reference | Original pixels | Local pixels | Explanation |
| --- | --- | --- | --- |
| English quote, its seven parameter variants and the filled view | 390 × 3905 | 390 × 3925 | Long label wraps within its tile, adding a line |
| English operator recruitment | 408 × 6066 | 390 × 6010 | Earnings fit the phone width |
| French operator recruitment | 390 × 6444 | 390 × 6476 | Earnings row wraps |
| French solar-panel cleaning | 390 × 6621 | 390 × 6581 | Price fits one line |

The remaining differences include position within the repeating footer strip as fonts load, antialiasing, narrow-screen label and price spacing, and slight scroll offsets after field focus. In particular the invalid-email fields in the French desktop and English mobile screenshots are vertically displaced by 3px and 2px respectively. Such offsets affect many pixels in a plain comparison. The visible content remained the same. The live gallery retains all four original screenshots of this field state.

## Repeating the checks

The optional screenshot tests used Node 24, Playwright 1.62.1, sharp 0.35.6 and an installed Google Chrome. The gallery and the site itself do not depend on these test tools. Use the repository root and an available loopback port. First start a local preview.

```sh
python3 tools/serve.py site --port 8000
```

In a second terminal, make the test dependencies available to Node. For a fresh setup with npm and internet access, the following commands put them outside the project.

```sh
DEPS="$(mktemp -d)"
npm install --prefix "$DEPS" playwright@1.62.1 sharp@0.35.6
export NODE_PATH="$DEPS/node_modules"
node tools/visual.cjs compare http://127.0.0.1:8000 work/visual-rerun
node tools/breakpoints.cjs http://127.0.0.1:8000 work/visual-rerun/breakpoints.json
```

Choose fresh output paths each time. Comparison returns a failure for missing captures, blocked requests or rendering errors. Set `EXACT=1` for a failure on any pixel change. To inspect only selected examples, append a JSON file containing a list of route strings, such as `["/","/fr","/operators"]`, to the comparison command. The capture tool accepts `CHROME` to override the browser executable. The breakpoint checker uses the installed Chrome channel.

If the public site remains available, a new read-only reference run can be made separately. Keep the preserved originals unchanged. The integrated capture command includes the calculator views.

```sh
node tools/visual.cjs capture https://dronecleaning.ca work/new-visual-record
node tools/gallery.cjs work/new-visual-record/reference
```

To regenerate just the gallery from this archive, run `node tools/gallery.cjs reference` in a disposable copy. It reads the PNG files and the existing JSON index and rewrites only `reference/index.html`.
