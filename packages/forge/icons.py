"""The icons: one plastic, white nylon, steel, and one red part. Each has a single mechanism you can follow, and does what its word says."""
import toys as T, math, numpy as np
from shape import *
from shapely.geometry import Polygon, box
import shapely.affinity as aff
from crafeed import rr, smooth, wire
from kit import *
def turned_(c,deg):
    """draw it standing straight, then turn it: one function for outlines, one for points"""
    a=math.radians(deg); return (lambda g: aff.rotate(g,deg,origin=c)),(lambda x,y:(c[0]+(x-c[0])*math.cos(a)-(y-c[1])*math.sin(a), c[1]+(x-c[0])*math.sin(a)+(y-c[1])*math.cos(a)))
def rib(*q,r=3,h=14): return [(*x,r,h) for x in q]
def coil(t,a,b,R,layer,z=22,wire=3.2,turns=6): t.coil(a,b,R,layer,z,wire,turns)
def oval(c,a,b): return aff.scale(disc(*c,1),a,b)
def megaphone():   # paid ads: say it louder. The plunger pulls the bell back; let go and it shouts
    t=T.Toy('megaphone'); g,p=turned_((256,256),-18)
    horn=Polygon(smooth([(92,186),(160,184),(232,166),(300,128),(352,84),(372,76),(372,402),(352,394),(300,350),(232,312),(160,294),(92,292)],14)[:,:2]).buffer(0); grip=Polygon([(136,270),(226,270),(248,452),(166,452)])
    case(t,g(R(unary_union([R(horn,12,8),grip]),18,14)),'blue',wall=21,screws=(p(203,404),),r=17,ribs=rib((p(116,205),p(116,275)),(p(330,120),p(330,212)),(p(330,266),p(330,360))))
    c=(388,239); t.add(plate(g(oval(c,45,176)),8,48,15,[(g(oval(c,29,156)),16,9)]),NY,'p:mouth'); t.solid(g(oval(c,28.5,155)),T.gloss(.015,.10,.50,rough=.22),'p:mouth',26,33,3); t.add(plate(g(oval(c,15,58)),28,46,9),NY,'p:mouth'); t.add(plate(g(oval(c,7,27)),42,51,5),ST,'p:mouth')
    t.add(rod(p(112,239),p(350,239),6.5,24),ST,'p:mouth'); cup(t,p(292,239),p(312,239),28,29,'p:mouth')
    coil(t,p(182,239),p(292,239),20,'p:spring',27,3.4,7); cup(t,p(154,239),p(182,239),25,27)
    t.solid(g(rr(44,198,82,280,17)),RED,'p:cap',6,42,14); cup(t,p(80,239),p(96,239),22,25,'p:cap',ST); a=math.radians(-18); t.note(a=p(182,239),b=p(292,239),dir=(math.cos(a),math.sin(a))).save()
def pencil():      # creative: a click pencil; the spring pushes the lead all the way to the point
    t=T.Toy('pencil'); g,p=turned_((256,256),45); w=68
    body=R(Polygon([(256-w,104),(256+w,104),(256+w,340),(256+19,456),(256-19,456),(256-w,340)]),14,6); case(t,g(body),'amber',wall=20,screws=(p(256,146),),r=16.5)
    t.solid(g(R(Polygon([(256-19,454),(256+19,454),(256+4,504),(256-4,504)]),3,0)),T.gloss(.04,.04,.05,rough=.3),'p:lead',6,38,15)
    t.add(rod(p(256,290),p(256,440),7,24),ST,'p:lead'); cup(t,p(256,284),p(256,310),27,27,'p:lead'); cup(t,p(256,392),p(256,414),19,25)
    coil(t,p(256,206),p(256,284),22,'p:spring',27,3.5,5.5); cup(t,p(256,180),p(256,206),27,27)
    for y in (76,90,104): t.add(lathe(p(256,y-8),p(256,y+8),[(0,w-3),(.18,w),(.5,w+2),(.82,w),(1,w-3)],-34),dict(kind='steel',rgb=[.55,.54,.53],rough=.28),'cap')
    t.solid(g(rr(256-w+11,8,256+w-11,82,25)),RED,'p:click',4,44,18)
    d=math.radians(135); t.note(a=p(256,206),b=p(256,284),tip=p(256,498),dir=(math.cos(d),math.sin(d))).save()
