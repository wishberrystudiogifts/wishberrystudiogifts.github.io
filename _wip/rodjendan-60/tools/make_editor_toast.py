#!/usr/bin/env python3
# 60th "Zdravica": the buyer's page (personalize-r6xk.html), made from the New Year's Eve editor (layout, sending,
# video, print) + the guest list of the LAB editor + this product's own fields and words.
# usage: make_editor_toast.py SITE_ROOT          env: AGE (60), WORD (Sixty)
import sys, os
SITE = sys.argv[1]; AGE = os.environ.get('AGE', '60'); WORD = os.environ.get('WORD', 'Sixty')
P = 'product/birthday-60-invitation-1-2026-12-02'; KEY = 'birthday-60-1'
s = open(os.path.join(SITE, 'product/new-years-eve-invitation-1-2026-11-27/personalize-t8nz.html'), encoding='utf-8').read()
lab = open(os.path.join(SITE, 'product/lab-party-1-2026-11-24/personalize-l4b7.html'), encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) >= 1, a[:80]
    s = s.replace(a, b) if n == 0 else s.replace(a, b, n)
def between(a, b, new):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + new + s[j:]

rep("<title>Make your New Year's Eve party invitation</title>", "<title>Make your %sth birthday invitation</title>" % AGE)
# palette of this product: burgundy and gold instead of midnight navy
for a, b in (('#16213F', '#5E1022'), ('rgba(31,51,38,.15)', 'rgba(94,16,34,.15)'), ('#EEF1F7', '#F7EEEA'), ('#CFD6E4', '#E3CFC6'), ('#F4F6FA', '#FBF3F0')):
    rep(a, b, 0)
rep("@media (max-width:420px){.dz{font-size:13.5px;padding:4px 4px 7px}.designs{gap:8px}}", "@media (max-width:420px){.dz{font-size:13.5px;padding:4px 4px 7px}.designs{gap:8px}}\n.guestbox{border-top:2px solid #EADFCB;margin-top:14px;padding-top:12px}.guestbox .btn{margin:6px 6px 0 0}\n.lead2{text-align:center;margin:-12px 0 22px;color:#5B5248;font-size:17px}")
rep('<script src="/shared/config.js?v=20261127n"></script>', '<script src="/shared/config.js?v=20261202a"></script>')
rep('<script src="/shared/product-link.js?v=20261124"></script>', '<script src="/shared/product-link.js?v=20261124"></script>\n<script src="/shared/rsvp.js?v=20261202a"></script>')
rep("ProductLink.entry({ product: 'new-years-eve-1' });", "ProductLink.entry({ product: '%s' });" % KEY)
rep('<div class="top">New Year\'s Eve Party Invitation</div>', '<div class="top">%sth Birthday Invitation</div>' % AGE)
rep('<h1>Make your party invitation</h1>', '<h1>Make your %sth birthday invitation</h1>' % AGE)
rep('<p class="lead">Fill in your party details &middot; about two minutes</p>', '<p class="lead">Fill in the details &middot; about two minutes</p>\n  <p class="lead2">Guests reply right on the invitation &mdash; you see every reply on your private guest list.</p>')

