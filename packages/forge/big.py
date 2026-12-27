"""The big ones on the front page. One outline you know at a glance, one plastic, one mechanism, and a lot of room around it.
All of them share one steel shaft, 330 down from the top of the cell, so they can stand on it side by side."""
import toys as T, math, numpy as np
from shape import *
from shapely.geometry import Polygon, LineString
import shapely.affinity as aff
from kit import *
from crafeed import smooth, rr, wire
AXIS=330
def curve(p,n=16): return [tuple(q) for q in np.asarray(smooth([*p],n))[:,:2]]
def play_(): return R(Polygon([(40,0),(40,660),(612,330)]),54,0)
def knight_():
    head=Polygon([(150,560)]+curve([(150,540),(160,476),(200,418),(240,364),(246,330),(214,330),(172,352),(134,374),(96,364),(66,326),(64,288),(92,246),(124,200),(150,150),(186,112)])+[(206,30),(262,88)]+curve([(262,88),(336,108),(404,164),(446,240),(460,328),(452,424),(440,500),(440,560)]))
    return R(R(head,11,16).union(rr(84,528,500,632,36)),0,18)
def tag_(): return R(Polygon([(160,84),(320,84),(444,206),(444,632),(36,632),(36,206)]),46,0)
SHAPES=dict(play=(play_,640,660),knight=(knight_,560,660),tag=(tag_,480,660))
WIDE=30   # the wall: fatter than on the small ones, because here you look at it from close by
def toy(n,c,screws): f,w,h=SHAPES[n]; t=T.Toy(n,w,h); case(t,f(),c,wall=WIDE,H=58,screws=screws,r=19); return t
def rodded(t,a,b,r,z=22,ends=(),layer='fix'): t.add(rod(a,b,r,z),ST,layer); [cup(t,p,q,k,z,layer) for p,q,k in ends]
def rupee():       # drawn, because the site's typeface has none
    w=7.5; L=lambda *p: LineString(p).buffer(w,24)
    bowl=LineString([(-30,-46),(-12,-46)]+[T.around((-12,-23),23,a) for a in np.linspace(-math.pi/2,math.pi/2,30)]+[(-30,0)]).buffer(w,24)
    return R(unary_union([L((-32,-46),(34,-46)),L((-32,-23),(34,-23)),bowl,L((-16,0),(22,50))]),2,2)
def brand():       # the Crafeed mark, straight from the logo: the arrow's three planes
    import re; return [path_poly(d,.02) for d in re.findall(r'<path class="cls-[275]" d="([^"]+)"',open(T.HERE+'/../../apps/web/site/img/logo.svg').read())]+[Polygon([(172.96,46.55),(108.03,111.47),(0,3.45),(129.83,3.45)])]
def heart(c,w):    # from the well known curve, so both halves agree
    P=[(16*math.sin(a)**3,-(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))) for a in np.linspace(0,2*math.pi,200,endpoint=False)]
    return R(aff.translate(aff.scale(Polygon(P).buffer(0),w/32,w/32,origin=(0,-2.5)),c[0],c[1]+2.5),2,1)
def outline(p,w=6.4): return p.difference(p.buffer(-w,48))
def bubble(c,r): x,y=c; return R(disc(x,y,r).union(Polygon([(x-r*.98,y+r*1.02),(x-r*.86,y),(x,y+r*.9)])),2,3)
def ribbon(c,w,h): x,y=c; return R(Polygon([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x,y+h*.2),(x-w/2,y+h/2)]),3,1)
SLATE=T.gloss(.085,.092,.112,rough=.16)   # the phone, and everything in it that is only an outline
def marks():       # customers small enough to sit in a ring: only the symbol of each logo, in the brand's own colour
    G=[T.S_(g.buffer(1.6),2.5,1.4) for g in T.logo('cosmix',w=930,c=(512,142))]; s=G[0]; b=s.bounds; r=(b[3]-b[1])/2; inn=s.intersection(disc(b[2]-r,(b[1]+b[3])/2,r)); swirl=[max(getattr(inn,'geoms',[inn]),key=lambda g:g.area)]
    n=T.logo('necesera',w=930,c=(512,122),exact=True)[:2]; d=T.logo('dressfolk',h=300,c=(256,180),ref=[0,1,2,3],W=9000)[:4]
    m=T.logo('myavni',w=410,c=(262,262),ref=range(16),exact=True); o=T.logo('sleepyowl',w=900,c=(516,198)); k=T.logo('knya',w=930,c=(512,172),exact=True)[:4]
    return [(swirl,[.016,.15,.010],50),(n,T.SMOKE,44),(d,[.84,.40,.03],52),([m[i].buffer(1.6) for i in (5,10,7,9)],[.010,.072,.036],46),(o[:3],[.007,.007,.009],52),(k,[.098,.032,.38],46)]
