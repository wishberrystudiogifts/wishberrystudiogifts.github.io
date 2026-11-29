# sample party details of the Friendsmas invitation "Delivered" (listing pictures, videos, tests). Usage: python3 friendsmas-sample-data.py sample|nogift|long|short <design or ->
import base64, json, sys
def enc(o):
    return base64.urlsafe_b64encode(json.dumps(o, ensure_ascii=False, separators=(',', ':')).encode('utf-8')).decode().rstrip('=')
SAMPLE = {"h":"Anna & Jake","d":"2026-12-12","tm":"19:00","p":"24 Holly Lane, Apt 3B, Springfield","n":"Like Christmas, but nobody asks about your job.","g":"White elephant — $20 limit","r":"Anna","c":"+1 555 014 2233","rd":"2026-12-05"}
NOGIFT = {k: v for k, v in SAMPLE.items() if k != 'g'}
LONG = {"k":"Please join us for an evening at our","t":"Annual Friendsmas Dinner & Cookie Swap","h":"Margaret, Jonathan & the Whole Henderson Family","d":"2026-12-24","tm":"18:30",
        "p":"The Grand Ballroom, Riverside Hotel & Conference Center, 1250 North Lakeshore Drive, Suite 400, Chicago, IL 60611",
        "n":"Ugly sweaters welcome! Bring your favorite board game for after dinner too.","g":"White elephant — bring a wrapped gift under $25, please","r":"Margaret Henderson-Smith","c":"margaret.henderson.family@examplemail.com","rd":"2026-12-15"}
SHORT = {"d":"2026-12-12","p":"Our place"}
if __name__ == '__main__':
    which, v = sys.argv[1], sys.argv[2]
    o = dict({'sample': SAMPLE, 'nogift': NOGIFT, 'long': LONG, 'short': SHORT}[which])
    if v != '-': o['v'] = v
    for k, lim in {'k':40,'t':40,'h':50,'p':120,'n':80,'g':60,'r':40,'c':60}.items():
        if k in o and len(o[k]) > lim: print('TOO LONG', k, len(o[k]), file=sys.stderr)
    print(enc(o))
