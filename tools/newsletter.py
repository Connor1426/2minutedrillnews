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

def shell(pre, kicker, title, intro, body, cta_text, cta_href):
    return f"""<table width="100%" cellpadding="0" cellspacing="0" style="background:#e9e4d8;padding:24px 0;font-family:Arial,Helvetica,sans-serif;color:#1b2620"><tr><td align="center">
<span style="display:none">{e(pre)}</span>
<table width="600" cellpadding="0" cellspacing="0" style="max-width:600px;background:#fbf8f1;border-radius:10px;overflow:hidden">
<tr><td style="background:#14331f;padding:22px 28px;border-bottom:4px solid #e3a72f"><div style="font:bold 28px Arial;color:#f5efe2">&#9201; 2 Minute Drill</div>
<div style="margin-top:6px;font:13px Arial;color:#cfc8b6">a <span style="background:#fff;color:#1e4a34;font:italic 900 14px Arial;padding:2px 8px;border-radius:3px;border-bottom:3px solid #e3a72f">CSPN</span> show</div></td></tr>
<tr><td style="background:#0a0d0b;padding:8px 28px;font:bold 12px 'Courier New',monospace;letter-spacing:2px;color:#e3a72f">{kicker}</td></tr>
<tr><td style="padding:28px 28px 8px"><h1 style="margin:0 0 10px;font:bold 30px Arial;line-height:1.15;color:#1b2620">{title}</h1><p style="margin:0;font:16px/1.5 Arial;color:#3c463f">{intro}</p></td></tr>
{body}
<tr><td align="center" style="padding:10px 28px 30px"><a href="{cta_href}" style="display:inline-block;background:#e3a72f;color:#1a1200;font:bold 17px Arial;text-decoration:none;padding:14px 28px;border-radius:8px">{cta_text}</a></td></tr>
<tr><td style="background:#14331f;padding:18px 28px;font:12px/1.6 Arial;color:#cfc8b6">You're getting this because you signed up at 2minutedrillnews.com. By Connor Stern.</td></tr>
</table></td></tr></table>"""

def head(label):
    return f'<tr><td style="padding:18px 28px 4px"><div style="font:bold 13px Arial;letter-spacing:1.5px;color:#1e4a34;border-bottom:2px solid #1e4a34;padding-bottom:6px">{label}</div></td></tr>'

def short_title(p):
    return p["title"].split(": ", 1)[-1].replace(" Preview", "").replace(" Recap", "")

def prow(p):
    h = plain(p.get("hook", ""))
    sub = h.split(" - ", 1)[-1] if " - " in h else (h.split(". ", 1)[-1] if ". " in h else h)
    return (f'<table width="100%" cellpadding="0" cellspacing="0" style="border-bottom:1px solid #e3dccb"><tr><td style="padding:11px 0">'
            f'<a href="{SITE}/#{p["id"]}" style="font:bold 16px Arial;color:#1b2620;text-decoration:none">{e(short_title(p))}</a>'
            f'<div style="font:13px/1.4 Arial;color:#5e675f;margin-top:3px">{e(sub)}</div></td>'
            f'<td align="right" style="padding-left:10px;font:bold 13px Arial;color:#a06a10;white-space:nowrap"><a href="{SITE}/#{p["id"]}" style="color:#a06a10;text-decoration:none">Read &rarr;</a></td></tr></table>')

if kind == "saturday":
    # previews for games from this Saturday through Monday
    lo, hi = today, today + dt.timedelta(days=2)
    pv = [p for p in DATA if p["kind"] == "preview" and p["sport"] in ("college", "nfl") and lo.isoformat() <= p["date"] <= hi.isoformat()]
    if not pv:
        print("NOTHING-NEW"); sys.exit(0)
    body = ""
    for sp, name in (("college", "COLLEGE FOOTBALL"), ("nfl", "NFL")):
        L = sorted([p for p in pv if p["sport"] == sp], key=lambda p: p["date"])
        if L:
            body += head(f"{name} &middot; {len(L)} PREVIEW{'S' if len(L) > 1 else ''}") + '<tr><td style="padding:0 28px">' + "".join(prow(p) for p in L) + "</td></tr>"
    subject = f"This weekend's previews are out ({today.strftime('%b')}. {today.day})"
    content = shell("Every college and NFL preview for this weekend is up.", "SATURDAY &middot; PREVIEW DAY",
                    "This weekend's previews are out",
                    "Every college game and every NFL game I'm watching this weekend is previewed, with the key stats, injuries and the storylines to watch.",
                    body, "Read every preview", SITE)
