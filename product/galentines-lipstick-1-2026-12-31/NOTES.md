# Second Galentine's - "Lipstick on the Mirror" (2026-12-31)
A party page kept by the service (`site: true`, README section 18), with its own form and guest page (`ownPages`).
- `index.html` + `party.js` (opens #w=<party>&to=<name>, the bare address is the public sample) + `invite.js` (the page) + `envelope.js` (velvet bow, open envelope) + `lipstick.js` + `letters.js` (outlines of the font Damion, SIL OFL; made by `_wip/galentines-2/tools/slova.py`).
- `personalize-k4mx.html` / `edit.html` + `maker.js` (the hostess's form, links, guest list) + `booth.js` (three photos -> one black and white strip, in her browser).
- Guests' names are never sent to the service. Test: `node service/test/galentines2-pages.test.mjs`. Test order 1000000944.
- Listing package and tools: `_wip/galentines-2/` (sources of the pictures: branch `galentines2-wip`).
