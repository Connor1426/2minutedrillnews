# Makes app/feed.json, the file the 2 Minute Drill app reads to get new stories by itself.
# build.py runs this after every site build. Nothing here changes the site, and if something
# goes wrong the old feed stays, so the app keeps its last good stories.
# src/app/: colors.json (team colors), es.json (Spanish recaps), stinfo.json (stadium facts),
#           ask.json (Ask Connor), audio.json (which stories have audio, and where each paragraph starts)
import json, re, os, time
here = os.path.dirname(os.path.abspath(__file__))
V = 1  # raise this only when the feed changes in a way older apps can't read
L = lambda f: json.load(open(os.path.join(here, f)))

def build(teams_now=None):
    D=sorted(L('data.json'),key=lambda p:(p['date'],p['kind']=='recap'),reverse=True);by={p['id']:p for p in D}
    C=L('app/colors.json');col,nfl=C['col'],C['nfl']
    CF=re.compile(r'^(CFP )?(First Round|Quarterfinal|Semifinal|National Championship) ')
    FR=re.compile(r'Final score (.+?) (\d+),? (.+?) (\d+)');n=lambda s:re.sub(r'^(no\.\s*\d+|#\d+)\s+','',s.lower())
    wks,nx,pk={},[],[]
    for p in D:
        if p['kind']!='preview' or not p.get('pick') or p['sport']=='nba':continue
        r=by.get(p['id'].replace('-preview','-recap'));m=r and FR.match(r['final'].replace('**',''))
        nm=CF.sub('',re.sub(r' Preview$','',p['name']));res='Pending'
        if m:
            w=n(m[1]);k=n(p['pick']);res='Win' if p.get('grade')=='win' or k in w or w in k else 'Loss'
        pk.append(dict(n=nm,k=p['pick'],d=p['date'],r=res));a,b=nm.split(' vs. ')
        if p['sport']=='nfl' and m and int(m[2])!=int(m[4]):wks.setdefault(p['week'],[]).append(dict(a=a,b=b,pick=p['pick'],win=m[1],ws=int(m[2]),los=m[3],ls=int(m[4]),rid=r['id'],o=p['date']+('%05.2f'%(float(p['time'].replace(':','.'))%12))))
        elif p['sport']=='college' and re.match(r'cfp-|national-champ',p['id']) and not m:nx.append(dict(id=p['id'],a=a,b=b,pick=p['pick'],d=p['date'],t=p['time'],tv=p['tv'],bowl=p['title'].split(' CFP')[0]))
    # a week opens in the picks game only when every pick in it is decided, so nobody plays half a week
    waiting={p['week'] for p in D if p['kind']=='preview' and p.get('pick') and p['sport']=='nfl' and p['id'].replace('-preview','-recap') not in by}
    wks={w:v for w,v in wks.items() if w not in waiting and len(v)>=5}
    for v in wks.values():v.sort(key=lambda g:g['o'])
    for g in [g for v in wks.values() for g in v]:
        assert {g['a'],g['b']}=={g['win'],g['los']} and g['pick'] in(g['a'],g['b']),g;g.pop('o')
    nx.sort(key=lambda g:(g['d'],{'12:00':0,'4:00':1}.get(g['t'],2)))
    T=L('teams.json')
    rc=lambda t:f"{t['w']}-{t['l']}"+(f"-{t['t']}" if t.get('t') else '')
    T=teams_now or T
    pg=lambda v,g:f"{v/g:.1f}"
    gp=lambda t:t['w']+t['l']+(t.get('t') or 0)
    teams={k:[[t['team'],rc(t),pg(t['pf'],gp(t)),pg(t['pa'],gp(t))] for t in (sorted(T[k],key=lambda t:-(t['w']+.5*(t.get('t') or 0))/gp(t)) if k=='nfl' else T[k])] for k in('nfl','cfb')}
    teams['nba']=[[t['team'],rc(t),f"{t['pts']:.1f}",f"{t['opp']:.1f}"] for t in sorted(T['nba'],key=lambda t:-t['w']/gp(t))]
    import datetime,zoneinfo
    today=str(datetime.datetime.now(zoneinfo.ZoneInfo('America/New_York')).date())
    up=sorted([p for p in D if p['kind']=='preview' and p['date']>=today and p['id'].replace('-preview','-recap') not in by],key=lambda p:(p['date'],float((p.get('time') or '7:00').replace(':','.'))%12))
    up=[dict(id=p['id'],d=p['date'],t=p.get('time',''),tv=p.get('tv',''),sport=p['sport'],n=CF.sub('',re.sub(r' Preview$','',p['name']))) for p in up][:6]
    conf={t['team']:t['div'][:3] for t in T['nfl']}
    import collections
    def kind(s,l):
        if s=='nba':return 'p' if re.match(r'\d+ points',l) and ('FG' in l or 'assists' in l or 'rebounds' in l) else None
        if re.match(r'\d+/\d+ \d+ passing yards',l):return 'q'
        if re.match(r'\d+ carries \d+ rushing',l):return 'r'
        if re.match(r'\d+ receptions? \d+ receiving',l):return 'w'
    NM=re.compile(r"((?:[A-Z][\w.'’-]*|\d+ers)(?: (?:[A-Z][\w.'’-]*|II|III))+) (.*)")
    gq=[];cn=collections.Counter()
    for p in D:
        if p['kind']!='recap' or p['sport'] not in('nfl','nba'):continue
        for l in p['stats']:
            x=NM.match(l.replace('**',''))
            if not x or re.search(r"[A-Z][a-z'’]+ [A-Z][a-z]",x[2]):continue
            t=kind(p['sport'],x[2])
            if t:gq.append(dict(s=p['sport'],n=x[1],l=x[2],t=t,id=p['id']));cn[x[1],t]+=1
    gq=[g for g in gq if cn[g['n'],g['t']]>1 and len(g['l'])>12]
    keys=('id','title','name','sport','kind','date','time','tv','pick','paras','stats','final','next','hook')
    au=L('app/audio.json')
    def per(k):return lambda t:t[k]/(t.get('sgp') or gp(t))
    # teams with the same number share the same rank
    def ranks(f,rev):
        V={t['team']:round(f(t),6) for t in T['nfl']}
        return {k:1+sum(o>v if rev else o<v for o in V.values()) for k,v in V.items()}
    pp=lambda t:t['pf']/gp(t);pa=lambda t:t['pa']/gp(t);marg=lambda t:t['take']-t['give']
    defs=[('Points scored',pp,True,'%.1f'),('Points allowed',pa,False,'%.1f'),('Passing yards',per('pass'),True,'%.0f'),('Rushing yards',per('rush'),True,'%.0f'),('Turnover margin',marg,True,'%+d'),('Sacks',lambda t:t['sacks'],True,'%d')]
    R_={n:ranks(f,r) for n,f,r,_ in defs}
    tp={t['team']:dict(div=t['div'],strk=t.get('strk',''),st=[[n,fm%f(t),R_[n][t['team']]] for n,f,r,fm in defs]) for t in T['nfl']}
    asof=T.get('label','')
    def grp(L,defs,name=lambda t:t['team']):
        o={name(t):{'st':[]} for t in L}
        for n,f,rev,fm in defs:
            S=sorted(L,key=f,reverse=rev)
            for t in S:o[name(t)]['st'].append([n,fm(f(t)),1+sum(round(f(x),6)>round(f(t),6) if rev else round(f(x),6)<round(f(t),6) for x in L)])
        return o
    one=lambda v:f'{v:.1f}';pc=lambda v:f'{v*100:.1f}%';zero=lambda v:f'{v:.0f}'
    nb=grp(T['nba'],[('Points scored',lambda t:t['pts'],True,one),('Points allowed',lambda t:t['opp'],False,one),('Shooting',lambda t:t['fg'],True,pc),('Threes',lambda t:t['fg3'],True,pc),('Rebounds',lambda t:t['reb'],True,one),('Assists',lambda t:t['ast'],True,one)])
    cn=lambda t:t['team'].replace(' (FL)','').replace(' (OH)','')
    cb=grp(T['cfb'],[('Points scored',pp,True,one),('Points allowed',pa,False,one),('Passing yards',per('pass'),True,zero),('Rushing yards',per('rush'),True,zero)],cn)
    for t in T['nba']:nb[t['team']].update(s='nba',rec=rc(t),div=t['conf']+'ern Conference')
    for t in T['cfb']:cb[cn(t)].update(s='college',rec=rc(t),div=t['div'],ap=t['rank'])
    for t in T['nfl']:tp[t['team']].update(s='nfl',rec=rc(t))
    for p in D:
        if p['sport']=='college':
            for n in re.sub(r' (Preview|Recap)$','',CF.sub('',p['name'])).split(' vs. '):
                n=re.sub(r'^(CFP First Round |No\. \d+ |#\d+ )','',n)
                cb.setdefault(n,{'st':[],'s':'college','rec':'','div':'','n':1})
    clash=set(tp)&(set(nb)|set(cb))|set(nb)&set(cb);assert not clash,clash
    tp.update(nb);tp.update(cb)
    wko=sorted(wks,key=lambda w:max(p['date'] for p in D if p['week']==w and p['sport']=='nfl'),reverse=True)
    # the 3 big headlines on the app's Home page (src/headlines.json). The app hides any that are over 4 days old
    heads=[h for h in L('headlines.json') if h.get('head') and (h.get('link') in by or str(h.get('url','')).startswith('https://'))][:3] if os.path.exists(os.path.join(here,'headlines.json')) else []
    # last week's order, so the app can show who moved. It shows up by itself once a newer label is in rankings.json,
    # even if the old week gets written over there
    rk=L('rankings.json');hf=os.path.join(here,'app','rankhist.json')
    try: hist=json.load(open(hf))
    except Exception: hist=[]
    h0=json.dumps(hist)
    for w in rk[::-1]:
        o=[t['team'] for t in w['teams']];m=next((x for x in hist if x['label']==w['label']),None)
        if m: m['order']=o
        else: hist.insert(0,{'label':w['label'],'order':o})
    if json.dumps(hist)!=h0: json.dump(hist[:6],open(hf,'w'),ensure_ascii=False)
    prk=next((x['order'] for x in hist if x['label']!=rk[0]['label']),None)
    out=dict(heads=heads,wko=wko,rkl=L('rankings.json')[0]['label'],ask=L('app/ask.json'),stad=L('app/stinfo.json'),tp=tp,asof=asof,au=au,gq=gq,es=L('app/es.json'),up=up,conf=conf,pieces=[{k:p[k] for k in keys if p.get(k)} for p in D],wks=wks,nflb=L('bracket.json')['nfl'],next=nx,pk=pk,rec=[sum(x['r']==y for x in pk) for y in('Win','Loss')],col=col,nfl=nfl,ranks=L('rankings.json')[0]['teams'],brk=L('bracket.json')['cfp']['rounds'],arts=L('articles.json'),press=L('press.json'),hl=[{k:w[k] for k in('label','moments','gotw','potw') if w.get(k)} for w in L('highlights.json')],teams=teams)
    if prk: out['prk']=prk
    return out

def write(teams_now=None):
    f = os.path.join(here, '..', 'app', 'feed.json')
    out = build(teams_now)
    dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
    try: old = json.load(open(f))
    except Exception: old = {}
    if dump({k: v for k, v in old.items() if k not in ('v', 'at')}) == dump(out): return 'no change'
    os.makedirs(os.path.dirname(f), exist_ok=True)
    s = dump({'v': V, 'at': int(time.time()), **out})
    open(f + '.tmp', 'w').write(s); os.replace(f + '.tmp', f)
    return f'{len(s) // 1024} KB, {len(out["pieces"])} stories'

if __name__ == '__main__': print('app feed:', write())
