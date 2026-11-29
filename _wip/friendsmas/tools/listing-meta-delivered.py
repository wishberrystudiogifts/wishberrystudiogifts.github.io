# Friendsmas "Delivered" (29 Nov 2026): title, 13 tags, description, 12 alt texts - checked and written to listing-tekst.txt
# python3 listing-meta-delivered.py <opis.txt> <out listing-tekst.txt>
import hashlib, re, sys
TITLE = "Friendsmas Invitation Template, White Elephant Party Invite, Animated Ugly Sweater Digital RSVP, Printable 5x7"
TAGS = ["friendsmas invite", "friendsmas party", "friendsmas template", "white elephant party", "gift exchange invite", "ugly sweater party", "ugly sweater invite",
        "funny xmas invite", "digital invitation", "invitation template", "animated invitation", "christmas invitation", "secret santa invite"]
ALT = [
 "Animated Friendsmas invitation template on a festive table with a little Christmas tree, fairy lights and empty bottles: the invitation slides out of a mint envelope, a phone shows it with RSVP buttons, a pizza box in the corner",
 "A closed pizza box stamped Pizza (probably) next to the open box: a handwritten note in the lid and a mint envelope with the Friendsmas invitation peeking out",
 "Three phone screens: a pizza box slides onto the table and opens with a taped envelope inside, the tape comes off and the invitation slides out, the Friendsmas details with a Santa hat and reply buttons",
 "Three phone screens: type your Etsy order number, add your party details with ready-made funny lines, send the link by WhatsApp, text or email",
 "Three phone screens: a ready I'm in reply by text or WhatsApp, add the party to the calendar, the invitation with a directions button",
 "Make it a video: three frames of the 12-second vertical video - the pizza box, the envelope opening, your Friendsmas details - ready to drop in the group chat",
 "The three invitation designs included: Poster with a string of lights and hand-drawn doodles, Parcel in kraft paper with a No peeking stamp, Ugly Sweater knit with reindeer",
 "The five files included: Start Here PDF, print-shop PDF, print-at-home PDF, JPG and PNG images, animated preview video",
 "Perfect for Friendsmas dinners and hangouts, white elephant and gift swaps, Secret Santa nights, ugly sweater parties, favorite things parties, roommates, neighbors and work friends",
 "Questions and answers: no app needed, no Canva or account, your Etsy order number opens the page, it stays open 30 days, up to 100 invitation links, links keep working, printing",
 "The invitation printed with your details on a page with cut marks, and the three write-in versions to fill in by hand",
 "Instant download in three steps: buy, download the files from etsy.com in a web browser, open file 01 and type your Etsy order number",
]
desc = open(sys.argv[1], encoding='utf-8').read().rstrip('\n')
words = re.findall(r"[A-Za-z0-9']+", TITLE)
assert len(TITLE) <= 140 and len(words) < 15 and len(set(w.lower() for w in words)) == len(words), words
assert len(TAGS) == 13 and len(set(TAGS)) == 13 and all(len(t) <= 20 for t in TAGS), [(t, len(t)) for t in TAGS]
assert all(len(a) <= 250 for a in ALT) and len(ALT) == 12
low = (TITLE + ' ' + ' '.join(TAGS) + ' ' + desc + ' ' + ' '.join(ALT)).lower()
# 'christmas party' belongs to our Christmas Party listing; the rest are promises we do not make, links, or things of the earlier warm version
for bad in ('christmas party', 'rsvp tracking', 'track rsvp', 'http', 'www.', '[', 'best seller', 'bestseller', 'mail slot', 'red door', 'brass bell', 'green cord',
            'emerald', 'champagne night', 'friends tv', 'central perk', 'domino', 'pizza hut'):
    assert bad not in low, bad
sha = hashlib.sha256(desc.encode('utf-8')).hexdigest()
print('title', len(TITLE), 'chars', len(words), 'words'); print([(t, len(t)) for t in TAGS]); print('desc', len(desc), 'chars', sha); print('alt', [len(a) for a in ALT])
out = "LISTING 12 — Friendsmas Invitation „Delivered“ (29. nov 2026) — NOV LISTING, još nije objavljen; važi SEO dokument („Listing 12“). Naslov i tagovi provereni u eRank-u 29. nov (friendsmas invite 201 pretraga mesečno, white elephant invitation 102, ugly sweater party invitation 95).\n\n"
out += "NASLOV (%d znakova, %d reči; bez ponovljene reči):\n%s\n\n" % (len(TITLE), len(words), TITLE)
out += "TAGOVI (13; svaki do 20 znakova; broj znakova u zagradi):\n" + "\n".join("%s (%d)" % (t, len(t)) for t in TAGS) + "\n\n"
out += "CENA: 4.90 USD\nKATEGORIJA: Invitation Templates (rezerva: Invitations) · SEKCIJA: Invitations\n\n"
out += "OPIS (%d znakova, SHA-256 %s):\n%s\n\n" % (len(desc), sha, desc)
out += "ALT TEKSTOVI (slika → tekst):\n" + "\n".join("%d: %s" % (i + 1, a) for i, a in enumerate(ALT)) + "\n"
open(sys.argv[2], 'w', encoding='utf-8').write(out)
