# Writes dist/: a copy of site/ plus index.html, made from words.py and reading/, so every number and every word lives in one place.
#   python3 apps/web/build.py      needs Python 3.12 or newer and nothing else
import json,html,os,shutil,re,struct,sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'.'); sys.dont_write_bytecode=True
from words import *
E=html.escape; SHEETS=json.load(open('site/machines/sheets.json'))
CURSORS=dict(arrow=((141,44,423,459),(0,0)),hand=((559,24,932,462),(512,0)),caret=((1144,51,1368,446),(1024,0)),lens=((65,534,462,957),(0,512)),move=((545,520,969,950),(512,512)),hourglass=((1107,538,1412,948),(1024,512)))
arrow='<svg class="arr" viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h9.5M8.5 4l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/></svg>'
def M(n,label='',cls='',style='',attrs='',eager=False):
    """a machine: its still picture, and the canvas that takes over. With a label it is a button, without one it is a picture"""
    if n in CURSORS: (x0,y0,x1,y1),(ox,oy)=CURSORS[n]; W=H=640; ox-=64; oy-=64
    else: s=SHEETS[n]; x0,y0,x1,y1=s['bounds']; W,H=s['cell'][0]+128,s['cell'][1]+128; ox=oy=-64
    w,h=x1-x0,y1-y0; tag='button' if label else 'span'; a=f'type="button" aria-label="{E(label)}"' if label else 'aria-hidden="true"'
    return f'<{tag} class="m {cls}" {a} data-m="{n}" {attrs} style="aspect-ratio:{w:g}/{h:g};{style}"><span style="width:{W/w*100:.2f}%;height:{H/h*100:.2f}%;left:{(ox-x0)/w*100:.2f}%;top:{(oy-y0)/h*100:.2f}%"><img src="machines/{n}.still.webp" alt="" width="{W}" height="{H}" {"fetchpriority=high" if eager else "loading=lazy"} decoding="async" draggable="false"><canvas aria-hidden="true" width="8" height="8"></canvas></span></{tag}>'
def bound(n): return SHEETS[n]['bounds']
def coin(n,label=None,tag='button',attrs=''):
    """a customer: the same white resin coin for everyone, their logo set inside it, as big as the round floor allows"""
    b=bound(n); w,h=b[2]-b[0],b[3]-b[1]; r=(w*w+h*h)**.5; a=f'type="button" aria-label="{E(label or NAMES[n])}"' if tag=='button' else 'aria-hidden="true"'
    return f'<{tag} class="coin" {a} {attrs}>{M("coin",attrs="data-quiet")}{M(n,style=f"width:{w/r*64:.1f}%")}</{tag}>'
pic=lambda f:f'img/{f if "_" in f else "ad_"+f}.webp'
C={c[0]:c for c in CASES}
def view(k,title,body,note=''): return f'<div class="view" data-view="{k}" data-title="{E(title)}"{"" if k=="home" else " hidden"}>{body}</div>\n'
def top(h,p='',extra=''): return f'<section class="top-of wrap"><h1>{h}</h1>{f"<p class=lede>{p}</p>" if p else ""}{extra}</section>'
def read(k):
    L=open(f'reading/{k}.md').read().strip().split('\n'); return L[0][2:],''.join(f'<h2>{E(l[3:],False)}</h2>' if l.startswith('## ') else f'<p>{E(l,False)}</p>' for l in L[1:])
def ask(items,first=True): return ''.join(f'<details{" open" if i==0 and first else ""}><summary>{q}<i aria-hidden="true"></i></summary><p>{a}</p></details>' for i,(q,a) in enumerate(items))
def quote(q,full=False): return f'<figure><blockquote>{"".join(f"<p>{E(t,False)}</p>" for t in (q[5] if full else [q[4]]))}</blockquote><figcaption><img src="img/p_{q[0]}.webp" alt="" width="240" height="240" loading="lazy"><span><b>{q[1]}</b>{q[2]}</span></figcaption></figure>'

