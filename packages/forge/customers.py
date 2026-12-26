"""The customers. Each logo is the case; what moves inside is what the company sells."""
from shapely.ops import nearest_points
from shapely.geometry import LineString
import toys as T, math, numpy as np
from shape import *
from shapely.geometry import Polygon
import shapely.affinity as aff
def beco():        # kitchen rolls and bags: the E is three drawers, a marble runs round the C and the O
    t=T.Toy('beco',1024,300); B,E,C,O=[T.S_(g,3,2) for g in T.logo('beco',w=940,c=(512,150))]; g=[.03,.95,.012]
    for p in (B,E,C,O): t.shell(p,g,wall=8.5,H=34,ledge=2.5)
    k=940/1600; X=lambda x:512+(x-800)*k; Y=lambda y:150+(y-177)*k
    for i,(y,x) in enumerate(((40.5,800),(180,776),(318,800))):
        n=f'p:pin{i+1}'; t.add(rod((X(345),Y(y)),(X(x-46),Y(y)),3,16),T.STEEL,n); t.collar((X(x-62),Y(y)),(X(x-40),Y(y)),7.6,16,T.gloss(.95,.62,.01),n); t.coil((X(420),Y(y)),(X(x-150),Y(y)),6,f'p:spring{i+1}',16,1.3); t.collar((X(400),Y(y)),(X(422),Y(y)),7.6,16,layer='cap')
    t.note(x0=X(420),x1=X(650),y=[Y(40.5),Y(180),Y(318)],x=[X(650),X(626),X(650)],C=(X(1042),Y(178)),O=(X(1418),Y(177)),rc=141*k,ro=145*k)
    t.add(ball(X(1042)-141*k,Y(178),17,10.5),'chrome','p:ball1'); t.add(ball(X(1418)-145*k,Y(177),17,10.5),'white','p:ball2'); t.screws((X(36),Y(50)),(X(36),Y(320)),r=7.5); t.save()
def petsy():       # pets: the y is a tail, and it wags
    t=T.Toy('petsy',1024,430); G=[T.S_(g,1.6,1.2) for g in T.logo('petsy',w=930,c=(512,212))]; r=[.68,.006,.012]
    for i in (0,3,4,5,6): t.shell(G[i],r,wall=9,H=34)
    for i in (1,2): t.glass(G[i],r,z1=26)
    a=G[4].bounds; x=(G[4].intersection(box(a[0],a[1]+90,a[2],a[1]+100)).bounds); cx=(x[0]+x[2])/2; y0,y1=a[1]+22,a[3]-40
    t.collar((cx,y1),(cx,y1+14),9,17,layer='cap'); t.coil((cx,y0+58),(cx,y1),7.4,'p:spring',17,1.5); t.add(rod((cx,y0),(cx,y0+58),3.6,17),T.STEEL,'p:rod'); t.collar((cx,y0+46),(cx,y0+60),9.4,17,layer='p:rod'); t.collar((cx,y0-4),(cx,y0+12),9.4,17,T.gloss(.95,.62,.01),'p:rod')
    t.shell(G[8],r,'p:tail',wall=9,H=34); b=G[8].bounds; q=G[8].intersection(box(b[0],b[1],b[2],b[1]+60)).centroid; t.screws((q.x,q.y+4),r=9,z=8,layer='p:tail')
    for i in (7,9): t.solid(G[i],T.WHITE,'fix',2,22,4)
    p=G[0].bounds; t.screws((p[0]+22,p[1]+24),(p[0]+22,p[3]-24),r=8.5); e=G[3].centroid
    t.note(cx=cx,y0=y0+60,y1=y1,hinge=(q.x,q.y+4)).solo('tail').save()
