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
def feed():        # a timeline you can play with. Stories on top, posts that roll by, and a wheel at the side to roll them with
    t=T.Toy('feed',700,1000); O=rr(40,40,600,960,98); x0,x1=98,532
    case(t,O,'blue',wall=WIDE,H=58,pale=(.075,.33,.93),screws=((108,104),(532,104),(108,900),(532,900)),r=17)
    t.solid(rr(262,96,378,112,8),ST,'fix',8,16,3); t.solid(rr(270,101,370,107,3),T.BLACK,'fix',15.4,16.6,.5)
    # stories: a steel ring each, a pink one over it until you have looked, and a button in the middle that spins
    SX=(133,257,383,507); SY=190; s=lambda i:(SX[i],SY)
    for i in range(4): t.solid(ring(*s(i),47,40),ST,'fix',8,22,3)
    t.solid(ring(*s(0),48.5,38.5),T.gloss(.95,.06,.33,rough=.12),'p:new',10,28,4.5)
    for g in T.put(brand(),h=36,c=(s(0)[0]+2,SY)): t.solid(R(g.buffer(-.5),1,1),T.gloss(.01,.12,.86,rough=.14),'p:s1',28,36,3)
    t.add(plate(disc(*s(0),36),10,30,7),NY,'p:s1')
    t.add(plate(disc(*s(1),36),10,32,5,[(ring(*s(1),31,-1).intersection(disc(*s(1),30)),4,3)]),T.spun(*s(1)),'p:s2'); t.solid(aff.translate(aff.scale(rupee(),.40,.40,origin=(0,0)),*s(1)),ST,'p:s2',27,37,1.6)
    x,y=s(2); t.add(plate(disc(x,y,36),10,30,7),T.gloss(.98,.24,.012,rough=.12),'p:s3'); t.solid(R(Polygon([(x-15,y-8),(x+15,y-8),(x+10,y+19),(x-10,y+19)]),3,0),NY,'p:s3',28,38,3)
    for d in (-6,6): t.solid(LineString([(x+d,y-14),(x+d+2,y-18),(x+d,y-23)]).buffer(2.2,16),NY,'p:s3',28,35,1.6)
    x,y=s(3); t.add(plate(disc(x,y,36),10,30,7),T.gloss(.20,.62,.03,rough=.12),'p:s4'); t.solid(LineString([T.around((x,y-1),18,a) for a in np.linspace(.25,math.pi-.25,30)]).buffer(3.4,16),NY,'p:s4',28,37,2.6); [t.solid(disc(x+d,y-9,4.4),NY,'p:s4',28,37,3) for d in (-10,10)]
    # what the posts slide under: a steel rod, used twice
    TOP,END=256,856
    q=TOP; rodded(t,(76,q),(564,q),6.5,30,[((74,q),(92,q),12),((548,q),(566,q),12)],'p:rod')
    # one post, in outline: who, the picture, what you can do with it, and a caption
    y=306; av=(126,y); t.solid(rr(166,y-15,318,y-3,6).union(rr(166,y+6,258,y+15,4.5)),NY,'p:who',8,18,3.5); [t.solid(disc(q,y,4.6),NY,'p:who',8,17,3.5) for q in (494,509,524)]
    y=708; h,c,p,b=(124,y),(188,y-1),(252,y),(510,y)
    t.solid(outline(heart(h,54)),NY,'p:heart',8,20,3); t.solid(outline(bubble(c,23)),NY,'p:talk',8,20,3)
    pl=R(Polygon([(p[0]-25,y-21),(p[0]+27,y-21),(p[0]+3,y+25),(p[0]-5,y-1)]),4,1); t.solid(outline(pl,6).union(LineString([(p[0]-4,y-2),(p[0]+18,y-15)]).buffer(2.8,16)),NY,'p:send',8,20,3)
    t.solid(outline(ribbon(b,36,48)),NY,'p:save',8,20,3); t.solid(ribbon(b,38,50),T.gloss(.98,.50,.012,rough=.12),'p:saved',10,26,6)
    t.solid(rr(100,750,430,762,6),NY,'p:line1',8,18,3.5); t.solid(rr(100,776,300,788,6),NY,'p:line2',8,18,3.5)
    L=(315,504); t.solid(heart(L,132),T.gloss(.95,.05,.27,rough=.10),'p:love',14,52,17)
    card=rr(x0,344,x1,664,34); low=dict(wall=16,H=30)
    # a film: press play, the wheels turn and the knob runs along the bottom
    case(t,card,'pink','p:film',**low); k=(206,476); t.solid(ring(*k,60,51),ST,'p:film',10,30,4)
    t.add(plate(disc(*k,48),12,40,12),NY,'p:play'); t.solid(R(Polygon([(k[0]-14,k[1]-23),(k[0]-14,k[1]+23),(k[0]+26,k[1])]),5,0),T.gloss(.95,.06,.33,rough=.1),'p:play',34,46,4)
    m=9; ga=(342,466); gb,q=meshed(ga,12,m,10,24); wheel(t,ga,m*6,12,'p:gearA',z0=12,z1=34,m=m); wheel(t,gb,m*5,10,'p:gearB',z0=12,z1=34,m=m,phase=q)
    run=((146,602),(484,602)); t.add(rod(*run,5.5,18),ST,'p:film'); [t.solid(disc(*e,12),NY,'p:film',8,28,4) for e in run]; t.solid(disc(172,602,17),NY,'p:knob',12,40,9)
    # something to sell: a jar on a shelf, and a price that swings
    case(t,card,'violet','p:shop',**low); t.add(rod((134,622),(496,622),7,18),ST,'p:shop'); [t.solid(disc(e,622,13),NY,'p:shop',8,30,5) for e in (134,496)]
    t.solid(rr(172,440,298,614,26),NY,'p:jar',14,48,14); t.solid(rr(180,408,290,446,8),ST,'p:jar',14,44,8); t.solid(rr(172,484,298,574,3),T.gloss(.90,.10,.02,rough=.18),'p:jar',44,50,2)
    bean=aff.rotate(aff.scale(disc(235,529,30),.68,1),32,origin=(235,529)); cut_=aff.rotate(LineString([(235+5*math.sin(v/9),529+v) for v in range(-34,35)]),32,origin=(235,529)).buffer(2.6); t.solid(R(bean.difference(cut_),2,0),NY,'p:jar',48,55,3)
    nail=(412,392); tag_p=R(Polygon([(382,456),(396,440),(428,440),(442,456),(442,560),(382,560)]),8,1).difference(disc(412,460,6)); t.solid(tag_p,NY,'p:price',16,28,4); t.solid(ring(412,460,11,6),ST,'p:price',26,31,1.6)
    t.add(tube([(412,394,26),(411,415,27),(410,440,30),(412,458,32)],2.2),ST,'p:price'); t.solid(aff.translate(aff.scale(rupee(),.62,.62,origin=(0,0)),412,514),RED,'p:price',26,34,2.4); t.add(screw(*nail,20,11),ST,'p:shop')
    # numbers: four bars that jump
    case(t,card,'green','p:sums',**low); t.add(rod((134,626),(496,626),7,18),ST,'p:sums'); [t.solid(disc(e,626,13),NY,'p:sums',8,30,5) for e in (134,496)]
    B=[(170+i*76,618-hh) for i,hh in enumerate((64,104,92,164))]
    for i,(bx,by) in enumerate(B): t.solid(rr(bx,by,bx+52,619,9),T.gloss(.95,.06,.33,rough=.12) if i==3 else NY,f'p:bar{i+1}',12,38,9)
    # home, one more, look around
    y=906; x=212; t.solid(outline(R(Polygon([(x,y-26),(x+26,y-3),(x+21,y-3),(x+21,y+22),(x-21,y+22),(x-21,y-3),(x-26,y-3)]),3,1),6.4),NY,'p:home',8,20,3)
    x=320; t.solid(ring(x,y-1,33,27),ST,'fix',8,22,2.5); t.add(plate(disc(x,y-1,25),10,32,8),T.gloss(.95,.06,.33,rough=.1),'p:more'); t.solid(bar((x-11,y-1),(x+11,y-1),3.6).union(bar((x,y-12),(x,y+10),3.6)),NY,'p:more',30,38,3)
    x=428; t.solid(ring(x-4,y-5,20,13.4).union(bar((x+10,y+9),(x+21,y+20),4)),NY,'p:find',8,20,3)
    # the wheel you roll it with, half out of the case
    G=(600,556); wheel(t,G,63,16,'p:roll',z0=52,z1=84,m=7.6)
    t.info['quiet']=[n for n in t.box if n!='roll']; t.info['faint']={n:0 for n in 'shop jar price sums bar1 bar2 bar3 bar4 saved love'.split()}
    t.note(story=[s(i) for i in range(4)],who=av,heart=h,talk=c,send=p,save=b,love=L,win=(TOP,END),pic=(x0,344,x1,664),play=k,A=ga,B=gb,run=run,knob=(172,602),jar=(235,614),nail=nail,bars=[(bx+26,619) for bx,_ in B],home=(212,906),more=(320,905),find=(428,906),roll=G,cut=(100,756),cut2=(100,782)).save()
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