STEPS = '''      <div class="step"><div class="num">1</div><div class="body">
        <div class="stitle">Who are we celebrating?</div>
        <label for="t">Name</label>
        <input id="t" maxlength="22" placeholder="For example: Margaret" autocomplete="off">
        <p class="help">The name is printed large on the invitation &mdash; one name or a nickname fits best.</p>
        <label for="y">Year of birth <span class="opt">(optional)</span></label>
        <input id="y" maxlength="4" inputmode="numeric" placeholder="For example: 1967" autocomplete="off">
        <p class="help">Shown under the number as &ldquo;Est. 1967&rdquo;.</p>
        <label for="h">Hosted by <span class="opt">(optional)</span></label>
        <input id="h" maxlength="40" placeholder="For example: Anna &amp; David" autocomplete="off">
        <details><summary>Change the words above and below the number</summary>
          <label for="k" style="margin-top:10px">First line</label>
          <input id="k" maxlength="46" placeholder="Please join us for a dinner celebrating" autocomplete="off">
          <div class="chips">
            <button class="chip" type="button" data-for="k">Please join us for a dinner celebrating</button>
            <button class="chip" type="button" data-for="k">Please join us in celebrating</button>
            <button class="chip" type="button" data-for="k">You&rsquo;re invited to a surprise dinner for</button>
            <button class="chip" type="button" data-for="k">Raise a glass with us to celebrate</button>
          </div>
          <label for="s">The line in script</label>
          <input id="s" maxlength="26" placeholder="%(WORD)s Years of" autocomplete="off">
          <div class="chips">
            <button class="chip" type="button" data-for="s">%(WORD)s Years of</button>
            <button class="chip" type="button" data-for="s">Cheers to %(WORD)s Years of</button>
            <button class="chip" type="button" data-for="s">%(WORD)s &amp; Fabulous</button>
            <button class="chip" type="button" data-for="s">The %(AGE)sth Birthday of</button>
          </div>
        </details>
      </div></div>
      <div class="step"><div class="num">2</div><div class="body">
        <div class="stitle">When and where</div>
        <div class="two">
          <div><label for="d">Date</label><input id="d" type="date"></div>
          <div><label for="tm">Time <span class="opt">(optional)</span></label><input id="tm" type="time"></div>
        </div>
        <p id="needd" class="help err" hidden>Please choose the date of the celebration.</p>
        <label for="p">Place</label>
        <input id="p" maxlength="100" placeholder="For example: The Oak Room, 12 Harbor Street, Boston" autocomplete="off">
        <p class="help">Guests get a &ldquo;Directions&rdquo; button that opens this address in their maps.</p>
        <p id="needp" class="help err" hidden>Please write where the celebration is.</p>
        <label for="sc">The evening <span class="opt">(optional)</span></label>
        <input id="sc" maxlength="70" placeholder="For example: 7:00 Cocktails &middot; 7:30 Dinner &middot; 9:00 Toasts" autocomplete="off">
        <div class="chips">
          <button class="chip" type="button" data-for="sc">Cocktails &middot; Dinner &middot; Toasts</button>
          <button class="chip" type="button" data-for="sc">7:00 Cocktails &middot; 7:30 Dinner &middot; 9:00 Toasts</button>
          <button class="chip" type="button" data-for="sc">Dinner and dancing to follow</button>
        </div>
        <label for="dc">Dress code <span class="opt">(optional)</span></label>
        <input id="dc" maxlength="36" placeholder="For example: Cocktail attire" autocomplete="off">
        <div class="chips">
          <button class="chip" type="button" data-for="dc">Cocktail attire</button>
          <button class="chip" type="button" data-for="dc">Black tie optional</button>
          <button class="chip" type="button" data-for="dc">Smart casual</button>
        </div>
        <label for="n">A short note <span class="opt">(optional)</span></label>
        <input id="n" maxlength="64" placeholder="For example: Your presence is the only gift we need" autocomplete="off">
        <div class="chips">
          <button class="chip" type="button" data-for="n">Your presence is the only gift we need</button>
          <button class="chip" type="button" data-for="n">Shh &mdash; it&rsquo;s a surprise!</button>
        </div>
      </div></div>
      <div class="step"><div class="num">3</div><div class="body">
        <div class="stitle">Replies</div>
        <p class="help" style="margin:0 0 6px">Guests tap &ldquo;I&rsquo;ll be there&rdquo; on the invitation, write their name, how many are coming and a birthday wish &mdash; and you see every reply on your private guest list.</p>
        <label for="r">Who collects the replies?</label>
        <input id="r" maxlength="30" placeholder="For example: Anna" autocomplete="off">
        <label for="rd">Reply by <span class="opt">(optional)</span></label>
        <input id="rd" type="date">
        <label for="c">Your phone or email <span class="opt">(optional)</span></label>
        <input id="c" maxlength="40" placeholder="For example: +1 555 014 2233" autocomplete="off" inputmode="email">
        <p class="help">Printed on the invitation for guests who prefer to call or write. For WhatsApp, write the number with the country code (+1 &hellip;).</p>
      </div></div>
''' % dict(WORD=WORD, AGE=AGE)
between('      <div class="step"><div class="num">1</div>', '      <button id="send"', STEPS)
# guest list box from the LAB editor
i = lab.index('        <div id="guestbox"'); j = lab.index('      </div>\n      <p id="linkerr"', i); guestbox = lab[i:j]
guestbox = guestbox.replace('name, how many, and a note', 'name, how many are coming and a birthday wish')
guestbox = guestbox.replace('Guests reply on the invitation &mdash; name, how many are coming and a birthday wish. See every reply here. Keep this link to yourself.', 'No names to type in &mdash; your list fills itself: each guest replies on the invitation (name, how many are coming, a birthday wish) and appears here. Save this link in your notes and keep it to yourself. Lost it? Open your page again and tap &ldquo;Send my invitation&rdquo; &mdash; the same list comes back.')  # 2 Dec 19:10: Nikola - buyers must know the list fills itself
rep('        <p class="keep">Send this link to your guests &mdash; not the address of the page you are on. That one is your personal page.</p>\n',
    '        <p class="keep">Send this link to your guests &mdash; not the address of the page you are on. That one is your personal page.</p>\n' + guestbox)