def perfora():     # toothpaste: two plungers push it up the p and the f
    t=T.Toy('perfora',1024,350); G=[T.S_(g,.8,.7) for g in T.logo('perfora',w=940,c=(512,172),ref=range(6))][:6]; c=T.SMOKE
    for g in G: t.shell(g,c,wall=7.5,H=34,ledge=2,lip=2)
    for n,i,ya,yb in (('a',0,.30,.86),('b',3,.30,.80)):
        b=G[i].bounds; h=b[3]-b[1]; m=G[i].intersection(box(b[0],b[1]+h*.55,b[2],b[1]+h*.6)); m=min(getattr(m,'geoms',[m]),key=lambda g:g.bounds[0]).bounds if n=='a' else max(getattr(m,'geoms',[m]),key=lambda g:-abs(g.centroid.x-(b[0]+h*.36))).bounds; x=(m[0]+m[2])/2; y0,y1=b[1]+h*ya,b[1]+h*yb
        t.collar((x,y1),(x,y1+13),9.5,17,layer='cap'); t.coil((x,y0+40),(x,y1),7.6,'p:spring'+n,17,1.5); t.add(rod((x,y0),(x,y0+40),3.4,17),T.STEEL,'p:rod'+n); t.collar((x,y0+30),(x,y0+42),9.8,17,layer='p:rod'+n); t.collar((x,y0-12),(x,y0+4),9.4,17,T.gloss(.93,.93,.95),'p:rod'+n); t.note(**{n:(x,y0+42,y1)})
    t.save()
def phool():       # incense from temple flowers: the full O is a marigold, and it opens
    t=T.Toy('phool',1024,400); G=T.logo('phool',w=930,c=(512,196)); o=[.70,.46,.035]; k=930/1600
    for i in (0,6,11,25): t.glass(T.S_(G[i],3,2),o,z1=20,top=7)
    c=T.mid(G[18]); r=G[18].bounds; r=(r[2]-r[0])/2; t.shell(disc(*c,r),o,wall=9,H=30); t.glass(G[1].buffer(.8),o,z1=9,top=3); t.glass(T.S_(G[19],3,0),o,z1=16)
    fl=lambda R,n,q:unary_union([aff.rotate(aff.scale(disc(c[0]+R*.62,c[1],R*.38),1,.62),i*360/n+q,origin=c) for i in range(n)]+[disc(*c,R*.5)])
    t.add(plate(soften(fl(r-17,11,0),.6,1.4),9,15,2.4),T.gloss(.90,.58,.04),'p:big'); t.add(plate(soften(fl(r-34,9,14),.6,1.2),15,22,2.4),T.gloss(.97,.36,.008),'p:small'); t.add(plate(disc(*c,11),20,30,5),T.gloss(.62,.10,.004),'p:small')
    t.words([G[i] for i in range(28) if i not in (0,1,6,11,18,19,25)],8); t.note(c=c).save()
def cosmix():      # protein you shake: the swirl in the O spins
    t=T.Toy('cosmix',1024,290); G=[T.S_(g.buffer(1.6),2.5,1.4) for g in T.logo('cosmix',w=930,c=(512,142))]; v=[.016,.15,.010]; k=930/1600
    s=G[0]; b=s.bounds; R=(b[3]-b[1])/2; c=(b[2]-R,(b[1]+b[3])/2); cut=disc(*c,R*.80); inn=s.intersection(cut); inn=max(getattr(inn,'geoms',[inn]),key=lambda g:g.area)
    t.glass(s.difference(cut.buffer(1.5)),v,z1=20,top=7); t.shell(disc(*c,R-9),[.45,.72,.22],wall=3,H=9,floor=4,ledge=1,ledge_h=6,lip=0)
    t.glass(inn,v,'p:whirl',9,26,6); t.add(ball(*c,24,8),'chrome','cap')
    for g in G[1:]: t.glass(g,v,z1=20,top=7)
    t.note(c=c).save()
def oddgiraffe():  # stationery with a long neck: the two fs stretch
    t=T.Toy('oddgiraffe',1024,400); G=[T.S_(g,1.6,1.4) for g in T.logo('oddgiraffe',w=940,c=(512,232))]; y=T.SMOKE
    b=G[3].bounds; f=G[3]; cut=b[1]+(b[3]-b[1])*.40; up=f.intersection(box(b[0]+(b[2]-b[0])*.30,b[1]-5,b[2],cut)); up=unary_union([g for g in getattr(up,'geoms',[up]) if g.area>300]); low=f.difference(up.buffer(.6)); low=unary_union([g for g in getattr(low,'geoms',[low]) if g.area>200])
    for g in (G[0],G[1],G[2],low): t.shell(g,y,wall=7,H=32,ledge=2)
    for g in getattr(up,'geoms',[up]): t.shell(g,y,'p:neck',wall=7,H=32,ledge=2)
    s=f.intersection(box(b[0],cut+4,b[2],cut+14)); xs=[g for g in getattr(s,'geoms',[s]) if g.centroid.x>up.bounds[0]-4 and g.centroid.x<up.bounds[2]+4]
    for g in xs: x=g.centroid.x; t.add(rod((x,cut-24),(x-2,cut+34),2.6,12),T.STEEL,'p:rods')
    t.glass(G[4],y,'p:dot',0,26,8); t.note(cut=cut).solo('neck').save()