# ---------------------------------------------------------------- home
SCR=SHEETS['mac']['at']['screen']; mb=bound('mac'); mw,mh=mb[2]-mb[0],mb[3]-mb[1]
lb=bound('loupe'); lc=SHEETS['loupe']['at']['c']; lr=SHEETS['loupe']['at']['r']
post=f'<div class="post"><div class="by"><i>P</i><span><b>Perfora</b><small>Sponsored</small></span><em aria-hidden="true">•••</em></div><img src="img/ad_w2.webp" alt="A Perfora ad. You can brush with Mango Bite?" width="524" height="524" fetchpriority="high"><div class="act" aria-hidden="true"><svg viewBox="0 0 77 24"><path d="M12 20S3 14.6 3 8.800A4.600 4.600 0 0 1 12 7a4.600 4.600 0 0 1 9 1.800C21 14.600 12 20 12 20ZM39 3.500a8.300 8.300 0 1 1-4 15.600L30.500 20.500l1.400-4.300A8.300 8.300 0 0 1 39 3.500ZM56 5h18l-8 15-2.500-8.500ZM63.500 11.500 74 5"/></svg><span>Shop now</span></div></div>'
hero=f'''<section class="hero wrap" id="hero">
  <div class="say"><h1>You want sales. <span>The ads are our problem.</span></h1>
    <p class="lede">Most agencies hand you ads and wish you luck. Crafeed signs up for what happens after. Frontier AI agents do the fast part, some incredible humans do the tasteful part, and you get time for chai.</p>
    <div class="acts"><a class="btn" href="#contact" data-pick="k-call">Let's grab chai</a><a class="btn clear" href="#contact" data-pick="k-audit">Roast my ads</a></div></div>
  <div class="xray">
    <div class="look" id="look" data-c="{(lc[0]-lb[0])/(lb[2]-lb[0]):.4f},{(lc[1]-lb[1])/(lb[3]-lb[1]):.4f},{lr/(lb[2]-lb[0]):.4f}">
      <div class="lay" data-l="3">{M('sales')}</div><div class="lay" data-l="2">{M('strategy')}</div><div class="lay" data-l="1">{M('creative',eager=True)}</div><div class="lay" data-l="0">{post}</div>
      <div class="glass">{M('loupe','Magnifying glass. Press to go one layer deeper',eager=True)}</div>
    </div>
    <div class="dial" role="group" aria-label="Look inside the ad">{''.join(f'<button type="button" aria-pressed="{"true" if i==0 else "false"}" data-l="{i}" class="c-{k}">{n}</button>' for i,(k,n,_) in enumerate(LAYERS))}</div>
    <p class="tell" id="tell" aria-live="polite">{LAYERS[0][2]}</p>
  </div>
</section>'''
stack=f'''<section class="layers" id="layers">
  <div class="wrap"><h2>Every ad has layers. <span>We work on all of them, and make them agree with each other.</span></h2>
  <div class="split"><div class="stack" id="stack" aria-hidden="true"><div class="tilt">{''.join(f'<div class="sheet" style="--i:{3-i}">{post if k=="ad" else M(k)}</div>' for i,(k,_,_) in reversed(list(enumerate(LAYERS))))}</div></div>
  <ol class="tells">{''.join(f'<li class="c-{k}" data-k="{3-i}"><h3>{n}</h3><p>{t}</p></li>' for i,(k,n,t) in enumerate(LAYERS))}</ol></div></div>
</section>'''
sorter=f'''<section class="sort" id="sort"><div class="wrap">
  <h2>Machines make plenty. <span>People pick.</span></h2>
  <p class="lede">Every ball is an ad. Most end up at the sides, and that's the plan. Nobody can guess the winner. We've tried, with confidence, and been wrong.</p>
  <div class="big">{M('sorter','A machine full of balls. Press to pour more ads','wide')}<div class="bins" aria-hidden="true"><span>Scrolled past</span><span class="win">Sold</span><span>Scrolled past</span></div></div>
  <div class="two"><div><h3>The agents</h3><ul>{''.join(f'<li>{x}</li>' for x in AGENTS)}</ul></div><div><h3>The humans</h3><ul>{''.join(f'<li>{x}</li>' for x in HUMANS)}</ul></div></div>
</div></section>'''
low=lambda n:n if n in ('Amazon','Shopify') else n[0].lower()+n[1:]
def tool(i): k,n,s,l,p=DO[i]; return f'<button class="tool" type="button" aria-pressed="{"true" if i==0 else "false"}" data-do="{i}">{M(k)}<b>{low(n)}</b></button>'
services=f'''<section class="do" id="do"><div class="wrap">
  <h2 class="run">We do {' '.join(f'<i class=nb>{tool(i)}{x}</i>' for i,x in enumerate((',',',',',',',',', and','.')))} <span>So a good ad always lands somewhere good.</span></h2>
  <div class="dos" aria-live="polite">{''.join(f'<p{" hidden" if i else ""}>{s} <a href="#services" data-to="do-{k}">More on {low(n)}{arrow}</a></p>' for i,(k,n,s,*_) in enumerate(DO))}</div>
</div></section>'''
def slide(c,i): k,num,what,tr,did,got,u,im,line,col=c; return f'<div class="slide" data-case="{k}"{" hidden" if i else ""}><img src="{pic(im[0] if k=="petsy" else "b_"+k)}" alt="From {E(NAMES[k])}" loading="lazy"><div><strong>{num}</strong><em>{what}</em></div></div>'
results=f'''<section class="proof" id="proof"><div class="wrap">
  <h2>It worked for them. <span>Press the computer, there's a disk in it.</span></h2>
  <div class="split"><div class="mac">{M('mac','See-through computer. Press for the next story')}<div class="screen" style="left:{(SCR[0]-mb[0])/mw*100:.2f}%;top:{(SCR[1]-mb[1])/mh*100:.2f}%;width:{(SCR[2]-SCR[0])/mw*100:.2f}%;height:{(SCR[3]-SCR[1])/mh*100:.2f}%">{''.join(slide(c,i) for i,c in enumerate(CASES))}</div></div>
  <div class="story" aria-live="polite">{''.join(f'<div data-case="{k}"{" hidden" if i else ""}><h3>{NAMES[k]}</h3><p>{tr}</p><p class="got">{got} {line}</p><a class="more" href="#{k}">See what we did{arrow}</a></div>' for i,(k,num,what,tr,did,got,u,im,line,col) in enumerate(CASES))}</div></div>
  <div class="disks" role="group" aria-label="Pick a brand">{''.join(f'<button type="button" aria-pressed="{"false" if i else "true"}" data-case="{c[0]}" aria-label="{NAMES[c[0]]}">{coin(c[0],tag="span")}</button>' for i,c in enumerate(CASES))}</div>
  <p class="sum"><b>5.2×</b> average ROAS, on <b>$30M+</b> of ad spend, for <b>120+</b> D2C brands in food, beauty, fashion and wellness. Powered by <b>7K+</b> cups of chai.</p>
</div></section>'''
shot=lambda f,alt,cls='':f'<span class="case {cls}"><img src="img/{f}.webp" alt="{E(alt)}" loading="lazy"></span>'
def proof(k,line): c=C[k]; return f'<a class="proofs" href="#{k}" style="--c:{c[9]}">{coin(k,tag="span")}<span><strong>{c[1]}</strong> <b>{c[2]}</b><small>{NAMES[k]}. {line}</small></span></a>'
mon=f'<dl>{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a,b in MONDAY)}</dl>'
def bet(img,name,fact,right,yes,no): return f'<div class="bet" data-right="{right}">{shot(img,name+", a Country Bean ad")}<h4>{name}</h4><p>{fact}</p><div class="dial" role="group" aria-label="What would you do with {name}?"><button type="button" aria-pressed="false" data-v="feed">Feed it</button><button type="button" aria-pressed="false" data-v="fix">Fix it</button></div><p class="call" aria-live="polite" data-yes="{E(yes)}" data-no="{E(no)}">Go on, pick.</p></div>'
W=WAYS
ways=f'''<section class="ways" id="ways"><div class="wrap"><h2>There are better ways to sell than hoping. <span>These are ours.</span></h2>
  <div class="way split"><div class="photo">{shot('b_cosmix','Cosmix plant protein and a glass of it')}</div><div><h3>{W['leak'][0]}</h3><p>{W['leak'][1]}</p>{proof('cosmix',W['leak'][3])}</div></div>
  <div class="way split flip"><div class="bets">{bet('ad_w3','Dramatic Coffee','Lowest CPA of the fortnight, at ₹272.','feed','Same call we made: move budget here.','Brave. Our call was to move budget here.')}{bet('ad_g7','Tiramisu Glass','Convert score of 61. The weakest of the four.','fix','Same call we made: brief a new hook this week.','We like your optimism. Our call was a new hook.')}</div><div><h3>{W['score'][0]}</h3><p>{W['score'][1]}</p><p>{W['score'][3]}</p>{proof('countrybean','More jars out the door.')}</div></div>
  <div class="way split"><div class="clock">{M('timer','A clear kitchen timer. Press to wind it')}</div><div><h3>{W['monday'][0]}</h3><p>{W['monday'][1]}</p>{mon}</div></div>
  <div class="way split flip"><div class="photo">{shot('b_myavni','Avni reusable period pads')}</div><div><h3>{W['second'][0]}</h3><p>{W['second'][1]}</p>{proof('myavni',W['second'][3])}</div></div>
</div></section>'''
founders=f'''<section class="words" id="words"><div class="wrap"><h2>Don't take it from us.</h2>
  <div class="talk">{''.join(f'<div data-q="{i}"{" hidden" if i else ""}>{quote(q)}</div>' for i,q in enumerate(QUOTES))}</div>
  <div class="faces" role="group" aria-label="Pick a founder">{''.join(f'<button type="button" aria-pressed="{"false" if i else "true"}" data-q="{i}" aria-label="{q[1]}, {q[2]}"><img src="img/p_{q[0]}.webp" alt="" width="240" height="240" loading="lazy"></button>' for i,q in enumerate(QUOTES))}<a class="more" href="#customers">Read them in full{arrow}</a></div>
</div></section>'''
wall=f'''<section class="shelf" id="shelf"><div class="wrap"><h2>You've probably got one of these at home. <span>Go on, press a coin.</span></h2></div>
  <div class="rail" tabindex="0" role="group" aria-label="Products from brands we work with">{''.join(f'<figure>{shot("b_"+k,"A product from "+NAMES[k])}{coin(k)}</figure>' for k in SHELF)}</div>
  <div class="wrap"><div class="logos">{''.join(coin(k) for k in WALL if k not in SHELF)}</div><p class="after">And ninety-odd more. We ran out of plastic. Product photos are from each brand's own shop.</p></div></section>'''
