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
