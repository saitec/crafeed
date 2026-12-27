# Writes dist/: a copy of site/ plus index.html, made from words.py and reading/, so every number and every word lives in one place.
#   python3 apps/web/build.py      needs Python 3.12 or newer and nothing else
import json,html,os,shutil,re,struct,sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'.'); sys.dont_write_bytecode=True
from words import *
E=html.escape; SHEETS=json.load(open('site/machines/sheets.json'))
BIG={n:round((SHEETS[n]['cell'][0]+128)*(2 if n in 'feed play knight tag' else 1.5)) for n in 'feed play knight tag mac sorter calendar chai flame mark'.split()}
def M(n,label='',cls='',style='',attrs='',small=False,eager=False,wide=''):
    """a machine: a picture for the day and one for the night. The live canvas is added when somebody touches it (machine.js). With a label it is a button, without one it is part of the button round it. small: beside words"""
    s=SHEETS[n]; x0,y0,x1,y1=s['bounds']; W,H=s['cell'][0]+128,s['cell'][1]+128; w,h=x1-x0,y1-y0; tag='button' if label else 'span'; a=f'type="button" aria-label="{E(label)}"' if label else 'aria-hidden="true"'; i='.i' if small else ''
    half=f' srcset="machines/{n}.%s.m.webp {BIG[n]*5//8}w, machines/{n}.%s.webp {BIG[n]}w" sizes="{wide or "(max-width: 700px) 86vw, 40vw"}"' if n in BIG and not small else ''   # half as big for small screens
    im=lambda c,f,l:f'<img class="{c}" src="machines/{n}.{f}{i}.webp"{half and half%(f,f)} alt="" width="{W}" height="{H}" {l} decoding="async" draggable="false">'
    return f'<{tag} class="m {cls}" {a} data-m="{n}" {attrs} style="aspect-ratio:{w:g}/{h:g};{style}"><span style="width:{W/w*100:.2f}%;height:{H/h*100:.2f}%;left:{(-64-x0)/w*100:.2f}%;top:{(-64-y0)/h*100:.2f}%">{im("day","still","fetchpriority=high" if eager else "loading=lazy")}{im("dusk","dark","loading=lazy")}</span></{tag}>'
def bound(n): return SHEETS[n]['bounds']
def ratio(n): b=bound(n); return (b[2]-b[0])/(b[3]-b[1])
def logo(n,label='',cls='',small=False,attrs=''):
    """a customer: their own logo, moulded. Long words and square badges get about the same amount of plastic"""
    return M(n,label,'logo '+cls,f'--r:{min(1,(ratio(n)/4.2)**.5):.3f}',attrs,small)
B_=lambda t:re.sub(r'\*(.+?)\*',r'<b>\1</b>',t)   # *this* is the dark part of a grey line
pic=lambda f:f'img/{f if "_" in f else "ad_"+f}.webp'
C={c[0]:c for c in CASES}
def view(k,title,body,note=''): return f'<div class="view" data-view="{k}" data-title="{E(title)}"{"" if k=="home" else " hidden"}>{body}</div>\n'
def top(h,p='',extra=''): return f'<section class="top-of wrap"><h1>{B_(h)}</h1>{f"<p class=lede>{p}</p>" if p else ""}{extra}</section>'
def read(k):
    L=open(f'reading/{k}.md').read().strip().split('\n'); return L[0][2:],''.join(f'<h2>{E(l[3:],False)}</h2>' if l.startswith('## ') else f'<p>{E(l,False)}</p>' for l in L[1:])
def ask(items,first=True): return ''.join(f'<details{" open" if i==0 and first else ""}><summary>{q}<i aria-hidden="true"></i></summary><p>{a}</p></details>' for i,(q,a) in enumerate(items))
def quote(q,full=False): return f'<figure><blockquote>{"".join(f"<p>{E(t,False)}</p>" for t in (q[5] if full else [q[4]]))}</blockquote><figcaption><img src="img/p_{q[0]}.webp" alt="" width="240" height="240" loading="lazy"><span><b>{q[1]}</b>{q[2]}</span></figcaption></figure>'

