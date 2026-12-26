"""The icons: one plastic, white nylon, steel, and one red part. Each has a single mechanism you can follow, and does what its word says."""
import toys as T, math, numpy as np
from shape import *
from shapely.geometry import Polygon, LineString, box
import shapely.affinity as aff
from crafeed import rr, smooth, wire
from kit import *
import kit
def case(t,poly,c,layer='shell',wall=21,screws=(),r=17.5,ribs=(),bosses=(),**k):
    from shapely.geometry import Point
    ribs,bosses=list(ribs),list(bosses); e=poly.boundary
    for x,y in screws:   # each screw post is held by the wall next to it
        q=e.interpolate(e.project(Point(x,y))); ribs.append(((x,y),(q.x,q.y),3.6,20)); bosses.append((x,y,r*1.32,0))
    kit.case(t,poly,c,layer,wall*1.24,screws=screws,r=r*.88,ribs=ribs,bosses=bosses,**k)   # small things need thicker walls to read as plastic
def flat(m,z,k): v,n,t=m; v=v.copy(); n=n.copy(); v[:,2]=z+(v[:,2]-z)*k; n[:,2]/=k; return v,n/np.linalg.norm(n,axis=1,keepdims=True),t   # press a round thing flatter
def funnel(c,a,b,dx,z1,z0,deg,n=200,m=150):   # an oval horn, seen from the side: wide and high at the rim, narrow and deep at the throat
    f=lambda u,v:(lambda k:np.stack([c[0]+dx*(1-u)+a*k*np.cos(v),c[1]+b*k*np.sin(v),z0+(z1-z0)*u**1.7+2.2*np.exp(-((u-.66)/.05)**2)],-1))(.02+.98*u)
    u,v=np.meshgrid(np.linspace(0,1,m),np.linspace(0,2*np.pi,n,endpoint=False),indexing='ij'); e=1e-3; q=np.cross(f(u+e,v)-f(u-e,v),f(u,v+e)-f(u,v-e)); q/=np.linalg.norm(q,axis=-1,keepdims=True)+1e-9; q*=np.sign(q[...,2:]+1e-9)
    x=f(u,v); w=math.radians(deg); M=np.array([[math.cos(w),-math.sin(w),0],[math.sin(w),math.cos(w),0],[0,0,1]]); o=np.array([256,256,0]); i,j=np.meshgrid(np.arange(m-1),np.arange(n),indexing='ij'); k=lambda i,j:i*n+j%n
    t=np.concatenate([np.stack([k(i,j),k(i+1,j),k(i+1,j+1)],-1).reshape(-1,3),np.stack([k(i,j),k(i+1,j+1),k(i,j+1)],-1).reshape(-1,3)]); k0=len(x.reshape(-1,3)); y=x.copy(); y[...,2]-=5; e_=np.arange(n); a0,a1=(m-1)*n+e_,(m-1)*n+(e_+1)%n; side=np.concatenate([np.stack([a0,a1,a1+k0],-1),np.stack([a0,a1+k0,a0+k0],-1)])[:,::-1]   # the back skin and the rim that joins them
    v=np.concatenate([x.reshape(-1,3),y.reshape(-1,3)]); q=np.concatenate([q.reshape(-1,3),-q.reshape(-1,3)]); t=np.concatenate([t[:,::-1],t+k0,side]); return ((v-o)@M.T+o).astype(np.float32),(q@M.T).astype(np.float32),t.astype(np.int32)
def leaned(m,c,deg,ax):   # tip a thing over a little, about its own middle
    v,n,t=m; a,b=math.radians(ax),math.radians(deg); k=np.array([math.cos(a),math.sin(a),0]); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); M=(np.eye(3)+math.sin(b)*K+(1-math.cos(b))*K@K).T; o=np.array([*c,float(v[:,2].mean())]); return ((v-o)@M+o).astype(np.float32),(n@M).astype(np.float32),t