def parcel():      # Amazon: a box on a roller belt, on its way to someone's door
    t=T.Toy('parcel'); case(t,rr(92,62,420,366,24),'caramel','p:box',wall=21,screws=((142,112),(370,112)),r=15,ribs=rib(((112,250),(400,250))))
    nylon(t,rr(228,60,284,190,7),'p:box',36,47,3.5); t.solid(rr(236,182,276,187,2),T.gloss(.55,.54,.52),'p:box',46.4,47.6,.4,vox=.3)
    t.add(plate(rr(212,216,390,332,10),14,27,4),NY,'p:box'); 
    for x,w in ((230,5),(241,10),(257,4),(267,8),(281,4),(291,11),(308,5),(319,9),(334,4)): t.solid(rr(x,234,x+w,276,1.2),T.gloss(.03,.03,.04),'p:box',26,28.4,.6,vox=.35)
    t.solid(rr(230,292,316,299,3),T.gloss(.35,.35,.36),'p:box',26,28,.8,vox=.4); t.solid(rr(230,307,286,314,3),T.gloss(.35,.35,.36),'p:box',26,28,.8,vox=.4); t.solid(disc(360,303,14),RED,'p:box',24,33,4)
    case(t,rr(48,374,464,470,30),'smoke',wall=15,H=34); q=[(108+i*74,422) for i in range(5)]
    for i,c in enumerate(q):
        n=f'p:r{i+1}'; t.add(plate(disc(*c,31),12,44,8,[(ring(*c,24,12),7,3)]),NY,n); t.add(plate(disc(*c,10.5),38,47,4),T.spun(*c),n); t.solid(disc(*T.around(c,18,.5+i),4),RED if i==2 else ST,n,36,42,2)
    t.note(r=q,floor=374).save()
def scooter():     # quick commerce: ten minutes, two wheels, one box
    t=T.Toy('scooter'); A,B=(126,392),(404,392); K=T.gloss(.025,.025,.03,rough=.42)
    body=Polygon(smooth([(52,308),(66,266),(110,248),(180,246),(246,246),(270,270),(284,318),(306,334),(328,314),(330,264),(318,206),(314,168),(338,150),(366,162),(380,222),(400,292),(440,314),(466,352),(448,370),(402,352),(354,374),(332,398),(204,398),(180,358),(126,338),(80,354),(56,342)],10)[:,:2]).buffer(0)
    t.add(tube(smooth([(344,190,24),(338,140,30),(322,110,34),(298,102,34),(262,112,34)],14),9),ST,'cap'); t.add(tube(smooth([(302,103,34),(284,105.5,34),(258,113,34),(240,120,34)],8),15),K,'cap'); cup(t,(345,172),(341,152),19,30,'cap')
    case(t,R(body,10,12),'red',wall=15,H=42)
    nylon(t,rr(76,222,96,262,6),'fix',10,34,5); nylon(t,rr(150,222,170,262,6),'fix',10,34,5)
    case(t,rr(44,62,216,226,24),'red','p:box',wall=17,H=44); t.solid(R(Polygon([(142,92),(94,152),(127,152),(115,196),(168,134),(135,134),(150,92)]),3,1.5),NY,'p:box',14,40,8)
    nylon(t,rr(178,226,284,262,17),'cap',22,54,14)
    for q,n in ((A,'wa'),(B,'wb')):
        t.solid(ring(*q,62,36),K,'p:'+n,4,44,15); t.add(plate(disc(*q,38),8,32,5,[(ring(*q,30,14),8,4)]),NY,'p:'+n); t.add(plate(disc(*q,13),30,40,4),T.spun(*q),'p:'+n)
        for i in range(5): t.solid(bar(T.around(q,16,i*2*math.pi/5),T.around(q,29,i*2*math.pi/5),4),NY,'p:'+n,18,31,3)
    # the shock absorber: from under the seat down to the back wheel
    a,b=(238,292),(162,372); t.add(rod(a,b,5.5,30),ST,'cap'); coil(t,(226,304.6),(174,359.4),15,'cap',34,3.4,5); cup(t,(238,292),(224,306.7),19,34,'cap'); cup(t,(176,357.2),(162,372),19,34,'cap')
    t.add(plate(disc(388,204,25),12,42,7),ST,'fix'); t.solid(disc(390,204,18),T.gloss(.99,.86,.45,rough=.1),'fix',34,50,8)
    t.note(A=A,B=B,box=(130,226)).save()