# ---------------------------------------------------------------- home
SCR=SHEETS['mac']['at']['screen']; mb=bound('mac'); mw,mh=mb[2]-mb[0],mb[3]-mb[1]
shot=lambda f,alt,cls='':f'<span class="case {cls}"><img src="img/{f}.webp" alt="{E(alt)}" loading="lazy"></span>'
def reel(files,name,cls=''):
    """a clear case with more than one picture in it. Press, and the next one slides in"""
    im=''.join(f'<img {"src" if i==0 else "data-src"}="{pic(f)}" alt="{E(name)}, picture {i+1}" loading="lazy"{" class=on" if i==0 else ""}>' for i,f in enumerate(files)); return f'<button class="case reel {cls}" type="button" aria-label="{E(name)}. Show the next one">{im}</button>'
def proof(k,line): c=C[k]; return f'<a class="proof-line" href="#{k}"><b>{c[1]} {c[2]}</b><span>{NAMES[k]}. {line}</span></a>'
# like a post and it pays out: a real result, from a real customer. The first one is there before anybody presses
def paid(c,i): k,num,what=c[:3]; return f'<a href="#{k}"{" hidden" if i else ""}>{M(k,small=True,style=f"--w:{min(4.4,1.75*ratio(k)**.5):.2f}")}<span><b>{num}</b> {what}</span></a>'
fx0,fy0,fx1,fy1=bound('feed'); at=SHEETS['feed']['at']['roll']   # the wheel is the one part a finger can turn without the page scrolling along
ARROW='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h13M12.500 6l6 6-6 6"/></svg>'
hero=f"""<section class="hello wrap" id="hello">
  <h1><span class="line-of">{TOP[0]} </span><span class="line-of">{TOP[1]} </span><span class="sr">{', '.join(TOP[2][:-1])} and {TOP[2][-1]}</span><b class="types" id="types" aria-hidden="true" data-words="{' '.join(TOP[2])}">{TOP[2][0]}</b></h1>
  <div class="start"><p>{TOP[3]}</p>
    <form class="hi" id="hi" novalidate><div class="key grow"><button type="button" id="hi-open" aria-expanded="false" aria-controls="hi-mail">Grab some chai</button><input id="hi-mail" name="email" type="email" placeholder="you@brand.com" aria-label="Your email" autocomplete="email" required tabindex="-1"><button type="submit" id="hi-send" aria-label="Start chatting" tabindex="-1">{ARROW}</button></div>
      <p class="msg" id="hi-msg" role="status"></p></form>
    <div class="paid" id="paid" aria-live="polite">{''.join(paid(c,i) for i,c in enumerate(CASES))}</div></div>
  <div class="ad">{M('feed','A see-through phone with a feed inside. Press to like a post, use the left and right arrows for the next one',eager=True,wide='(max-width: 900px) 76vw, 36vw').replace('</button>',f'<i class="grab" style="left:{(at[0]-88-fx0)/(fx1-fx0)*100:.1f}%;top:{(at[1]-92-fy0)/(fy1-fy0)*100:.1f}%;width:{176/(fx1-fx0)*100:.1f}%;height:{184/(fy1-fy0)*100:.1f}%"></i></button>')}</div>
</section>"""
def part(k,n,t): x0,y0,x1,y1=bound(k); return f'<li class="part"><div class="stand">{M(k,n+". Press it, and it passes it on",style=f"--w:{x1-x0:g};--y:{y0:g}",wide="(max-width: 700px) 80vw, 30vw")}</div><h3>{n}</h3><p>{t}</p></li>'
layers=B_(f"""<section class="layers" id="layers">
  <div class="wrap"><h2>Strategy, creative and sales usually meet on the blame call. *Ours move together.*</h2></div>
  <div class="train" id="train" tabindex="-1"><div class="line"><div class="shaft" aria-hidden="true">{M('rail',attrs='data-still')}</div>
    <ol>{''.join(part(*p) for p in PARTS)}</ol><i class="bead" aria-hidden="true">{M('bead',attrs='data-still')}</i><i class="bead" aria-hidden="true">{M('bead',attrs='data-still')}</i></div></div>
</section>""")
two=lambda:f'<div class="two"><div><h3>The agents</h3><ul>{"".join(f"<li>{x}</li>" for x in AGENTS)}</ul></div><div><h3>The humans</h3><ul>{"".join(f"<li>{x}</li>" for x in HUMANS)}</ul></div></div>'
sorter=B_(f"""<section class="sort wrap" id="sort">
  <h2>Machines make plenty. *People pick.*</h2>
  <p class="big">Every ball is an ad. Most end up at the sides, and that's the plan. Nobody can guess the winner. We've tried, with confidence, and been wrong.</p>
  <div class="wide">{M('sorter','A machine full of balls. Press to pour more ads',wide='(max-width: 700px) 140vw, 80vw')}<div class="bins" aria-hidden="true"><span>Scrolled past</span><b>Sold</b><span>Scrolled past</span></div></div>
  {two()}
</section>""")
W=WAYS
def bet(f,name,fact,v,call): return f'<button class="bet" type="button" data-v="{v}" data-call="{E(call)}">{shot(f,name+", a Country Bean ad")}<img class="coin" src="img/coin.webp" alt="" width="108" height="108" loading="lazy"><b>{name}</b><span>{fact}</span></button>'
ways=B_(f"""<section class="way wrap" id="ways"><div class="words"><h2>{W['leak'][0]}</h2><div><p>{W['leak'][1]}</p>{proof('cosmix',W['leak'][3])}</div></div>{reel(C['cosmix'][7],'Cosmix ads')}</section>
<section class="bets wrap" id="score"><div class="words"><h2>{W['score'][0]}</h2><p>{W['score'][1]}</p></div>
  <div class="game"><p class="big">Your turn. Two coffee ads from Country Bean, and *one coin*. Press the ad that should get it.</p>
    <div class="pair">{bet('ad_w3','Dramatic Coffee','Lowest cost per sale of the fortnight, ₹272.','feed',"Same call we made. *It sells, so it gets more money.* The other one gets a new hook.")}{bet('ad_g7','Tiramisu Glass','Convert score of 61, the weakest of the four.','fix',"Brave. We gave it to Dramatic Coffee. *This one doesn't get money, it gets a new hook.*")}</div>
    <p class="call" aria-live="polite">Go on. It's not your money.</p></div>
  {proof('countrybean','More jars out the door.')}</section>
<section class="way wrap" id="monday">{M('calendar','A desk calendar in clear plastic. Press to turn the page','toy')}<div class="words"><h2>{W['monday'][0]}</h2><div><p>{W['monday'][1]}</p><dl>{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a,b in MONDAY)}</dl></div></div></section>
<section class="way wrap" id="second"><div class="words"><h2>{W['second'][0]}</h2><div><p>{W['second'][1]}</p>{proof('myavni',W['second'][3])}</div></div>{reel(['b_myavni','a1'],'My Avni')}</section>""")
low=lambda n:n if n in ('Amazon','Shopify') else n[0].lower()+n[1:]
def tool(i): k,n,s,l,p=DO[i]; return f'<button class="tool" type="button" aria-pressed="{"true" if i==0 else "false"}">{M(k,small=True)}<span>{low(n)}</span></button>'
services=B_(f"""<section class="do wrap" id="do">
  <h2>We do *all of this*.</h2><div class="tools">{''.join(tool(i) for i in range(len(DO)))}</div>
  <div class="tell" aria-live="polite">{''.join(f'<p class="big"{" hidden" if i else ""}>{s} <a href="#services" data-to="do-{k}">More on {low(n)}</a></p>' for i,(k,n,s,*_) in enumerate(DO))}</div>
</section>""")
def slide(c,i): k,num,what,tr,did,got,u,im,line,col=c; f=pic(im[0] if k=="petsy" else "b_"+k); return f'<div class="slide"{" hidden" if i else ""}><img {"data-src" if i else "src"}="{f}" alt="From {E(NAMES[k])}" loading="lazy"><div><strong>{num}</strong><em>{what}</em></div></div>'
results=B_(f"""<section class="proof wrap" id="proof">
  <h2>That outcome we keep going on about, *with receipts*. Press the computer.</h2>
  <div class="mac">{M('mac','See-through computer. Press for the next story')}<div class="screen" style="left:{(SCR[0]-mb[0])/mw*100:.2f}%;top:{(SCR[1]-mb[1])/mh*100:.2f}%;width:{(SCR[2]-SCR[0])/mw*100:.2f}%;height:{(SCR[3]-SCR[1])/mh*100:.2f}%">{''.join(slide(c,i) for i,c in enumerate(CASES))}</div></div>
  <div class="story"><div class="pick" role="group" aria-label="Pick a brand">{''.join(f'<button type="button" aria-pressed="{"false" if i else "true"}">{NAMES[c[0]]}</button>' for i,c in enumerate(CASES))}</div>
  <div class="tell" aria-live="polite">{''.join(f'<div{" hidden" if i else ""}><p class="big">{tr}</p><p class="big"><b>{got}{" "+line if k in ("cosmix","necesera") else ""}</b></p><a href="#{k}">See what we did</a></div>' for i,(k,num,what,tr,did,got,u,im,line,col) in enumerate(CASES))}</div></div>
  <p class="sum">*5.2×* average ROAS, on *$30M+* of ad spend, for *120+* D2C brands in food, beauty, fashion and wellness. Powered by *7K+* cups of chai.</p>
</section>""")
founders=f"""<section class="founders wrap" id="words"><h2>Don't take it <b>from us</b>.</h2>
  <div class="pick" role="group" aria-label="Pick a founder">{''.join(f'<button type="button" aria-pressed="{"false" if i else "true"}">{q[2]}</button>' for i,q in enumerate(QUOTES))}</div>
  <div class="talk" aria-live="polite">{''.join(f'<div{" hidden" if i else ""}>{quote(q)}</div>' for i,q in enumerate(QUOTES))}</div><a href="#customers">Read them in full</a></section>"""