def turned_(c,deg):
    """draw it standing straight, then turn it: one function for outlines, one for points"""
    a=math.radians(deg); return (lambda g: aff.rotate(g,deg,origin=c)),(lambda x,y:(c[0]+(x-c[0])*math.cos(a)-(y-c[1])*math.sin(a), c[1]+(x-c[0])*math.sin(a)+(y-c[1])*math.cos(a)))
def rib(*q,r=4,h=19): return [(*x,r,h) for x in q]
def coil(t,a,b,R,layer,z=22,wire=3.2,turns=6): t.coil(a,b,R,layer,z,wire*.84,turns*1.55)
def oval(c,a,b): return aff.scale(disc(*c,1),a,b)
def megaphone():   # paid ads: say it louder. The plunger pulls the bell back; let go and it shouts
    t=T.Toy('megaphone'); g,p=turned_((256,256),-18)
    horn=Polygon(smooth([(92,186),(160,184),(232,166),(300,128),(352,84),(372,76),(372,402),(352,394),(300,350),(232,312),(160,294),(92,292)],14)[:,:2]).buffer(0); grip=Polygon([(136,270),(226,270),(248,452),(166,452)])
    case(t,g(R(unary_union([R(horn,12,8),grip]),18,14)),'blue',wall=21,screws=(p(203,404),p(317,167)),r=17,ribs=rib((p(150,200),p(150,280)),(p(326,100),p(326,378)),(p(150,240),p(182,240)),(p(170,420),p(236,420)),(p(170,460),p(236,460))),bosses=((*p(150,240),7,0),(*p(326,240),7,0)))
    c=(388,239); t.add(plate(g(oval(c,46,177)),6,50,16,[(g(oval(c,31,158)),43,7)]),NY,'p:mouth')
    t.add(funnel(c,32,159,-7,42,10,-18),T.clear([.05,.27,.84]),'p:mouth')
    q=(c[0]-7,c[1]); t.add(plate(g(oval(q,12,56)),14,34,10),NY,'p:mouth'); t.add(plate(g(oval((q[0]+1,q[1]),5.5,25)),30,39,5),ST,'p:mouth')
    t.add(rod(p(112,239),p(350,239),6.5,24),ST,'p:mouth'); cup(t,p(292,239),p(312,239),28,29,'p:mouth')
    coil(t,p(182,239),p(292,239),20,'p:spring',27,3.4,7); cup(t,p(154,239),p(182,239),25,27)
    t.solid(g(rr(44,198,82,280,17)),RED,'p:push',6,42,14); cup(t,p(80,239),p(96,239),22,25,'p:push',ST); a=math.radians(-18); t.note(a=p(182,239),b=p(292,239),dir=(math.cos(a),math.sin(a))).save()
def pencil():      # creative: a click pencil; the spring pushes the lead all the way to the point
    t=T.Toy('pencil'); g,p=turned_((256,256),45); w=74
    body=R(Polygon([(256-w,92),(256+w,92),(256+w,330),(256+25,452),(256-25,452),(256-w,330)]),22,10); case(t,g(body),'amber',wall=20,screws=(p(256,136),p(256,366)),r=17.5,ribs=rib((p(212,130),p(212,330)),(p(300,130),p(300,330)),(p(212,250),p(300,250))),bosses=((*p(212,250),6,0),(*p(300,250),6,0)))
    t.solid(g(R(Polygon([(256-28,458),(256+28,458),(256+4,528),(256-4,528)]),3,0)),T.gloss(.04,.04,.05,rough=.3),'p:lead',6,38,15)
    t.add(rod(p(256,280),p(256,344),7,24),ST,'p:lead'); cup(t,p(256,284),p(256,308),27,27,'p:lead')
    coil(t,p(256,206),p(256,284),22,'p:spring',27,3.5,5.5); cup(t,p(256,180),p(256,206),27,27)
    [t.add(flat(lathe(p(256,y),p(256,y+16),[(0,w-5),(.18,w),(.82,w),(1,w-5)],2),2,.6),dict(kind='steel',rgb=[.42,.41,.39],rough=.25),'cap') for y in (54,70,86)]; cup(t,p(256,444),p(256,464),33,25,'cap')
    t.solid(g(rr(256-w+24,4,256+w-24,70,28)),T.gloss(.95,.35,.32),'p:click',4,20,8); t.solid(g(rr(256-w+11,-8,256+w-11,70,36)),T.clear([.62,.012,.012]),'p:click',2,46,22)
    d=math.radians(135); t.note(a=p(256,206),b=p(256,284),tip=p(256,520),dir=(math.cos(d),math.sin(d))).save()
