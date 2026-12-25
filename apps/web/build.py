# Writes dist/: a copy of site/ plus index.html, made from the data below, so every number and every word lives in one place.
#   python3 apps/web/build.py      needs Python 3.12 or newer and nothing else
import json,html,os,shutil
os.chdir(os.path.dirname(os.path.abspath(__file__)))
E=html.escape
B='https://crafeed.com'
LIVE='https://saitec.github.io/crafeed/' # where this build is published, for the picture people see when they share it
def gold(n): return f'<button class="gp gp{n}" type="button" data-gold="{n}" aria-label="A golden petal"><img src="img/petal_gold.webp" alt="" width="160" height="160"></button>'
# founders, in their own words (crafeed.com, trimmed for length only)
Q=[('apurv','Apurv Agarwal','My Avni','butter',"We've been working with Crafeed for almost a year now, and the results have been fantastic. Our growth has more than tripled, and their team handles everything so smoothly that we can fully focus on scaling our core operations."),
('drishti','Drishti Singhal','Perfora','coral',"I have not met a team that hustles as hard as you guys and it's been an amazing journey building & scaling this brand with you guys. You are in the truest sense a part of this journey as much as any of us."),
('manas','Manas Seth','Gudhgrams','white',"It never felt like a typical client-agency setup. They really got into the weeds with us, treated Gudhgrams like their own, and have stayed hands-on through every challenge."),
('shah','Sinal Shah','Petsy','pink',"This was the best decision we have made… No thing is too big or too small to ask from the team. They have supported us right through the first COVID lockdown through the waves of uncertainty…"),
('shruti','Shruti','RangSutra','magenta',"Partnering with Crafeed allowed us to double down on what we do best, production and product innovation, while they handled our ads like pros. Their support and results have been consistently impressive."),
('misal','Apurv Misal','Phool','lilac',"What stands out is the team's focus on reinventing and applying strategies with utmost sincerity to deliver results… they are always accessible and take ownership of whatever they sign up for.")]
LOGOS=[('perfora','Perfora'),('phool','Phool'),('sleepyowl','Sleepy Owl Coffee'),('juicychemistry','Juicy Chemistry'),('beco','Beco'),('petsy','Petsy'),('wellversed','Wellversed'),('starstuck','StarStruck by Sunny Leone'),('knya','Knya'),('vsmani','VS Mani & Co'),('ketofy','Ketofy'),('raisinglobal','Raisin'),('dekorcompany','Dekor Company'),('animall','Animall'),('mcleodrussel','McLeod Russel'),('heelium','Heelium'),('newtonschool','Newton School'),('sfhealth','SF Health Tech'),('polkapop','Polka Pop'),('tuna','Tuna')]
# every logo we have a file for, in black: file, name, how wide it sits in its cell
WALL=[('knya', 'Knya', 0.849), ('perfora', 'Perfora', 0.704), ('phool', 'Phool', 0.691), ('sleepyowl', 'Sleepy Owl Coffee', 0.641), ('juicychemistry', 'Juicy Chemistry', 0.813), ('beco', 'Beco', 0.822), ('petsy', 'Petsy', 0.624), ('countrybean', 'Country Bean', 1), ('necesera', 'NeceSera', 0.809), ('wellversed', 'Wellversed', 0.739), ('dressfolk', 'Dressfolk', 1), ('starstuck', 'StarStruck by Sunny Leone', 0.921), ('vsmani', 'VS Mani & Co', 0.394), ('chaika', 'Chaika', 0.857), ('ketofy', 'Ketofy', 0.687), ('polkapop', 'Polka Pop', 0.463), ('tuna', 'Tuna', 0.913), ('raisinglobal', 'Raisin', 0.841), ('dekorcompany', 'Dekor Company', 0.518), ('gudhgrams', 'Gudhgrams', 0.677), ('parvati', 'Parvati', 0.804), ('heelium', 'Heelium', 0.492), ('animall', 'Animall', 0.857), ('mcleodrussel', 'McLeod Russel', 0.515), ('newtonschool', 'Newton School', 1), ('sfhealth', 'SF Health Tech', 0.719)]; WALL[3:3]=[('cosmix','Cosmix',.86),('oddgiraffe','Odd Giraffe',.80)]; WALL[12:12]=[('myavni','Avni Wellness',.46)]; LGF=lambda k: k+('.webp' if k in ('oddgiraffe','myavni') else '.svg')
SIDE=dict(cosmix='ad_g2,ad_x1',necesera='ad_w4,ad_g4',dressfolk='',countrybean='ad_c5,ad_c4',oddgiraffe='',myavni='',petsy='')
# brand key, number, what it is, the trouble, what we did, what happened, crafeed.com page, picture, creative
CASES=[('cosmix','Cosmix','7x','Shopify revenue','A product people wanted, and paid ads that had stopped growing.',['Went through the whole funnel, from first ad to checkout, and wrote down everything that leaked.','Rebuilt Meta and Google from zero, with tighter audiences.','Mixed UGC that stops your thumb with hooks that teach you something.','Fixed what happens after the first order, so people came back.'],'7x Shopify revenue within months. A sharp drop in CAC.','case-study-cosmix/','lilac','#5146c4','#fff',['x2','g2','w1','x1']),
('necesera','NeceSera','2x','revenue, at a lower CPA','Lovely loungewear. CPAs going up. Meta going nowhere.',['Rebuilt the ad account and the audiences.','Tested new creative constantly: editorial, founder videos and UGC.','Gave every stage of the funnel its own ad.','Made the landing page feel like it was made for you.'],'Revenue doubled in a few months. CPAs came down with it.','case-study-necesera/','pink','#ffb9d2','#3d0d2a',['n1','w4','g4','g6']),
('dressfolk','Dressfolk','3x','ROAS in festive campaigns','Festive season is when everyone sells sarees. Loudly.',['Split Meta and Google by how people shop in festive months.','Launched limited collections around Diwali and Karwa Chauth.','Made carousel lookbooks, reels and UGC shot in festive settings.','Followed up with people who looked twice.'],'3x ROAS through the festive months, and more first-time buyers.','case-study-dressfolk/','coral','#ff7a54','#3a0f14',['w_dressfolk']),
('countrybean','Country Bean','124%','growth in units sold','Flavoured coffee in a country that runs on chai. We took it personally.',['Built the funnel stage by stage and patched the leaks at each one.','Refreshed creative on a schedule, before anyone got bored.','Pushed cross-sells, because one jar gets lonely.','Brought more customers back for a refill.'],'124% more units sold, and a better conversion rate.','case-study-country-bean/','butter','#ffc629','#3a2204',['c2','c5','c4','g3']),
('oddgiraffe','Odd Giraffe','120%','revenue growth','Great design that needed to sell as well as it looked.',['Built a new bank of ads as playful as the stationery.','Filmed ASMR unboxings and colour-pop flatlays.','Wrote funny copy about planning your life and failing.','Scaled the winners and went after new audiences.'],'Revenue up 120%, more returning customers, CAC in check.','case-study-odd/','magenta','#c9156f','#fff',['w_odd']),
('myavni','My Avni','40%','boost in retention','More people were finding them. Next job: getting them to stay.',['Made ads that explain instead of shout.','Talked about real pain points in menstrual wellness, plainly.','Set up emails that know if you are new, loyal or drifting.','Ran remarketing for each of them, separately.'],'Retention up 40%, and customers worth more over time.','case-study-myavni/','white','#fff6e6','#0e1440',['ad_a1']),
('petsy','Petsy','Lower','CAC, bigger pack','A crowded pet market, and every bidder wants the same dog.',['Went after first-time pet parents, breed communities and repeat buyers.','Gave the best sellers their own campaigns: supplements, grooming, treats.','Made ads from real pet-parent moments.','Nudged people just as the food was about to run out.'],'Lower CAC, better ROAS, and a lot more repeat pet parents.','case-study-petsy-new/','coral','#e5332a','#fff',['ad_p1'])]
# every piece of creative: file, brand, what it is, the frame it is shown in, who it was made for
ADS=[('g2','Cosmix','Hydration Mix','feed','the always-active'),('c7','Country Bean','Iced, on the floor','tall',''),('w3','Country Bean','Dramatic Coffee','reel',''),('x2','Cosmix','Mango, limited edition','square',''),('p1','Petsy','The good boy billboard','board',''),('w4','NeceSera',"I'd wear this set anywhere",'square',''),('c1','Country Bean','With The Spicery','tall',''),('w2','Perfora','Mango Bite toothpaste','feed',''),('g6','NeceSera','Creator, on yoga','reel','the comfort-first dresser'),('d1','Dressfolk','Festive silk','square',''),('c4','Country Bean',"Valentine's Day",'feed',''),('g5','Country Bean','Caramel recipe','reel','the recipe saver'),('n1','NeceSera','The blue set','tall',''),('w1','Cosmix','Yeast Protein','feed','the clean protein seeker'),('c5','Country Bean','Dripping, on purpose','square',''),('o1','Odd Giraffe','The yellow one','feed',''),('g1','Country Bean','Indulgent Coffee','reel','the café-at-home fan'),('c3','Country Bean','Iced, in the sun','tall',''),('a1','My Avni','Make your own pack','square',''),('g4','NeceSera','Nessies Skinwear','feed','the quiet premium'),('c6','Country Bean','Roses and a donut','square',''),('g3','Country Bean','Mocha Frappe','reel','the café-at-home fan'),('x1','Cosmix','Plant protein','square',''),('c8','Country Bean','Breakfast tray','feed',''),('g7','Country Bean','Tiramisu Glass','reel','the recipe saver'),('c2','Country Bean','Pour slowly','square','')]
DO=[('Paid ads','Meta, Google, LinkedIn, Amazon, TikTok. We plan them, run them and wake up at 3am about them, so you can sleep.','white','g2'),('Creative','Hooks, stills, reels, UGC. A lot of it, because the one you were sure about never wins.','pink','c4'),('Amazon','Listings, A+ pages, sponsored ads, search. We accept full blame for the pile of boxes at your customer\'s door.','butter','c1'),('Quick commerce','Blinkit, Zepto, Instamart. So they find you between the milk and the maggi.','coral','c7'),('Email and SMS','Welcome flows, loyalty, winbacks. For people who loved you once and then went a bit quiet.','lilac','a1'),('Shopify','Themes, landing pages, checkout. So a good ad never dies on a slow page.','magenta','o1')]
AIM=[('Get you off Ads Manager.',"You started a brand, not a relationship with a dashboard. We'd like that tab closed by lunch and forgotten by dinner."),
('Make more ads than any sane person would.',"Nobody can guess the winner. We've tried, with confidence, and been wrong. So we make lots, for different people, all the time."),
('Let the good ones pay for everything.',"Clicks are nice. Orders are nicer. We judge an ad by what it sold, and whether that person came back for more.")]
LIFE=[('Seed','We read your reviews, your numbers and what your customers actually say. The best headline is usually in a two-star review.','<i class="sd"></i>'),
('Sprout','Hooks, stills, reels, UGC. Lots of them, each for one kind of person. Some are weird. We like those.','<img src="img/bud.webp" alt="" loading="lazy">'),
('Race','Every ad gets a small budget and a fair chance. The agents watch all of them, all night, without coffee.','<img src="img/d_white.webp" alt="" loading="lazy"><img src="img/d_pink.webp" alt="" loading="lazy"><img src="img/d_butter.webp" alt="" loading="lazy">'),
('Bloom','The ones that sell get more money and a few cousins that look suspiciously like them.','<img src="img/d_magenta.webp" alt="" loading="lazy">'),
('Compost','Every ad gets tired. We retire it before your customers do, and what it taught us feeds the next one.','<img src="img/petal0.webp" alt="" loading="lazy"><img src="img/petal1.webp" alt="" loading="lazy"><img src="img/petal3.webp" alt="" loading="lazy">')]
ASK=[('Do I have to know what ROAS means?',"No. But it's how much you get back for every rupee you put into ads. There, now you know, and you can use it at weddings."),
('What do the agents really do?',"The bits that would make a person cry. Trying every hook against every audience, sorting what worked and why, and noticing at 4am that an ad is getting tired."),
('So who do I talk to?',"Humans. They decide what to make, what to kill and what to say to you on Monday. You will not be chatting with a bot unless you ask for one."),
('Where do you run ads?',"Meta, Google, LinkedIn, Amazon and TikTok. We also look after Blinkit, Zepto and Instamart, email and SMS, and your Shopify store, because a good ad needs somewhere nice to land."),
('Is Roast My Ads really free?',"Yes. We hop on a call and take your ads apart. You leave with notes, we leave happy. We just love geeking out about this."),
('Where are you?',"Pune, Bangalore and Dubai. The chai is best in Pune. Bangalore disagrees.")]
KEPT=[('Real people did the selling.','Creators, founders, unboxings, someone\'s actual dog. People trust people.',['cosmix','necesera','dressfolk','oddgiraffe','petsy']),
('We kept talking after the first order.','The second order is the one that pays for the chai.',['cosmix','countrybean','myavni','petsy']),
('Different ads for different moments.','Someone who just met you and someone with you in their cart should not see the same thing.',['necesera','countrybean','myavni','dressfolk']),
('Fresh ones, before anyone got bored.','You are tired of your ad after a week. Your customers are not far behind.',['countrybean','necesera','oddgiraffe'])]
WORDS=[('ROAS','What you get back for every 1 you put into ads. Ours averages 5.2. We mention it at parties.'),('CAC','What it costs to win one new customer. Lower is better. It is golf, basically.'),('CPA','What it costs to get one order. CAC\'s impatient cousin.'),('LTV','What one customer is worth before they forget you. The job is to not be forgotten.'),('UGC','A real person, a phone and your product. Often beats the shoot with the smoke machine.')]
FULL={'drishti':"Thank you Raghav, Imran and the entire team of Crafeed that works on helping us build Perfora. I have not met a team that hustles as hard as you guys and it's been an amazing journey building & scaling this brand with you guys. You are in the truest sense a part of this journey as much as any of us. Thank you for being with us in helping us build the most loved oral care brand. To many more beautiful milestones ahead.",
'misal':"PHOOL has been working with Crafeed for over a year now in driving the digital growth of the brand. What stands out is the team's focus on reinventing and applying strategies with utmost sincerity to deliver results. The team has proactively suggested changes and stepped up in times of need. Furthermore, they are always accessible and take ownership of the whatever they sign up for. The engagement has been one characterized by incremental growth filled with insights from the Crafeed team.",
'shah':"Crafeed team is genuine and gave us the vibe of positivity and fresh energy. … We didn't even feel the need to consider any other providers and moved all our accounts to Crafeed. This was the best decision we have made - our account is handled with professionalism, expertise and a team of experts who are proactive. No thing is too big or too small to ask from the team. They have supported us right through the first COVID lockdown through the waves of uncertainty and have continued helping us navigate through the digital marketing world.",
'apurv':"We've been working with Crafeed for almost a year now, and the results have been fantastic. Our growth has more than tripled, and their team handles everything so smoothly that we can fully focus on scaling our core operations. Highly recommend them!"}
AGAIN=[('They show up.',[('they are always accessible','Phool'),('No thing is too big or too small to ask','Petsy')]),('They care like it\'s theirs.',[('treated Gudhgrams like their own','Gudhgrams'),('a part of this journey as much as any of us','Perfora')]),('We got our time back.',[('we can fully focus on scaling our core operations','My Avni'),('double down on what we do best','RangSutra')])]
AISLE=[('Kitchen',['sleepyowl','vsmani','mcleodrussel','polkapop','ketofy','wellversed']),('Bathroom shelf',['perfora','juicychemistry','starstuck']),('Wardrobe',['knya','raisinglobal','heelium']),('Around the house',['phool','beco','dekorcompany','petsy']),('Harder to shelve',['animall','newtonschool','sfhealth','tuna'])]
def by7(who): return ''.join(f'<i{" class=on" if c[0] in who else " aria-hidden=true"} style="--paper:{c[9]};--on:{c[10]}">{c[1]}</i>' for c in CASES)
LN=dict(LOGOS); assert sorted(sum((k for _,k in AISLE),[]))==sorted(LN)
arrow='<svg class="arr" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 12 12 4M5.5 4H12v6.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
import re
raw=open('shopos.svg').read(); word=re.search(r'<g id="sol-word">(.*?)</g>',raw,re.S).group(1)
logo=re.findall(r'(?: d="([^"]+)"| points="([^"]+)")',open('site/img/logo-light.svg').read()); logo=[d or 'M'+q+'Z' for d,q in logo]
assert len(logo)==10
loader='const LOGO='+json.dumps([logo[1],logo[0],logo[2]]+logo[3:])+';\n'+open('loader.js').read()
loader='{\n'+loader+'}'
out=f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Crafeed</title>
<meta name="claude:search" content="Crafeed website. An ads agency for D2C brands, run on frontier AI agents and some incredible humans. The home page tells it all: a field of pink and white daisies under a blue sky, a small ray of light that travels underground as you scroll, brand cards that move through the meadow, customer logos. Three pages go deeper: how it works, case studies with a wall of real ads, and founders in full. One call to action under blossom branches at dusk: chai and a chat, or Roast My Ads. Real-time WebGL sunbeams, water and stems that bend. Five hidden golden petals.">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>{{ // one screen, measured once: on a phone only a new width counts, so the browser's bar sliding away never makes the page taller
  const mouse = matchMedia('(pointer:fine)').matches; let w = 0, h = 0; const fit = () => {{ if (innerWidth && (mouse || innerWidth !== w || innerHeight > h * 1.3)) {{ w = innerWidth; h = innerHeight; document.documentElement.style.setProperty('--page', h + 'px') }} }}; fit(); addEventListener('resize', fit) }}</script>