table=B_(f"""<section class="box wrap" id="shelf"><h2>You've probably got one of these at home. They're all on one table. *Throw them.*</h2>
  <div class="table" id="table">{''.join(f'<div class="spot">{logo(k,E(NAMES[k])+". Press it, or throw it","loose")}</div>' for k in WALL)}</div>
  <p class="after">And ninety-odd more. We ran out of plastic. <button class="quiet" type="button" id="tidy">Put them back</button></p></section>""")
home=hero+layers+sorter+ways+services+results+founders+table+f'<section class="ask wrap"><h2>Things people ask us <b>over chai</b>.</h2><div>{ask(ASK[:4])}<a class="more" href="#questions">All of them</a></div></section>'

# ---------------------------------------------------------------- the other pages
work=top('Now the *long version*.','What was broken, what we did about it, and what happened next.')+f'<section class="wrap list">{"".join(f"""<div class="row">{logo(k,f"{NAMES[k]} logo. Press it")}<a href="#{k}"><strong>{num}</strong> <b>{what}</b><span>{tr}</span></a></div>""" for k,num,what,tr,did,got,u,im,line,col in CASES)}</section>'
work+=B_(f'<section class="wrap kept"><h2>Very different brands. *The same things kept working.*</h2><ul>{"".join(f"""<li><h3>{h}</h3><p>{t}</p><p class="who">{", ".join(f"<a href=#{w}>{NAMES[w]}</a>" for w in who)}</p></li>""" for h,t,who in KEPT)}</ul></section>')
work+=B_(f"""<section class="wrap ads" id="ads"><h2>*The ads themselves.* Real work for real brands.</h2><div class="pick" role="group" aria-label="Filter by brand">{"".join(f'<button type="button" aria-pressed="{"false" if i else "true"}" data-brand="{E(b)}">{b}</button>' for i,b in enumerate(["All of them","Country Bean","Cosmix","NeceSera","Everyone else"]))}</div><ul class="grid">{"".join(f'<li data-of="{E(b)}"><span class="case"><img src="{pic(a)}" alt="{E(b)} ad: {E(n)}" loading="lazy"></span><p><b>{b}</b> {n}{f"<small>for {w}</small>" if w else ""}</p></li>' for a,b,n,w in ADS)}</ul></section>""")
def story(i):
    k,num,what,tr,did,got,u,im,line,col=CASES[i]; nx=CASES[(i+1)%len(CASES)]; q=next((q for q in QUOTES if q[3]==k),None); more=im+([f"b_{k}_b"] if os.path.exists(f"site/img/b_{k}_b.webp") else [])
    return view(k,f'{NAMES[k]}, {num} {what}',f"""<article class="tale">
<section class="wrap lead"><div><h1><b>{num}</b> {what}</h1>{logo(k,f'{NAMES[k]} logo. Press it')}</div>{shot("b_"+k,"A product from "+NAMES[k]) if k!="petsy" else shot("ad_"+im[0],"A Petsy ad")}</section>
<section class="wrap was"><div><h2>What was <b>wrong</b></h2><p class="big">{tr}</p></div><div><h2>What <b>we did</b></h2><ol>{"".join(f"<li>{d}</li>" for d in did)}</ol></div></section>
<section class="wrap pics n{len(more)}">{"".join(f'<span class="case"><img src="{pic(a)}" alt="{E(NAMES[k])} creative" loading="lazy"></span>' for a in more)}{"" if k=="petsy" else f"<p class=src>Product photos from {NAMES[k]}, ads from us.</p>"}</section>
<section class="wrap then"><h2 class="huge"><b>{got}</b></h2>{quote(q) if q else ""}<p><a href="{B}/{u}" target="_blank" rel="noopener">The same story on crafeed.com</a></p></section>
<section class="wrap next"><h2><a href="#{nx[0]}">Next, {NAMES[nx[0]]}. <b>{nx[1]} {nx[2]}</b></a></h2></section></article>""")
customers=top('Founders, *uncut*.','Their words, not ours. We only fixed the lighting.')+f'<section class="wrap full">{"".join(quote(q,True) for q in QUOTES)}</section>'
customers+=f'<section class="wrap kept"><h2>What <b>keeps coming up</b>.</h2><ul>{"".join(f"""<li><h3>{h}</h3>{"".join(f"<blockquote>“{q}”<cite>{c}</cite></blockquote>" for q,c in qs)}</li>""" for h,qs in AGAIN)}</ul></section>'
customers+=B_(f'<section class="wrap aisles"><h2>You probably have *some of these at home*. Here they are, sorted by where you\'d look for them.</h2>{"".join(f"""<div class="aisle"><h3>{h}</h3><div class="logos">{"".join(logo(k,E(NAMES[k])+". Press it") for k in ks)}</div></div>""" for h,ks in AISLE)}</section>')
shelf=[k for k in SHELF if os.path.exists(f'site/img/b_{k}.webp')]
customers+=B_(f'<section class="wrap stock"><h2>*The actual products.* We had to try them all. For work.</h2><ul class="grid">{"".join(f"""<li><span class="case"><img src="img/b_{k}.webp" alt="A product from {E(NAMES[k])}" loading="lazy"></span><p><b>{NAMES[k]}</b></p></li>""" for k in shelf)}</ul><p class="src">Photos from the brands themselves.</p></section>')
svc=top('*How you get there*, all under one roof.','One team for all of it, so nobody gets to say "that\'s the other agency".')+''.join(f"""<section class="wrap svc{" flip" if i%2 else ""}" id="do-{k}">{M(k,f"{n}. Press it",'toy')}<div><h2><b>{n}</b></h2><p class="big">{s}</p><p>{l}</p><ul>{"".join(f"<li>{x}</li>" for x in p)}</ul></div></section>""" for i,(k,n,s,l,p) in enumerate(DO))
how=top('Ads go in. *Sales come out.*',"That's the whole company, and it's also our logo: one long feed, folded once. This page is about what happens at the fold.",M("mark","The Crafeed mark. Press to unfold it",'toy'))
how+=f'<section class="wrap kept"><h2>What we\'re <b>trying to do</b>.</h2><ul>{"".join(f"<li><h3>{h}</h3><p>{t}</p></li>" for h,t in AIM)}</ul></section>'
how+=B_(f'<section class="wrap life"><h2>*How an ad grows up.* Most of them don\'t make it. That\'s the plan.</h2><ol>{"".join(f"""<li>{M(m,f"{h}. Press it")}<h3>{h}</h3><p>{t}</p></li>""" for h,t,m in LIFE)}</ol></section>')
how+=B_(f'<section class="wrap"><h2>*Who does what.* The agents never sleep. The humans have opinions.</h2>{two()}</section>')
about=top('We are *Crafeed*.','We are disruptors. We are innovators. We are creators. We are executors. Mostly, we are on our second chai.')+f"""<section class="wrap way us"><div class="words"><h2>Marketing isn't only about the things you sell. <b>It's about the stories you tell.</b></h2><p>Plenty of agencies will send you ads. We're the only one that signs up for what they sell. We look after your business as if it were ours, and we get a bit obsessive about it.</p><p>We marry creative ideas with strategy that can show its working. We've done it for online shops, and for banks and insurance, which is a lot harder to make funny.</p><p>Crafeed is part of Ikigai Chase.</p></div><span class="case"><img src="img/team.webp" alt="Three people from the Crafeed team taking a selfie at the office" width="511" height="642" loading="lazy"></span></section>"""
about+=f'<section class="wrap offices"><h2>Where <b>the chai</b> is.</h2><ul>{"".join(f"""<li><h3>{n}</h3><p>{a}</p>{f"<a href={u} target=_blank rel=noopener>Open the map</a>" if u else ""}</li>""" for n,a,u in OFFICES)}</ul></section>'
R={k:read(k) for k in POSTS+['privacy','terms']}
reading=top('Things *worth reading*.','From our blog. Best with something hot.')+f'<section class="wrap list posts">{"".join(f"""<div class="row"><a href="#{k}"><b>{R[k][0]}</b><span>{POST_NOTE[k]}</span></a></div>""" for k in POSTS)}</section>'
questions=top('Things people ask us *over chai*.')+f'<section class="wrap ask one"><div>{ask(ASK)}</div></section><section class="wrap gloss"><h2>The three-letter words, <b>explained</b>.</h2><dl>{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a,b in GLOSSARY)}</dl></section>'
def paper(k,back=True): return view(k,R[k][0],f'<article class="wrap paper"><h1><b>{R[k][0]}</b></h1>{R[k][1]}{f"<p><a href=#reading>More to read</a></p>" if back else ""}</article>')
pages=view('home','Crafeed. Performance ads',home)+view('work','Work',work)+''.join(story(i) for i in range(len(CASES)))+view('customers','Customers',customers)+view('services','Services',svc)+view('how','How we work',how)+view('about','About',about)+view('reading','Reading',reading)+''.join(paper(k) for k in POSTS)+view('questions','Questions',questions)+paper('privacy',False)+paper('terms',False)