def envelope():    # email and SMS: the letter sits on a spring, it wants to be read
    t=T.Toy('envelope'); case(t,rr(38,104,474,418,34),'violet',wall=21,screws=((90,366),(422,366)))
    t.add(plate(rr(112,150,400,322,13),14,32,6,[(bar((142,264),(256,264),5),6,4),(bar((142,290),(214,290),5),6,4)]),NY,'p:letter')
    coil(t,(256,332),(256,372),27,'p:spring',22,4,4); cup(t,(256,314),(256,334),32,24,'p:letter'); cup(t,(256,370),(256,390),32,24)
    f=R(Polygon([(76,122),(436,122),(288,266),(224,266)]),18,4); case(t,f,'violet','p:flap',wall=14,H=26,up=34,floor=0); t.add(plate(disc(256,222,27),44,56,5),NY,'p:flap'); t.solid(disc(256,222,20),RED,'p:flap',52,70,10)
    t.info['under']=dict(flap=['p:letter']); t.note(hinge=122,s=256,a=332,b=372).save()
def shop():        # Shopify: a shopfront. Pull the awning down and the lights are on
    t=T.Toy('shop'); case(t,rr(70,142,442,470,26),'green',wall=21,ribs=rib(((90,420),(262,420))))
    # the door, on its hinge, and the window with a sign that swings
    t.add(plate(rr(290,258,396,446,10),14,34,5,[(rr(308,276,378,352,7),9,4),(rr(308,370,378,428,7),5,4)]),NY,'p:door'); t.solid(rr(309,277,377,351,6),T.gloss(.10,.42,.05,rough=.2),'p:door',20,26,2); t.solid(disc(302,361,6.5),ST,'p:door',32,42,4)
    nylon(t,rr(104,246,268,262,7),'fix',10,30,6)
    for x in (146,226): coil(t,(x,264),(x,300),8,'p:s1' if x<190 else 'p:s2',20,2.5,5)
    t.solid(R(rr(118,298,254,366,14),0,0),RED,'p:sign',14,34,8); 
    nylon(t,rr(140,324,232,332,4),'p:sign',33,37,1.6); nylon(t,rr(140,342,200,349,3.5),'p:sign',33,37,1.6)
    W=(56,456); n=5; w=(W[1]-W[0])/n
    for i in range(n):
        x=W[0]+i*w; q=unary_union([box(x+.8,70,x+w-.8,176),aff.scale(disc(x+w/2,176,1),w/2-.8,34)]); q=R(q,5,0)
        if i%2: t.add(plate(q,40,60,9),NY,'p:awn')
        else: t.add(plate(q,40,60,9,vox=.5),mat('green'),'p:awn')
    t.solid(rr(44,52,468,92,18),NY,'cap',36,72,15); t.screws((74,72),(438,72),r=13,z=70,layer='cap')
    t.note(top=80,hinge=396,sx=(146,226),a=264,b=300,sign=(186,300)).save()
def clapper():     # make: and, action
    t=T.Toy('clapper'); case(t,rr(50,212,462,470,30),'teal',wall=21,screws=((102,418),(410,418)),ribs=rib(((66,276),(446,276)),((256,232),(256,276))))
    h=(88,194); y=146; g=lambda q: aff.rotate(q,-15,origin=h); case(t,g(rr(50,y,466,y+70,18)),'teal','p:stick',wall=12,H=44,floor=.6); q=rr(61,y+11,455,y+59,8)
    for i in range(4): x=128+i*82; t.solid(g(R(Polygon([(x,y),(x+44,y),(x+76,y+70),(x+32,y+70)]).intersection(q),2.5,0)),NY,'p:stick',12,37,5)
    t.add(plate(rr(58,172,118,262,24),46,58,5),ST,'fix_') if False else t.add(plate(rr(60,166,116,256,26),44,57,6),NY,'cap'); t.screws((88,194),(88,232),r=16,z=56,layer='cap')
    t.add(rod((132,352),(384,352),7,24),ST,'fix'); cup(t,(110,352),(134,352),27,27); cup(t,(378,352),(402,352),27,27); coil(t,(134,352),(216,352),20,'p:spring',27,3.5,5.5)
    t.solid(R(Polygon([(214,284),(214,420),(338,352)]),16,0),RED,'p:play',12,46,17)
    t.note(hinge=h,play=(262,352),a=(134,352),b=(216,352)).save()