def sleepyowl():   # coffee: it wakes up
    t=T.Toy('sleepyowl'); G=T.logo('sleepyowl',h=268,c=(256,170),ref=[0]); a=T.SMOKE; whole=G[0].buffer(24); whole=T.S_(Polygon(whole.exterior).buffer(-24),1.6,1.4)
    t.shell(whole,a,wall=10,H=34); face=whole.difference(G[0].buffer(.5)).buffer(-2.5).buffer(2.5); face=max(getattr(face,'geoms',[face]),key=lambda g:g.area)
    t.solid(T.S_(face.buffer(-1),2,1),T.WHITE,'fix',7,14,2.4)
    t.solid(T.S_(G[0].intersection(whole.buffer(-12)),1,.8),T.clear([.02,.02,.025]),'fix',6,13,2.4)
    E=[T.mid(G[1]),T.mid(G[2])]; r=(G[1].bounds[2]-G[1].bounds[0])/2
    for n,c,g in (('eyeL',E[0],G[1]),('eyeR',E[1],G[2])): t.solid(T.S_(g,.8,.6),T.INK,'p:'+n,14,22,2.4)
    for n,c in (('lidL',E[0]),('lidR',E[1])): t.add(plate(disc(*c,r+5),22,32,5),T.clear([.10,.10,.11]),'p:'+n); t.add(rod((c[0]-r-2,c[1]+1),(c[0]+r+2,c[1]+1),1.3,33),T.STEEL,'p:'+n)
    H=T.put([G[i] for i in range(3,18)],w=250,c=(256,408)); t.words([T.S_(g,.6,.5) for g in H]); t.note(L=E[0],R=E[1],r=r).save()
def juicychemistry(): # skincare from plants: the dots are drops
    t=T.Toy('juicychemistry',1024,360); G=T.logo('juicychemistry',w=940,c=(512,190)); g=T.SMOKE; d=(1,4,28)
    main=[i for i in range(len(G)) if G[i].centroid.y<190+20 and i not in d and G[i].bounds[3]-G[i].bounds[1]>40]
    for i in main: t.glass(T.S_(G[i].buffer(1.3),1,1),g,z1=20,top=6)
    for n,i in enumerate(d): t.glass(disc(*T.mid(G[i]),11),[.96,.36,.003],f'p:drop{n+1}',0,24,11)
    t.note(drop=[T.mid(G[i]) for i in d]).save()
def countrybean(): # flavoured coffee: beans rattle in the letters
    t=T.Toy('countrybean',1024,300); G=[T.S_(g,1.8,1.4) for g in T.logo('countrybean',w=950,c=(512,150),ref=range(11))][:11]; c=[.018,.013,.20]
    for g in G: t.shell(g,c,wall=7.5,H=32,ledge=2)
    B=[]; 
    for n,(i,u,w) in enumerate(((0,.16,.5),(2,.13,.55),(4,.42,.62),(7,.16,.26),(9,.86,.5),(10,.14,.6))):
        b=G[i].bounds; x,y=b[0]+(b[2]-b[0])*u,b[1]+(b[3]-b[1])*w; m=G[i].buffer(-9.5); q=m.exterior.interpolate(0) if False else __import__('shapely').ops.nearest_points(m,Point(x,y))[0]; x,y=q.x,q.y; e=aff.rotate(aff.scale(disc(x,y,10.5),.78,1.12),(-14,10,0,8,-8,12)[n],origin=(x,y))
        t.add(plate(e,8,22,6,[(aff.rotate(aff.scale(disc(x,y,9),.14,1.15),(-14,10,0,8,-8,12)[n]+8,origin=(x,y)),3,1.6)],vox=.35),T.gloss(.17,.045,.012,rough=.35),f'p:bean{n+1}'); B.append((x,y))
    t.note(bean=B).save()