def parcel():      # Amazon: a box on a roller belt, on its way to someone's door
    t=T.Toy('parcel').solo('box'); case(t,rr(88,78,424,382,24),'caramel','p:box',wall=21,screws=((136,158),(376,158)),r=16,ribs=rib(((136,158),(376,158)),((176,158),(176,344)),((336,158),(336,344)),((110,316),(402,316))),bosses=((176,316,7,0),(336,316,7,0),(176,158,7,0),(336,158,7,0)))
    case(t,rr(70,48,442,124,20),'caramel','p:box',wall=13,H=34,up=30,ribs=rib(((120,62),(120,110)),((392,62),(392,110))))   # the lid
    cup(t,(116,264),(136,264),22,26,'p:box'); coil(t,(136,264),(214,264),17,'p:box',26,3.4,5.5)
    z=[(226,47),(286,47),(286,186)]+[(286-6*i,186+(8 if i%2 else 0)) for i in range(1,10)]+[(226,186)]; t.add(plate(R(Polygon(z),1.2,.6),65,71,2.4),T.gloss(.90,.74,.50,rough=.40),'p:box')
    t.add(rod((116,264),(396,264),6.5,17),ST,'p:box'); cup(t,(382,264),(400,264),20,24,'p:box'); t.add(plate(rr(204,218,372,328,12),14,29,5),NY,'p:box')
    for x,w in ((224,7),(238,13),(258,5),(270,11),(289,5),(301,8)): t.solid(rr(x,240,x+w,306,1.6),T.gloss(.03,.03,.04),'p:box',28,30.6,.8,vox=.35)
    t.solid(rr(322,244,356,254,4),T.gloss(.03,.03,.04),'p:box',28,30.6,.8,vox=.35); t.solid(rr(322,264,346,274,4),T.gloss(.03,.03,.04),'p:box',28,30.6,.8,vox=.35)
    case(t,rr(48,374,464,470,30),'smoke',wall=15,H=34); q=[(118+i*92,422) for i in range(4)]
    for i,c in enumerate(q):
        n=f'p:r{i+1}'; t.add(plate(disc(*c,32),12,42,7,[(ring(*c,24,17),3,2)]),T.spun(*c),n); t.add(plate(Polygon([T.around(c,13,.3+i+k*math.pi/3) for k in range(6)]).buffer(1.5),38,49,3),T.STEEL,n)
    t.note(r=q,floor=374).save()
