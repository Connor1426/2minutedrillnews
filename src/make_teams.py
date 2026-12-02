import json
# ESPN standings, after Thanksgiving week games, before Sunday Nov 29
base = """AFC East|BUF|Bills|10-1-0|326|218|W7
AFC East|NE|Patriots|5-5-0|221|242|L2
AFC East|NYJ|Jets|3-8-0|221|278|W1
AFC East|MIA|Dolphins|1-9-0|157|250|L4
AFC North|CIN|Bengals|7-3-0|298|215|L1
AFC North|PIT|Steelers|7-4-0|241|206|W1
AFC North|CLE|Browns|6-4-0|188|220|W1
AFC North|BAL|Ravens|4-7-0|242|294|L6
AFC South|JAX|Jaguars|7-3-0|287|167|L1
AFC South|HOU|Texans|4-6-0|259|222|W1
AFC South|IND|Colts|3-8-0|211|297|L1
AFC South|TEN|Titans|1-9-0|197|290|L4
AFC West|DEN|Broncos|8-3-0|241|237|L1
AFC West|KC|Chiefs|8-3-0|281|176|L1
AFC West|LV|Raiders|4-7-0|275|327|L3
AFC West|LAC|Chargers|1-9-0|168|266|L1
NFC East|NYG|Giants|6-3-1|226|214|W1
NFC East|WSH|Commanders|4-5-1|218|243|W2
NFC East|DAL|Cowboys|5-7-0|375|351|L1
NFC East|PHI|Eagles|4-7-0|206|275|W2
NFC North|CHI|Bears|9-2-0|301|232|W6
NFC North|DET|Lions|8-3-0|323|259|L1
NFC North|MIN|Vikings|7-3-0|186|161|L1
NFC North|GB|Packers|6-5-0|239|247|L2
NFC South|CAR|Panthers|5-5-0|254|269|W2
NFC South|TB|Buccaneers|3-7-0|223|209|L2
NFC South|ATL|Falcons|3-7-0|201|258|L3
NFC South|NO|Saints|3-7-0|215|257|L2
NFC West|SF|49ers|9-1-0|316|206|W3
NFC West|LAR|Rams|7-4-0|274|200|W5
NFC West|SEA|Seahawks|6-4-0|223|175|W2
NFC West|ARI|Cardinals|3-8-0|191|323|L3"""
# NFL.com: rush yds | pass yds (offense), def sacks, def INT, def fumble recoveries
rush = dict(l.split() for l in """Bills 1635|Bears 1570|Ravens 1541|Colts 1435|Rams 1571|Cowboys 1334|Lions 1568|Buccaneers 1595|Chargers 1375|Jets 1296|Seahawks 1258|Falcons 1532|49ers 1487|Giants 1226|Patriots 1292|Jaguars 1229|Raiders 923|Commanders 1281|Chiefs 1416|Cardinals 1184|Vikings 1153|Broncos 1029|Texans 1027|Dolphins 1194|Browns 1052|Saints 1018|Steelers 1235|Titans 1150|Eagles 956|Panthers 1054|Bengals 920|Packers 725""".split("|"))
pas = dict(l.split() for l in """Cowboys 3340|Cardinals 2507|Saints 2633|Raiders 2985|Bengals 3236|Packers 3039|Rams 2776|Texans 3009|Steelers 2385|Colts 2180|Bears 2836|Panthers 2698|Lions 3047|Chiefs 2883|Giants 2634|Commanders 2474|Broncos 2124|Browns 2687|Ravens 2709|Jets 2782|Eagles 2212|Titans 2215|Jaguars 2851|Seahawks 2540|Patriots 2666|Vikings 2094|49ers 2854|Bills 2638|Falcons 2227|Chargers 2055|Dolphins 2005|Buccaneers 1610""".split("|"))
sacks = dict(l.split() for l in """Cowboys 32|Cardinals 23|Saints 30|Raiders 26|Bengals 31|Packers 30|Rams 22|Texans 35|Steelers 33|Colts 27|Bears 33|Panthers 17|Lions 40|Chiefs 22|Giants 20|Commanders 22|Broncos 32|Browns 33|Ravens 30|Jets 34|Eagles 24|Titans 22|Jaguars 21|Seahawks 28|Patriots 29|Vikings 41|49ers 26|Bills 24|Falcons 22|Chargers 18|Dolphins 18|Buccaneers 18""".split("|"))
fr = dict(l.split() for l in """Jets 10|Raiders 10|49ers 8|Cowboys 4|Rams 3|Steelers 8|Commanders 10|Bengals 7|Browns 6|Ravens 5|Chargers 6|Falcons 6|Broncos 5|Colts 5|Saints 6|Eagles 2|Cardinals 5|Panthers 9|Bears 7|Lions 3|Chiefs 6|Vikings 8|Patriots 5|Bills 7|Texans 4|Dolphins 3|Packers 6|Jaguars 5|Giants 4|Seahawks 5|Titans 2|Buccaneers 5""".split("|"))
# CBS turnovers: city -> GP, INT (takeaways), fumbles lost, INT thrown
city = {"Atlanta":"Falcons","Indianapolis":"Colts","Arizona":"Cardinals","New England":"Patriots","L.A. Chargers":"Chargers","Buffalo":"Bills","L.A. Rams":"Rams","Seattle":"Seahawks","Chicago":"Bears","Green Bay":"Packers","Las Vegas":"Raiders","Miami":"Dolphins","New Orleans":"Saints","Tampa Bay":"Buccaneers","Minnesota":"Vikings","N.Y. Giants":"Giants","Baltimore":"Ravens","Carolina":"Panthers","Dallas":"Cowboys","Denver":"Broncos","Jacksonville":"Jaguars","Philadelphia":"Eagles","Cincinnati":"Bengals","Pittsburgh":"Steelers","San Francisco":"49ers","Tennessee":"Titans","Detroit":"Lions","Cleveland":"Browns","Houston":"Texans","Kansas City":"Chiefs","N.Y. Jets":"Jets","Washington":"Commanders"}
cbs = """Atlanta|11|4|7|16
Indianapolis|12|4|7|14
Arizona|12|5|3|13
New England|11|8|8|13
L.A. Chargers|11|9|10|12
Buffalo|11|8|7|11
L.A. Rams|11|11|5|11
Seattle|11|9|7|11
Chicago|11|9|10|10
Green Bay|11|15|9|9
Las Vegas|12|8|5|9
Miami|11|9|5|9
New Orleans|11|5|11|9
Tampa Bay|10|16|5|9
Minnesota|11|13|4|8
N.Y. Giants|11|11|8|8
Baltimore|12|5|10|7
Carolina|10|7|6|7
Dallas|12|5|5|7
Denver|11|9|4|7
Jacksonville|11|12|2|7
Philadelphia|11|4|4|7
Cincinnati|11|6|4|6
Pittsburgh|11|9|3|6
San Francisco|11|10|6|6
Tennessee|11|9|8|6
Detroit|11|7|3|5
Cleveland|11|7|9|4
Houston|11|6|2|4
Kansas City|11|9|3|4
N.Y. Jets|12|4|6|4
Washington|11|10|4|4"""
to = {}
for l in cbs.splitlines():
    c, gp, i, fl, it = l.split("|"); to[city[c]] = (int(gp), int(i), int(fl), int(it))
