# Reply form on a phone (branch rsvp-obrazac-wip, 29 Dec 2026)

Seven invitations: birthday 40, 50, 60, 70, 80, Surprise 40th, Galentine's. Base: main cb3ecaa.

## What changed and why
- `shared/rsvp.css` - rules under `#controls.rsvpopen`. While the form is open `#controls` reaches from the top to the bottom of the
  window and the box shrinks to fit. No vh / dvh is used, so nothing depends on how a browser counts its bars.
  The other buttons (`.crows`) are hidden on a phone but keep their place, because the card is laid out above them. On a wide window
  higher than 600 px they stay visible as before. "Send my reply" and the error line are sticky; the button's background is the
  box's own colour and the coloured button is drawn in `::before`.
- `shared/rsvp.js` - option `inBox: true`: typed values stay in the page's memory (not in localStorage) after "Close"; dropped after a
  sent reply. The HTML of the form is unchanged (`rsvp-bring.test.mjs` compares it). Without the option nothing changes.
- 7 x `invite.js` - `formOpen()` sets / removes the class `rsvpopen`; the form is called with `inBox: true`.
- `invite.css` of Surprise 40th and Galentine's - the 20 Dec rule `calc(100vh - 350px)` removed, replaced by the shared rules.
- `personalize-s4hq.html` - placeholders of `#h` and `#r`: Sarah -> Emma.
- `?v=20261229a` on every page that loads a changed file (wedding pages, LAB pages and guests.html: only the query string).
- `service/test/rsvp-visible.test.mjs` - new, in `run-all.mjs`.

## Known
- `run-all.mjs`: one step fails, `wedding-pages.test.mjs`, "...not there while that listing is not published". It fails the same way
  on untouched main cb3ecaa: that commit published the listing. Not changed here.
- `lab-party-1` has the same old box (its own `<style>`, 70vh). It is not one of the seven; left as it was.
- Not tested: a real phone, Safari, a real on-screen keyboard. The keyboard is simulated by a shorter window. Real iOS and Chrome on
  Android normally lay the keyboard OVER the page without making it shorter: the name field (111-165 px) should then stay visible,
  while "Send" is under the keyboard until it is closed or the page is moved. The keyboard's own Go / Return key submits the form.

## Run again
    cd service && npm ci && cd ..
    node service/test/rsvp-visible.test.mjs
    ONLY=birthday-80 SHOTS_DIR=/tmp/shots SHOTS_TAG=after node service/test/rsvp-visible.test.mjs

In the "after" table Send's rectangle includes 10 px of solid backing above and below the coloured button.

## Before (main cb3ecaa): 112 passed, 121 failed
| product | window | title top | name top / bottom | Send top / bottom | window height | all three seen |
|---|---|---|---|---|---|---|
| birthday-40 | 390x664 | -92 | -20 / 34 | 369 / 427 | 664 | no |
| birthday-40 | 360x640 | -99 | -27 / 27 | 396 / 454 | 640 | no |
| birthday-40 | 1440x810 | 4 | 76 / 130 | 465 / 523 | 810 | yes |
| birthday-50 | 390x664 | -78 | -6 / 48 | 406 / 464 | 664 | no |
| birthday-50 | 360x640 | -85 | -13 / 41 | 410 / 468 | 640 | no |
| birthday-50 | 1440x810 | 14 | 86 / 140 | 475 / 533 | 810 | yes |
| birthday-60 | 390x664 | -78 | -6 / 48 | 406 / 464 | 664 | no |
| birthday-60 | 360x640 | -85 | -13 / 41 | 410 / 468 | 640 | no |
| birthday-60 | 1440x810 | 14 | 86 / 140 | 475 / 533 | 810 | yes |
| birthday-70 | 390x664 | -92 | -20 / 34 | 369 / 427 | 664 | no |
| birthday-70 | 360x640 | -99 | -27 / 27 | 396 / 454 | 640 | no |
| birthday-70 | 1440x810 | 4 | 76 / 130 | 465 / 523 | 810 | yes |
| birthday-80 | 390x664 | -92 | -20 / 34 | 574 / 632 | 664 | no |
| birthday-80 | 360x640 | -99 | -27 / 27 | 601 / 659 | 640 | no |
| birthday-80 | 1440x810 | 4 | 76 / 130 | 670 / 728 | 810 | no |
| surprise-40 | 390x664 | 59 | 131 / 185 | 520 / 578 | 664 | no |
| surprise-40 | 360x640 | 59 | 131 / 185 | 530 / 588 | 640 | no |
| surprise-40 | 1440x810 | 4 | 76 / 130 | 465 / 523 | 810 | yes |
| galentines | 390x664 | 59 | 131 / 185 | 520 / 578 | 664 | no |
| galentines | 360x640 | 59 | 131 / 185 | 530 / 588 | 640 | no |
| galentines | 1440x810 | 4 | 76 / 130 | 465 / 523 | 810 | yes |