def scooter():     # quick commerce: ten minutes, two wheels, one box
    t=T.Toy('scooter'); A,B=(126,392),(404,392); K=T.gloss(.025,.025,.03,rough=.42)
    body=Polygon(smooth([(52,308),(66,266),(110,248),(180,246),(246,246),(270,270),(284,318),(306,334),(328,314),(322,264),(308,206),(304,168),(336,146),(372,160),(390,222),(408,292),(446,310),(482,350),(476,378),(402,352),(354,374),(332,398),(204,398),(180,358),(126,338),(80,354),(56,342)],40)[:,:2]).buffer(0)
    t.add(tube(smooth([(344,190,24),(338,140,30),(322,110,34),(298,102,34),(262,112,34)],14),12),ST,'cap'); t.add(tube(smooth([(302,103,34),(284,105.5,34),(258,113,34),(240,120,34)],8),17),K,'cap'); cup(t,(345,172),(341,152),19,30,'cap')
    case(t,R(body.simplify(.3).difference(disc(*B,69)).difference(disc(*A,69)),13,12),'red',wall=14.5,H=42,screws=((96,292),),r=14,ribs=rib(((150,262),(150,320)),((236,376),(330,376)),((350,200),(372,330))))
    nylon(t,rr(66,218,276,250,14),'cap',10,46,13)
    case(t,rr(64,76,214,218,24),'red','p:box',wall=15,H=44); [(t.add(rod((x,200),(x,240),7,24),ST,'cap'),cup(t,(x,208),(x,222),13,34,'cap')) for x in (94,184)]; t.solid(R(Polygon([(142,92),(94,152),(127,152),(115,196),(168,134),(135,134),(150,92)]),3,1.5),NY,'p:box',14,40,8)
    for q,n in ((A,'wa'),(B,'wb')):
        t.solid(ring(*q,62,36),K,'p:'+n,4,44,15); t.add(plate(disc(*q,38),8,32,5,[(ring(*q,30,14),8,4)]),NY,'p:'+n); t.add(plate(disc(*q,13),30,40,4),T.spun(*q),'p:'+n); n=='wa' and t.add(plate(disc(*q,14),46,56,5),T.spun(*q),'cap')
        for i in range(5): t.solid(bar(T.around(q,16,i*2*math.pi/5),T.around(q,29,i*2*math.pi/5),4),NY,'p:'+n,18,31,3)
    t.add(rod((126,392),(216,344),9,46),ST,'cap')
    t.add(rod((372,250),B,9.5,46),ST,'cap'); cup(t,(366,226),(376,264),17,46,'cap'); t.add(plate(disc(*B,14),46,56,5),T.spun(*B),'cap')
    # the shock absorber: from under the seat down to the back wheel
    a,b=(272,280),(216,344); u=lambda k:(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k); t.add(rod(a,b,5.5,30),ST,'cap'); coil(t,u(.16),u(.84),17.5,'cap',34,4,5); cup(t,a,u(.18),21,34,'cap'); cup(t,u(.82),b,21,34,'cap')
    t.add(plate(disc(388,204,25),12,42,7),ST,'fix'); t.solid(disc(390,204,18),T.gloss(.99,.86,.45,rough=.1),'fix',34,50,8)
    t.note(A=A,B=B,box=(130,226)).save()
def envelope():    # email and SMS: the letter sits on a spring, it wants to be read
    t=T.Toy('envelope'); case(t,rr(38,104,474,418,34),'violet',wall=21,screws=((92,364),(420,364)),ribs=rib(((60,330),(150,262)),((452,330),(362,262)),((92,364),(214,364)),((298,364),(420,364)),((170,364),(170,410)),((342,364),(342,410))),bosses=((170,364,7,0),(342,364,7,0)))
    t.add(plate(rr(112,146,400,306,13),14,32,6,[(bar((322,262),(378,262),5),6,4),(bar((338,284),(378,284),5),6,4)]),NY,'p:letter')
    t.solid(R(unary_union([rr(128,232,204,288,22),Polygon([(140,270),(166,284),(134,300)])]),3,2),T.gloss(.03,.50,.16,rough=.25),'p:letter',30,44,8)
    for x in (149,166,183): t.solid(disc(x,260,5.6),NY,'p:letter',42,48,3)
    coil(t,(256,308),(256,372),18,'p:spring',22,3.7,6); t.add(plate(rr(230,288,282,312,8),26,36,4),NY,'p:letter'); cup(t,(256,368),(256,390),23,24)
    f=R(Polygon([(38,104),(474,104),(474,118),(292,240),(220,240),(38,118)]),1,0).intersection(rr(46,112,466,410,27)).buffer(-12,48).buffer(12,48); case(t,f,'violet','p:flap',wall=16,H=26,up=40,floor=0); t.add(plate(disc(256,213,25),50,62,5),NY,'p:flap'); t.solid(disc(256,213,18.5),RED,'p:flap',56,76,10)
    t.info['under']=dict(flap=['p:letter']); t.note(hinge=104,cx=256,a=308,b=372).save()