home=hero+stack+ways+sorter+services+results+founders+wall+f'<section class="ask"><div class="wrap split"><h2>Things people ask us over chai.</h2><div>{ask(ASK[:4])}<a class="more" href="#questions">All of them{arrow}</a></div></div></section>'

# ---------------------------------------------------------------- the other pages
work=top('Now the long version.','What was broken, what we did about it, and what happened next.')+f'<section class="wrap list">{"".join(f"""<a class="row" href="#{k}" style="--c:{col}"><span class="lg">{coin(k,tag="span")}</span><span class="n"><strong>{num}</strong> {what}</span><span class="t">{tr}</span>{arrow}</a>""" for k,num,what,tr,did,got,u,im,line,col in CASES)}</section>'
work+=f'<section class="kept"><div class="wrap"><h2>What kept working. <span>Very different brands. The same things, again and again.</span></h2><ul>{"".join(f"""<li><h3>{h}</h3><p>{t}</p><p class="who">{", ".join(f"<a href=#{w}>{NAMES[w]}</a>" for w in who)}</p></li>""" for h,t,who in KEPT)}</ul></div></section>'
work+=f'''<section class="ads" id="ads"><div class="wrap"><h2>The ads themselves. <span>Real work for real brands. We only made the cases.</span></h2><div class="chips" role="group" aria-label="Filter by brand">{"".join(f'<button type="button" aria-pressed="{"false" if i else "true"}" data-brand="{E(b)}">{b}</button>' for i,b in enumerate(["All of them","Country Bean","Cosmix","NeceSera","Everyone else"]))}</div><ul class="grid">{"".join(f'<li data-of="{E(b)}"><span class="case"><img src="{pic(a)}" alt="{E(b)} ad: {E(n)}" loading="lazy"></span><p><b>{b}</b> {n}{f"<small>for {w}</small>" if w else ""}</p></li>' for a,b,n,w in ADS)}</ul></div></section>'''
def story(i):
    k,num,what,tr,did,got,u,im,line,col=CASES[i]; nx=CASES[(i+1)%len(CASES)]; q=next((q for q in QUOTES if q[3]==k),None)
    return view(k,f'{NAMES[k]}, {num} {what}',f'''<article class="tale" style="--c:{col}">
<section class="wrap lead"><h1><strong>{num}</strong> {what}</h1><div class="face">{shot("b_"+k,"A product from "+NAMES[k]) if k!="petsy" else shot("ad_"+im[0],"A Petsy ad")}{coin(k,f'{NAMES[k]} logo. Press it')}</div></section>
<section class="wrap split was"><div><h2>What was wrong</h2><p>{tr}</p></div><div><h2>What we did</h2><ol>{"".join(f"<li>{d}</li>" for d in did)}</ol></div></section>
<section class="wrap pics n{len(im)+os.path.exists(f"site/img/b_{k}_b.webp")}">{"".join(f'<span class="case"><img src="{pic(a)}" alt="{E(NAMES[k])} creative" loading="lazy"></span>' for a in im+([f"b_{k}_b"] if os.path.exists(f"site/img/b_{k}_b.webp") else []))}{"" if k=="petsy" else f"<p class=src>Product photos from {NAMES[k]}, ads from us.</p>"}</section>
<section class="wrap then"><p class="huge">{got}</p>{quote(q) if q else ""}<p><a class="more" href="{B}/{u}" target="_blank" rel="noopener">The same story on crafeed.com{arrow}</a></p></section>
<a class="next" href="#{nx[0]}"><span class="wrap"><small>Next</small>{coin(nx[0],tag="span")}<b>{nx[1]} {nx[2]}</b>{arrow}</span></a></article>''')
customers=top('Founders, uncut.','Their words, not ours. We only fixed the lighting.')+f'<section class="wrap full">{"".join(quote(q,True) for q in QUOTES)}</section>'
customers+=f'<section class="kept"><div class="wrap"><h2>What keeps coming up.</h2><ul>{"".join(f"""<li><h3>{h}</h3>{"".join(f"<blockquote>“{q}”<cite>{c}</cite></blockquote>" for q,c in qs)}</li>""" for h,qs in AGAIN)}</ul></div></section>'
customers+=f'<section class="aisles"><div class="wrap"><h2>You probably have some of these at home. <span>Some of the 120+ brands so far, sorted by where you\'d look for them.</span></h2>{"".join(f"""<div class="aisle"><h3>{h}</h3><div class="logos">{"".join(coin(k) for k in ks)}</div></div>""" for h,ks in AISLE)}</div></section>'
svc=top('What we take off your plate.','One team for all of it, so nobody gets to say "that\'s the other agency".')+f'<section class="wrap svcs">{"".join(f"""<article id="do-{k}"><div class="ic">{M(k,f"{n}. Press it")}</div><div><h2>{n}</h2><p class="big-p">{s}</p><p>{l}</p><ul class="tags">{"".join(f"<li>{x}</li>" for x in p)}</ul></div></article>""" for k,n,s,l,p in DO)}</section>'
how=top('Ads go in. Sales come out.',"That's the whole company, and it's also our logo: one long feed, folded once. This page is about what happens at the fold.",f'<div class="fold">{M("mark","The Crafeed mark. Press to unfold it",eager=True)}</div>')
how+=f'<section class="kept"><div class="wrap"><h2>What we\'re trying to do.</h2><ul>{"".join(f"<li><h3>{h}</h3><p>{t}</p></li>" for h,t in AIM)}</ul></div></section>'
how+=f'<section class="life"><div class="wrap"><h2>How an ad grows up. <span>Most of them don\'t make it. That\'s the plan.</span></h2><ol>{"".join(f"""<li><div class="ic">{M(m,f"{h}. Press it")}</div><h3>{h}</h3><p>{t}</p></li>""" for h,t,m in LIFE)}</ol></div></section>'
how+=f'<section class="sort"><div class="wrap"><h2>Who does what. <span>The agents never sleep. The humans have opinions.</span></h2><div class="two"><div><h3>The agents</h3><ul>{"".join(f"<li>{x}</li>" for x in AGENTS)}</ul></div><div><h3>The humans</h3><ul>{"".join(f"<li>{x}</li>" for x in HUMANS)}</ul></div></div></div></section>'+ways.replace(' id="ways"','')
about=top('We are Crafeed.','We are disruptors. We are innovators. We are creators. We are executors. Mostly, we are on our second chai.')+f'''<section class="wrap split us"><span class="case"><img src="img/team.webp" alt="Three people from the Crafeed team taking a selfie at the office" width="550" height="678" loading="lazy"></span><div><p class="huge">Marketing isn't only about the things you sell. It's about the stories you tell.</p><p>Plenty of agencies will send you ads. We're the only one that signs up for what they sell. We look after your business as if it were ours, and we get a bit obsessive about it.</p><p>We marry creative ideas with strategy that can show its working. We've done it for online shops, and for banks and insurance, which is a lot harder to make funny.</p><p>Crafeed is part of Ikigai Chase.</p></div></section>'''
about+=f'<section class="wrap offices"><h2>Where the chai is.</h2><ul>{"".join(f"""<li><h3>{n}</h3><p>{a}</p>{f"<a class=more href={u} target=_blank rel=noopener>Open the map{arrow}</a>" if u else ""}</li>""" for n,a,u in OFFICES)}</ul></section>'
R={k:read(k) for k in POSTS+['privacy','terms']}
reading=top('Things worth reading.','From our blog. Best with something hot.')+f'<section class="wrap list posts">{"".join(f"""<a class="row" href="#{k}"><span class="n">{R[k][0]}</span><span class="t">{POST_NOTE[k]}</span>{arrow}</a>""" for k in POSTS)}</section>'
questions=top('Things people ask us over chai.')+f'<section class="wrap ask"><div>{ask(ASK)}</div></section><section class="wrap gloss"><h2>The three-letter words, explained.</h2><dl>{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a,b in GLOSSARY)}</dl></section>'
def paper(k,back=True): return view(k,R[k][0],f'<article class="wrap paper"><h1>{R[k][0]}</h1>{R[k][1]}{f"<p><a class=more href=#reading>More to read{arrow}</a></p>" if back else ""}</article>')
pages=view('home','Crafeed. You want sales, the ads are our problem',home)+view('work','Work',work)+''.join(story(i) for i in range(len(CASES)))+view('customers','Customers',customers)+view('services','Services',svc)+view('how','How we work',how)+view('about','About',about)+view('reading','Reading',reading)+''.join(paper(k) for k in POSTS)+view('questions','Questions',questions)+paper('privacy',False)+paper('terms',False)