contact=f"""<section class="contact wrap" id="contact"><form id="form" novalidate>
  <div class="cup"><div data-for="k-call">{M('chai','A glass of cutting chai. Press for a sip')}</div><div data-for="k-audit" hidden>{M('flame','A flame. Press to turn it up')}</div></div>
  <div><h2><b>Your turn.</b> What are you up for?</h2>
    <fieldset class="pick"><legend class="sr">What are you up for?</legend><label><input type="radio" name="kind" id="k-call" value="Chai and a chat" checked><span>Chai and a chat</span></label><label><input type="radio" name="kind" id="k-audit" value="Roast My Ads"><span>Roast my ads</span></label></fieldset>
    <p class="pitch" aria-live="polite" data-chai="Thirty minutes. Tell us what you sell and what's keeping you up. Ginger or elaichi, your call." data-roast="We hop on a call and take your ads apart, every hook and every format. It's on the house, because we love geeking out about this. Your ads may cry. You'll be fine.">Thirty minutes. Tell us what you sell and what's keeping you up. Ginger or elaichi, your call.</p>
    <p class="mad">Hi, I'm <input id="f-name" name="name" placeholder="your name" aria-label="Your name" autocomplete="name" required> and <span data-chai="I run" data-roast="my ads are at">I run</span> <input id="f-brand" name="brand" placeholder="your brand" aria-label="Your brand" autocomplete="organization">. We spend <select id="f-spend" name="spend" aria-label="Monthly ad spend"><option value="">a bit</option><option>under ₹5 lakh</option><option>₹5 to 20 lakh</option><option>₹20 lakh to 1 crore</option><option>over ₹1 crore</option></select> on ads a month. Write to me at <input id="f-email" name="email" type="email" placeholder="you@brand.com" aria-label="Your email" autocomplete="email" required>.</p>
    <div class="acts"><button class="key" type="submit" data-chai="Let's grab chai" data-roast="Roast my ads">Let's grab chai</button><p class="msg" id="msg" role="status">We write back within one business day.</p></div>
  </div></form></section>"""