def feed():        # a timeline you can play with, in a phone with nothing in it but the timeline. The page shows right through
    t=T.Toy('feed',700,1000); O=rr(40,40,600,960,104); x0,x1=104,536; X=(x0+x1)/2
    case(t,O.difference(rr(70,70,570,930,76)),'grey',wall=13.5,H=44,floor=0,fringe=1)
    for y0,y1 in ((236,292),(312,412)): t.solid(rr(31,y0,41,y1,4),ST,'fix',10,26,3)     # the buttons on its side
    # stories: a grey ring each, a pink one over it until you have looked, and a customer in the middle
    SX=(154,320,486); SY=152; s=lambda i:(SX[i%3],SY)
    for i in range(3): t.solid(ring(*s(i),50,43.5),SLATE,'fix',8,18,3)
    t.solid(ring(*s(0),52,42),T.gloss(.95,.06,.33,rough=.12),'p:new',10,26,4.5)
    for i,(G,c,h) in enumerate(marks()):
        G=T.put([T.S_(g,1,.6) for g in G],h=h,c=s(i)); w=unary_union(G).bounds
        if w[2]-w[0]>58: G=T.put(G,w=58,c=s(i))
        for g in G: t.solid(g,T.gloss(*c,rough=.14),f'p:s{i+1}',8,22,3)
    TOP,END=234,945; t.add(rod((66,TOP),(574,TOP),3.2,24),ST,'p:rod')     # the posts go in under this, and out under the frame
    # one post, in outline: who, the picture, what you can do with it, and a line about it
    y=292; av=(130,y); t.solid(ring(*av,25,20.5),SLATE,'p:who',8,16,2); t.solid(rr(172,y-6,300,y+6,6),SLATE,'p:who',8,16,3)
    P=(x0,342,x1,742); t.solid(outline(rr(*P,40),6),SLATE,'p:pic',8,18,3)
    y=796; h,c,b=(130,y),(210,y-1),(512,y)
    t.solid(outline(heart(h,54),6),SLATE,'p:heart',8,18,3); t.solid(outline(bubble(c,23),6),SLATE,'p:talk',8,18,3); t.solid(outline(ribbon(b,36,48),6),SLATE,'p:save',8,18,3); t.solid(ribbon(b,38,50),T.gloss(.98,.50,.012,rough=.12),'p:saved',10,26,6)
    t.solid(rr(x0,850,400,862,6),SLATE,'p:line',8,16,3)
    L=(X,542); t.solid(heart(L,132),T.gloss(.95,.05,.27,rough=.10),'p:love',14,52,17)
    # the wheel you roll it with, half out of the case
    G=(600,560); wheel(t,G,63,16,'p:roll',z0=46,z1=78,m=7.6)
    # what is in the pictures: three toys that are on the site already. pack.py brings their pieces over
    k=.68; put=lambda n,c,**at: (t.info.setdefault('borrow',{}).update({n:[k,X-k*c[0],L[1]-k*c[1]]}),t.note(**{n+'_'+q:(X+k*(v[0]-c[0]),L[1]+k*(v[1]-c[1])) for q,v in at.items()}))
    put('clapper',(251,255),hinge=(88,194)); put('shop',(256,263),awn=(256,74),door=(418,350)); put('piggy',(255,277),tail=(74,266))
    t.info['quiet']=[n for n in t.box if n!='roll']; t.info['faint']={n:0 for n in 's4 s5 s6 saved love'.split()}
    t.note(story=[s(i) for i in range(3)],who=av,heart=h,talk=c,save=b,love=L,win=(TOP,END),pic=P,roll=G,line=(x0,856)).save()
