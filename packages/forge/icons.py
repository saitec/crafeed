"""The icons: one plastic, white nylon, steel, and one red part. Each has a single mechanism you can follow, and does what its word says."""
import toys as T, math, numpy as np
from shape import *
from shapely.geometry import Polygon, LineString, box
import shapely.affinity as aff
from crafeed import rr, smooth, wire
from kit import *
import kit
def case(t,poly,c,layer='shell',wall=21,**k): kit.case(t,poly,c,layer,wall*1.24,**k)   # small things need thicker walls to read as plastic
def flat(m,z,k): v,n,t=m; v=v.copy(); n=n.copy(); v[:,2]=z+(v[:,2]-z)*k; n[:,2]/=k; return v,n/np.linalg.norm(n,axis=1,keepdims=True),t   # press a round thing flatter
def funnel(c,a,b,dx,z1,z0,deg,n=200,m=150):   # an oval horn, seen from the side: wide and high at the rim, narrow and deep at the throat
    f=lambda u,v:(lambda k:np.stack([c[0]+dx*(1-u)+a*k*np.cos(v),c[1]+b*k*np.sin(v),z0+(z1-z0)*u**1.7+1.5*np.exp(-((u-.62)/.022)**2)+1.5*np.exp(-((u-.84)/.018)**2)],-1))(.02+.98*u)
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
def coil(t,a,b,R,layer,z=22,wire=3.2,turns=6): t.coil(a,b,R,layer,z,wire*.94,turns*1.4)
def oval(c,a,b): return aff.scale(disc(*c,1),a,b)
def megaphone():   # paid ads: say it louder. The plunger pulls the bell back; let go and it shouts
    t=T.Toy('megaphone'); g,p=turned_((256,256),-18)
    horn=Polygon(smooth([(92,186),(160,184),(232,166),(300,128),(352,84),(372,76),(372,402),(352,394),(300,350),(232,312),(160,294),(92,292)],14)[:,:2]).buffer(0); grip=Polygon([(136,270),(226,270),(248,452),(166,452)])
    case(t,g(R(unary_union([R(horn,12,8),grip]),18,14)),'blue',wall=21,screws=(p(203,404),p(317,167)),r=17,ribs=rib((p(150,200),p(150,280)),(p(326,100),p(326,378)),(p(204,300),p(204,380))))
    c=(388,239); t.add(plate(g(oval(c,46,177)),6,50,16,[(g(oval(c,31,158)),43,7)]),NY,'p:mouth')
    t.add(funnel(c,32,159,-7,42,10,-18),T.clear([.05,.24,.80]),'p:mouth')
    q=(c[0]-7,c[1]); t.add(plate(g(oval(q,12,56)),14,34,10),NY,'p:mouth'); t.add(plate(g(oval((q[0]+1,q[1]),5.5,25)),30,39,5),ST,'p:mouth')
    t.add(rod(p(112,239),p(350,239),6.5,24),ST,'p:mouth'); cup(t,p(292,239),p(312,239),28,29,'p:mouth')
    coil(t,p(182,239),p(292,239),20,'p:spring',27,3.4,7); cup(t,p(154,239),p(182,239),25,27)
    t.solid(g(rr(44,198,82,280,17)),RED,'p:push',6,42,14); cup(t,p(80,239),p(96,239),22,25,'p:push',ST); a=math.radians(-18); t.note(a=p(182,239),b=p(292,239),dir=(math.cos(a),math.sin(a))).save()