word=re.search(r'<g id="sol-word">(.*?)</g>',open('shopos.svg').read(),re.S).group(1)
brand='<img class="lt" src="img/logo.svg" alt="" width="1266" height="220"><img class="dk" src="img/logo-light.svg" alt="" width="1266" height="220">'
foot=f'''<footer class="wrap"><p class="huge">Let us create brands that will <b>outlast us</b>.</p>
  <div class="cols"><p><a href="mailto:{MAIL}">{MAIL}</a><a href="tel:{TEL.replace(" ","")}">{TEL}</a></p>
  <p><a href="#work">Work</a><a href="#customers">Customers</a><a href="#services">Services</a><a href="#how">How we work</a></p>
  <p><a href="#about">About</a><a href="#reading">Reading</a><a href="#questions">Questions</a></p>
  <p><a href="https://www.instagram.com/crafeed/" target="_blank" rel="noopener">Instagram</a><a href="https://www.linkedin.com/company/crafeed/" target="_blank" rel="noopener">LinkedIn</a><a href="https://www.facebook.com/crafeed" target="_blank" rel="noopener">Facebook</a></p></div>
  <div class="base"><p>© 2026 Crafeed (Ikigai Chase)</p><p><a href="#privacy">Privacy policy</a><a href="#terms">Terms</a></p><a class="co" href="https://shopos.ai/" target="_blank" rel="noopener">A <svg viewBox="0 0 1118 212" role="img" aria-label="ShopOS">{word}</svg> company</a></div></footer>'''
