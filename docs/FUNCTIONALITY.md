# Browser behavior and backend handoff

The reconstruction in [project](../project/) contains local UI code in [interface.js](../project/ui/interface.js). The original framework, traffic collection and API code remain inert in the [archive](../archive/). Do not serve the archive, even as a preview. All observations are from public GETs, page controls, rendered markup and reading downloaded scripts. No live submission or API replay was performed.

## What visitors can do

* The desktop header opens a service list on hover. Small screens use a drawer with section links, locale choices and quote action. The hydrated language switch pairs each path via its hreflang targets. Raw source on 296 pages initially points the other language to a homepage. The rebuild emits the final paired link in HTML. The 13-site footer strip uses a repeated desktop carousel and mobile next/previous control. Outbound clicks can leave the local preview. [The original external destinations](../seo/external.csv) include 11 unavailable Vercel deployments. The 13 are preserved as-is pending a confirmed replacement for each.
* Each home has six service choices with a localized price range, a continuation link and 15 native expandable answers. The second step opens the quote form with a service slug. See [price selections](../content/quote-widget.json) and [all query checks](../seo/quote-queries.csv). Both languages use the same English slug vocabulary including multiple-services. Six French slug spellings on the French form load without checking a box.
* The [English directory](../project/pages/en/operators.html) has All Cities and 17 city filters, including empty results. The French directory uses city links. Operator applications lead to the ordinary quote form. No separate application endpoint, customer authentication, checkout, site search, CMS API or standalone booking system was identified in the public pages. Search in the archive catalogue is a recovery tool.
* The cost comparison uses height 1–80 floors (default 20) and area 1,000–200,000 in steps of 1,000 (default 50,000). The observed baseline is 2,200 times floors plus 0.3 times area, with days rounded up from 1.2 times floors. Cost multipliers for scaffolding, rope, swing and drone are 1, 0.65, 0.80, 0.38. Duration multipliers are 1, 0.70, 0.85, 0.20, rounded to at least a day. Savings use rounded 62% of cost and 80% of baseline days. The slider changes these client-side estimates without a price lookup. Preserve the original localized units and copy when interpreting them.

## Quote request

[English fields](../content/en/quote-contact.json) and [French fields](../content/fr/quote-contact.json) include literal labels, localized choices, required flags, names, types, placeholders and control attributes. The [English messages](../content/en/messages.json) and [French messages](../content/fr/messages.json) preserve response states and code offsets. Source chunks [ecb33224e515777e](../archive/original/dronecleaning.ca/_next/static/chunks/ecb33224e515777e.js) and [4dfc4668029fb31d](../archive/original/dronecleaning.ca/_next/static/chunks/4dfc4668029fb31d.js) define the client contract. It is inferred from code. Server acceptance criteria and delivery remain unknown.

| JSON key | Observed field or origin |
| --- | --- |
| locale, page | en or fr and the current path without the query |
| attribution | First-touch object with referrer, landing_page and utm |
| website | Hidden text field normally blank, consistent with a spam trap |
| buildingType | Required, one of seven localized radio values |
| service | Seven optional checkbox values. Unchecked group omitted. Repeated keys are joined with comma and space, not sent as an array |
| height, area | Required localized strings. Six height options and five area ranges. English uses square feet, French square metres |
| name, email | Required text and browser-validated email |
| phone | Optional. Strip all but digits and plus. Prefix 10 digits with +1, or 11 digits beginning with 1 with +. For leading + accept 8–15 digits |
| city | Required select, five city names plus Other or Autre |
| notes | Required, minimum 10 characters |

The English form uses noValidate and checks validity explicitly, focuses the first invalid control and marks missing fields. French uses native browser validation. A bad optional phone stops both forms. The public code then builds FormData, keeps only strings, joins duplicates, and sends JSON by POST to `/api/quote` with `Content-Type: application/json`. A successful HTTP response triggers confirmation without requiring a response body. Failed responses and network errors lead to a localized retry message. The text promises a response within 24 hours. No receiving mailbox, transport, CRM, persistence, spam checks, rate limits, validation on the server or notification jobs were verified.

Example shape with synthetic fields, provided for implementing a replacement only.

```json
{"locale":"en","page":"/get-a-quote","attribution":{"referrer":null,"landing_page":"/","utm":null},"website":"","buildingType":"Commercial Office","service":"Window Cleaning, Roof Cleaning","height":"4-10 storeys","area":"5,000-15,000 sq ft","name":"Demo","email":"example@example.invalid","phone":"+14165550100","city":"Toronto","notes":"Synthetic example only"}
```

[Attribution code](../archive/original/dronecleaning.ca/_next/static/chunks/82f017d4e1169719.js) stores lh_attr locally. It retains an external referrer and the landing path with search up to 2,000 characters, and up to 500 characters for each of utm_source, utm_medium, utm_campaign, utm_term, utm_content, gclid, msclkid, fbclid and ref. A previous direct landing can be replaced when a tagged or referred visit arrives. The reconstruction never records this data. Its form prevents delivery at the handler, form method and content-policy levels, returning a clearly marked local simulation. Nothing is sent, saved or queued.

## Other integrations

* [Heatmap code](../archive/original/app.wtf.ca/) uses app.wtf.ca/hm.js with project dronecleaning. It can generate a session ID, sample visitors, record mouse, clicks, touch, scroll, DOM and session replay. The optional hm-record.js was captured. Collector routes under /api/hm include /sessions/start, /sessions/end, /events/batch and /rr/batch.
* [Experiment code](../archive/original/uhnwi.ai/xp.js) uses uhnwi.ai with site dronecleaning. The script references /api/visit, /api/xp/assign and /api/xp/event. It can assign variants, change the DOM and report interactions using fetch or beacon. It contains consent handling, session storage and a shared xp_vid cookie mechanism. No visitor identifiers or server-side assignments were collected. The gallery documents the base site with those integrations blocked.
* Both fonts and all image loads are local in the export. The production framework includes React / Next.js with Turbopack bundles and server components. Public transports and static chunks preserve data and rendering evidence. They do not expose editable backend source or deployment control.

## Replacement acceptance criteria

Build a separate server endpoint, decide how to route quote versus operator requests, validate fields on the server, reject abusive traffic, define retention, secure storage, delivery retries and idempotency, and configure a verified sending domain with monitored recipients. Keep secrets outside the repository. Use a dedicated non-production destination to test success, failure, duplicate handling and actual receipt in both languages. Update the preview-only handler, form method and content policy together in a deployment branch. Establish data handling and consent requirements before reconnecting analytics or recording sessions. Verify integrations against new accounts. The captured JavaScript proves the client interfaces only.