def pencil():      # creative: a click pencil; the spring pushes the lead all the way to the point
    t=T.Toy('pencil'); g,p=turned_((256,256),45); w=84
    body=R(Polygon([(256-w,104),(256+w,104),(256+w,340),(256+22,450),(256-22,450),(256-w,340)]),22,10); case(t,g(body),'amber',wall=20,screws=(p(256,146),),r=17.5,ribs=rib((p(204,140),p(204,340)),(p(308,140),p(308,340))))
    t.solid(g(R(Polygon([(256-23,452),(256+23,452),(256+4,510),(256-4,510)]),3,0)),T.gloss(.04,.04,.05,rough=.3),'p:lead',6,38,15)
    t.add(rod(p(256,290),p(256,440),7,24),ST,'p:lead'); cup(t,p(256,284),p(256,310),27,27,'p:lead'); cup(t,p(256,392),p(256,414),19,25)
    coil(t,p(256,206),p(256,284),22,'p:spring',27,3.5,5.5); cup(t,p(256,180),p(256,206),27,27)
    t.add(flat(lathe(p(256,74),p(256,112),[(0,w-5),(.05,w-1),(.2,w-1),(.28,w-6),(.36,w-1),(.64,w-1),(.72,w-6),(.8,w-1),(.95,w-1),(1,w-5)],2),2,.6),dict(kind='steel',rgb=[.46,.455,.45],rough=.27),'cap'); cup(t,p(256,440),p(256,458),28,25,'cap')
    t.solid(g(rr(256-w+14,16,256+w-14,86,36)),RED,'p:click',2,46,22)
    d=math.radians(135); t.note(a=p(256,206),b=p(256,284),tip=p(256,504),dir=(math.cos(d),math.sin(d))).save()
def parcel():      # Amazon: a box on a roller belt, on its way to someone's door
    t=T.Toy('parcel'); case(t,rr(88,54,424,382,26),'caramel','p:box',wall=21,screws=((136,130),(376,130)),r=16,ribs=rib(((100,166),(412,166)),((256,168),(256,360)),((192,166),(192,200)),((320,166),(320,200))))
    cup(t,(116,264),(136,264),22,26,'p:box'); coil(t,(136,264),(214,264),17,'p:box',26,3.4,5.5)
    z=[(226,53),(286,53),(286,176)]+[(286-6*i,176+(8 if i%2 else 0)) for i in range(1,10)]+[(226,176)]; t.add(plate(R(Polygon(z),1.2,.6),40,46,3),T.clear([.70,.02,.012]),'p:box')
    t.add(plate(rr(204,218,386,328,12),14,29,5),NY,'p:box'); 
    for x,w in ((224,7),(238,13),(258,5),(270,11),(289,5),(301,8)): t.solid(rr(x,240,x+w,306,1.6),T.gloss(.03,.03,.04),'p:box',28,30.6,.8,vox=.35)
    t.solid(rr(326,244,366,254,4),T.gloss(.03,.03,.04),'p:box',28,30.6,.8,vox=.35); t.solid(rr(326,264,354,274,4),T.gloss(.03,.03,.04),'p:box',28,30.6,.8,vox=.35)
    case(t,rr(48,374,464,470,30),'smoke',wall=15,H=34); q=[(118+i*92,422) for i in range(4)]
    for i,c in enumerate(q):
        n=f'p:r{i+1}'; t.add(plate(disc(*c,32),12,42,7,[(ring(*c,24,17),3,2)]),T.spun(*c),n); t.add(plate(disc(*c,9),40,49,4),NY,n); t.solid(disc(*T.around(c,20.5,.5+i),2.6),T.BLACK,n,38,40.6,.6)
    t.note(r=q,floor=374).save()