contact=f'''<section class="contact" id="contact"><form class="wrap split" id="form" novalidate>
  <div class="cup"><div data-for="k-call">{M('chai','A glass of cutting chai. Press for a sip')}</div><div data-for="k-audit" hidden>{M('flame','A flame. Press to turn it up')}</div></div>
  <div><h2>Your turn. <span>What are you up for?</span></h2>
    <fieldset class="dial pick"><legend class="sr">What are you up for?</legend><label><input type="radio" name="kind" id="k-call" value="Chai and a chat" checked><span>Chai and a chat</span></label><label><input type="radio" name="kind" id="k-audit" value="Roast My Ads"><span>Roast my ads</span></label></fieldset>
    <p class="pitch" aria-live="polite" data-chai="Thirty minutes. Tell us what you sell and what's keeping you up. Ginger or elaichi, your call." data-roast="We hop on a call and take your ads apart, every hook and every format. It's on the house, because we love geeking out about this. Your ads may cry. You'll be fine.">Thirty minutes. Tell us what you sell and what's keeping you up. Ginger or elaichi, your call.</p>
    <p class="mad">Hi, I'm <input id="f-name" name="name" placeholder="your name" aria-label="Your name" autocomplete="name" required> and <span data-chai="I run" data-roast="my ads are at">I run</span> <input id="f-brand" name="brand" placeholder="your brand" aria-label="Your brand" autocomplete="organization">. We spend <select id="f-spend" name="spend" aria-label="Monthly ad spend"><option value="">a bit</option><option>under ₹5 lakh</option><option>₹5 to 20 lakh</option><option>₹20 lakh to 1 crore</option><option>over ₹1 crore</option></select> on ads a month. Write to me at <input id="f-email" name="email" type="email" placeholder="you@brand.com" aria-label="Your email" autocomplete="email" required>.</p>
    <div class="acts"><button class="btn" type="submit" data-chai="Let's grab chai" data-roast="Roast my ads">Let's grab chai</button><p class="msg" id="msg" role="status">We write back within one business day.</p></div>
  </div></form></section>'''