icon=lambda p:f'<svg viewBox="0 0 24 24" aria-hidden="true">{p}</svg>'
head=f'''<header id="top"><div class="bar"><a class="brand" href="#home" aria-label="Crafeed, home">{brand}</a>
  <nav id="nav" aria-label="Main"><a href="#work">Work</a><a href="#customers">Customers</a><a href="#services">Services</a><a href="#how">How we work</a><a href="#about">About</a></nav>
  <div class="ends"><button id="lights" type="button" aria-pressed="true" aria-label="Lights and sound" title="Lights and sound">{icon('<circle cx="12" cy="12" r="8.250"/><path d="M12 3.750a8.250 8.250 0 0 1 0 16.500z"/>')}</button><a class="key small" id="up" href="#contact" data-pick="k-call">Let's grab chai</a><button class="ico" id="burger" type="button" aria-expanded="false" aria-controls="nav" aria-label="Menu">{icon('<path class="a" d="M4 8.500h16"/><path class="b" d="M4 15.500h16"/>')}</button></div></div></header>'''
out=f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Crafeed</title>
<meta name="claude:search" content="Crafeed website. A performance marketing agency for D2C brands that signs up for sales, run on frontier AI agents and some incredible humans. Everything is see-through: a hollow gray phone with a feed you can roll, like and save, a play button, a chess knight and a price tag on one steel shaft, a ball machine, a clear computer with seven case studies, and every customer logo rebuilt as a clear plastic machine you can press. Light and dark. Chai and a chat, or Roast My Ads.">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Performance ads for D2C brands. We set up the system, own the outcome, get it done. Frontier AI agents do the fast part, some incredible humans do the tasteful part."><meta name="theme-color" content="#faf9fb">
<meta property="og:title" content="Crafeed. Performance ads."><meta property="og:type" content="website"><meta property="og:url" content="{LIVE}"><meta property="og:description" content="Go on, like something."><meta property="og:image" content="{LIVE}img/share.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="img/mark.svg" type="image/svg+xml">
<script>let t;try{{t=localStorage.getItem('crafeed-lights')}}catch{{}}document.documentElement.dataset.theme=(t?t==='off':matchMedia('(prefers-color-scheme: dark)').matches)?'dark':'light';document.documentElement.classList.add('js','wait')</script>
<link rel="preload" href="fonts/inter-tight.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="site.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{head}
<div id="veil" aria-hidden="true"><i class="tint"></i><i class="sheet"></i><div class="ride"><img src="machines/mark.still.i.webp" alt="" width="64" height="64"><i></i></div></div>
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