def scooter():     # quick commerce: ten minutes, two wheels, one box
    t=T.Toy('scooter'); A,B=(126,392),(404,392); K=T.gloss(.025,.025,.03,rough=.42)
    body=Polygon(smooth([(52,308),(66,266),(110,248),(180,246),(246,246),(270,270),(284,318),(306,334),(328,314),(330,264),(318,206),(314,168),(338,150),(366,162),(380,222),(400,292),(446,310),(482,350),(476,378),(402,352),(354,374),(332,398),(204,398),(180,358),(126,338),(80,354),(56,342)],40)[:,:2]).buffer(0)
    t.add(tube(smooth([(344,190,24),(338,140,30),(322,110,34),(298,102,34),(262,112,34)],14),12),ST,'cap'); t.add(tube(smooth([(302,103,34),(284,105.5,34),(258,113,34),(240,120,34)],8),17),K,'cap'); cup(t,(345,172),(341,152),19,30,'cap')
    case(t,R(body.simplify(.3).difference(disc(*B,69)).difference(disc(*A,69)),13,12),'red',wall=12.5,H=42,screws=((96,292),),r=14,ribs=rib(((150,262),(150,320)),((236,376),(330,376)),((350,200),(372,330))))
    nylon(t,rr(58,226,268,246,10),'fix',8,36,6); [nylon(t,rr(x,218,x+24,254,7),'fix',10,40,6) for x in (66,168)]
    case(t,rr(52,68,212,222,24),'red','p:box',wall=15,H=44); t.solid(R(Polygon([(142,92),(94,152),(127,152),(115,196),(168,134),(135,134),(150,92)]),3,1.5),NY,'p:box',14,40,8)
    nylon(t,rr(178,226,284,262,17),'cap',22,54,14)
    for q,n in ((A,'wa'),(B,'wb')):
        t.solid(ring(*q,62,36),K,'p:'+n,4,44,15); t.add(plate(disc(*q,38),8,32,5,[(ring(*q,30,14),8,4)]),NY,'p:'+n); t.add(plate(disc(*q,13),30,40,4),T.spun(*q),'p:'+n); n=='wa' and t.add(plate(disc(*q,14),46,56,5),T.spun(*q),'cap')
        for i in range(5): t.solid(bar(T.around(q,16,i*2*math.pi/5),T.around(q,29,i*2*math.pi/5),4),NY,'p:'+n,18,31,3)
    t.add(plate(R(LineString([(126,392),(216,344)]).buffer(11),3,3),40,50,5),ST,'cap')
    t.add(plate(R(LineString([(372,262),B]).buffer(10),3,3),40,50,5),ST,'cap'); t.add(plate(disc(*B,14),46,56,5),T.spun(*B),'cap')
    # the shock absorber: from under the seat down to the back wheel
    a,b=(272,280),(216,344); u=lambda k:(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k); t.add(rod(a,b,5.5,30),ST,'cap'); coil(t,u(.16),u(.84),17.5,'cap',34,4,5); cup(t,a,u(.18),21,34,'cap'); cup(t,u(.82),b,21,34,'cap')
    t.add(plate(disc(388,204,25),12,42,7),ST,'fix'); t.solid(disc(390,204,18),T.gloss(.99,.86,.45,rough=.1),'fix',34,50,8)
    t.note(A=A,B=B,box=(130,226)).save()
def envelope():    # email and SMS: the letter sits on a spring, it wants to be read
    t=T.Toy('envelope'); case(t,rr(38,104,474,418,34),'violet',wall=21,screws=((92,364),(420,364)),ribs=rib(((60,330),(150,262)),((452,330),(362,262))))
    t.add(plate(rr(112,146,400,306,13),14,32,6,[(bar((146,252),(200,252),5),6,4),(bar((146,278),(186,278),5),6,4)]),NY,'p:letter')
    coil(t,(256,308),(256,372),18,'p:spring',22,3.7,6); t.add(plate(rr(222,282,290,312,8),26,36,4),NY,'p:letter'); cup(t,(256,368),(256,390),23,24)
    f=R(Polygon([(38,104),(474,104),(474,118),(296,274),(216,274),(38,118)]),1,0).intersection(rr(46,112,466,410,27)).buffer(-12,48).buffer(12,48); case(t,f,'violet','p:flap',wall=16,H=26,up=40,floor=0); t.add(plate(disc(256,216,27),50,62,5),NY,'p:flap'); t.solid(disc(256,216,20),RED,'p:flap',56,76,10)
    t.info['under']=dict(flap=['p:letter']); t.note(hinge=104,cx=256,a=308,b=372).save()