word=re.search(r'<g id="sol-word">(.*?)</g>',open('shopos.svg').read(),re.S).group(1)
brand='<img class="lt" src="img/logo.svg" alt="" width="1266" height="220"><img class="dk" src="img/logo-light.svg" alt="" width="1266" height="220">'
foot=f'''<footer><div class="wrap"><div class="end">{M('mark','The Crafeed mark. Press it')}<p class="huge">Let us create brands that will outlast us.</p></div>
  <div class="cols"><div><h3>Say hello</h3><p><a href="mailto:{MAIL}">{MAIL}</a><a href="tel:{TEL.replace(" ","")}">{TEL}</a></p></div>
  <div><h3>Look around</h3><p><a href="#work">Work</a><a href="#customers">Customers</a><a href="#services">Services</a><a href="#how">How we work</a></p></div>
  <div><h3>Read up</h3><p><a href="#about">About</a><a href="#reading">Reading</a><a href="#questions">Questions</a></p></div>
  <div><h3>Follow</h3><p><a href="https://www.instagram.com/crafeed/" target="_blank" rel="noopener">Instagram</a><a href="https://www.linkedin.com/company/crafeed/" target="_blank" rel="noopener">LinkedIn</a><a href="https://www.facebook.com/crafeed" target="_blank" rel="noopener">Facebook</a></p></div></div>
  <div class="base"><p>© 2026 Crafeed (Ikigai Chase)</p><p><a href="#privacy">Privacy policy</a><a href="#terms">Terms</a></p><a class="co" href="https://shopos.ai/" target="_blank" rel="noopener">A <svg viewBox="0 0 1118 212" role="img" aria-label="ShopOS">{word}</svg> company</a></div></div></footer>'''