def necesera():    # loungewear: both sides give a little
    t=T.Toy('necesera'); G=T.logo('necesera',h=300,c=(256,180),ref=[0,1]); c=T.SMOKE
    for n,i in (('a',0),('b',1)):
        g=T.S_(G[i],3,2); b=g.bounds; t.shell(g,c,'p:'+n,wall=11,H=36,ledge=3); q=g.buffer(-20); q=max(getattr(q,'geoms',[q]),key=lambda g:g.area).bounds; x=(q[0]+q[2])/2 if n=='a' else (q[0]+q[2])/2
        x=b[0]+(b[2]-b[0])*(.36 if n=='a' else .64); t.coil((x,b[1]+52),(x,b[3]-52),13,'p:'+n,18,2.2); t.collar((x,b[1]+38),(x,b[1]+54),16,18,layer='p:'+n); t.collar((x,b[3]-54),(x,b[3]-38),16,18,layer='p:'+n)
    t.words([T.S_(g,.8,.6) for g in T.put(G[2:],w=330,c=(256,418))]); t.solo('a','b').save()
def myavni():      # menstrual wellness: a plant that opens
    t=T.Toy('myavni'); G=T.logo('myavni',w=400,c=(262,262),ref=range(16)); g=[.020,.17,.075]; P=lambda i:T.S_(G[i].buffer(.8),.8,.8)
    f=lambda i:unary_union([Polygon(r) for r in G[i].interiors]) if G[i].interiors else Polygon()
    b=(256,G[5].bounds[3]); base=(( G[5].bounds[2]+G[10].bounds[0])/2,b[1])
    for n,i in (('left',5),('right',10)): t.glass(P(i),g,'p:'+n,0,16,5); [t.add(plate(f(i).buffer(1.2),1,6,1),T.clear([.30,.72,.20]),'p:'+n) if not f(i).is_empty else 0]
    t.glass(P(7),g,'p:mid',0,18,5); [t.add(plate(f(7).buffer(1.2),1,6,1),T.clear([.30,.72,.20]),'p:mid') if not f(7).is_empty else 0]; t.add(ball(*T.mid(Polygon(G[9].exterior)),12,8.5),T.gloss(.75,.01,.05),'p:mid')
    for i in (1,3,11,15): t.shell(T.S_(G[i],1.5,1.2),g,wall=7,H=28,ledge=2)
    q=G[15].bounds; t.screws(((q[0]+q[2])/2,q[1]+16),((q[0]+q[2])/2,q[3]-16),r=6.5); t.words([T.S_(G[i],.6,.5) for i in (0,2,4,6,8,12,13,14)]); t.note(base=base).save()
def dressfolk():   # handwoven sarees: the motif turns and the corners fly
    t=T.Toy('dressfolk'); G=T.logo('dressfolk',h=300,c=(256,180),ref=[0,1,2,3],W=9000); c=[.84,.40,.03]; q=T.mid(G[1]); k=300/846; q=(268,180); a=208*k; n=41*k; d=lambda x,y,r:Polygon([(x-r,y),(x,y-r),(x+r,y),(x,y+r)])
    m=box(q[0]-a,q[1]-a,q[0]+a,q[1]+a)
    for i in range(4): m=m.difference(aff.rotate(box(q[0]-n,q[1]-a-1,q[0]+n,q[1]-a+78*k),i*90,origin=q))
    m=T.S_(m,2.5,2).difference(T.S_(d(*q,70*k),2,0)); t.shell(m,c,'p:motif',wall=8,H=34,ledge=2)
    for i in range(4): e=T.around(q,72,i*math.pi/2+math.pi/4); t.screws(e,r=8,z=7,layer='p:motif')
    for i in range(4): e=T.around(q,42,i*math.pi/2+math.pi/4); t.solid(disc(*e,6),T.BRASS,'p:motif',7,16,2)
    o=352*k
    for name,x,y in (('w',-1,0),('s',0,1),('n',0,-1)): t.glass(T.S_(d(q[0]+x*o,q[1]+y*o,71*k),3,1),[.84,.40,.03],'p:'+name,0,22,7)
    L=sorted(G[4:],key=lambda g:g.bounds[0]); U=[]
    for g in L:
        if U and g.bounds[0]<U[-1].bounds[2]: U[-1]=unary_union([U[-1],g])
        else: U.append(g)
    x=0; W=[]; h=max(g.bounds[3]-g.bounds[1] for g in U)
    for g in U: W.append(aff.translate(g,x-g.bounds[0],0)); x+=g.bounds[2]-g.bounds[0]+h*.62
    t.words([T.S_(g,.5,.4) for u in T.put(W,w=430,c=(256,424)) for g in getattr(u,'geoms',[u])]); t.note(c=q).solo('motif').save()