def shop():        # Shopify: a shopfront. Pull the awning down and a bag pops up in the window
    t=T.Toy('shop'); case(t,rr(62,172,450,476,30),'green',wall=21,ribs=rib(((288,190),(288,462)),((288,214),(440,214)),((344,190),(344,214)),((396,190),(396,214))),bosses=((288,214,7,0),))
    f=rr(298,222,408,454,13); t.add(plate(f.difference(rr(312,236,394,372,8)).difference(rr(312,386,394,440,8)),14,40,6),NY,'p:door'); t.solid(rr(304,228,402,448,9),T.clear([.30,.62,.20]),'p:door',16,24,3); t.add(tube([(336,272,26),(353,250,28),(370,272,26)],2.2),ST,'p:door'); t.solid(rr(327,270,379,304,8),RED,'p:door',26,38,6); t.add(tube([(353+11*math.cos(a),283+7*math.sin(a),39) for a in np.linspace(.15,math.pi-.15,20)],2.3),NY,'p:door'); t.solid(disc(312,379,9),ST,'p:door',36,50,5)   # a frosted pane, all the way down
    t.add(plate(rr(92,226,276,440,16).difference(rr(103,237,265,421,9)),14,34,6),NY,'fix')
    coil(t,(184,374),(184,410),25,'p:spring',20,4.4,3); nylon(t,rr(142,404,226,424,7),'fix',12,32,5)   # the bag's spring stands on a shelf
    t.add(tube([(184+27*math.cos(a),290-40*math.sin(a),20) for a in np.linspace(.0,math.pi,30)],4.6),ST,'p:pop'); t.solid(R(Polygon([(134,286),(234,286),(242,376),(126,376)]),8,0),RED,'p:pop',10,36,15); t.solid(R(Polygon([(147,298),(221,298),(222,305),(146,305)]),3,0),T.gloss(.40,.005,.006,rough=.3),'p:pop',34,37,1)
    t.solid(rr(306,232,400,446,9),T.clear([.95,.55,.10]),'fix',7,12,2)   # somebody left the light on in there
    for y,cs in ((300,(326,)),(362,(322,346)),(424,(330,))):   # shelves, and what is on them
        nylon(t,rr(309,y,397,y+7,3),'fix',11,22,2); [t.solid(rr(cx-10,y-(24 if n else 30),cx+10,y,4),RED if (n+y)%2 else T.clear([.27,.50,.02]),'fix',12,24,4) for n,cx in enumerate(cs)]
    U,V=(72,440),(34,478); n=7; X=lambda i,y: (lambda f: (U[0]+(U[1]-U[0])*i/n)*(1-f)+(V[0]+(V[1]-V[0])*i/n)*f)((y-66)/94); w=(V[1]-V[0])/n   # the awning leans out: narrow at the wall, wide over the street
    for i in range(n):
        q=lambda e: R(unary_union([Polygon([(X(i,66)+e,66),(X(i+1,66)-e,66),(X(i+1,160)-e,160),(X(i,160)+e,160)]),aff.scale(disc((X(i,160)+X(i+1,160))/2,160,1),w/2-e,27)]),4,0)
        t.solid(q(3),NY,'p:awn',30,38,3); t.out.append(q(.8))
        if i%2: t.add(plate(q(.8),51,66,8),NY,'p:awn')
        else: t.add(plate(q(.8),50,70,9),T.clear([.27,.50,.02]),'p:awn')
    t.solid(rr(54,50,458,82,16),NY,'cap',36,80,14); t.screws((84,66),(428,66),r=11,z=78,layer='cap')
    t.note(top=74,hinge=404,cx=184,a=374,b=412).save()