def play():        # creative: one reel, and an arm that keeps the tape tight
    t=toy('play','pink',((100,118),(100,542),(494,330))); c=(226,330)
    tape=T.gloss(.10,.035,.012,rough=.3); hub=disc(*c,74)
    for i in range(3): hub=hub.difference(aff.rotate(rr(c[0]-13,c[1]-57,c[0]+13,c[1]-26,10),i*120,origin=c))
    t.solid(ring(*c,142,72),tape,'p:reel',12,34,4)
    for r in (88,102,116,129): t.solid(ring(*c,r+.8,r),T.gloss(.22,.09,.035),'p:reel',33.6,34.8,.3,vox=.4)
    t.add(plate(hub,12,42,5,[(ring(*c,67,21),4,2)]),NY,'p:reel'); t.add(plate(disc(*c,15),38,48,3),T.spun(*c),'p:reel')
    rodded(t,(374,330),(478,330),6.5,24); cup(t,(454,330),(472,330),15,24)
    t.coil((402,330),(454,330),13,'p:spring',24,3.4,6); cup(t,(376,330),(404,330),17,24,'p:arm'); t.add(ball(374,330,24,12),ST,'p:arm')
    t.note(reel=c,arm=(404,330),stop=(454,330)).save()
def knight():      # strategy: two wheels that think it over
    t=toy('knight','violet',((126,580),(458,580),(108,310))); m=10.4; a=(326,426); b,q=meshed(a,15,m,10,-81)
    wheel(t,a,m*7.5,15,'p:gearA',z0=12,z1=38,m=m); wheel(t,b,m*5,10,'p:gearB',z0=12,z1=38,m=m,phase=q)
    e=(212,196); t.solid(ring(*e,27,17),ST,'fix',12,30,4); t.add(plate(disc(*e,17),10,28,9),T.gloss(.012,.012,.016,rough=.12),'p:eye')
    t.note(A=a,B=b,eye=e).save()
def tag():         # sales: a bell, and a hammer that can't wait
    t=toy('tag','green',((90,574),(390,574))); e=(240,154); t.solid(ring(*e,31,17),ST,'fix',14,58,6)
    k=curve([(240,154),(222,116),(200,70),(206,30),(240,14),(274,30),(280,70),(258,116),(240,154)],14); t.add(tube([(x,y,52) for x,y in k],6.5),RED,'cap'); t.out.append(LineString(k).buffer(6.5))
    b=(240,338); t.add(plate(ring(*b,126,117),10,20,3),ST,'fix'); t.add(plate(disc(*b,117),12,58,42),T.spun(*b),'p:bell'); t.solid(disc(*b,20),ST,'p:bell',52,66,6)
    h=(334,560); tip=(292,476); t.solid(R(bar(h,tip,9).union(disc(*tip,22)),1,8),NY,'p:hammer',16,40,8); t.add(plate(disc(*h,20),16,44,5),NY,'p:hammer'); t.add(screw(*h,42,13),ST,'p:hammer')
    rodded(t,(136,560),(314,560),5.5,22,[((136,560),(156,560),14)]); t.coil((158,560),(306,560),11,'p:spring',22,3,13)
    t.note(bell=b,hinge=h).save()
def bead():        # what runs along the shaft from one to the next
    t=T.Toy('bead',120,120); p=rr(30,24,90,96,17); t.out.append(p); t.add(lathe((30,60),(90,60),[(0,28),(.06,33),(.16,36),(.84,36),(.94,33),(1,28)],36),RED,'fix'); t.save()
BIGONES=('feed','play','knight','tag','bead')