def animall():     # a cattle market on your phone: the ears flap
    t=T.Toy('animall'); G=T.logo('animall',h=280,c=(256,176),ref=[0,1,2,3,4]); g=[.008,.38,.14]
    for n,i in (('left',0),('right',3)): t.shell(T.S_(G[i],2,1.6),g,'p:'+n,wall=10,H=36,ledge=3); b=G[i].bounds; q=G[i].buffer(-24); q=max(getattr(q,'geoms',[q]),key=lambda g:g.area); t.screws((q.centroid.x,q.centroid.y),r=9,z=8,layer='p:'+n)
    egg=lambda g: aff.scale(T.disc(*T.mid(g),1),(g.bounds[2]-g.bounds[0])/2,(g.bounds[3]-g.bounds[1])/2)
    for n,i in (('eyes',1),('eyes',4),('nose',2)): t.solid(egg(G[i]) if n=='eyes' else G[i].convex_hull.buffer(-6).buffer(6),T.gloss(.05,.035,.03),'p:'+n,2,20,6)
    dot=lambda g: T.disc(*T.mid(g),3.6) if g.bounds[3]-g.bounds[1]<9 else T.S_(g,.6,.5); t.words([dot(g) for g in T.put(G[5:],w=330,c=(256,410))]); t.note(L=(G[0].bounds[2],G[0].bounds[3]-6),R=(G[3].bounds[0],G[3].bounds[3]-6)).solo('left','right').save()
def chaika():      # every letter is a key
    from drawn import chaika_faces, chaika as base
    t=T.Toy('chaika',1024,320); A=base()+chaika_faces(); A=T.put(A,w=940,c=(512,158)); t.shell(T.S_(A[0],2,1),[.004,.14,.66],wall=6,H=18,floor=5,ledge=2,ledge_h=9)
    for i,f in enumerate(A[1:]): t.solid(T.S_(f,2.2,1.4),T.WHITE,f'p:k{i+1}',10,28,4,.45)
    t.save()
def dekorcompany(): # furniture: two drawers slide out from the middle
    t=T.Toy('dekorcompany'); G=T.logo('dekorcompany',w=452,c=(256,256)); c=[.24,.022,.015]; y0,y1=mean(G[1].bounds,1),mean(G[2].bounds,1)
    for n,I in (('left',(1,2)),('right',(12,13))):
        for i in I: t.shell(T.S_(G[i],1.4,1.2),c,'p:'+n,wall=8,H=34)
    for y,I in ((y1,(1,13)),(y0,(2,12))): pass
    for i in (9,10): b=G[i].bounds; t.solid(T.S_(G[i],1.5,0),T.BRASS,'fix',2,22,3); 
    for i,x in ((1,.86),(2,.86),(12,.07),(13,.07)): b=G[i].bounds
    for y in (G[1].centroid.y,G[2].centroid.y): 
        t.add(rod((150,y),(362,y),2.6,13),T.STEEL,'p:bars')
    I=[0,3,4,5,6,7,8,11,14,15,16]; q=min(I,key=lambda i:G[i].area); k=min((i for i in I if i!=q),key=lambda i:G[i].distance(G[q])) # the thin line that holds the K's serif on
    G[k]=unary_union([G[k],G[q],LineString([p.coords[0] for p in nearest_points(G[k],G[q])]).buffer(.5)]); t.words([T.S_(G[i],.12,.2) for i in I if i!=q],12); t.solo('left','right').save()
def mean(b,k): return (b[k]+b[k+2])/2
def gudhgrams():   # jaggery: the ribbon on the G waves
    t=T.Toy('gudhgrams',1024,440); G=[T.S_(g,1.2,1.1) for g in T.logo('gudhgrams',w=930,c=(512,216))]; a=T.SMOKE
    for i in (1,3,11,14): t.shell(G[i],a,wall=7,H=32,ledge=2)
    for i in (0,2): t.glass(G[i],[.01,.42,.10],'p:ribbon',0,26,8)
    q=G[0].bounds; tag=[i for i in range(len(G)) if i not in (0,1,2,3,11,14)]
    for i in tag: t.solid(G[i],T.INK,'p:ink',0,8,1.6); t.out.append(G[i])
    b=G[11].bounds; j=G[11].intersection(box(b[0],b[1],b[2],b[3])); 
    t.note(root=(q[2]-6,mean(q,1)+8)).save()