def clapper():     # make: and, action
    t=T.Toy('clapper').solo('stick'); case(t,rr(50,212,462,470,30),'teal',wall=21,screws=((110,410),(402,410)),ribs=rib(((66,268),(446,268)),((110,410),(402,410)),((196,410),(196,460)),((316,410),(316,460)),((400,268),(400,330)),((190,268),(190,238)),((322,268),(322,238)),r=3.6,h=17),bosses=((196,410,7,0),(316,410,7,0),(400,268,7,0)))
    h=(88,194); y=146; g=lambda q: aff.rotate(q,-15,origin=h); y-=16; case(t,g(rr(50,y,466,y+90,22)),'teal','p:stick',wall=17,H=44,floor=.8); q=rr(50,y,466,y+90,22).buffer(-20.5)
    t.out.append(g(q)); t.add(plate(g(R(q,4,0)),9,15,2.5),T.clear([.006,.045,.10]),'p:stick')
    for i in range(4): x=112+i*84; t.solid(g(R(Polygon([(x,y),(x+52,y),(x+92,y+90),(x+40,y+90)]).intersection(q),2.5,0)),NY,'p:stick',14,33,6)
    t.add(plate(rr(58,172,118,262,24),46,58,5),ST,'fix_') if False else t.add(plate(rr(66,164,122,258,26),44,57,6),NY,'cap'); t.screws((94,194),(94,232),r=13.5,z=56,layer='cap')
    t.add(rod((132,352),(384,352),7,24),ST,'fix'); cup(t,(110,352),(134,352),27,27); cup(t,(378,352),(402,352),27,27); coil(t,(134,352),(216,352),20,'p:spring',27,3.5,5.5)
    t.solid(R(Polygon([(214,284),(214,420),(338,352)]),16,0),RED,'p:play',12,46,17)
    t.note(hinge=h,play=(262,352),a=(134,352),b=(216,352)).save()
def flag():        # race: everyone gets a fair start
    t=T.Toy('flag').solo('cloth'); up=lambda x:62+18*math.sin((x-120)/300*2*math.pi); X=np.linspace(128,486,70); K=T.gloss(.030,.031,.038,rough=.17); H=274
    F=R(Polygon([(x,up(x)) for x in X]+[(x,up(x)+H) for x in X[::-1]]),18,6); case(t,F,'red','p:cloth',wall=21,H=42)
    n,m=5,4; w=(486-128-60)/n; hh=(H-60)/m
    for i in range(n):
        for j in range(m):
            if (i+j)%2: continue
            x0=128+30+i*w; y0=30+j*hh; q=[(x,up(x)+y0+.8) for x in np.linspace(x0-.6,x0+w+.6,10)]; g=R(Polygon(q+[(x,y+hh+.2) for x,y in q[::-1]]),3.5,0); t.out.append(g); t.add(plate(g,8,30,9),T.clear([.022,.023,.03]),'p:cloth')
    t.add(rod((100,56),(100,452),16,28),dict(kind='steel',rgb=[.40,.40,.41]),'fix'); t.add(ball(100,44,28,28),RED,'fix'); nylon(t,rr(5,434,195,484,24),'fix',5,50,16); t.screws((34,459),(166,459),r=11,z=48)
    for y in (92,268): cup(t,(100,y),(100,y+40),27,30,'p:cloth'); t.solid(rr(112,y+6,152,y+34,9),NY,'p:cloth',20,48,7)
    t.screws((140,112),(140,288),r=9.5,z=47,layer='p:cloth')
    coil(t,(100,308),(100,434),22,'p:spring',30,3.8,8); t.note(pole=100,mid=(290,200),a=308,b=434).save()
