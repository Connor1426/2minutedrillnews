#!/usr/bin/env python3
"""Build the 2 Minute Drill email for Buttondown.

Usage: python3 tools/newsletter.py saturday|monday [YYYY-MM-DD]

Reads the site data straight out of index.html, writes the email as a new item
at the top of feeds/saturday.xml or feeds/monday.xml (Buttondown's RSS-to-email
automation sends each new item), and saves a preview copy to feeds/<kind>-latest.html.
Prints NOTHING-NEW and changes nothing when there is nothing to send.
"""
import datetime as dt, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://2minutedrillnews.com"
kind = sys.argv[1]
today = dt.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else dt.date.today()

page = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
def blob(name):
    m = re.search(r'<script type="application/json" id="%s">(.*?)</script>' % name, page, re.S)
    return json.loads(m.group(1).replace("<\\/", "</")) if m else []
DATA, HL = blob("data"), blob("highlights")
e = html.escape
plain = lambda s: re.sub(r"\*\*", "", s or "")

F = "font-family:Arial,Helvetica,sans-serif;"

def shell(pre, kicker, title, intro, body, cta_text, cta_href):
    # phone first: fills the screen, no fixed width, big text
    return f"""<table width="100%" cellpadding="0" cellspacing="0" style="background:#fbf8f1;{F}color:#1b2620"><tr><td align="center">
<span style="display:none">{e(pre)}</span>
<table width="100%" cellpadding="0" cellspacing="0" style="max-width:640px;background:#fbf8f1">
<tr><td style="background:#fbf8f1;padding:16px 18px;border-bottom:5px solid #e3a72f"><span style="{F}font-weight:bold;font-size:26px;color:#2f855a">&#9201; 2 Minute Drill</span>
<span style="{F}font-size:14px;color:#3c463f;white-space:nowrap">&nbsp;a <span style="background:#2f855a;color:#ffffff;font-style:italic;font-weight:900;padding:1px 7px;border-radius:3px">CSPN</span> show</span></td></tr>
<tr><td style="padding:20px 18px 6px"><div style="{F}font-weight:bold;font-size:13px;letter-spacing:2px;color:#2f855a">{kicker}</div><h1 style="margin:6px 0 8px;{F}font-weight:bold;font-size:32px;line-height:1.1;color:#1b2620">{title}</h1><p style="margin:0;{F}font-size:18px;line-height:1.45;color:#3c463f">{intro}</p></td></tr>
{body}
<tr><td style="padding:22px 18px 26px"><a href="{cta_href}" style="display:block;text-align:center;background:#e3a72f;color:#1a1200;{F}font-weight:bold;font-size:20px;text-decoration:none;padding:16px 10px;border-radius:10px">{cta_text}</a></td></tr>
<tr><td style="background:#14331f;padding:16px 18px;{F}font-size:13px;line-height:1.5;color:#ffffff">You're getting this because you signed up at 2minutedrillnews.com. By Connor Stern.</td></tr>
</table></td></tr></table>"""

def head(label):
    return f'<tr><td style="padding:20px 18px 2px"><div style="{F}font-weight:bold;font-size:15px;letter-spacing:1.5px;color:#2f855a;border-bottom:3px solid #2f855a;padding-bottom:6px">{label}</div></td></tr>'

def short_title(p):
    return p["title"].split(": ", 1)[-1].replace(" Preview", "").replace(" Recap", "")

def row(href, left, right=""):
    r = f'<td align="right" style="{F}font-weight:bold;font-size:17px;color:#2f855a;white-space:nowrap;padding-left:8px">{right}</td>' if right else ""
    return (f'<tr><td style="padding:13px 0;border-bottom:1px solid #e3dccb"><table width="100%" cellpadding="0" cellspacing="0"><tr>'
            f'<td><a href="{href}" style="{F}font-weight:bold;font-size:19px;line-height:1.3;color:#1b2620;text-decoration:none">{left}</a></td>{r}</tr></table></td></tr>')

def block(rows):
    return f'<tr><td style="padding:0 18px"><table width="100%" cellpadding="0" cellspacing="0">{rows}</table></td></tr>'


def pick_record():
    import re as _re
    byid = {p["id"]: p for p in DATA}
    w = l = 0
    k = lambda x: _re.sub(r"^(no\.\s*\d+|#\d+)\s+", "", x.lower())
    for p in DATA:
        if p["kind"] != "preview" or not p.get("pick") or p.get("sport") == "nba": continue
        r = byid.get(p["id"].replace("-preview", "-recap"))
        if not r or not r.get("final"): continue
        m = _re.match(r"^(.+?)\s+(\d+),?\s+(.+?)\s+(\d+)", _re.sub(r"^Final score ", "", r["final"]))
        if not m: continue
        win = m.group(1) if int(m.group(2)) >= int(m.group(4)) else m.group(3)
        if k(p["pick"]) in k(win) or k(win) in k(p["pick"]): w += 1
        else: l += 1
    return w, l