## After: 233 passed, 0 failed
| product | window | title top | name top / bottom | Send top / bottom | window height | all three seen |
|---|---|---|---|---|---|---|
| birthday-40 | 390x664 | 39 | 111 / 165 | 490 / 568 | 664 | yes |
| birthday-40 | 360x640 | 39 | 111 / 165 | 475 / 553 | 640 | yes |
| birthday-40 | 1440x810 | 39 | 111 / 165 | 477 / 555 | 810 | yes |
| birthday-50 | 390x664 | 39 | 111 / 165 | 501 / 579 | 664 | yes |
| birthday-50 | 360x640 | 39 | 111 / 165 | 477 / 555 | 640 | yes |
| birthday-50 | 1440x810 | 39 | 111 / 165 | 487 / 565 | 810 | yes |
| birthday-60 | 390x664 | 39 | 111 / 165 | 501 / 579 | 664 | yes |
| birthday-60 | 360x640 | 39 | 111 / 165 | 477 / 555 | 640 | yes |
| birthday-60 | 1440x810 | 39 | 111 / 165 | 487 / 565 | 810 | yes |
| birthday-70 | 390x664 | 39 | 111 / 165 | 490 / 568 | 664 | yes |
| birthday-70 | 360x640 | 39 | 111 / 165 | 475 / 553 | 640 | yes |
| birthday-70 | 1440x810 | 39 | 111 / 165 | 477 / 555 | 810 | yes |
| birthday-80 | 390x664 | 39 | 111 / 165 | 499 / 577 | 664 | yes |
| birthday-80 | 360x640 | 39 | 111 / 165 | 475 / 553 | 640 | yes |
| birthday-80 | 1440x810 | 39 | 111 / 165 | 477 / 555 | 810 | yes |
| surprise-40 | 390x664 | 39 | 111 / 165 | 490 / 568 | 664 | yes |
| surprise-40 | 360x640 | 39 | 111 / 165 | 475 / 553 | 640 | yes |
| surprise-40 | 1440x810 | 39 | 111 / 165 | 477 / 555 | 810 | yes |
| galentines | 390x664 | 39 | 111 / 165 | 490 / 568 | 664 | yes |
| galentines | 360x640 | 39 | 111 / 165 | 475 / 553 | 640 | yes |
| galentines | 1440x810 | 39 | 111 / 165 | 477 / 555 | 810 | yes |

## Window shortened as with a keyboard (after)
- birthday-40 390x664 -> 364: title 39, name 111/165 seen, Send 199/277 seen, box scrolled 0
- birthday-40 360x640 -> 360: title 39, name 111/165 seen, Send 195/273 seen, box scrolled 0
- birthday-50 390x664 -> 364: title 39, name 111/165 seen, Send 201/279 seen, box scrolled 0
- birthday-50 360x640 -> 360: title 39, name 111/165 seen, Send 197/275 seen, box scrolled 0
- birthday-60 390x664 -> 364: title 39, name 111/165 seen, Send 201/279 seen, box scrolled 0
- birthday-60 360x640 -> 360: title 39, name 111/165 seen, Send 197/275 seen, box scrolled 0
- birthday-70 390x664 -> 364: title 39, name 111/165 seen, Send 199/277 seen, box scrolled 0
- birthday-70 360x640 -> 360: title 39, name 111/165 seen, Send 195/273 seen, box scrolled 0
- birthday-80 390x664 -> 364: title 39, name 111/165 seen, Send 199/277 seen, box scrolled 0
- birthday-80 360x640 -> 360: title 39, name 111/165 seen, Send 195/273 seen, box scrolled 0
- surprise-40 390x664 -> 364: title 39, name 111/165 seen, Send 199/277 seen, box scrolled 0
- surprise-40 360x640 -> 360: title 39, name 111/165 seen, Send 195/273 seen, box scrolled 0
- galentines 390x664 -> 364: title 39, name 111/165 seen, Send 199/277 seen, box scrolled 0
- galentines 360x640 -> 360: title 39, name 111/165 seen, Send 195/273 seen, box scrolled 0

## 29 Dec 2026, after the fix: the wedding pages test
`service/test/wedding-pages.test.mjs` failed on untouched `main` (cb3ecaa) on "...not there while that listing is not published":
cb3ecaa filled `listingUrl` of `wedding-site-1` in `shared/config.js`, so a plain page now rightly shows the box that leads to the
website listing. The test now checks both cases: a plain page follows `shared/config.js` (box with that address, or no box while
the address is empty), and a page with the address emptied (`phone({ listing: '' })`) has no box. Nothing in the product changed.

Suite on this branch, 29 Dec: every step passes (steps 1-15 in one `run-all` run; the new phone test 233/0, the wedding pages 93/0 and
the card recipe 11/0 run one by one, because one `run-all` run is now longer than the 10 minute limit of the tool it was run from).
Not tested: a real phone, iOS Safari, a real on-screen keyboard.

## 31 Dec 2026: brought up to date with main
Merged `slika-zamena-wip` (main 3655b31 + the Save the Date address + replacing one picture). Two conflicts, both only `?v=` numbers in
Surprise 40th (`index.html`, `personalize-s4hq.html`): `invite.css` and `invite.js` now hold both changes (the 31 Dec stamp and this
form), so they got a new number, `20261231b`; `videomaker.js` keeps main's `20261231a`.