rep('download="new-years-eve-video-invitation.mp4"', 'download="%sth-birthday-video-invitation.mp4"' % AGE)
rep("Get a 12-second video of your invitation opening with your party details", "Get a 12-second video of your invitation opening with your details")
rep('<script src="invite.js?v=20261127n"></script>', '<script src="invite.js?v=20261202a"></script>')
rep('<script src="/video/videomaker.js?v=20261127n"></script>', '<script src="/video/videomaker.js?v=20261202a"></script>')
# script: fields, draft key, defaults, the guest list, share words, video template
rep("var C = window.InviteCodec, KEY = 'inviteDraft-new-years-eve-1';", "var C = window.InviteCodec, KEY = 'inviteDraft-%s';" % KEY)
rep("var F = ['k', 't', 'h', 'd', 'tm', 'p', 'n', 'r', 'c', 'rd'];", "var F = ['k', 's', 't', 'y', 'h', 'd', 'tm', 'p', 'sc', 'dc', 'n', 'r', 'c', 'rd'];")
rep("var SHARE_TEXT = 'You’re invited! 🥂 Tap to open your invitation:';", "var SHARE_TEXT = 'You’re invited to a %sth birthday dinner! 🥂 Tap to open your invitation:';" % AGE)
rep("  if (!$('d').value) $('d').value = new Date().getFullYear() + '-12-31'; // New Year's Eve: the date is almost always December 31\n", "")
rep("  function packed() { var d = data(), o = { v: d.v || C.defaultDesign }; F.forEach(function (f) { if (d[f]) o[f] = d[f]; }); return C.encode(o); }",
    "  var guests = null; // the buyer's guest list (shared/rsvp.js): { event, key, hostUrl } once made\n  function packed() { var d = data(), o = { v: d.v || C.defaultDesign }; F.forEach(function (f) { if (d[f]) o[f] = d[f]; }); if (guests) o.ev = guests.event; return C.encode(o); }")
rep("    ProductLink.invitationLink(packed()).then(showLink, function (err) {",
    "    // the guest list first (its id goes into the signed data); without it the invitation still works, replies go as messages\n    (window.WBRsvp ? WBRsvp.event({ date: $('d').value }) : Promise.resolve(null)).then(function (ev) {\n      guests = ev || guests;\n      return ProductLink.invitationLink(packed());\n    }).then(showLink, function (err) {")
rep("    var subject = 'You’re invited: ' + C.full(data()).t;", "    var subject = 'You’re invited: ' + C.full(data()).t + '’s %sth birthday';" % AGE)
rep("    $('sendbox').hidden = false;\n    $('sendbox').scrollIntoView", "    $('guestbox').hidden = !guests;\n    if (guests) $('guestlink').href = guests.hostUrl;\n    $('sendbox').hidden = false;\n    $('sendbox').scrollIntoView")
i = lab.index("  $('guestcopy').addEventListener"); j = lab.index("  });\n", i) + 6
rep("  // Make it a video", lab[i:j] + "  // Make it a video")
rep("var VT = 'new-years-eve-1', VFILE = 'new-years-eve-video-invitation.mp4'", "var VT = '%s', VFILE = '%sth-birthday-video-invitation.mp4'" % (KEY, AGE))
# one design: no design picker (the step and its code stay out)
rep("  var design = saved && C.designs.hasOwnProperty(saved.v) ? saved.v : C.defaultDesign;", "  var design = C.defaultDesign;   // one design for this number")
i = s.index("  var dzs = Array.prototype.slice.call"); j = s.index("  showDesign();\n", i) + len("  showDesign();\n"); s = s[:i] + s[j:]
for bad in ("New Year", "new-years", "party invitation", "Midnight", "dz\" type"):
    assert bad not in s, bad
open(os.path.join(SITE, P, 'personalize-r6xk.html'), 'w', encoding='utf-8').write(s)
print('ok', len(s))
