import json
base=open(__import__('os').path.join(__import__('os').path.dirname(__file__),'base.html')).read()
beams=''.join(f'<div class="beam" style="left:{x}px"></div>' for x in (-120,320,700))
def S(dur,inner,conf=None):
    c=f' data-conf="{conf}"' if conf is not None else ''
    return f'<div class="scene" data-dur="{dur}"{c}>{inner}</div>'
def it(html,d=0,fx='up',cls='',extra=''):
    return f'<div class="it {cls}" data-d="{d}" data-fx="{fx}" {extra}>{html}</div>'
def cnt(n,d,cls,frm=0,dec=0,pre='',suf='',cd=1.1,fx='pop'):
    return f'<div class="it {cls}" data-d="{d}" data-fx="{fx}" data-count="{n}" data-from0="{frm}" data-dec="{dec}" data-pre="{pre}" data-suf="{suf}" data-cd="{cd}">{n}</div>'
def stat(n,l,d,dec=0,suf=''):
    return f'<div class="it stat" data-d="{d}" data-fx="pop"><div class="n it" data-d="{d}" data-fx="up" data-count="{n}" data-from0="0" data-dec="{dec}" data-suf="{suf}">{n}</div><div class="l">{l}</div></div>'
def board(a,sa,b,sb,mid,d=0,fa=0,fb=0):
    return it(f'<div class="board"><div class="tm">{a}<div class="sc it" data-d="{d+.3}" data-fx="up" data-count="{sa}" data-from0="{fa}" data-cd="1.4">{sa}</div></div><div class="mid">{mid}</div><div class="tm">{b}<div class="sc it" data-d="{d+.3}" data-fx="up" data-count="{sb}" data-from0="{fb}" data-cd="1.4">{sb}</div></div></div>',d,'pop')
def cta(d=0):
    return S(3.2,it('FULL STORY',0,'slam','k s140 gold glow')+it('2minutedrillnews.com',.6,'pop','url')+it('Follow for every game',1.1,'up','sub'),conf=.3)
def page(bg,plane,scenes,name):
    h=base.replace('__BG__',bg).replace('__PLANE__',plane).replace('__BEAMS__',beams).replace('__SCENES__',''.join(scenes))
    open(name,'w').write(h)

# 1 PREVIEW Texas vs Georgia
page('','field',[
 S(3.2,it('SEC TITLE',0,'pill','pill')+it('PREVIEW',.3,'slam','k s240 gold glow')+it('SAT · 4:00 · ABC',1.0,'up','sub')),
 S(3.6,'<div class="vs">'+it('<div class="card r"><div class="nm">#3 TEXAS</div><div class="ln">10-2</div><div class="ln">Manning<br>22 TD · 11 INT</div></div>',0,'left')+it('<div class="card"><div class="nm">#1 UGA</div><div class="ln">11-1</div><div class="ln">Stockton<br>22 TD · 4 INT</div></div>',.2,'right')+'</div>'+it('VS',.8,'slam','k s200 red rglow')),
 S(3.4,it('GEORGIA HAS WON',0,'up','k s90')+cnt(3,.3,'k s240 gold glow',cd=.8,fx='slam')+it('STRAIGHT SINCE TEXAS JOINED THE SEC',.9,'up','sub')+it('incl. 22-19 OT in last year’s title game',1.4,'up','small')),
 S(3.6,it('THE UGA DEFENSE',0,'up','k s110')+'<div class="statrow">'+stat(12.8,'PPG ALLOWED',.3,1)+stat(33,'SACKS',.5)+stat(72.4,'STOCKTON CMP%',.7,1)+'</div>'+it('Texas has given up 30+ sacks',1.3,'up','sub')),
 S(3.4,it('MY PICK',0,'up','k s110 dim')+it('GEORGIA',.4,'stamp','stamp')+it('Dawgs favored by 9.5',1.2,'up','sub'),conf=.7),
 cta()],'v1.html')

# 2 RECAP Heat 105 Hawks 100
page('court','court',[
 S(3.0,it('FINAL',0,'pill','pill')+board('HAWKS',100,'HEAT',105,'FINAL',.2)+it('Hawks 6-game streak: SNAPPED',1.4,'slam','k s70 red rglow')),
 S(3.6,it('GIANNIS',0,'left','k s170 gold glow')+'<div class="statrow">'+stat(27,'PTS',.3)+stat(9,'REB',.5)+stat(5,'AST',.7)+'</div>'+it('11 of 15 from the field',1.2,'up','sub')),
 S(3.8,it('KLAY',0,'right','k s170 gold glow')+'<div class="dots">'+''.join(it('3',.3+i*.15,'pop','dot') for i in range(7))+'</div>'+it('7 THREES · 27 PTS',1.5,'up','k s70')+cnt(2972,1.9,'k s110 gold',frm=2900,cd=1.0,fx='up')+it('career threes, 1 from tying Ray Allen for 3rd',2.2,'up','small')),
 S(3.4,it('FROM THREE',0,'up','k s110')+it('<div class="bar r" ><i></i><b>HAWKS 10/40</b></div>',.3,'left','',' data-bar="25" style="width:900px"')+it('<div class="bar"><i></i><b>HEAT 14/41</b></div>',.6,'left','',' data-bar="34" style="width:900px"')+it('Jalen Johnson 29-9-7 in the loss',1.3,'up','sub')),
 S(3.0,it('HEAT HAVE WON',0,'up','k s90')+cnt(10,.3,'k s240 gold glow',cd=.8,fx='slam')+it('OF THEIR LAST 11',.9,'up','k s90'),conf=.5),
 cta()],'v2.html')

