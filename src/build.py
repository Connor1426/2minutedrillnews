# Builds the 2 Minute Drill site (index.html) from:
#   data.json        every recap and preview (newest first after sorting)
#   highlights.json  one entry per week, newest first: crazy moments + players of the week
#   finals.json      every final score for the ticker (games with no recap too):
#                    [{"sport":"nfl","date":"2026-11-29","winner":"Patriots","ws":24,"loser":"Chargers","ls":20,"ot":""}]
#   template.html    the page design and code
# Usage: python3 build.py   (run inside this folder)
import json, re, os

here = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(here, "data.json")))
highlights = json.load(open(os.path.join(here, "highlights.json")))
fp = os.path.join(here, "finals.json")
finals = json.load(open(fp)) if os.path.exists(fp) else []
tpl = open(os.path.join(here, "template.html")).read()
tp = os.path.join(here, "teams.json")
teams = json.load(open(tp)) if os.path.exists(tp) else {"asof": "", "nfl": []}
# articles.json: opinion pieces (Articles tab). bracket.json: CFP + NFL playoff bracket (Bracket tab)
ap = os.path.join(here, "articles.json"); articles = json.load(open(ap)) if os.path.exists(ap) else []
rp = os.path.join(here, "rankings.json"); rankings = json.load(open(rp)) if os.path.exists(rp) else []  # newest week first
stad = json.load(open(os.path.join(here, "stadiums.json")))  # stadium facts for the team pages; the 3D models are in /stadium
pp = os.path.join(here, "press.json"); press = json.load(open(pp)) if os.path.exists(pp) else []  # Press Room quotes; "take" is Connor's own reaction, never made up
bp = os.path.join(here, "bracket.json"); bracket = json.load(open(bp)) if os.path.exists(bp) else {}

# newest first; recaps before previews on the same day
data.sort(key=lambda p: (p["date"], p["kind"] == "recap"), reverse=True)
ids = {p["id"] for p in data}

# player names for the lookup suggestions, taken from stat lines
stop = {"Turnovers", "Penalties", "LSU", "Auburn", "Oregon", "Tennessee"}
names = set()
for p in data:
    for l in p["stats"]:
        m = re.match(r"([A-Z][\w.'-]*(?: [A-Z][\w.'-]*)+)", l.replace("**", ""))
        if m and m.group(1).split()[0] not in stop:
            names.add(m.group(1))
for w in highlights:
    for pw in w["potw"]:
        names.add(pw["name"])
names |= {"Luka Doncic", "Austin Reaves", "Zach Edey", "Ty Jerome", "Jayson Tatum", "Victor Wembanyama",
          "Paul George", "Brock Purdy", "Sam Darnold", "Aaron Rodgers", "Lane Kiffin", "Saquon Barkley"}

# NFL team table: apply any game that finished after teams.json was last refreshed
NICK = {"Bucs": "Buccaneers", "Niners": "49ers", "Pats": "Patriots", "Jags": "Jaguars", "Commies": "Commanders", "Birds": "Eagles"}
def apply_game(w, ws, l, ls):
    w, l = NICK.get(w, w), NICK.get(l, l)
    by = {t["team"]: t for t in teams["nfl"]}
    if w not in by or l not in by: return
    for nm, mine, opp in ((w, ws, ls), (l, ls, ws)):
        t = by[nm]; t["pf"] += mine; t["pa"] += opp; t["gp"] += 1
        res = "W" if mine > opp else "L" if mine < opp else "T"
        t[res.lower()] += 1
        t["strk"] = res + str(int(t["strk"][1:]) + 1) if t["strk"][:1] == res else res + "1"
seen = set()
for p in data:
    if p["sport"] == "nfl" and p["kind"] == "recap" and p["date"] > teams["asof"]:
        m = re.match(r"Final score (.+?) (\d+) (.+?) (\d+)", p["final"].replace("**", ""))
        if m and (p["date"], m[1], m[3]) not in seen:
            seen.add((p["date"], m[1], m[3])); apply_game(m[1], int(m[2]), m[3], int(m[4]))
for f in finals:
    if f.get("sport") == "nfl" and f["date"] > teams["asof"] and (f["date"], f["winner"], f["loser"]) not in seen:
        seen.add((f["date"], f["winner"], f["loser"])); apply_game(f["winner"], f["ws"], f["loser"], f["ls"])

def js(x):
    return json.dumps(x).replace("</", "<\\/")

out = tpl.replace("__DATA__", js(data)).replace("__HIGHLIGHTS__", js(highlights)).replace("__PLAYERS__", js(sorted(names))).replace("__FINALS__", js(finals)).replace("__TEAMS__", js(teams)).replace("__ARTICLES__", js(articles)).replace("__BRACKET__", js(bracket)).replace("__RANKINGS__", js(rankings)).replace("__PRESS__", js(press)).replace("__STADIUMS__", js(stad))
open(os.path.join(here, "index.html"), "w").write(out)

bad = [m["id"] for w in highlights for m in w["moments"] if m["id"] not in ids] + \
      [pw["link"] for w in highlights for pw in w["potw"] if pw["link"] not in ids] + \
      [w["gotw"]["id"] for w in highlights if w.get("gotw") and w["gotw"]["id"] not in ids] + \
      [g["id"] for r in bracket.get("cfp", {}).get("rounds", []) for g in r["games"] if g.get("id") and g["id"] not in ids] + \
      [q["link"] for q in press if q.get("link") and q["link"] not in ids]
print(len(finals), "extra finals for the ticker")
print(len(articles), "articles"); print(len(data), "pieces,", len(highlights), "weeks of highlights")
print("broken links:", bad or "none")

try:
    import pages
    print("privacy and support pages:", pages.write())
except Exception as e:
    print("pages not updated:", repr(e))

# the phone app's feed (app/feed.json). It is added to git here so every update carries it along.
try:
    import subprocess, appfeed
    print("app feed:", appfeed.write(teams))
    subprocess.run(["git", "-C", os.path.join(here, ".."), "add", "app/feed.json", "src/app/rankhist.json", "privacy.html", "support.html"], capture_output=True)
except Exception as e:
    print("app feed not updated:", repr(e))