def heelium():     # socks that feel like floating: it lifts off its springs
    t=T.Toy('heelium'); G=[T.S_(g,1.6,1.2) for g in T.logo('heelium',w=440,c=(256,250))]; c=[.035,.20,.065]; k=440/1600
    for n,i in (('left',0),('right',1)):
        b=G[i].bounds; t.shell(G[i],c,'p:'+n,wall=5.4,H=26,ledge=1.4,lip=2); x=b[0]+(b[2]-b[0])*(.72 if i==0 else .28); a,z=b[1]+68*k+3,b[3]-74*k-3; t.coil((x,a),(x,z),11,'p:'+n,13,1.8,6); 
    b=G[2].bounds; t.solid(G[2],T.BRASS,'p:pole',2,20,3); t.words([G[i] for i in range(3,10)]); t.solo('left','right').save()
def square(k,rgb,w0,hole,ref=0,tail=(1,),**q):
    pass
def ketofy():      # keto snacks: one big key
    t=T.Toy('ketofy'); G=T.logo('ketofy',h=290,c=(256,170),ref=[0]); b=G[0].bounds; c=[.78,.70,.004]; sq=soften(box(*b),14,0); K=[Polygon(r) for r in G[0].interiors]; K=max(K,key=lambda g:g.area)
    t.shell(sq,c,wall=14,H=38,ledge=4); m=mean(b,0),mean(b,1); cap=soften(box(m[0]-86,m[1]-86,m[0]+86,m[1]+86),16,0)
    for i,(x,y) in enumerate(((-1,-1),(1,-1),(-1,1),(1,1))): t.screws((m[0]+x*108,m[1]+y*108),r=8.5)
    for i,y in enumerate((-1,1)): t.coil((m[0]-60,m[1]+y*98),(m[0]+60,m[1]+y*98),7,'fix',16,1.5)
    t.add(plate(cap,14,34,7),T.WHITE,'p:key'); t.add(plate(T.S_(K,1.5,1),33,37.5,1.2),T.gloss(.10,.17,.006),'p:key')
    t.words([T.S_(g,.6,.5) for g in T.put(T.name([G[i] for i in range(1,25) if i not in (20,22)]),w=270,c=(256,408))]); t.note(c=m).save()
def wellversed():  # nutrition: the W is a balance
    t=T.Toy('wellversed'); G=T.logo('wellversed',h=290,c=(256,170),ref=[0]); b=G[0].bounds; c=[.003,.40,.34]; sq=soften(box(*b),14,0); W=max([Polygon(r) for r in G[0].interiors],key=lambda g:g.area); m=mean(b,0),mean(b,1); W=T.put([W],w=176,c=m)[0]
    t.shell(sq,c,wall=14,H=38,ledge=4,bosses=[(*m,20,12)])
    for x in (-1,1): t.screws((m[0]+x*108,m[1]-108),(m[0]+x*108,m[1]+108),r=8.5); X=m[0]+x*70; t.coil((X,m[1]+62),(X,m[1]+104),9,'p:s'+'ab'[x>0],16,1.7); t.collar((X,m[1]+102),(X,m[1]+114),11,16,layer='cap')
    t.add(plate(T.S_(W,3,1.6),16,32,5),T.WHITE,'p:w'); t.words([T.S_(g,.6,.5) for g in T.put(T.name(G[1:]),w=310,c=(256,396))]); t.note(c=m,legs=[(m[0]-70,m[1]+62,m[1]+104),(m[0]+70,m[1]+62,m[1]+104)]).save()
def knya():        # scrubs for doctors: a heartbeat runs under the letters
    t=T.Toy('knya',1024,350); G=[T.S_(g.buffer(1.6),1.6,1) for g in T.logo('knya',w=900,c=(512,138),bend=60,flat=9)]; c=[.16,.05,.62]
    for i,g in enumerate(G): t.glass(g,c,f'p:k{i+1}',0,22,7)
    y=284; P=[(62,y),(400,y),(424,y-10),(444,y),(462,y),(478,y-44),(500,y+34),(516,y-10),(528,y),(560,y),(584,y-12),(606,y),(962,y)]; L=[]
    for a,b in zip(P,P[1:]): n=max(2,int(math.dist(a,b)/3)); L+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
    L=np.array(L+[P[-1]]); s=np.array([np.convolve(np.pad(L[:,i],2,'edge'),np.ones(5)/5,'valid') for i in (0,1)]).T
    t.add(tube([(x,y,6) for x,y in s],3.2),T.STEEL,'fix'); t.add(ball(*P[0],14,10),T.gloss(.80,.01,.02),'p:pulse'); t.collar((52,y),(66,y),8,8,layer='fix'); t.collar((958,y),(972,y),8,8,layer='fix'); t.out.append(box(50,y-44,974,y+36)); t.note(path=P).save()