def piggy():       # feed: the ones that sell get more
    t=T.Toy('piggy').solo('coin'); b=aff.scale(disc(248,290,1),174,138); snout=rr(368,220,490,350,60); legs=[rr(x-40,340,x+40,474,34) for x in (164,316)]; ear=R(Polygon([(276,184),(332,104),(392,122),(410,214),(330,240)]),38,0)
    case(t,soften(unary_union([b,snout,ear]+legs),24,40),'pink',wall=21,screws=((122,268),),r=17,ribs=rib(((164,410),(164,452)),((316,410),(316,452)),((346,238),(300,172)),((346,238),(420,224)),((346,238),(330,300)),((122,268),(222,312))),bosses=((222,312,7,0),(346,238,30,0)))
    t.add(tube([(80-50*s_-17*math.sin(s_*3*math.pi)*(1-.35*s_),264-10*s_-19*(1-math.cos(s_*3*math.pi))*(1-.3*s_),20+22*s_) for s_ in np.linspace(0,1,110)],5.6),dict(kind='steel',rgb=[.36,.35,.33],rough=.24),'p:tail'); cup(t,(64,263),(86,272),21,25,'cap')
    t.add(plate(disc(346,238,19),10,24,4),NY,'fix'); t.solid(disc(348,239,12.5),T.BLACK,'fix',20,44,9)
    t.out.append(box(4,210,60,290))
    t.add(plate(aff.scale(disc(454,285,1),35,47),8,40,13),T.gloss(.84,.13,.26,rough=.16),'fix')
    for y in (270,300): t.solid(aff.scale(disc(452,y,1),7,8.5),T.BLACK,'fix',36,43,3)
    for x in (181,263): nylon(t,rr(x-6,204,x+6,326,6),'fix',9,34,5)   # a chute: a coin has one way to go, down
    G=dict(kind='gold')
    def coin(x,y,z,layer='fix',r=35,a=0,lean=0):
        k=lambda m: leaned(m,(x,y),lean,a+70); t.out.append(disc(x,y,r)); t.add(k(plate(disc(x,y,r),z,z+15,4.5,[(disc(x,y,r*.80),3.6,2.4)])),G,layer); t.add(k(plate(aff.rotate(rr(x-4.6,y-r*.44,x+4.6,y+r*.44,4),a,origin=(x,y)),z+6,z+16,2.6)),G,layer)
    for x,y,z,a in ((186,374,8,-24),(290,376,8,20),(238,356,27,6)): coin(x,y,z,a=a,lean=5,r=40)
    coin(222,276,14,a=8,lean=4,r=33)
    c=(222,147); lip=oval((222,182),62,17); nylon(t,lip,'p:slot',34,52,7); t.solid(oval((222,180),47,8),T.BLACK,'p:slot',48,53,2); t.out.append(lip)   # a slot you can see into, a little from above
    coin(*c,40,'p:coin',46); nylon(t,R(lip.intersection(box(100,184,340,220)),4,0),'cap',50,64,6)
    t.note(coin=c,tail=(74,266)).save()