# 3 CRAZY MOMENT Bears Lions
mini=('<div class="mini">'+'<div class="ez">END ZONE</div>'+''.join(f'<div class="yl" style="top:{y}px"></div>' for y in (360,540,720))+
 '<div class="p o" style="left:450px;top:800px"></div><div class="p o" style="left:330px;top:760px"></div><div class="p o" style="left:570px;top:760px"></div>'+
 '<div class="p d" style="left:450px;top:640px"></div><div class="p d" style="left:220px;top:300px"></div>'+
 '<div class="it" data-d="0" data-fx="left"><div class="p o" style="left:0;top:0;z-index:4;transform:translate(170px,120px)"></div></div>'+
 '<div class="fb" data-path="450,800,190,110,260,.8,1.3" data-grow=".8"></div></div>')
page('','field',[
 S(3.0,it('CRAZY MOMENT',0,'pill','pill')+it('0:03',.3,'slam','k s240 red rglow','data-blink=""')+it('LEFT ON THE CLOCK',.8,'up','k s90')+it('Bears down 35-33 in Detroit',1.3,'up','sub')),
 S(3.6,it('CALEB ➜ ODUNZE',0,'up','k s110 gold glow')+it(mini,.1,'pop')+it('TOUCHDOWN',2.2,'slam','k s170 gold glow'),conf=2.3),
 S(3.4,it('THE BEARS LED FOR',0,'up','k s90')+it('3 SECONDS',.4,'slam','k s200 gold glow')+it('First lead of the whole game, and it was the only one that mattered',1.1,'up','sub')),
 S(3.4,board('BEARS',39,'LIONS',35,'FINAL',0,33,35)+'<div class="statrow">'+stat(345,'CALEB YDS',.6)+stat(2,'ODUNZE TD',.8)+stat(205,'GIBBS RUSH',1.0)+'</div>'),
 cta()],'v3.html')

# 4 GAME OF THE WEEK Eagles Cowboys
posts='<svg viewBox="0 0 520 560"><path d="M260 560 V330 M70 330 H450 M70 330 V20 M450 330 V20" stroke="#e3a72f" stroke-width="22" fill="none" stroke-linecap="round"/></svg>'
fg=('<div class="it posts" data-d="0" data-fx="pop" style="position:relative">'+posts+'<div class="fb" data-path="260,600,260,140,120,.5,1.2" data-grow="-.5" style="z-index:5"></div></div>')
page('','field',[
 S(3.2,it('GAME OF THE WEEK',0,'pill','pill')+it('EAGLES',.3,'left','k s200 gold glow')+it('COWBOYS',.5,'right','k s200')+it('Thanksgiving',1.1,'up','sub')),
 S(3.4,board('EAGLES',10,'COWBOYS',31,'3RD QTR',0)+it('DOWN 21',.9,'stamp','stamp')+it('No Saquon. No DeJean. No Goedert.',1.5,'up','sub')),
 S(3.6,it('THE COMEBACK',0,'up','k s110 gold glow')+it('Blocked punt TD · Ty Robinson',.4,'left','sub')+it('Joe Milton 21/31 · 331 yds',.7,'right','sub')+it('DeVonta Smith 11 rec · 200 yds · 2 TD',1.0,'left','sub')+cnt(200,1.4,'k s200 gold glow',cd=1.0,suf=' YDS')),
 S(3.8,it('JAKE ELLIOTT',0,'up','k s110')+cnt(59,.2,'k s170 gold glow',cd=.6,suf=' YARDS')+fg+it("IT'S GOOD",1.8,'slam','k s170 gold glow'),conf=1.9),
 S(3.4,board('EAGLES',39,'COWBOYS',38,'FINAL',0,31,38)+it('Biggest comeback in Thanksgiving Day history',.9,'up','sub'),conf=.6),
 cta()],'v4.html')

# 5 STAT Wemby
page('court','court',[
 S(3.0,it('STAT OF THE WEEK',0,'pill','pill')+it('WEMBY',.3,'slam','k s240 gold glow')+it('is doing something nobody does',1.0,'up','sub')),
 S(3.0,cnt(31.0,0,'k s240 gold glow',dec=1,cd=1.2,fx='slam')+it('POINTS PER GAME',.5,'up','k s90')),
 S(3.0,cnt(12.5,0,'k s240 gold glow',dec=1,cd=1.2,fx='slam')+it('REBOUNDS PER GAME',.5,'up','k s90')),
 S(3.0,cnt(3.8,0,'k s240 red rglow',dec=1,cd=1.2,fx='slam')+it('BLOCKS PER GAME',.5,'up','k s90')),
 S(3.4,it('CAREER HIGH',0,'up','k s90 dim')+cnt(52,.3,'k s240 gold glow',cd=1.0,fx='slam')+it('vs. Dallas · Nov. 4 · Spurs won 112-111',1.0,'up','sub')),
 S(3.4,it('SPURS',0,'up','k s110')+it('18-5',.3,'slam','k s240 gold glow')+it('1st in the West',.8,'up','k s70')+it('Fri: Spurs @ Mavs · NBA Cup QF · 9:30 Prime',1.3,'up','sub'),conf=.6),
 cta()],'v5.html')
print('ok')
