# privacy.html and support.html. Apple asks for a link to both. The contact email comes from src/app/ask.json,
# so filling in "email" there opens the contact section on the next build.
import json, os
from html import escape as e
here = os.path.dirname(os.path.abspath(__file__)); UPDATED = "December 30, 2026"
CSS = """body{margin:0;background:#fbf8f1;color:#17231c;font:18px/1.6 "Source Sans 3",system-ui,sans-serif}header{background:#10291a;color:#fbf8f1;padding:26px 20px 24px}header a{color:#f3cd74;font-weight:700;text-decoration:none}h1,h2{font-family:"Barlow Condensed",system-ui,sans-serif;line-height:1.05;margin:0}h1{font-size:46px;color:#e9ab2b;margin-top:10px}header p{margin:6px 0 0}.w{max-width:680px;margin:0 auto}main{padding:8px 20px 50px}h2{font-size:29px;margin:32px 0 6px}p{margin:0 0 12px}main a{color:#1e4a34;font-weight:700}.box{background:#1e4a34;color:#fbf8f1;border-radius:16px;padding:18px 20px;margin-top:26px}.box h2{margin:0 0 6px;color:#e9ab2b}.box a{color:#fbf8f1}footer{border-top:1px solid #e4dccb;padding:18px 20px;font-size:16px}footer a{color:#1e4a34;font-weight:700;display:inline-block;padding:8px 14px 8px 0}"""
def page(title, sub, body):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} | 2 Minute Drill</title><meta name="description" content="{sub}">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@700&family=Source+Sans+3:wght@400;700&display=swap"><style>{CSS}</style></head><body>
<header><div class="w"><a href="/">2 Minute Drill</a><h1>{title}</h1><p>{sub}</p></div></header><main><div class="w">{body}</div></main>
<footer><div class="w"><a href="/">Home</a><a href="/privacy.html">Privacy</a><a href="/support.html">Support</a></div></footer></body></html>
"""
def write():
    mail = json.load(open(os.path.join(here, "app", "ask.json"))).get("email", "").strip()
    m = f'<a href="mailto:{e(mail)}">{e(mail)}</a>' if mail else ''
    sec = lambda h, *p: f"<h2>{h}</h2>" + "".join(f"<p>{x}</p>" for x in p)
    priv = (sec("The short version", "The app has no accounts, no ads and no tracking. We never sell your information.")
      + sec("What the app saves", "Your favorite teams, picks, saved stories, game scores, streaks, bracket, settings and any friend names you add. All of it stays on your phone. None of it is sent to us.",
            "To erase it, open the menu, tap You and settings, then tap Delete my data. Deleting the app also erases it.")
      + sec("Reminders", "If you tap Remind me on a game, your phone sets that reminder by itself. We don't get told about it. You can turn notifications off any time in your phone's settings.")
      + sec("What the app downloads", "New stories come from 2minutedrillnews.com, which is hosted by GitHub. Like any web host, GitHub can see the internet address that asks for a page. It does not get your teams, picks or anything else you save.")
      + sec("The website", "The site remembers a few choices in your browser, like which sport you were looking at and if you closed the email box. Its fonts come from Google and its 3D stadium tool comes from Cloudflare, so those companies can see your internet address when a page loads. We don't run ads or tracking on the site.")
      + sec("The email list", "If you sign up for emails, your address goes to Buttondown, the service that sends them. It is only used to send you 2 Minute Drill. You can unsubscribe any time from a link in the emails. Buttondown has its own privacy policy at <a href=\"https://buttondown.com\">buttondown.com</a>.")
      + sec("Links to other sites", "Highlights and some headlines open on other sites, like ESPN or a team's page. Those sites have their own privacy policies.")
      + sec("Kids", "We don't knowingly collect personal information from children under 13. If you think a child signed up for the emails, tell us and we'll remove the address.")
      + sec("Changes", "If this policy changes, the new version goes on this page with a new date.")
      + sec("Contact", f"Questions about privacy? Email {m}." if m else "Questions about privacy? Use the contact on the <a href=\"/support.html\">support page</a>."))
    sup = (f'<div class="box"><h2>Contact</h2><p>Found a mistake, have a question or something isn\'t working? Email {m}.</p></div>' if mail else
           '<div class="box"><h2>Contact</h2><p>Our support email opens soon. It will be right here.</p></div>')
    sup += (sec("How does Beat Connor work?", "Pick a week and start the clock. You get two minutes to pick the winner of every game. Any game you don't reach counts as a loss. Your first try each week is the one that counts for your record.")
      + sec("Do I need an account?", "No. Everything in the app works without one.")
      + sec("How do I change my teams?", "On Home, tap Change next to Your teams.")
      + sec("How do I listen to a story?", "Tap Listen on any story that shows it. The voices are computer-made. Some stories are also in Spanish.")
      + sec("My reminder didn't show up", "Open your phone's Settings, find 2 Minute Drill and make sure notifications are allowed. Then set the reminder again.")
      + sec("New stories aren't loading", "Check that you're online, then close the app and open it again.")
      + sec("How do I delete my data?", "Open the menu, tap You and settings, then tap Delete my data. It erases everything you saved in the app.")
      + sec("How do I stop the emails?", "Use the unsubscribe link in any 2 Minute Drill email.")
      + sec("Is this betting?", "No. The games are for fun. There is no money and there are no prizes.")
      + sec("Who makes this?", "2 Minute Drill is by Connor Stern. Stories are AI-assisted sports analysis. 2 Minute Drill is independent. It is not affiliated with or endorsed by any league, team, school or news site. Team names are only used to say who played."))
    root = os.path.join(here, "..")
    open(os.path.join(root, "privacy.html"), "w").write(page("Privacy policy", f"Updated {UPDATED}", priv))
    open(os.path.join(root, "support.html"), "w").write(page("Support", "Help with the 2 Minute Drill app and website", sup))
    return "email is on" if mail else "no contact email yet"