<meta name="description" content="We take care of the ads. You make more sales and, finally, the chai.">
<meta name="theme-color" content="#2f7bea">
<meta property="og:title" content="Crafeed"><meta property="og:type" content="website"><meta property="og:url" content="{LIVE}"><meta property="og:description" content="We take care of the ads. You make more sales and, finally, the chai."><meta property="og:image" content="{LIVE}img/share.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="img/daisy_m.webp" as="fetch" crossorigin media="(max-aspect-ratio: 949/1000)"><link rel="preload" href="img/daisy_d.webp" as="fetch" crossorigin media="(min-aspect-ratio: 95/100)">
<link rel="modulepreload" href="app.js"><link rel="modulepreload" href="meadow.js"><link rel="modulepreload" href="render.js"><link rel="modulepreload" href="flowers.js"><link rel="modulepreload" href="fieldset.js"><link rel="modulepreload" href="sets.js"><link rel="modulepreload" href="places.js"><link rel="modulepreload" href="film.js"><link rel="modulepreload" href="loose.js"><link rel="modulepreload" href="dig.js"><link rel="modulepreload" href="digset.js"><link rel="modulepreload" href="cards.js"><link rel="modulepreload" href="moon.js"><link rel="modulepreload" href="feel.js"><link rel="modulepreload" href="drift.js"><link rel="modulepreload" href="sound.js">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<style>.loading,.loading body{{background:#1a1c58}}.loading body{{margin:0}}#loader{{position:fixed;inset:0;width:100%;height:100%;z-index:100;touch-action:none;cursor:default}}.loading .brand,.landing .brand{{opacity:0}}.loading h1 .ch{{animation-play-state:paused!important}}</style>
</head>
<body>
<script>{loader}</script>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@1,6..72,400;1,6..72,500&amp;family=Schibsted+Grotesk:wght@400..700&amp;display=swap">
<link rel="stylesheet" href="site.css">
<a class="skip" href="#main">Skip to content</a>
<header class="top" id="top">
  <div class="home"><a class="brand" href="#home" aria-label="Crafeed, home"><img class="on-dark" src="img/logo-light.svg" alt="" width="1266" height="220"><img class="on-light" src="img/logo.svg" alt="" width="1266" height="220"></a><span class="found" id="found" hidden role="status"></span></div>
  <nav id="nav" aria-label="Main"><a href="#story">The story</a><a href="#results">Results</a><a href="#customers">Customers</a></nav>
  <a class="btn small" href="#contact" data-pick="k-call">Let's grab chai</a>
  <button class="snd" type="button" aria-pressed="true" aria-label="Sound"><i></i><i></i><i></i><i></i></button>
  <button class="burger" id="burger" aria-expanded="false" aria-controls="nav" aria-label="Menu"><i></i><i></i></button>
</header>
<main id="main">

<div class="view" data-view="home">
<section class="hero" id="hero">
  <div class="scene later" id="scene-hero"><canvas aria-hidden="true"></canvas></div>
  <div class="hero-shade"></div>
  <div class="hero-copy">
    <h1 id="h1">We take care of the ads. <br>You make more sales <br>and, finally, the chai.<span class="cup" aria-hidden="true"><i></i><i></i><i></i><img src="img/chai.webp" alt="" width="360" height="466"></span></h1>
    <div class="hero-side">
      <p>You have too many tabs open and one of them is Ads Manager. Close that one. Our frontier AI agents and some incredible, very picky humans have it from here.</p>
      <form class="drop" id="drop" novalidate><input id="d-email" name="email" type="email" placeholder="you@brand.com" aria-label="Your email" autocomplete="email" aria-describedby="d-msg" required><button class="btn" type="submit">Write to me</button></form>
      <p class="msg" id="d-msg" role="status"></p>
    </div>
  </div>
</section>
<section class="dig" id="film">
  <div class="scene later" id="scene-story"></div>
  <div class="lay la"><div class="tellit"><h2>Under every good ad are the ones that flopped.</h2><p>Your feed used to be your friends. Now it's mostly ads, and thumbs have got picky. So we plant lots of different ones and see what comes up.</p><p class="hint" id="dug" role="status">These didn't. Tap one, it can take it.</p></div></div>
  <div class="lay lb"><div class="tellit"><h2>Frontier agents work the night shift.</h2><p>And the day shift. They try every hook, format and audience, and tell us what's growing.</p></div></div>
  <div class="lay lc"><div class="tellit"><h2>Incredible humans pick what gets watered.</h2><p>They know a good ad when they see one. They've also sat through all the other ones.</p></div></div>
  <div class="lay ld"><div class="tellit"><h2>And it all grows from here.</h2><p>More orders, better ROAS, customers who come back. That's our problem now. Yours is ginger or elaichi.</p></div></div>
  <div class="seeds"><button class="seed" type="button" aria-expanded="false" aria-label="Dig up: “FLAT 10% OFF!!!”" data-ad="“FLAT 10% OFF!!!”" data-why="Seen it. Twice this morning."></button><button class="seed" type="button" aria-expanded="false" aria-label="Dig up: Smiling woman holds up a jar" data-ad="Smiling woman holds up a jar" data-why="Nobody looks at a jar like that."></button><button class="seed" type="button" aria-expanded="false" aria-label="Dig up: “You won't believe this”" data-ad="“You won't believe this”" data-why="Correct."></button><button class="seed" type="button" aria-expanded="false" aria-label="Dig up: Four seconds of logo first" data-ad="Four seconds of logo first" data-why="Lovely logo. Gone by second two."></button><button class="seed" type="button" aria-expanded="false" aria-label="Dig up: Founder reads a script" data-ad="Founder reads a script" data-why="Blink twice if you need help."></button><button class="seed" type="button" aria-expanded="false" aria-label="Dig up: Nine fonts, one image" data-ad="Nine fonts, one image" data-why="The thumb got a headache."></button><button class="seed" type="button" aria-expanded="false" aria-label="Dig up: “Dear valued customer”" data-ad="“Dear valued customer”" data-why="That's my bank."></button><button class="seed" type="button" aria-expanded="false" aria-label="Dig up: Drone shot of the factory" data-ad="Drone shot of the factory" data-why="Nobody asked about the factory."></button><button class="seed" type="button" aria-expanded="false" aria-label="Dig up: Dancing next to the product" data-ad="Dancing next to the product" data-why="The dance did well."></button><button class="seed" type="button" aria-expanded="false" aria-label="Dig up: “Link in bio”" data-ad="“Link in bio”" data-why="That's homework."></button><button class="seed" type="button" aria-expanded="false" aria-label="Dig up: Same ad, now with confetti" data-ad="Same ad, now with confetti" data-why="It was not the confetti."></button><button class="seed" type="button" aria-expanded="false" aria-label="Agent, day shift" data-ad="Agent, day shift" data-why="Testing hook number who’s counting."></button><button class="seed" type="button" aria-expanded="false" aria-label="Agent, night shift" data-ad="Agent, night shift" data-why="Never slept. Never complained."></button><button class="seed" type="button" aria-expanded="false" aria-label="Agent, carrying a maybe" data-ad="Agent, carrying a maybe" data-why="Has a good feeling about this one."></button></div>
  <p class="verdict" id="verdict" role="status"></p>
</section>
<section class="gold" id="work">
  <div class="scene later" id="scene-gold"><canvas aria-hidden="true"></canvas></div>
  <div class="wrap gold-in">
    <h2 class="huge">The results speak for themselves.</h2>
    <dl class="big"><div class="roas"><dt>average ROAS. That's 5.2 back for every 1 you put in.</dt><dd>5.2×</dd></div><div><dt>ad spend handled, carefully</dt><dd>$30M+</dd></div><div><dt>D2C brands in food, beauty, fashion and wellness</dt><dd>120+</dd></div><div class="chai"><dt>cups of chai, and counting</dt><dd>7K+</dd><img src="img/chai.webp" alt="" loading="lazy">{gold(3)}</div></dl>
  </div>
</section>
<section class="cards" id="cards">
  <div class="stage">
    <div class="scene later" id="scene-cards"><canvas aria-hidden="true"></canvas></div>
    <div class="meet"><h2>Let's take a closer look.</h2><p class="lede">What was broken, what we did, and what the numbers said after.</p></div>
    <ol class="tells">{''.join(f'<li class="tell" data-key="{key}" data-side="{SIDE[key]}" data-m="{-1 if key in ('necesera','countrybean','myavni') else 1}" data-paper="{pa}" data-on="{k}" style="--paper:{pa};--on:{k}"><img class="face" src="img/card_{key}.webp" alt="{E(n)} logo above one of their ads" width="720" height="960" loading="lazy"><div class="said"><h3><span class="sr">{n}</span><strong>{c}</strong><em>{t}</em></h3><p>{E(tr,False)}</p><p class="did">{E(did[0],False)}</p><p class="got">{E(got,False)}</p><a href="#results" data-case="case-{key}">See every step{arrow}</a></div></li>' for key,n,c,t,tr,did,got,u,f,pa,k,im in CASES)}</ol>
    <div class="tabs" role="group" aria-label="Jump to a brand">{''.join(f'<button type="button" aria-pressed="false" aria-label="{E(c[1])}"><img src="img/logos/{LGF(c[0])}" alt="" loading="lazy"></button>' for c in CASES)}</div>
  </div>
</section>
<section class="pond" id="pond">
  <div class="scene later" id="scene-pond"><canvas aria-hidden="true"></canvas></div>
  <div class="wrap"><h2 class="huge">So do our customers.</h2><p class="lede">We asked founders what we're like to work with, then hid behind a tree.</p></div>
</section>
<section class="quotes some" id="clients">
  <div class="wrap">{gold(5)}
    <div class="qs">{''.join(f'<figure class="q{i}"><blockquote>{E(q,False)}</blockquote><figcaption><span class="ff"><img src="img/d_{f}.webp" alt="" width="360" height="360" loading="lazy"><img src="img/p_{k}.webp" alt="" width="240" height="240" loading="lazy"></span><span><b>{n}</b>{c}</span></figcaption></figure>' for i,(k,n,c,f,q) in enumerate(Q[:3]))}</div>
  </div>
</section>
<section class="names">
  <div class="wrap"><h2>You've probably bought something from them.</h2><p class="lede">120+ D2C brands so far. Here are some of them. If you've bought from one at 2am, sorry, that was us.</p>
  <ul>{''.join(f'<li><img src="img/logos/{LGF(k)}" alt="{E(n)}" loading="lazy" style="--w:{w}"></li>' for k,n,w in WALL)}<li class="more">and ninety-odd more. We ran out of wall.</li></ul></div>
</section>
</div>

<div class="view" data-view="story" hidden>
<section class="fold" id="fold">
  <div class="scene later" id="scene-dawn"><canvas aria-hidden="true"></canvas></div>
  <canvas class="ribbon" id="ribbon" aria-hidden="true"></canvas>
  <div class="wrap"><h1>Ads go in. Sales come out.</h1><p class="lede">That's the whole company, and it's also our logo: one long feed, folded once. This page is about what happens at the fold.</p></div>
</section>
<section class="aim">
  <div class="wrap">
    <h2>What we're trying to do.</h2>
    <ol>{''.join(f'<li><h3>{h}</h3><p>{t}</p></li>' for h,t in AIM)}</ol>
  </div>
</section>
<section class="life">
  <div class="wrap">
    <h2>How an ad grows up.</h2>
    <p class="lede">Most of them don't make it. That's the plan.</p>
    <ol>{''.join(f'<li class="l{i}"><span class="pot" aria-hidden="true">{pic}</span><h3>{h}</h3><p>{t}</p></li>' for i,(h,t,pic) in enumerate(LIFE))}</ol>
  </div>
</section>
<section class="who">
  <div class="half agents"><div><h2>The agents</h2><ul><li>Try every hook, format and audience.</li><li>Sort every ad by who it was for and why it worked.</li><li>Notice when an ad is getting tired.</li><li>Work through Diwali.</li><li>Have never once asked for biscuits.</li></ul></div></div>
  <div class="half humans"><div><h2>The humans</h2><ul><li>Have taste.</li><li>Decide what to make next, and what to kill.</li><li>Argue about headlines, sometimes loudly.</li><li>Know your brand like it's theirs.</li><li>Eat all the biscuits.</li></ul><figure><img src="img/team.webp" alt="Three people from the Crafeed team taking a selfie at the office" width="550" height="678" loading="lazy"><figcaption>Some of the humans</figcaption></figure></div></div>
</section>
<section class="plate">
  <div class="wrap">
    <h2>What's off your plate now.</h2>{gold(4)}
    <ul class="do">{''.join(f'<li><img class="fl" src="img/d_{f}.webp" alt="" width="360" height="360" loading="lazy"><div><h3>{n}</h3><p>{E(t,False)}</p></div></li>' for n,t,f,a in DO)}</ul>
  </div>
</section>
<section class="monday">
  <div class="wrap">
    <h2>Every Monday, thirty minutes.</h2>
    <p class="lede">You bring the chai. We bring the answers.</p>
    <ol><li><span class="tile t1"><img src="img/d_coral.webp" alt="A flower in full bloom" loading="lazy"></span><h3>What's flying?</h3><p>These get more money.</p></li><li><span class="tile t2"><img src="img/d_coral.webp" alt="The same flower, faded and drooping" loading="lazy"></span><h3>What's getting tired?</h3><p>These get a rest. Thank you for your service.</p></li><li><span class="tile t3" aria-hidden="true">?</span><h3>What do we make next?</h3><p>This is the fun part. It's also why the call runs over.</p></li></ol>
  </div>
</section>
<section class="ask">
  <div class="wrap">
    <h2>Things people ask us over chai.</h2>
    <div>{''.join(f'<details{" open" if i==0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i,(q,a) in enumerate(ASK))}</div>
  </div>
</section>
<a class="next" href="#results"><span>The results speak for themselves.</span>{arrow}</a>
</div>

<div class="view" data-view="results" hidden>
<section class="lake" id="lake">
  <div class="scene later" id="scene-lake"><canvas aria-hidden="true"></canvas></div>
  <div class="wrap"><h1>Now the long version.</h1><p class="lede">What was broken, what we did about it, and what happened next.</p>
  <nav class="jumps" aria-label="Case studies">{''.join(f'<a href="#case-{key}" data-jump="case-{key}">{n} <b>{c}</b></a>' for key,n,c,*_ in CASES)}</nav></div>
</section>
<section class="cases">
  <div class="wrap">{''.join(f"""<article class="case" id="case-{key}" style="--paper:{pa};--on:{k}">
    <header><p class="lgo {key}"><img src="img/logos/{LGF(key)}" alt="{E(n)}" loading="lazy"></p><img class="posy" src="img/card_{key}_f.webp" alt="" width="1130" height="676" loading="lazy"><strong>{c}</strong><span>{t}</span></header>
    <div class="pics n{len(im)} {key}">{''.join(f'<i><img src="img/{a if "_" in a else "ad_"+a}.webp" alt="{E(n)} creative" loading="lazy"></i>' for a in im)}</div>
    <div class="tale"><h3>{tr}</h3><ul>{''.join(f'<li>{d}</li>' for d in did)}</ul><p class="got">{got}</p><a href="{B}/{u}" target="_blank" rel="noopener" aria-label="Read the whole {E(n)} story on crafeed.com">Read the whole thing{arrow}</a></div>
  </article>""" for key,n,c,t,tr,did,got,u,f,pa,k,im in CASES)}</div>
</section>
<section class="kept">
  <div class="wrap">
    <h2>What kept working.</h2>
    <p class="lede">Very different brands. The same things, again and again.</p>
    <ul>{''.join(f'<li><div><h3>{h}</h3><p>{t}</p></div><p class="by7">{by7(who)}</p></li>' for h,t,who in KEPT)}</ul>
  </div>
</section>
<section class="wall" id="ads">
  <div class="wrap">
    <h2>The ads themselves.</h2>
    <p class="lede">Real work for real brands, and no two the same. We only drew the frames.</p>
    <div class="chips" role="group" aria-label="Filter by brand">{''.join(f'<button type="button" aria-pressed="{"true" if i==0 else "false"}" data-brand="{E(b)}">{b}</button>' for i,b in enumerate(["All of them","Country Bean","Cosmix","NeceSera","Everyone else"]))}</div>
    <ul class="ads">{''.join(f'<li class="{k}" data-of="{E(b)}"><div class="fr">{"<i class=bars><u></u><u></u><u></u></i>" if k=="tall" else ""}<div class="by"><i style="--c:{i*47%360}">{b[0]}</i><b>{b}</b><small>Sponsored</small></div><div class="im"><img src="img/ad_{a}.webp" alt="{E(b)} ad: {E(n)}" loading="lazy">{"<svg viewBox=&quot;0 0 40 40&quot; aria-hidden=true><path d=&quot;M14 10v20l17-10Z&quot;/></svg>".replace("&quot;",chr(34)) if k=="reel" else ""}</div></div><p>{n}{f"<span>for {w}</span>" if w else ""}</p></li>' for i,(a,b,n,k,w) in enumerate(ADS))}</ul>
  </div>
</section>
<section class="words">
  <div class="wrap">
    <h2>The three-letter words, explained.</h2>
    <dl>{''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a,b in WORDS)}</dl>
  </div>
</section>
<a class="next" href="#customers"><span>So do our customers.</span>{arrow}</a>
</div>

<div class="view" data-view="customers" hidden>
<section class="garden" id="garden">
  <div class="scene later" id="scene-garden"><canvas aria-hidden="true"></canvas></div>
  <div class="wrap"><h1>The founders, in full bloom.</h1><p class="lede">In their own words. We only did the watering.</p></div>
</section>
<section class="quotes full" id="founders">
  <div class="wrap">
    <div class="qs">{''.join(f'<figure class="q{i}"><blockquote>{E(FULL.get(k,q),False)}</blockquote><figcaption><span class="ff"><img src="img/d_{f}.webp" alt="" width="360" height="360" loading="lazy"><img src="img/p_{k}.webp" alt="" width="240" height="240" loading="lazy"></span><span><b>{n}</b>{c}</span></figcaption></figure>' for i,(k,n,c,f,q) in enumerate(Q))}</div>
  </div>
</section>
<section class="again">
  <div class="wrap">
    <h2>What keeps coming up.</h2>
    <ul>{''.join(f'<li><h3>{h}</h3>{"".join(f"<blockquote><q>{q}</q><cite>{c}</cite></blockquote>" for q,c in qs)}</li>' for h,qs in AGAIN)}</ul>
  </div>
</section>
<section class="aisles">
  <div class="wrap"><h2>You probably have some of these at home.</h2><p class="lede">Some of the 120+ brands so far, sorted by where you'd look for them.</p>
  <div>{''.join(f'<section><h3>{h}</h3><ul>{"".join(f"<li><img src={chr(34)}img/c_{k}.webp{chr(34)} alt={chr(34)}{E(LN[k])}{chr(34)} width={chr(34)}400{chr(34)} height={chr(34)}179{chr(34)} loading={chr(34)}lazy{chr(34)}></li>" for k in ks)}</ul></section>' for h,ks in AISLE)}</div></div>
</section>
</div>

<section class="contact" id="contact">
  <div class="scene later" id="scene-dusk"><canvas aria-hidden="true"></canvas></div>
  <form class="wrap" id="form" novalidate>
    <fieldset class="pick"><legend>Your turn. What are you up for?</legend><label><input type="radio" name="kind" id="k-call" value="Chai and a chat" checked><span>Chai and a chat</span></label><label><input type="radio" name="kind" id="k-audit" value="Roast My Ads"><span>Roast my ads</span></label></fieldset>
    <p class="pitch" data-chai="Thirty minutes. Tell us what you sell and what's keeping you up. We'll write back within a business day. Ginger or elaichi, your call." data-roast="We hop on a call and take your ads apart, every hook and every format. It's a series and it's on the house, because we love geeking out about this stuff. Your ads may cry. You'll be fine." aria-live="polite">Thirty minutes. Tell us what you sell and what's keeping you up. We'll write back within a business day. Ginger or elaichi, your call.</p>
    <p class="say">Hi, I'm <span class="nw"><input id="f-name" name="name" placeholder="your name" aria-label="Your name" autocomplete="name" required>.</span> <span data-chai="I run" data-roast="My ads are at">I run</span> <span class="nw"><input id="f-brand" name="brand" placeholder="your brand" aria-label="Your brand" autocomplete="organization">.</span> Write to me at <span class="nw"><input id="f-email" name="email" type="email" placeholder="you@brand.com" aria-label="Your email" autocomplete="email" required>.</span></p>
    <div class="go"><button class="btn" type="submit" data-chai="Let's grab chai" data-roast="Roast my ads">Let's grab chai</button><p class="msg" id="msg" role="status"></p></div>
    {gold(1)}
  </form>
</section>
</main>

<footer class="night" id="night">
  <div class="scene later" id="scene-night"><canvas aria-hidden="true"></canvas></div>
  <a class="seal" id="seal" href="https://shopos.ai/" target="_blank" rel="noopener" aria-label="Crafeed is a ShopOS company">
    <img src="img/moon.webp" loading="lazy" alt="" width="640" height="640"><div class="scene later" id="scene-moon"><canvas aria-hidden="true"></canvas></div>
    <svg viewBox="0 0 400 400" aria-hidden="true"><circle cx="200" cy="200" r="172"/><g class="spin"><circle class="sat" cx="200" cy="28" r="3.4"/></g></svg>
    <span class="co">A <svg viewBox="0 0 1118 212" role="img" aria-label="ShopOS">{word}</svg> company</span>
  </a>
  <p class="last">Let us create brands <br>that will outlast us.</p>
  <div class="foot wrap">
    <div class="fcols">{gold(2)}
      <div><img src="img/logo-light.svg" alt="Crafeed" width="1266" height="220" class="flogo"><p><a href="mailto:hello@crafeed.com">hello@crafeed.com</a><br><a href="tel:+919354609592">+91 935 460 9592</a></p></div>
      <div><h3>Offices</h3><p><a href="https://goo.gl/maps/3E2Z1ZQG7QVqmYSS8" target="_blank" rel="noopener">Pune</a>, Rohan Seher Lane, Baner<br><a href="https://maps.app.goo.gl/csUYyHgTJbuPvRhH7" target="_blank" rel="noopener">Bangalore</a>, Peridot Plaza, Adugodi<br>Dubai, Makateb Building, Port Saeed</p></div>
      <div><h3>Company</h3><p><a href="{B}/about/" target="_blank" rel="noopener">About</a><br><a href="{B}/blog/" target="_blank" rel="noopener">Blog</a><br><a href="{B}/services/" target="_blank" rel="noopener">Services</a></p></div>
      <div><h3>Follow</h3><p><a href="https://www.instagram.com/crafeed/" target="_blank" rel="noopener">Instagram</a><br><a href="https://www.linkedin.com/company/crafeed/" target="_blank" rel="noopener">LinkedIn</a><br><a href="https://www.facebook.com/crafeed" target="_blank" rel="noopener">Facebook</a></p></div>
    </div>
    <div class="base"><p>© 2026 Crafeed (Ikigai Chase)</p><p><a href="{B}/privacy-policy-fb-app/" target="_blank" rel="noopener">Privacy policy</a><a href="{B}/terms-of-service-fb-app/" target="_blank" rel="noopener">Terms</a><button class="pic" type="button">Picture settings</button></p><button class="snd" type="button" aria-pressed="true" aria-label="Sound"><i></i><i></i><i></i><i></i></button></div>
  </div>
</footer>
<script type="module" src="app.js"></script>
{open('hot.txt').read()}
</body>
</html>
'''
# every picture knows its shape before it arrives, so nothing below it moves
import re,os,struct
def shape(f):
    d=open('site/'+f,'rb').read()
    if f.endswith('.svg'):
        t=d.decode(); m=re.search(r'viewBox="([^"]+)"',t); return m and tuple(map(float,re.split(r'[ ,]+',m[1].strip())[2:]))
    k=d[12:16]
    if k==b'VP8X': return 1+int.from_bytes(d[24:27],'little'),1+int.from_bytes(d[27:30],'little')
    if k==b'VP8L': b=int.from_bytes(d[21:25],'little'); return (b&16383)+1,(b>>14&16383)+1
    return tuple(x&16383 for x in struct.unpack('<HH',d[26:30]))
def sized(m):
    t=m[0]; f=re.search(r'src="(img/[^"]+)"',t)
    if not f or ' height=' in t or not os.path.exists('site/'+f[1]): return t
    q=shape(f[1])
    if not q: return t
    r=f'aspect-ratio:{q[0]:g}/{q[1]:g}'
    return t.replace('style="','style="'+r+';',1) if 'style="' in t else t[:-1]+f' style="{r}">'
out=re.sub(r'<img[^>]*>',sized,out)
shutil.rmtree('dist',ignore_errors=True); shutil.copytree('site','dist'); open('dist/index.html','w').write(out)
n=sum(os.path.getsize(os.path.join(d,f)) for d,_,fs in os.walk('dist') for f in fs); print(f'built apps/web/dist: page {len(out)//1000} KB, everything {n/1e6:.1f} MB')