def shop():        # Shopify: a shopfront. Pull the awning down and a bag pops up in the window
    t=T.Toy('shop'); case(t,rr(62,172,450,476,30),'green',wall=21,ribs=rib(((288,190),(288,462)),((74,452),(440,452))))
    f=rr(300,226,404,440,12); t.add(plate(f.difference(rr(318,244,386,360,8)).difference(rr(318,378,386,422,8)),14,38,6),NY,'p:door'); t.solid(disc(310,369,7.5),ST,'p:door',36,48,4)
    t.add(plate(rr(92,226,276,440,16).difference(rr(111,245,257,421,9)),14,34,6),NY,'fix')
    coil(t,(184,388),(184,414),25,'p:spring',20,4.4,2)
    t.add(tube([(184+23*math.cos(a),300-34*math.sin(a),20) for a in np.linspace(.0,math.pi,30)],4.6),ST,'p:pop'); t.solid(R(Polygon([(142,296),(226,296),(232,386),(136,386)]),8,0),RED,'p:pop',12,34,9)
    W=(42,470); n=7; w=(W[1]-W[0])/n; t.solid(R(unary_union([rr(W[0]+3,60,W[1]-3,160,4)]+[aff.scale(disc(W[0]+(i+.5)*w,160,1),w/2-3,25) for i in range(n)]),2,0),NY,'p:awn',36,50,3)
    for i in range(n):
        x=W[0]+i*w; q=R(unary_union([box(x+.8,66,x+w-.8,160),aff.scale(disc(x+w/2,160,1),w/2-.8,29)]),4,0)
        if i%2: t.add(plate(q,51,66,8),NY,'p:awn')
        else: t.out.append(q); t.add(plate(q,50,70,9),T.clear([.72,.05,.035]),'p:awn')
    t.solid(rr(32,50,480,82,16),NY,'cap',36,80,14); t.screws((64,66),(448,66),r=11,z=78,layer='cap')
    t.note(top=74,hinge=404,cx=184,a=388,b=414).save()
def clapper():     # make: and, action
    t=T.Toy('clapper'); case(t,rr(50,212,462,470,30),'teal',wall=21,screws=((110,410),(402,410)),ribs=rib(((66,270),(446,270)),((192,226),(192,270)),((320,226),(320,270)),((110,410),(110,300)),((402,410),(402,300)),((110,410),(402,410)),r=3.6,h=17))
    h=(88,194); y=146; g=lambda q: aff.rotate(q,-15,origin=h); y-=16; case(t,g(rr(50,y,466,y+90,22)),'teal','p:stick',wall=17,H=44,floor=.8); q=rr(50,y,466,y+90,22).buffer(-20.5)
    t.out.append(g(q)); t.add(plate(g(R(q,4,0)),9,15,2.5),T.clear([.006,.045,.10]),'p:stick')
    for i in range(4): x=112+i*84; t.solid(g(R(Polygon([(x,y),(x+52,y),(x+92,y+90),(x+40,y+90)]).intersection(q),2.5,0)),NY,'p:stick',14,27,4)
    t.add(plate(rr(58,172,118,262,24),46,58,5),ST,'fix_') if False else t.add(plate(rr(60,166,116,256,26),44,57,6),NY,'cap'); t.screws((88,194),(88,232),r=16,z=56,layer='cap')
    t.add(rod((132,352),(384,352),7,24),ST,'fix'); cup(t,(110,352),(134,352),27,27); cup(t,(378,352),(402,352),27,27); coil(t,(134,352),(216,352),20,'p:spring',27,3.5,5.5)
    t.solid(R(Polygon([(214,284),(214,420),(338,352)]),16,0),RED,'p:play',12,46,17)
    t.note(hinge=h,play=(262,352),a=(134,352),b=(216,352)).save()
def flag():        # race: everyone gets a fair start
    t=T.Toy('flag'); up=lambda x:62+18*math.sin((x-120)/300*2*math.pi); X=np.linspace(112,476,70); K=T.gloss(.030,.031,.038,rough=.17); H=274
    F=R(Polygon([(x,up(x)) for x in X]+[(x,up(x)+H) for x in X[::-1]]),18,6); case(t,F,'clear','p:cloth',wall=21,H=42)
    n,m=5,4; w=(476-112-60)/n; hh=(H-60)/m
    for i in range(n):
        for j in range(m):
            if (i+j)%2: continue
            x0=112+30+i*w; y0=30+j*hh; q=[(x,up(x)+y0+.8) for x in np.linspace(x0-.6,x0+w+.6,10)]; g=R(Polygon(q+[(x,y+hh+.2) for x,y in q[::-1]]),3.5,0); t.out.append(g); t.add(plate(g,8,30,9),T.clear([.055,.058,.070]),'p:cloth')
    t.add(rod((84,56),(84,452),16,28),dict(kind='steel',rgb=[.40,.40,.41]),'fix'); t.add(ball(84,44,28,28),RED,'fix'); nylon(t,rr(-6,434,174,484,24),'fix',5,50,16); t.screws((24,459),(144,459),r=11,z=48)
    for y in (92,268): cup(t,(84,y),(84,y+40),27,30,'p:cloth'); t.solid(rr(96,y+6,136,y+34,9),NY,'p:cloth',20,48,7)
    t.screws((124,112),(124,288),r=9.5,z=47,layer='p:cloth')
    coil(t,(84,308),(84,434),22,'p:spring',30,3.8,8); t.note(pole=84,mid=(290,200),a=308,b=434).save()