def lounger():     # retire: an old ad, on a deck chair, under a parasol. It earned it
    t=T.Toy('lounger').solo('shade'); g,p=turned_((296,110),-8); C,R0,H0,Y=306,186,118,160; w=2*R0/5
    case(t,rr(30,430,482,484,25),'amber',wall=14,H=34,ribs=rib(*[((x,440),(x,474)) for x in (90,150,412)],h=14))   # the beach
    t.add(rod(p(C,130),p(C,456),8.5,20),ST,'fix'); cup(t,p(C,428),p(C,460),19,27); cup(t,p(C,250),p(C,268),17,26); coil(t,p(C,180),p(C,250),17,'p:spring',24,3.8,5.5)   # a spring holds the parasol up
    dome=Polygon([(C+R0*math.cos(a),Y-H0*math.sin(a)) for a in np.linspace(0,math.pi,80)]); dome=unary_union([dome]+[aff.scale(disc(C-R0+(i+.5)*w,Y-2,1),w/2-1,18) for i in range(5)])
    D=g(R(dome,5,0)); t.solid(D.buffer(-5),NY,'p:shade',36,41,3); e=lambda k,a: C+R0*(k/2.5-1)*math.sin(a)
    for i in range(5):   # five panels, sewn at the top
        q=Polygon([(e(i,a),Y-H0*math.cos(a)) for a in np.linspace(0,math.pi/2,40)]+[(e(i+1,a),Y-H0*math.cos(a)) for a in np.linspace(math.pi/2,0,40)]).buffer(0)
        q=g(R(unary_union([q.buffer(-1.1),aff.scale(disc(C-R0+(i+.5)*w,Y-1,1),w/2-2.2,18)]),4,0)); t.out.append(q)
        t.add(plate(q,46,66,11),NY,'p:shade') if i%2 else t.add(plate(q,46,70,13),T.clear([.02,.30,.80]),'p:shade')
    top=R(D.intersection(g(box(80,20,500,57))),4,0); t.add(plate(top,60,80,9),NY,'p:shade'); tip=p(C,38); t.add(ball(*tip,66,14),RED,'p:shade')   # the cap that holds the panels
    t.add(rod((104,436),(206,380),7,16),ST,'fix'); t.add(rod((258,436),(172,384),7,24),ST,'fix')   # the chair, from the side: two crossed legs and one long bent seat
    seat=LineString(smooth([(52,280),(158,376),(182,388),(284,366),(312,382)],14)[:,:2]).buffer(9.5); t.out.append(seat); t.add(plate(seat,12,46,9),T.clear([.02,.30,.80]),'fix')
    k,_=turned_((158,291),-48); c=rr(104,222,212,360,17); t.solid(k(c),NY,'p:ad',30,54,8); t.out.append(k(c)); t.solid(k(rr(115,233,201,319,11)),RED,'p:ad',52,64,8)   # the ad, lying back in its sunglasses
    t.solid(k(R(unary_union([rr(119,252,155,281,11),rr(161,252,197,281,11),box(150,256,166,263)]),2,0)),T.gloss(.02,.02,.025,rough=.12),'p:ad',62,73,5)
    t.solid(k(LineString([(158+15*math.cos(a),290+11*math.sin(a)) for a in np.linspace(.2,math.pi-.2,24)]).buffer(3.2)),NY,'p:ad',62,68,2)
    for y,x1 in ((330,199),(344,168)): t.solid(k(rr(117,y,x1,y+8,4)),T.gloss(.35,.36,.40),'p:ad',53,57,1.5)
    t.note(top=tip,pole=p(C,300),foot=(176,378),a=p(C,180),b=p(C,250)).save()
def review():      # read: a glass over what somebody said. The best headline is usually in a two-star review
    t=T.Toy('review'); g,p=turned_((206,206),-45); c=(206,206)
    case(t,soften(unary_union([disc(*c,180),g(rr(166,340,246,592,40))]),3,16),'violet',wall=21,r=16,screws=(p(206,552),),pale=(.80,.72,.95))
    for i in range(4): cup(t,T.around(c,139,i*math.pi/2+.785),T.around(c,158,i*math.pi/2+.785),15,22)
    b=R(unary_union([rr(112,130,300,258,34),Polygon([(150,240),(208,250),(152,302)])]),9,4); grow=lambda g: aff.translate(aff.scale(g,1.1,1.1,origin=(206,206)),0,-2); t.solid(grow(b),T.gloss(.96,.47,.012,rough=.36),'p:star',14,42,14)   # the review: a bubble with a star on it
    q=[T.around((206,197),(56 if i%2==0 else 26),-math.pi/2+i*math.pi/5) for i in range(10)]; t.solid(grow(R(Polygon(q),6,3)),NY,'p:star',38,54,7)
    a,b=p(206,424),p(206,512); t.add(rod(p(206,404),p(206,530),7,24),ST,'fix'); coil(t,a,b,19,'p:spring',26,3.6,6); cup(t,p(206,398),a,25,27,'p:slug'); cup(t,b,p(206,528),23,26)
    d=math.radians(45); t.note(c=c,a=a,b=b,dir=(math.cos(d),math.sin(d))).save()
ICONS=('megaphone','pencil','parcel','scooter','envelope','shop','clapper','flag','piggy','lounger','review')
