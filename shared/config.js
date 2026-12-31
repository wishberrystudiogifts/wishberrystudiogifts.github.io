/* Wishberry — site settings for the PRODUCT LINK (new standard for listings published from 26 Nov 2026).
   Guide: service/README.md.  Words: product link = the link the BUYER gets; invitation link = the link the buyer SENDS.

   Each new product has ONE permanent buyer address (…/product/<folder>/<entry>) and TWO modes from the same files:
     mode: 'hash'    new standard — the buyer types the Etsy order number, gets a personal link  /<hash>  with a
                     deadline and an opening counter, and the invitation links are signed (the recipient page checks).
     mode: 'direct'  reserve, the old flow — the buyer address opens the maker straight away; no order number,
                     no deadline, no counter, no signature. In this mode the pages never call the service.
   Switching a product = changing its ONE line "mode: …" below. (Published older products are not listed here at all.) */
window.WB_CONFIG = {
  serviceUrl: 'https://product-link.wishberrystudiogifts.workers.dev',
  shopUrl: 'https://wishberrystudiogifts.etsy.com',
  messageUrl: 'https://wishberrystudiogifts.etsy.com',

  /* What the pages SAY about the limits. Must equal "defaults" in service/config.json
     (service/tools/check-consistency.mjs compares the two files; maxLinks here = maxSigns there, 0 = no limit). */
  limits: { ttlHours: 720, maxOpens: 300, maxLinks: 100 },

  products: {
    // SECOND GALENTINE'S (31 Dec 2026) "Lipstick on the Mirror": a party page kept by the service like a wedding website (README §18),
    // with its own form (maker.js) and photo strip (booth.js). The guest link: #w=<party>&to=<her name>.
    'galentines-2': {
      mode: 'hash',   // stays 'hash': the page is kept by the service
      folder: 'product/galentines-lipstick-1-2026-12-31',
      entry: 'personalize-k4mx.html',
      name: 'Galentine\u2019s invitation \u201cLipstick on the Mirror\u201d',
      kind: 'invitation',
      siteLevel: 1,
      ownPages: true,   // its pages are not the wedding engine (service/tools/check-consistency.mjs)
      listingUrl: '',
      allowBare: true   // the bare address is the public sample
    },
    'new-year-card-1': {
      mode: 'hash',   // SWITCH of the New Year card "Written in light" (31 Dec 2026) — this ONE line: 'hash' or 'direct'
      folder: 'product/new-year-card-1-2026-12-31',
      entry: 'personalize-n5yr.html',
      name: 'New Year card \u201cWritten in Light\u201d',
      kind: 'card',
      allowBare: true   // the bare page address shows the sample card (no personal words), as the other cards do
    },
    'christmas-card-2': {
      mode: 'hash',   // SWITCH of Christmas Card 2 — this ONE line: 'hash' or 'direct'
      folder: 'product/christmas-card-2-2026-11-24',
      entry: 'personalize-gvhm.html',
      name: 'Christmas card “Snowy Cabin”',
      kind: 'card',
      allowBare: true   // the bare page address shows the sample card (no personal words), as the older cards do
    },
    'christmas-card-1': {
      mode: 'hash',   // SWITCH of the Christmas card "Gold Lantern" (new version "A light in the window") — this ONE line: 'hash' or 'direct'
      folder: 'product/christmas-card-1-2026-11-27',
      entry: 'personalize-q7ln.html',
      name: 'Christmas card “Gold Lantern”',
      kind: 'card',
      allowBare: true   // the bare page address shows the sample card (no personal words), as the older cards do
    },
    'birthday-card-1': {
      mode: 'hash',   // SWITCH of the birthday card "Gold Drip Cake" (new version "Make a wish") — this ONE line: 'hash' or 'direct'
      folder: 'product/birthday-card-1-2026-11-27',
      entry: 'personalize-m4wk.html',
      name: 'Birthday card “Gold Drip Cake”',
      kind: 'card',
      allowBare: true   // the bare page address shows the sample card (no personal words), as the older cards do
    },
    'christmas-party-1': {
      mode: 'hash',   // SWITCH of the Christmas Party invitation "The party's behind this door" — this ONE line: 'hash' or 'direct'
      folder: 'product/christmas-party-invitation-1-2026-11-26',
      entry: 'personalize-w6kd.html',
      name: 'Christmas Party invitation',
      kind: 'invitation'
    },
    'new-years-eve-1': {
      mode: 'hash',   // SWITCH of the New Year's Eve Party invitation "Midnight" — this ONE line: 'hash' or 'direct'
      folder: 'product/new-years-eve-invitation-1-2026-11-27',
      entry: 'personalize-t8nz.html',
      name: 'New Year’s Eve Party invitation',
      kind: 'invitation'
    },
    'friendsmas-1': {
      mode: 'hash',   // SWITCH of the Friendsmas invitation "Delivered" — this ONE line: 'hash' or 'direct'
      folder: 'product/friendsmas-invitation-1-2026-11-29',
      entry: 'personalize-q7fm.html',
      name: 'Friendsmas invitation',
      kind: 'invitation'
    },
    'birthday-60-1': {
      mode: 'hash',   // SWITCH of the 60th birthday invitation "The Toast" — this ONE line: 'hash' or 'direct'
      folder: 'product/birthday-60-invitation-1-2026-12-02',
      entry: 'personalize-r6xk.html',
      name: '60th Birthday invitation',
      kind: 'invitation'
    },
    'birthday-50-1': {
      mode: 'hash',   // SWITCH of the 50th birthday invitation "Fifty & Fabulous" — this ONE line: 'hash' or 'direct'
      folder: 'product/birthday-50-invitation-1-2026-12-03',
      entry: 'personalize-f5zq.html',
      name: '50th Birthday invitation',
      kind: 'invitation'
    },
    'birthday-70-1': {
      mode: 'hash',   // SWITCH of the 70th birthday invitation "The Long Lunch" — this ONE line: 'hash' or 'direct'
      folder: 'product/birthday-70-invitation-1-2026-12-06',
      entry: 'personalize-qobu.html',
      name: '70th Birthday invitation',
      kind: 'invitation'
    },
    'birthday-80-1': {
      mode: 'hash',   // SWITCH of the 80th birthday invitation "The Family Album" — this ONE line: 'hash' or 'direct'
      folder: 'product/birthday-80-invitation-1-2026-12-09',
      entry: 'personalize-kz3w.html',
      name: '80th Birthday invitation',
      kind: 'invitation'
    },
    'birthday-40-1': {
      mode: 'hash',   // SWITCH of the 40th birthday invitation "The Greatest Hits" — this ONE line: 'hash' or 'direct'
      folder: 'product/birthday-40-invitation-1-2026-12-11',
      entry: 'personalize-x4rv.html',
      name: '40th Birthday invitation',
      kind: 'invitation'
    },
    'surprise-40-1': {
      mode: 'hash',   // SWITCH of the surprise 40th birthday invitation "Top Secret" — this ONE line: 'hash' or 'direct'
      folder: 'product/surprise-40-invitation-1-2026-12-20',
      entry: 'personalize-s4hq.html',
      name: 'Surprise 40th Birthday invitation',
      kind: 'invitation'
    },
    'galentines-1': {
      mode: 'hash',   // SWITCH of the Galentine's party invitation "Love Is in the Air" — this ONE line: 'hash' or 'direct'
      folder: 'product/galentines-invitation-1-2026-12-21',
      entry: 'personalize-g7lv.html',
      name: 'Galentine\u2019s invitation',
      kind: 'invitation',
      allowBare: true   // 22 Dec 2026: the bare page address is the PUBLIC DEMO - the whole invitation with sample details; its reply form sends nothing
    },
    // WEDDING WEBSITES (26 Dec 2026): one folder and one guest link for two products (shared/wedding.js, service/README.md §18).
    // siteLevel must equal service/config.json. listingUrl: the listing's address, '' until it is published.
    'save-the-date-1': {
      mode: 'hash',   // stays 'hash': a wedding page is kept by the service, so there is no 'direct' reserve
      folder: 'product/wedding-tuscany-1-2026-12-26',
      entry: 'personalize-d6sv.html',
      name: 'Save the Date \u201cA Letter from Tuscany\u201d',
      kind: 'invitation',
      siteLevel: 1,
      listingUrl: 'https://wishberrystudiogifts.etsy.com/listing/4651742960',
      allowBare: true   // the bare address is the public demo; a guest link carries only the site's id (#w=…), there is nothing to sign
    },
    'wedding-site-1': {
      mode: 'hash',   // stays 'hash', see above
      folder: 'product/wedding-tuscany-1-2026-12-26',
      entry: 'personalize-w9tk.html',
      name: 'Wedding website \u201cA Letter from Tuscany\u201d',
      kind: 'invitation',
      siteLevel: 2,
      listingUrl: 'https://wishberrystudiogifts.etsy.com/listing/4650542390',
      allowBare: true
    },
    // TEST COPY of the wedding website (27 Dec 2026): the same pages in their own folder; opens ONLY with a test order number
    // (service/config.json: lab:true + mock.ranges 1000002000-1000002099). Remake the copy after every change of the product:
    //   node service/tools/make-lab-wedding.mjs      Never linked from a listing.
    'lab-wedding-1': {
      mode: 'hash',
      folder: 'product/lab-wedding-1-2026-12-27',
      entry: 'personalize-t3wd.html',
      name: 'Wedding website (TEST COPY)',
      kind: 'invitation',
      siteLevel: 2,
      listingUrl: '',
      allowBare: true   // a wedding page needs it: the bare address shows the sample page
    },
    'lab-party-1': {
      mode: 'hash',   // <-- THE SWITCH for this product: 'hash' or 'direct'
      folder: 'product/lab-party-1-2026-11-24',
      entry: 'personalize-l4b7.html',
      name: 'Christmas Party invitation (TEST COPY)',
      kind: 'invitation'
    }
  }
};