if kind == "saturday":
    # previews for games from this Saturday through Monday
    lo, hi = today, today + dt.timedelta(days=2)
    pv = [p for p in DATA if p["kind"] == "preview" and p["sport"] in ("college", "nfl", "nba") and lo.isoformat() <= p["date"] <= hi.isoformat()]
    launch = today == dt.date(2027, 1, 2)  # one time: the new tabs + the CFP quarterfinal finals
    if not pv and not launch:
        print("NOTHING-NEW"); sys.exit(0)
    body = ""
    if launch:
        rk, new = blob("rankings"), []
        if blob("stadiums"): new.append(("teams", "Team pages", "Every NFL stadium in 3D, plus stats, recaps and previews for your team"))
        if blob("articles"): new.append(("articles", "Articles", "My MVP, my Super Bowl pick and the coaches on the hot seat"))
        if rk: new.append(("rankings", "Power Rankings", f"All 32 NFL teams in my order, {rk[0]['teams'][0]['team']} at the top"))
        if blob("bracket"): new.append(("bracket", "Bracket", "The college playoff and the NFL picture, with my picks"))
        if blob("press"): new.append(("press", "Press Room", "The best things players and coaches have said lately"))
        body += head("NEW ON THE SITE") + block("".join(row(f"{SITE}/#{h}", f'{n}<br><span style="font-weight:normal;font-size:16px;color:#3c463f">{e(d)}</span>', "Open &rarr;") for h, n, d in new))
        qf = sorted([p for p in DATA if p["kind"] == "recap" and p["sport"] == "college" and "2026-12-30" <= p["date"] <= "2027-01-01"], key=lambda p: p["date"])
        if qf:
            body += head("COLLEGE PLAYOFF QUARTERFINALS") + block("".join(row(f"{SITE}/#{p['id']}", e(plain(p["final"]).replace("Final score ", "").rstrip(".")), "&rarr;") for p in qf))
    W, Lo = pick_record()
    if any(p.get("pick") for p in pv):
        body += (f'<tr><td style="padding:16px 18px 0"><a href="{SITE}/#picks" style="display:block;background:#0b0f14;border-radius:12px;padding:14px 18px;text-decoration:none">'
                 f'<span style="{F}font-weight:bold;font-size:13px;letter-spacing:1.5px;color:#e3a72f">MY PICKS RECORD</span><br>'
                 f'<span style="font-family:Menlo,Consolas,monospace;font-size:34px;font-weight:bold;color:#ffb000">{W}-{Lo}</span>'
                 f'<span style="{F}font-size:15px;color:#f5efe2"> &nbsp;See every pick &rarr;</span></a></td></tr>')
    for sp, name in (("college", "COLLEGE FOOTBALL"), ("nfl", "NFL"), ("nba", "NBA")):
        L = sorted([p for p in pv if p["sport"] == sp], key=lambda p: p["date"])
        if L:
            body += head(f"{name} &middot; {len(L)} PREVIEW{'S' if len(L) > 1 else ''}") + block("".join(row(f"{SITE}/#{p['id']}", e(short_title(p)), (f"Pick: {e(p['pick'])}" if p.get("pick") and p.get("sport") != "nba" else "Read &rarr;")) for p in L))
    ttl, intro = "This weekend's previews are out", "Every game I'm watching this weekend, with the key stats, injuries, storylines and my pick. Tap a game to read it."
    if launch:
        intro = "There's a lot of new stuff on the site, like every NFL stadium in 3D, and every game I'm watching this weekend is below. Tap anything to read it."
        if not pv: ttl, intro = "New on 2 Minute Drill", "There's a lot of new stuff on the site, like every NFL stadium in 3D. Tap one to check it out."
    subject = f"{ttl} ({today.strftime('%b')}. {today.day})" if not pv else f"This weekend's previews are out ({today.strftime('%b')}. {today.day})"
    content = shell("Every preview for this weekend is up, with my picks.", "SATURDAY &middot; PREVIEW DAY",
                    ttl, intro,
                    body, "Read every preview" if pv else "Go to the site", SITE)