else:
    # recaps for games from last Thursday through Sunday
    lo, hi = today - dt.timedelta(days=4), today - dt.timedelta(days=1)
    rc = [p for p in DATA if p["kind"] == "recap" and p["sport"] in ("college", "nfl") and lo.isoformat() <= p["date"] <= hi.isoformat()]
    if not rc:
        print("NOTHING-NEW"); sys.exit(0)
    rc.sort(key=lambda p: (p["sport"] != "college", p["date"]))
    H = next((w for w in HL if w.get("moments")), {"moments": [], "potw": []})
    body = ""
    g = H.get("gotw")
    if g:
        body += (f'<tr><td style="padding:18px 28px 0"><table width="100%" cellpadding="0" cellspacing="0" style="background:#14331f;border-radius:10px"><tr><td style="padding:18px 20px;color:#f5efe2">'
                 f'<div style="font:bold 12px \'Courier New\',monospace;letter-spacing:2px;color:#e3a72f">GAME OF THE WEEK</div><div style="font:bold 24px Arial;margin:6px 0">{e(g["headline"])}</div>'
                 f'<div style="font:14px/1.5 Arial;color:#d7d0bf">{e(g["why"])}</div></td></tr></table></td></tr>')
    rows = "".join(f'<tr><td style="padding:7px 0;border-bottom:1px solid #e3dccb;font:14px Arial"><a href="{SITE}/#{p["id"]}" style="color:#1b2620;text-decoration:none">{e(short_title(p))}</a></td>'
                   f'<td align="right" style="padding:7px 0;border-bottom:1px solid #e3dccb;font:bold 14px \'Courier New\',monospace;white-space:nowrap">{e(plain(p["final"]).replace("Final score ", "").rstrip("."))}</td></tr>' for p in rc)
    body += head(f"{len(rc)} NEW RECAPS &middot; FINAL SCORES") + f'<tr><td style="padding:0 28px"><table width="100%" cellpadding="0" cellspacing="0">{rows}</table></td></tr>'
    if H["moments"]:
        lis = "".join(f'<li style="margin:0 0 10px;font:15px/1.45 Arial">{e(m["text"])}</li>' for m in H["moments"][:3])
        body += head("CRAZY MOMENTS TAB IS UPDATED") + f'<tr><td style="padding:10px 28px 0"><ul style="margin:0;padding-left:20px">{lis}</ul><a href="{SITE}/#moments" style="font:bold 14px Arial;color:#a06a10">See all {len(H["moments"])} moments with video &rarr;</a></td></tr>'
    if H.get("potw"):
        tds = "".join(f'<td width="33%" valign="top" style="padding:12px;background:#f2ece0;border-top:4px solid #e3a72f"><div style="font:bold 11px Arial;color:#5e675f">{"CFB" if w["sport"] == "college" else w["sport"].upper()}</div>'
                      f'<div style="font:bold 17px Arial;margin:4px 0">{e(w["name"])}</div><div style="font:bold 13px Arial;color:#1e4a34">{e(w["line"])}</div></td><td width="8"></td>' for w in H["potw"])
        body += head("PLAYERS OF THE WEEK") + f'<tr><td style="padding:10px 28px 0"><table width="100%" cellpadding="0" cellspacing="0"><tr>{tds}</tr></table></td></tr>'
    body += f'<tr><td style="padding:16px 28px 0;font:15px/1.5 Arial;color:#3c463f">&#128202; <b>Player and team stats are updated too.</b> <a href="{SITE}/#teams" style="color:#a06a10">See where your team ranks</a> or <a href="{SITE}/#players" style="color:#a06a10">look up any player</a>.</td></tr>'
    subject = f"All the weekend's recaps are out ({today.strftime('%b')}. {today.day})"
    content = shell("Every recap is up, plus the craziest moments of the week.", "MONDAY &middot; RECAP DAY",
                    "All the weekend's recaps are out",
                    "Every college and NFL game I previewed is recapped. Here are the final scores, the game of the week and the craziest moments.",
                    body, "Read every recap", SITE)

os.makedirs(os.path.join(ROOT, "feeds"), exist_ok=True)
fp = os.path.join(ROOT, "feeds", f"{kind}.xml")
guid = f"{SITE}/feeds/{kind}/{today.isoformat()}"
old = open(fp, encoding="utf-8").read() if os.path.exists(fp) else ""
if guid in old:
    print("ALREADY-SENT", guid); sys.exit(0)
items = re.findall(r"<item>.*?</item>", old, re.S)[:7]
pub = dt.datetime.combine(today, dt.time(12, 0)).strftime("%a, %d %b %Y %H:%M:%S +0000")
item = (f"<item><title>{e(subject)}</title><link>{SITE}</link><guid isPermaLink=\"false\">{guid}</guid>"
        f"<pubDate>{pub}</pubDate><description><![CDATA[{content}]]></description></item>")
label = "Preview day" if kind == "saturday" else "Recap day"
xml = (f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>2 Minute Drill: {label}</title>'
       f"<link>{SITE}</link><description>2 Minute Drill {label.lower()} email</description>\n" + "\n".join([item] + items) + "\n</channel></rss>\n")
open(fp, "w", encoding="utf-8").write(xml)
open(os.path.join(ROOT, "feeds", f"{kind}-latest.html"), "w", encoding="utf-8").write(f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{e(subject)}</title></head><body style='margin:0'>{content}</body></html>")
print("WROTE", fp, "|", subject)