icon=lambda p:f'<svg viewBox="0 0 24 24" aria-hidden="true">{p}</svg>'
head=f'''<header id="top"><div class="bar"><a class="brand" href="#home" aria-label="Crafeed, home">{brand}</a>
  <nav id="nav" aria-label="Main"><a href="#work">Work</a><a href="#customers">Customers</a><a href="#services">Services</a><a href="#how">How we work</a><a href="#about">About</a></nav>
  <div class="ends"><button class="ico" id="lamp" type="button" aria-pressed="false" aria-label="Dark mode">{icon('<path class="g" d="M12 3a6 6 0 0 0-3.600 10.800c.7.6 1.100 1.300 1.100 2.200h5c0-.9.4-1.600 1.100-2.200A6 6 0 0 0 12 3Z"/><path d="M10 19h4M10.800 21.500h2.400"/>')}</button><button class="ico" id="snd" type="button" aria-pressed="true" aria-label="Sound">{icon('<path class="g" d="M4 9.500v5h3.500L12 18.500v-13L7.500 9.500Z"/><path class="on" d="M15.500 9a4.200 4.200 0 0 1 0 6M18 6.500a7.800 7.800 0 0 1 0 11"/><path class="off" d="m16 9.500 5 5m0-5-5 5"/>')}</button><a class="btn small" href="#contact" data-pick="k-call">Let's grab chai</a><button class="ico" id="burger" type="button" aria-expanded="false" aria-controls="nav" aria-label="Menu">{icon('<path class="a" d="M4 8.500h16"/><path class="b" d="M4 15.500h16"/>')}</button></div></div></header>'''