def flag():        # race: everyone gets a fair start
    t=T.Toy('flag'); up=lambda x:62+18*math.sin((x-120)/300*2*math.pi); X=np.linspace(112,476,70); K=T.gloss(.022,.022,.026,rough=.3); H=274
    F=R(Polygon([(x,up(x)) for x in X]+[(x,up(x)+H) for x in X[::-1]]),18,6); case(t,F,'clear','p:cloth',wall=21,H=42)
    n,m=5,4; w=(476-112-56)/n; hh=(H-56)/m
    for i in range(n):
        for j in range(m):
            if (i+j)%2: continue
            x0=112+28+i*w; y0=28+j*hh; q=[(x,up(x)+y0+.8) for x in np.linspace(x0+.8,x0+w-.8,10)]; g=R(Polygon(q+[(x,y+hh-1.6) for x,y in q[::-1]]),7,0); t.solid(g,K,'p:cloth',7,28,7)
    t.add(rod((84,56),(84,452),14,28),ST,'fix'); t.add(ball(84,44,28,28),RED,'fix'); nylon(t,rr(22,436,146,480,21),'fix',5,50,15)
    for y in (92,268): cup(t,(84,y),(84,y+40),27,30,'p:cloth'); t.solid(rr(96,y+6,136,y+34,9),NY,'p:cloth',20,48,7)
    t.screws((124,112),(124,288),r=9.5,z=47,layer='p:cloth')
    coil(t,(84,308),(84,434),22,'p:spring',30,3.8,8); t.note(pole=84,mid=(290,200),a=308,b=434).save()
def piggy():       # feed: the ones that sell get more
    t=T.Toy('piggy'); b=aff.scale(disc(240,290,1),180,138); snout=rr(386,232,480,340,40); legs=[rr(x-36,340,x+36,472,28) for x in (164,316)]; ear=R(Polygon([(306,160),(372,112),(388,196),(330,220)]),18,0)
    case(t,soften(unary_union([b,snout,ear]+legs),12,26),'pink',wall=21,screws=((122,268),),r=16.5)
    t.add(spring((62,268),(8,236),19,5,3,24),ST,'p:tail'); cup(t,(48,260),(72,274),27,25,'cap')
    t.add(plate(disc(346,238,19),10,24,4),NY,'fix'); t.solid(disc(348,239,12.5),T.BLACK,'fix',20,44,9)
    for y in (270,302): t.solid(aff.scale(disc(450,y,1),7,9),T.BLACK,'fix',34,46,4)
    G=dict(kind='gold')
    def coin(x,y,z,layer='fix',r=35,a=0): t.add(plate(disc(x,y,r),z,z+15,4.5,[(ring(x,y,r*.80,r*.0+.1),3.4,2.4)]),G,layer); t.solid(aff.rotate(rr(x-4.4,y-r*.42,x+4.4,y+r*.42,4),a,origin=(x,y)),G,layer,z+9,z+16,2.6)
    for x,y,z,a in ((176,372,8,-24),(300,376,8,20),(238,384,10,6),(206,330,20,-10),(272,334,20,30)): coin(x,y,z,a=a)
    c=(222,112); coin(*c,26,'p:coin',48); nylon(t,rr(152,138,292,176,17),'cap',22,62,14)
    t.note(coin=c,tail=(62,268)).save()
def switch():      # retire: it did its job. Slide it off, thank you, next
    t=T.Toy('switch'); O=rr(34,140,478,372,116); case(t,O,'clear',wall=21,H=46,ribs=rib(((256,150),(256,192)),((256,320),(256,362))))
    c=(154,256); t.add(rod((150,256),(414,256),9,24),ST,'fix'); cup(t,(404,256),(430,256),33,32); coil(t,(232,256),(404,256),26,'p:spring',30,4.6,7)
    t.add(plate(disc(*c,80),10,50,14,[(disc(*c,58),7,6)]),NY,'p:knob'); t.solid(ring(*c,34,22),RED,'p:knob',42,54,5); t.solid(rr(c[0]-6,c[1]-40,c[0]+6,c[1]-6,5.5),RED,'p:knob',42,56,5) if False else None
    t.note(knob=c,on=(358,256),a=(232,256),b=(404,256)).save()
ICONS=('megaphone','pencil','parcel','scooter','envelope','shop','clapper','flag','piggy','switch')
