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
def bag_():
    loop=LineString([(232,320),(232,182)]+[T.around((360,182),128,a) for a in np.linspace(math.pi,2*math.pi,60)]+[(488,182),(488,320)]).buffer(33,32)
    return R(R(Polygon([(84,232),(636,232),(684,800),(36,800)]),56,0).union(loop),0,18)
def play_(): return R(Polygon([(40,0),(40,660),(612,330)]),54,0)
def knight_():
    head=Polygon([(150,560)]+curve([(150,540),(160,476),(200,418),(240,364),(246,330),(214,330),(172,352),(134,374),(96,364),(66,326),(64,288),(92,246),(124,200),(150,150),(186,112)])+[(206,30),(262,88)]+curve([(262,88),(336,108),(404,164),(446,240),(460,328),(452,424),(440,500),(440,560)]))
    return R(R(head,11,16).union(rr(84,528,500,632,36)),0,18)
def tag_(): return R(Polygon([(160,84),(320,84),(444,206),(444,632),(36,632),(36,206)]),46,0)
SHAPES=dict(bag=(bag_,720,840),play=(play_,640,660),knight=(knight_,560,660),tag=(tag_,480,660))
WIDE=30   # the wall: fatter than on the small ones, because here you look at it from close by
def toy(n,c,screws): f,w,h=SHAPES[n]; t=T.Toy(n,w,h); case(t,f(),c,wall=WIDE,H=58,screws=screws,r=19); return t
def rodded(t,a,b,r,z=22,ends=(),layer='fix'): t.add(rod(a,b,r,z),ST,layer); [cup(t,p,q,k,z,layer) for p,q,k in ends]
def rupee():       # drawn, because the site's typeface has none
    w=7.5; L=lambda *p: LineString(p).buffer(w,24)
    bowl=LineString([(-30,-46),(-12,-46)]+[T.around((-12,-23),23,a) for a in np.linspace(-math.pi/2,math.pi/2,30)]+[(-30,0)]).buffer(w,24)
    return R(unary_union([L((-32,-46),(34,-46)),L((-32,-23),(34,-23)),bowl,L((-16,0),(22,50))]),2,2)
def brand():       # the Crafeed mark, straight from the logo: the arrow's three planes
    import re; return [path_poly(d,.02) for d in re.findall(r'<path class="cls-[275]" d="([^"]+)"',open(T.HERE+'/../../apps/web/site/img/logo.svg').read())]+[Polygon([(172.96,46.55),(108.03,111.47),(0,3.45),(129.83,3.45)])]
def bag():         # the whole business in one bag. Press the ad, the wheels turn, a coin goes up in the lift and rolls home
    t=toy('bag','blue',((134,286),(586,286),(92,742),(628,742))); m=8.8; k=(166,372); a=(286,366); b,q=meshed(a,14,m,10,-14); c,u=meshed(b,10,m,14,14,q)
    # the ad: a pink key with a play sign on it
    t.solid(ring(*k,55,46),ST,'fix',10,30,5); t.add(plate(disc(*k,44),12,46,12),T.gloss(.95,.06,.33,rough=.1),'p:key'); t.solid(R(Polygon([(k[0]-13,k[1]-19),(k[0]-13,k[1]+19),(k[0]+20,k[1])]),4,0),NY,'p:key',40,50,3)
    wheel(t,a,m*7,14,'p:gearA',z0=12,z1=36,m=m); wheel(t,b,m*5,10,'p:gearB',z0=12,z1=36,m=m,phase=q); wheel(t,c,m*7,14,'p:gearC',z0=12,z1=36,m=m,phase=u)
    # the lift, on its own rod
    L=(576,700); rodded(t,(576,452),(576,756),6,20,[((576,440),(576,462),15),((576,742),(576,762),15)])
    nylon(t,R(rr(L[0]-44,L[1]+24,L[0]+44,L[1]+50,12).difference(disc(L[0],L[1],39)),3,0),'p:cup',14,44,6)
    # two steel rails, and the bend in between
    r=38; A=((528,524),(206,572)); B=((132,712),(526,748))
    for p,e in (A,B): t.add(rod(p,e,6.5,24),ST,'fix'); [t.solid(disc(*q_,13),NY,'fix',8,38,5) for q_ in (p,e)]
    t.solid(R(LineString(curve([(104,556),(92,610),(88,668)],20)).buffer(8),2,0),NY,'fix',8,40,5)
    # the coin: a turned disc, and the sign on it, which is the part that rolls
    c0=(L[0],L[1]); t.add(plate(disc(*c0,r),14,42,5,[(ring(*c0,33,-1).intersection(disc(*c0,32)),4,3)]),T.spun(*c0),'p:coin'); t.solid(aff.translate(aff.scale(rupee(),.40,.40,origin=(0,0)),*c0),ST,'p:sign',36,45,1.6)
    # who made it: the mark, in nylon, with a steel rim
    P=T.put(brand(),h=66,c=(318,611)); out=unary_union([g.buffer(.6) for g in P]).buffer(-.6); t.solid(out.buffer(5),ST,'fix',8,17,3)
    for g in P: t.solid(R(g.buffer(-1.2),1,1),NY,'fix',15,26,4)
    # a bell where the coin comes down
    d=(133,474); t.solid(disc(*d,33),NY,'fix',8,15,3); t.add(plate(disc(*d,29),13,34,18),T.spun(*d),'p:bell'); t.solid(disc(*d,6),ST,'p:bell',32,38,2)
    t.note(bell=d,key=k,A=a,B=b,C=c,lift=L,top=(576,476),rail1=A,rail2=B,r=r,coin=c0).save()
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
BIGONES=('bag','play','knight','tag','bead')
