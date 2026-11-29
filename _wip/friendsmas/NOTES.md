# Friendsmas invitation "Delivered" - work in progress (started 29 Nov 2026, 15:23)

Not published. Does not touch `service/` or any live product. Notes for whoever continues this work.

## Concept (one story): "Friendsmas, delivered"
Casual, funny, for friends - the opposite of the warm family Christmas Party invitation.
1. SCENE - a low white coffee table in a flat, seen from above: mismatched mugs of cocoa, tangled fairy lights,
   a tiny tree with ONE ornament, clementines, popcorn, a striped sock - and a pizza box.
2. ARRIVAL - the closed pizza box knocks twice, its lid flips open (180 degrees, lands flat): inside, instead of a
   pizza, lies the envelope (and the last slice).
3. ENVELOPE - mint paper, straight flap, tomato lining with white doodles, shut with too much paper tape and a sticker.
   OPENING - the tape strips peel off one by one, the flap opens, the invitation slides out of the front pocket.
4. FINALE - the invitation comes to the lens; a tiny Santa hat drops onto its corner; stickers are slapped on around it.
   No fairy lights switching on, no confetti, no snow (taken by other products).
Three faces = three buyers: A poster with big letters (any Friendsmas) - B clumsily wrapped present with a label
(gift exchange / white elephant) - C ugly sweater with a sewn patch (ugly sweater party).
Lettering (all SIL OFL, outside the font register): Gochi Hand, Outfit, Caprasimo; face B Courier Prime + Covered By
Your Grace; face C Pixelify Sans + Fredoka.

## eRank, 29 Nov 2026 (USA, Etsy)
friendsmas invite 201 (competition 8,681) - white elephant invitation 102 (2,987) - ugly sweater party invitation 95
(3,803) - funny christmas party invitation: unknown (3,199) - favorite things party invitation < 20 (1,887).
Earlier: friendsmas invitation 203, christmas party invitation 950.

## Pictures (Hugging Face Z-Image-Turbo, 8 steps; prompts describe only what is seen, no negations)
- gen/scene-box-20261203.webp  1152x2048 seed 20261203 - upright scene; the model drew the box OPEN and flat
  (lid above, base below) - used as the final state; the closed state is built from it.
- gen/scene-wide-20261204.webp 1728x1296 seed 20261204 - wide table without a box (the box is pasted in).
- gen/hat-512.webp (seed 512), gen/stickers-513.webp (seed 513), gen/face-c-sweater-514.webp (seed 514, 1344x1728).
- scene-oak-20261201 / scene-white-20261202: rejected trials (oak: box would not stand out; white: no room for a box).
- HF daily quota ran out at 15:37 - the pizza slice (first try was blocked by the space's filter) and face B
  (wrapped present with a blank label) still to make in ComfyUI on Nikola's computer.


## State on 29 Nov 2026, 16:50 - product finished, before the site release
What changed against the first notes above (after the fresh-eye review):
- the last slice of pizza is NOT in the box (the picture tool refused it; the note in the lid carries the joke instead);
- lettering: Gochi Hand dropped (misread on the lid) - the marker is Covered By Your Grace everywhere;
- the closed lid says "Pizza (probably)"; the note inside says "sorry, it's not pizza. (it's better)";
- the envelope is shut with FIVE tape strips and a tree sticker, with a marker line "psst... you're invited";
- finale: the hat drops and sways, two tape strips are slapped on (the kawaii stickers were removed);
- face B "Parcel" is computed in code (no generated picture).
Site: product/friendsmas-invitation-1-2026-11-29/ (entry personalize-q7fm.html, version tag 20261129f), rows ADDED in
shared/config.js, service/config.json (listingIds empty until the listing is published) and video/videomaker.js
(card cx 300, bottom 962, s 1.1; text at 7.0667 s for 0.8 s). Three base videos video/friendsmas-1-{a,b,c}-base.mp4.
Videos: 1080x1920 (three bases, 05 preview) and 1920x1080 (listing video), 30 fps, 372 frames, one key frame, BT.709;
smoothness check: 0 jumps in the listing video; in the upright ones the checker marks 0.33-0.37 s, which is the first
knock starting from a still picture (by design). The listing video was rendered once more after the wide background
was repaired (a cut-off napkin shadow right of the box came along with the pasted tray).
Tests: tools/e2e-delivered.mjs 15/15, service npm test 11/11, check-consistency OK, reduced motion and 4x slower CPU OK.
Listing text: listing-tekst.txt here (title 110 chars, 13 tags, description 5368 chars, 12 alt texts).


## v2 - 29 Nov 2026, 17:15-18:00, after Nikola's review on his phone
Nikola: (1) the invitation itself looks "a bit childish" next to the scene - it should be more relaxed; (2) the cover is
doubtful - people who look for Christmas party invitations and see a brown pizza box may think the ad is a mistake;
(3) the whole mood should be relaxed - empty bottles or glasses, Christmas visible (a tree ...); the pizza box may be
there, but not in front; in the animation the box should come in from somewhere and the card out of it.
What changed:
- ARRIVAL: the table is seen first, without a box; the closed box SLIDES onto it from the lower edge (0.12-1.0 s, its
  own soft shadow under it), then the lid flips open as before. No knocking. The base and the envelope are hidden
  under a feathered "bare table" patch until the box has stopped (assets/bare.webp, bare-land.webp).
- TABLE: props photographed in ComfyUI on Nikola's computer (Z-Image-Turbo; gen2/: flase, case, tanjir, naslovna-sto),
  kept as multiply layers (tools/cut-props2-delivered.py) and laid on both tables: a bottle, a beer glass, a tumbler,
  a pine twig with a bauble (upright); two bottles with caps, a beer glass, a paper plate with the last two slices and
  a twig (wide - the sock, the card and the coin were removed there).
- POSTER face: a gig poster for grown-ups - tomato, dark green and mustard on cream, small bulbs on a thin wire, a dark
  green band of marker doodles; no pastel, no clip-art. Title shadow mustard, rule dark green.
- COVER D: a generated table of a relaxed Christmas evening (gen2/naslovna-sto_00003) with the invitation coming out of
  the envelope and the phone in front; the pizza box is in the corner. Title in a cream band at the foot.
- Base videos changed -> new names friendsmas-1-{a,b,c}-v2-base.mp4 and one ADDED line in video/videomaker.js
  (service test (g) forbids changing a committed file). All five videos rendered again: 0 jumps, BT.709.
- Page version tag 20261129h. Link preview: the table with the closed box.