def mcleodrussel(): # tea: the rhino charges
    t=T.Toy('mcleodrussel'); G=T.logo('mcleodrussel',w=420,c=(256,262)); e=[17,18,19,20,27]; A=T.put([G[i] for i in e],h=250,c=(256,146)); g=[.006,.28,.05]; c=T.mid(unary_union(A[:4]).convex_hull); R=(A[0].bounds[2]-A[0].bounds[0])/2
    t.shell(disc(*c,126),g,wall=10,H=34); 
    for a in A[2:4]: t.solid(T.S_(a.intersection(disc(*c,112)),1,1),T.WHITE,'fix',7,15,2)
    t.add(plate(T.S_(A[4],1,1),14,30,5),T.gloss(.03,.03,.035),'p:rhino'); t.screws((c[0]-104,c[1]),(c[0]+104,c[1]),r=8)
    rest=[G[i] for i in range(len(G)) if i not in e]; t.words([T.S_(q.buffer(.3),1,.4) for q in T.put(T.name(rest),w=400,c=(256,336))],7); t.note(c=c,foot=(A[4].bounds[0]+10,A[4].bounds[3])).save()
def newtonschool(): # Newton: the o drops
    t=T.Toy('newtonschool',1024,300); G=[T.S_(g,1.6,1.2) for g in T.logo('newtonschool',w=950,c=(512,120))]; c=[.012,.17,.78]
    for i in (0,1,2,3,5): t.shell(G[i],c,wall=7,H=32,ledge=2)
    t.shell(G[4],[.80,.02,.01],'p:apple',wall=7,H=32,ledge=2)
    for i in range(6,12): t.glass(G[i].buffer(1.6),c,z1=18,top=6)
    t.note(c=T.mid(G[4])).solo('apple').save()
def parvati():     # ethnic wear: a lotus
    t=T.Toy('parvati'); G=T.logo('parvati',h=250,c=(256,150),ref=[0,2,6,7,8,9,10,11]); m=[.86,.012,.30]; A=dict(left=(0,1,2,3,4,5),right=(10,11,12,13,14,15),mid=(6,7,8,9)); base=(256,max(G[0].bounds[3],G[11].bounds[3]))
    for n,I in A.items():
        for i in I: t.glass(T.S_(G[i],.9,.7),m if i not in (7,8,9) else [.95,.45,.01],'p:'+n,0,20,6)
    t.words([T.S_(g.buffer(.3),.5,.4) for g in T.put(T.name([G[i] for i in range(19,53)]),w=330,c=(256,392))],8); t.note(base=base).solo('left','right','mid').save()
def polkapop():    # fizzy drinks: pop
    t=T.Toy('polkapop'); G=T.logo('polkapop',w=450,c=(256,256)); g=[.03,.42,.03]; o=[.97,.42,.004]; k=450/1600
    for i in (0,1): t.shell(T.S_(G[i],3,2),g,wall=9,H=34)
    for i in range(3,9): t.shell(T.S_(G[i],1.6,1.2),g,wall=6,H=28,ledge=1.8)
    b=G[2]; c=T.mid(b); R=(b.bounds[2]-b.bounds[0])/2-1; t.shell(disc(*c,R),o,'p:pop',wall=9,H=38,ledge=3)
    for i in range(6): a=i*math.pi/3+.26; p=soften(Polygon([T.around(c,14,a+.52)]+[T.around(c,R-19,a+.12+j*.08) for j in range(11)]),5,0); t.add(plate(p,8,15,3),T.clear([.98,.66,.05]),'p:pop')
    t.glass(T.S_(G[9],1,0),[.10,.55,.01],'p:leaf',18,30,5)
    for i,q in enumerate(G[10:]): t.add(ball(*T.mid(q),20,5.6),'white','p:fizz')
    t.note(c=c,stem=(G[9].bounds[0],G[9].bounds[3])).solo('pop').save()
