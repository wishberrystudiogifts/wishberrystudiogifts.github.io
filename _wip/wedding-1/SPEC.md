# Wedding website — engine and first design (spec, 26 Dec 2026)

Written by the factory session (Fable) for whoever builds or continues the page. Project documents (Serbian):
"NOVI TEMELJ RADNJE - svadbeni sajtovi (25. dec)" and "DORADA Svadbeni sajt 1 - A Letter from Tuscany - stanje rada".
Service: `service/src/site.js`, guide `service/README.md` §18 (already built and tested on this branch).

## 1. What is sold
One design = TWO Etsy listings on the same engine and the same guest link:
- **Save the Date** — product key `save-the-date-1`, `siteLevel` 1, 14.90 USD.
- **Wedding website** — product key `wedding-site-1`, `siteLevel` 2, 24.90 USD.
A couple who bought the Save the Date and later buys the website upgrades the SAME site (`POST /api/site/upgrade`):
guests keep their link, the couple keeps the edit link, the texts and the replies stay.
Promise to the buyer: "One link, from save the date to thank you. No Canva: fill in a form, change it any time."

## 2. Files
- `shared/wedding.js` + `shared/wedding.css` — the ENGINE: everything that is the same for every design
  (loading the site, sections, countdown, calendar, map, reply form, the couple's editor logic, demo mode).
- `product/wedding-tuscany-1-2026-12-26/` — DESIGN 1: `index.html` (guest page), `design.js` + `design.css`
  (only art: pictures, fonts, colours, the envelope and its opening), `assets/`, `fonts/`, and the couple's page(s)
  `personalize-<code>.html` (follow how `product/galentines-invitation-1-2026-12-21/personalize-g7lv.html`,
  `shared/product-link.js` and `shared/config.js` work; one page per product key if that is what product-link needs).
- A second design later adds only its own folder with `design.js`, `design.css`, assets and fonts.

## 3. Guest page — order of things
1. **Arrival** (design): the scene fills the phone screen (see how Galentine's does it: `#view`, `scaleStage`, the
   blurred `#fill`), the sealed envelope waits, "Tap to open".
2. **Opening** (design): the envelope opens, the card comes out and stands in front of the scene. The card shows
   real text: the two names, the date, the city / venue. Level 1 card says SAVE THE DATE; level 2 card is the invitation.
3. **Under the card** (engine): a block "when / where" as real text of at least 16 px, then buttons:
   level 2 → "RSVP", "Add to calendar", "Directions"; level 1 → "Add to calendar", "Will you be there?".
   A quiet hint "The details ↓" on level 2.
4. **Sections** (engine, level 2 only; each one can be switched off by the couple; none is shown when empty):
   welcome note · countdown · the weekend (schedule by day: label, date, rows time / what / where) ·
   the venue (name, address, "Open in Maps") · travel & stay (cards: heading, text, optional https link) ·
   dress code · questions & answers · gifts (text + optional https link) · our story (optional) · RSVP.
   Level 1 shows only: countdown, "Add to calendar", the soft reply ("Will you be able to come?") and the line
   "Formal invitation to follow".
5. **Reply** — reuse `shared/rsvp.js` (guest list of README §15; the event id comes from `GET /api/site/{id}`):
   name, coming / not coming, how many, and ONE free field labelled "Meal choice, allergies or a note" (200 chars).
   After the reply the guest sees their own answer first (see how `showDone` is tested for Galentine's), then one
   quiet line "Planning your own? Wishberry Studio made this." + "See it on Etsy →" (`listingUrl` of the product
   that is shown; the couple can switch the line off).
6. **Coming back**: a guest who has already opened the envelope on this device goes straight to the card and the
   sections (remember it with localStorage inside try/catch; "Watch the opening again" stays available).
7. **Demo**: the bare link (no site id) shows a complete sample wedding and a reply form in demo mode that sends
   nothing (same idea as Galentine's `allowBare` + `WBRsvp.form({demo:true})`), with the pill
   "LIVE DEMO · Make it yours on Etsy →". `?level=1` on the bare link shows the Save the Date demo.
Texts from the service are ALWAYS written with `textContent`, never as HTML. Addresses only from fields that end
in `Url`. `prefers-reduced-motion` respected. Only `transform` / `opacity` animate. First load under ~1 MB.

## 4. The couple's page
- First visit through the product link: if the product is `wedding-site-1`, ask FIRST
  "Already sent a save the date with us? Paste your edit link" → upgrade; otherwise make a new site (`POST /api/site`).
- A form in clear groups (the two of you · the day · the weekend · getting there · good to know · gifts · replies),
  with a live preview of the guest page beside / above it (phone-sized), "Save" (handles 409 = someone else saved:
  offer to reload, never overwrite), and after saving: the GUEST link (copy / share) and the EDIT link.
- "Keep this edit link" must be impossible to miss: the service cannot give it back once the product link has run
  out (README §18 point 4). Offer "Copy" and "Email it to myself" (a `mailto:` with the link in the body).
- The guest list for the couple: link to `shared/guests.html` with the event id and host key, as other products do.
- The date is required (everything is deleted 60 days after it).
- Level 1 shows only the fields a Save the Date uses, and a quiet box "Turn this into your whole wedding website —
  same link, replies stay" with `listingUrl` of the website listing (empty until that listing is published).

## 5. Data (FINAL, 26 Dec; kept by the service: plain text, max 3 levels, lists up to 24, 16 KB in all)
The rows of the schedule stand in ONE flat list (`plan`), because `days[].rows[]` with objects is a 4th level, which `cleanData` in
`service/src/site.js` refuses. Everything is optional in the service; the form asks for `n1`, `n2` and the date. Times are `HH:MM`, dates `YYYY-MM-DD`.
`n1`, `n2` (names) · `intro` (script line under the names) · `time` · `city` · `venue`, `addr`, `mapUrl` · `welcome` ·
`days: [{label, date}]` · `plan: [{d, t, what, where}]` (`d` = index in `days`; at most 24 rows in all) ·
`travel: [{h, text, linkUrl}]` (8) · `dress` · `faq: [{q, a}]` (12; shown only with an answer) · `gifts`, `giftsUrl` · `story` · `rsvpBy` ·
`host` (whose name guests see at the reply; empty = the two names) ·
`off: {welcome, countdown, days, venue, travel, dress, faq, gifts, story, madeBy}` (true = hidden; an absent key = shown).
The wedding date itself is the service's own `date` field. A key the form does not know is kept as it is when the couple saves.

## 6. Design 1 — "A Letter from Tuscany" (art comes from the main session; build with placeholders)
- Scene (final): `_wip/wedding-1/src/T-terrace-u-261223.webp` (upright, 1152×2048: dusk terrace table with a linen
  runner, three candles, two spritz glasses, villa and cypresses beyond) and `T-terrace-s-261231.webp` (wide).
  The envelope lies on the linen runner, roughly y 52–82 % of the upright picture; light comes from the far end
  (candles, sky), so shadows fall toward the viewer.
- Envelope, seal, liner, card face, the opening motion and the fireflies after it are NOT part of this build:
  put a plain, clearly temporary envelope and card there (flat colours: olive green #5b6341 envelope, ivory #f4efe4
  card, terracotta #b5603c accents), behind ONE small interface in `design.js`:
  `WBDesign = { mount(stageEl, data, level), open() -> Promise, instant(), fonts: [...], sample(level) }`
  so the real art replaces it without touching the engine. (Final form, with `view`, `stamps`, `--wed-under` and `--wed-top`: head comment of `shared/wedding.js`.)
- Fonts (SIL OFL, served locally, none used by another product): **Della Respira** (headings, capitals),
  **Cardo** (text, italics), **Corinthia** (script accents: "and", "together with their families").
  Get them as files (e.g. `npm pack @fontsource/della-respira @fontsource/cardo @fontsource/corinthia`, latin +
  latin-ext woff2, plus the OFL text). Form controls use the system font, as on other products.
- Colours: ivory paper #f4efe4, ink #2f2a24, olive #5b6341, deep olive #2f3524 (page ground behind the paper
  panels), terracotta #b5603c (rules) and its darker shade #964a2a for WORDS on paper
  (#b5603c on ivory is only 3.9 : 1), dusk blue #6f7f96 (rare accent). No gold.
- Sections look like the pages of a letter: ivory paper panels on the deep olive ground, a thin terracotta rule,
  heading in spaced Della Respira capitals, text in Cardo 17–18 px. Leave an empty 72×88 px slot at the top of each
  panel for a small "postage stamp" picture (class `stamp`, hidden while it has no picture).

## 7. Rules
- Do not change other products. Additions to `shared/config.js`, `service/config.json`
  (`"site": true, "rsvp": true, "siteLevel"`, `listingIds: []`) and `service/test/run-all.mjs` only.
- `shared/terms.html` ("What we keep") and README §8 must say that for this product the page's text is sent to the
  service and kept until 60 days after the wedding — write that text.
- Tests: add a page test in `service/test/` in the style of `rsvp-bring.test.mjs` / `rsvp-demo.test.mjs`
  (local service + pages; couple makes a site → guest sees it → guest replies → couple edits → guest sees the change
  under the same link → save-the-date upgrade keeps the link and the replies; demo sends nothing; text with `<b>`
  is shown as text). `node service/test/run-all.mjs` (or the command NOTES of other products use) must end with
  "All steps passed." and the consistency check must pass.
- Work only on branch `svadba-wip`; commit there; never touch `main`; nothing is deployed.