def piggy():       # feed: the ones that sell get more
    t=T.Toy('piggy'); b=aff.scale(disc(248,290,1),174,138); snout=rr(372,226,486,344,54); legs=[rr(x-40,340,x+40,474,34) for x in (164,316)]; ear=R(Polygon([(286,176),(352,96),(398,132),(404,214),(330,240)]),26,0)
    case(t,soften(unary_union([b,snout,ear]+legs),24,40),'pink',wall=21,screws=((122,268),),r=17,ribs=rib(((150,200),(330,200)),((164,396),(164,452)),((316,396),(316,452)),((96,320),(150,352)),((340,352),(400,330))))
    t.add(spring((76,268),(14,230),16,4.2,8,24),dict(kind='steel',rgb=[.42,.42,.43]),'p:tail'); cup(t,(62,259),(84,272),25,25,'cap')
    t.add(plate(disc(346,238,19),10,24,4),NY,'fix'); t.solid(disc(348,239,12.5),T.BLACK,'fix',20,44,9)
    t.out.append(box(4,210,60,290))
    t.add(plate(aff.scale(disc(452,285,1),31,42),8,40,13),T.gloss(.84,.13,.26,rough=.16),'fix')
    for y in (270,300): t.solid(aff.scale(disc(452,y,1),7,8.5),T.BLACK,'fix',36,43,3)
    G=dict(kind='gold')
    def coin(x,y,z,layer='fix',r=35,a=0,lean=0):
        k=lambda m: leaned(m,(x,y),lean,a+70); t.out.append(disc(x,y,r)); t.add(k(plate(disc(x,y,r),z,z+15,4.5,[(disc(x,y,r*.80),3.6,2.4)])),G,layer); t.add(k(plate(aff.rotate(rr(x-4.6,y-r*.44,x+4.6,y+r*.44,4),a,origin=(x,y)),z+6,z+16,2.6)),G,layer)
    for x,y,z,a in ((180,364,9,-24),(300,366,9,20),(240,371,13,6),(208,322,23,-10),(272,324,23,30)): coin(x,y,z,a=a,lean=13 if a in (-24,30) else 7)
    c=(222,112); coin(*c,26,'p:coin',48); t.solid(rr(168,130,276,150,8),T.BLACK,'fix',8,24,3); nylon(t,rr(156,140,288,170,15),'cap',22,56,12)
    t.note(coin=c,tail=(74,266)).save()
def switch():      # retire: it did its job. Slide it off, thank you, next
    t=T.Toy('switch'); O=rr(26,116,486,396,140); case(t,O,'clear',wall=21,H=46,screws=((338,176),(338,336)),r=17,ribs=rib(((338,176),(338,336)),((170,222),(410,222)),((170,290),(410,290))))
    c=(156,256); t.add(rod((150,256),(414,256),9,24),ST,'fix'); t.solid(rr(406,200,434,312,13),NY,'fix',8,44,8); t.out.append(rr(410,232,430,280,10)); t.add(plate(rr(411,226,429,286,9),42,54,8),T.clear([.004,.20,.02]),'fix'); coil(t,(246,256),(408,256),25,'p:spring',30,4,9)
    t.add(plate(disc(*c,94),10,50,14,[(ring(*c,80,74),3,2),(disc(*c,66),8,7)]),NY,'p:knob'); t.solid(R(ring(*c,40,27).difference(Polygon([c,(c[0]-30,c[1]-60),(c[0]+30,c[1]-60)])),3,0),T.gloss(.05,.05,.055,rough=.3),'p:knob',42,54,5); t.solid(rr(c[0]-6.5,c[1]-44,c[0]+6.5,c[1]-2,6),T.gloss(.05,.05,.055,rough=.3),'p:knob',42,55,5)
    t.note(knob=c,on=(358,256),a=(246,256),b=(408,256)).save()
ICONS=('megaphone','pencil','parcel','scooter','envelope','shop','clapper','flag','piggy','switch')