def raisinglobal(): # clothes in autumn colours: the leaf turns
    t=T.Toy('raisinglobal'); G=T.logo('raisinglobal',h=290,c=(256,170),ref=[0]); c=T.mid(Polygon(G[0].exterior)); R=145; t.shell(disc(*c,R),[.32,.004,.06],wall=12,H=38,ledge=4)
    leaf=disc(*c,R-1).difference(G[0]); leaf=max(getattr(leaf,'geoms',[leaf]),key=lambda g:g.area); v=unary_union(G[1:4]); leaf=T.S_(aff.scale(leaf.difference(v.buffer(.6)),.88,.88,origin=c),1,.8)
    t.solid(leaf,T.gloss(.95,.42,.03),'p:leaf',14,26,4); 
    for i in range(3): t.screws(T.around(c,122,i*2*math.pi/3+.5),r=8)
    t.words([T.S_(g,.6,.5) for g in T.put(G[4:],w=330,c=(256,412))]); t.note(c=c).save()
def sfhealth():    # gym gear: the S pulls apart like a chest expander
    t=T.Toy('sfhealth'); G=T.logo('sfhealth',h=280,c=(256,170),ref=[0,1,2]); c=[.88,.03,.012]
    t.shell(T.S_(G[1],2,1.6),c,'p:top',wall=11,H=36,ledge=3); t.shell(T.S_(G[2],2,1.6),T.SMOKE,'p:bot',wall=11,H=36,ledge=3); t.shell(T.S_(G[0],2,1.6),T.SMOKE,'p:bot',wall=11,H=36,ledge=3)
    a,b=T.mid(G[1]),T.mid(G[2]); 
    for dx in (-26,26): t.coil((a[0]+dx+20,a[1]+40),(b[0]+dx-20,b[1]-30),7,'p:coils',10,1.6)
    q=G[1].buffer(-20); q=max(getattr(q,'geoms',[q]),key=lambda g:g.area); t.screws((q.centroid.x,q.centroid.y),r=9,z=8,layer='p:top'); q=G[2].buffer(-20); q=max(getattr(q,'geoms',[q]),key=lambda g:g.area); t.screws((q.centroid.x,q.centroid.y),r=9,z=8,layer='p:bot')
    t.words([T.S_(g,.6,.5) for g in T.put(G[3:],w=330,c=(256,408))]); t.note(m=T.mid(unary_union(G[:3]))).solo('top','bot').save()
def starstuck():   # make-up: a star is born
    t=T.Toy('starstuck'); G=T.logo('starstuck',h=280,c=(256,164),ref=[0,1,2,3,4]); c=[.82,.008,.24]; m=T.mid(G[2])
    for i in (0,1,3,4): q=T.mid(G[i]); n='abcd'[(q[0]>m[0])+2*(q[1]>m[1])]; t.shell(T.S_(G[i],2.4,1.6),c,'p:'+n,wall=8,H=32,ledge=2)
    t.solid(T.S_(aff.scale(G[2],1.12,1.12),2.4,1),T.BRASS,'p:star',16,34,8); W=T.put(G[5:],w=400,c=(256,402)); y=min(g.bounds[1] for g in W); t.words([T.S_(g,.5,.4) for g in W if g.bounds[1]<y+40],8); t.note(c=m).solo('a','b','c','d').save()
def tuna():        # fashion: the arrows shoot up
    from drawn import st
    t=T.Toy('tuna'); G=T.logo('tuna',h=290,c=(256,170),ref=[0]); c=T.SMOKE; A=T.put([st(41,(12,179),(144.5,27),(277,179)),unary_union([st(41,(53.5,271),(190,115)),st(41,(235.5,271),(99,115))])],h=272,c=(256,166))
    t.shell(T.S_(A[1],3,2),[.20,.20,.22],'p:low',wall=9,H=26); up=A[0]; t.shell(T.S_(up,3,2),c,'p:up',up=10,wall=9,H=30)
    b=up.bounds; m=(b[0]+b[2])/2; t.screws((m,b[1]+32),r=8,z=18,layer='p:up'); t.words([T.S_(g,1,.6) for g in T.put(G[1:],w=330,c=(256,412))]); t.solo('low','up').save()
def vsmani():      # filter coffee: the S is the steam
    t=T.Toy('vsmani'); G=[T.S_(g.buffer(1.2),1,1) for g in T.logo('vsmani',h=440,c=(256,256))]; c=[.80,.42,.02]
    t.glass(G[0],c,'p:v',0,22,6); t.glass(G[1],[.16,.02,.30],'p:s',0,24,6)
    for i in (2,3,4,5): t.glass(G[i],c,z1=20,top=6)
    t.words(G[6:]); b=G[1].bounds; t.note(foot=((b[0]+b[2])/2,b[3]),v=(G[0].centroid.x,G[0].bounds[3])).solo('s','v').save()