out=f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Crafeed</title>
<meta name="claude:search" content="Crafeed website. A performance marketing agency for D2C brands that signs up for sales, run on frontier AI agents and some incredible humans. Everything is see-through: an ad you can look inside with a magnifying glass, down to its creative, strategy and sales layers, a ball machine, a clear computer with seven case studies, and every customer logo rebuilt as a clear plastic machine you can press. Light and dark. Chai and a chat, or Roast My Ads.">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="A performance marketing agency for D2C brands. You want sales, the ads are our problem. Frontier AI agents do the fast part, some incredible humans do the tasteful part."><meta name="theme-color" content="#faf9fb">
<meta property="og:title" content="Crafeed. You want sales. The ads are our problem."><meta property="og:type" content="website"><meta property="og:url" content="{LIVE}"><meta property="og:description" content="Every ad has layers. Come and look inside one."><meta property="og:image" content="{LIVE}img/share.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="img/mark.svg" type="image/svg+xml">
<script>{{let t;try{{t=localStorage.getItem('crafeed-lamp')}}catch{{}}document.documentElement.dataset.theme=t==='dark'?'dark':'light';document.documentElement.classList.add('js')}}</script>
<link rel="preload" href="fonts/gabarito.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="site.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{head}
<main id="main" tabindex="-1">
{pages}{contact}
</main>
{foot}
<script type="module" src="app.js"></script>
{open('hot.txt').read()}
</body>
</html>
'''
# every picture knows its shape before it arrives, so nothing below it moves
def shape(f):
    d=open('site/'+f,'rb').read(); k=d[12:16]
    if k==b'VP8X': return 1+int.from_bytes(d[24:27],'little'),1+int.from_bytes(d[27:30],'little')
    if k==b'VP8L': b=int.from_bytes(d[21:25],'little'); return (b&16383)+1,(b>>14&16383)+1
    return tuple(x&16383 for x in struct.unpack('<HH',d[26:30]))
def sized(m):
    t=m[0]; f=re.search(r'src="(img/[^"]+\.webp)"',t)
    if not f or ' height=' in t: return t
    w,h=shape(f[1]); return t[:-1]+f' width="{w}" height="{h}">'
out=re.sub(r'<img[^>]*>',sized,out)
shutil.rmtree('dist',ignore_errors=True); shutil.copytree('site','dist',ignore=shutil.ignore_patterns('sheets.json')); open('dist/index.html','w').write(out)
open('dist/machines/sheets.js','w').write('export default '+json.dumps(SHEETS,separators=(',',':'))+';\n')
n=sum(os.path.getsize(os.path.join(d,f)) for d,_,fs in os.walk('dist') for f in fs); print(f'built apps/web/dist: page {len(out)//1000} KB, everything {n/1e6:.1f} MB')