teams = []
for l in base.splitlines():
    div, ab, nm, rec, pf, pa, st = l.split("|"); w, lo, t = map(int, rec.split("-"))
    gp, ti, fl, it = to[nm]
    teams.append(dict(team=nm, abbr=ab, div=div, w=w, l=lo, t=t, pf=int(pf), pa=int(pa), strk=st, gp=gp,
        rush=int(rush[nm]), pass_=int(pas[nm]), sacks=int(sacks[nm]), take=ti + int(fr[nm]), give=it + fl,
        int_take=ti, fum_take=int(fr[nm]), int_give=it, fum_give=fl))
DR = {"Bills": 1015, "Bears": 1186, "Ravens": 1281, "Colts": 1614, "Rams": 1023, "Cowboys": 1735, "Lions": 1080, "Buccaneers": 821, "Chargers": 1309, "Jets": 1588, "Seahawks": 968, "Falcons": 1298, "49ers": 923, "Giants": 1359, "Patriots": 1202, "Jaguars": 1019, "Raiders": 1721, "Commanders": 1116, "Chiefs": 1121, "Cardinals": 1497, "Vikings": 1294, "Broncos": 1379, "Texans": 1089, "Dolphins": 1236, "Browns": 1336, "Saints": 1440, "Steelers": 913, "Titans": 1363, "Eagles": 1359, "Panthers": 1273, "Bengals": 1352, "Packers": 1351}
DP = {"Cowboys": 3101, "Cardinals": 2809, "Saints": 2567, "Raiders": 2973, "Bengals": 2661, "Packers": 2434, "Rams": 2188, "Texans": 2763, "Steelers": 2655, "Colts": 2850, "Bears": 2655, "Panthers": 2237, "Lions": 2926, "Chiefs": 2286, "Giants": 2262, "Commanders": 2805, "Broncos": 2658, "Browns": 2367, "Ravens": 2906, "Jets": 2454, "Eagles": 2668, "Titans": 3117, "Jaguars": 2564, "Seahawks": 1887, "Patriots": 2746, "Vikings": 2153, "49ers": 2601, "Bills": 2583, "Falcons": 2705, "Chargers": 2549, "Dolphins": 2482, "Buccaneers": 2319}
for t in teams: t["opp_rush"] = DR[t["team"]]; t["opp_pass"] = DP[t["team"]]
# apply Sunday Nov 29 recaps
data = json.load(open("data.json")); import re
by = {t["team"]: t for t in teams}
def apply(wn, ws, ln, ls):
    for nm, mine, opp in ((wn, ws, ls), (ln, ls, ws)):
        t = by[nm]; t["pf"] += mine; t["pa"] += opp
        res = "W" if mine > opp else "L" if mine < opp else "T"
        t[{"W":"w","L":"l","T":"t"}[res]] += 1
        t["strk"] = res + str(int(t["strk"][1:]) + 1) if t["strk"][0] == res else res + "1"
for p in data:
    if p["sport"] == "nfl" and p["kind"] == "recap" and p["date"] == "2026-11-29":
        m = re.match(r"Final score (.+?) (\d+) (.+?) (\d+)", p["final"].replace("**", ""))
        apply(m[1], int(m[2]), m[3], int(m[4]))
for t in teams:
    t["pass"] = t.pop("pass_"); t["sgp"] = t["gp"]
    assert t["w"] + t["l"] + t["t"] == t["gp"], (t["team"], t["w"], t["l"], t["t"], t["gp"])
json.dump({"asof": "2026-11-29", "label": "Through Week 12 Sunday (MNF pending)", "nfl": teams}, open("teams.json", "w"), indent=1)
print("ok", len(teams))