else:
    # recaps for games from last Thursday through Sunday
    lo, hi = today - dt.timedelta(days=4), today - dt.timedelta(days=1)
    rc = [p for p in DATA if p["kind"] == "recap" and p["sport"] in ("college", "nfl") and lo.isoformat() <= p["date"] <= hi.isoformat()]
    if not rc:
        print("NOTHING-NEW"); sys.exit(0)
    rc.sort(key=lambda p: (p["sport"] != "college", p["date"]))
    H = HL[0] if HL else {"moments": [], "potw": []}  # this week only; old weeks never resent
    body = ""
    g = H.get("gotw")
    if g:
        body += (f'<tr><td style="padding:16px 18px 0"><a href="{SITE}/#{g["id"]}" style="text-decoration:none;display:block;background:#14331f;border-radius:12px;padding:16px 16px">'
                 f'<div style="{F}font-weight:bold;font-size:13px;letter-spacing:2px;color:#e3a72f">GAME OF THE WEEK</div><div style="{F}font-weight:bold;font-size:28px;color:#f5efe2;margin:6px 0 4px">{e(g["headline"])}</div>'
                 f'<div style="{F}font-weight:bold;font-size:16px;color:#e3a72f">Read the recap &rarr;</div></a></td></tr>')
    body += head("FINAL SCORES") + block("".join(row(f"{SITE}/#{p['id']}", e(plain(p["final"]).replace("Final score ", "").rstrip(".")), "&rarr;") for p in rc))
    if H.get("moments"):
        lis = "".join(f'<tr><td style="padding:12px 0;border-bottom:1px solid #e3dccb;{F}font-size:18px;line-height:1.4">&#128293; {e(m["text"])}</td></tr>' for m in H["moments"][:3])
        body += head("CRAZY MOMENTS") + block(lis) + f'<tr><td style="padding:12px 18px 0"><a href="{SITE}/#moments" style="{F}font-weight:bold;font-size:18px;color:#2f855a">Watch all {len(H["moments"])} with video &rarr;</a></td></tr>'
    if H.get("potw"):
        rws = "".join(row(f"{SITE}/#players", f'<span style="font-size:13px;color:#3c463f;letter-spacing:1px">{"CFB" if w["sport"] == "college" else w["sport"].upper()}</span><br>{e(w["name"])}<br><span style="font-size:16px;color:#2f855a">{e(w["line"])}</span>') for w in H["potw"])
        body += head("PLAYERS OF THE WEEK") + block(rws)
    body += f'<tr><td style="padding:18px 18px 0;{F}font-size:18px;line-height:1.45;color:#3c463f">&#128202; <b>Player and team stats are updated.</b> <a href="{SITE}/#teams" style="color:#2f855a;font-weight:bold">Team ranks</a> &middot; <a href="{SITE}/#players" style="color:#2f855a;font-weight:bold">Player lookup</a></td></tr>'
    subject = f"All the weekend's recaps are out ({today.strftime('%b')}. {today.day})"
    content = shell("Every recap is up, plus the craziest moments of the week.", "MONDAY &middot; RECAP DAY",
                    "All the weekend's recaps are out",
                    "Every college and NFL game I previewed is recapped. Tap a score to read it.",
                    body, "Read every recap", SITE)

os.makedirs(os.path.join(ROOT, "feeds"), exist_ok=True)
fp = os.path.join(ROOT, "feeds", f"{kind}.xml")
guid = f"{SITE}/feeds/{kind}/{today.isoformat()}"
old = open(fp, encoding="utf-8").read() if os.path.exists(fp) else ""
rebuild = os.environ.get("REBUILD") == "1"  # REBUILD=1 replaces today's item (e.g. to add a late game before it sends)
if guid in old and not rebuild:
    print("ALREADY-SENT", guid); sys.exit(0)
items = [i for i in re.findall(r"<item>.*?</item>", old, re.S) if guid not in i][:7]
pub = dt.datetime.combine(today, dt.time(12, 0)).strftime("%a, %d %b %Y %H:%M:%S +0000")
item = (f"<item><title>{e(subject)}</title><link>{SITE}</link><guid isPermaLink=\"false\">{guid}</guid>"
        f"<pubDate>{pub}</pubDate><description><![CDATA[{content}]]></description></item>")
label = "Preview day" if kind == "saturday" else "Recap day"
xml = (f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>2 Minute Drill: {label}</title>'
       f"<link>{SITE}</link><description>2 Minute Drill {label.lower()} email</description>\n" + "\n".join([item] + items) + "\n</channel></rss>\n")
open(fp, "w", encoding="utf-8").write(xml)
# combined feed (one Buttondown connection handles both Saturday and Monday emails)
fa = os.path.join(ROOT, "feeds", "all.xml")
olda = open(fa, encoding="utf-8").read() if os.path.exists(fa) else ""
itemsa = [i for i in re.findall(r"<item>.*?</item>", olda, re.S) if guid not in i][:13]
xmla = (f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>2 Minute Drill</title>'
        f"<link>{SITE}</link><description>2 Minute Drill emails: Saturday previews and Monday recaps</description>\n" + "\n".join([item] + itemsa) + "\n</channel></rss>\n")
open(fa, "w", encoding="utf-8").write(xmla)
open(os.path.join(ROOT, "feeds", f"{kind}-latest.html"), "w", encoding="utf-8").write(f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{e(subject)}</title></head><body style='margin:0'>{content}</body></html>")
print("WROTE", fp, "|", subject)
