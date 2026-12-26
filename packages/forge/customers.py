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
def sleepyowl():   # coffee: the lids drop, then it is wide awake
    t=T.Toy('sleepyowl',1024,400); G=T.logo('sleepyowl',w=900,c=(516,198)); a=[.007,.007,.009]
    t.glass(T.S_(G[0],1.2,1),a,z1=22,top=6)
    E=[T.mid(Polygon(G[i].exterior)) for i in (1,2)]; r=(G[1].bounds[2]-G[1].bounds[0])/2
    for n,e,g in (('eyeL',E[0],G[1]),('eyeR',E[1],G[2])): t.solid(T.S_(Polygon(g.exterior),.8,.6),T.INK,'p:'+n,0,13,3); [t.add(plate(Polygon(q).buffer(.3),11,14.5,1.2),T.WHITE,'p:'+n) for q in g.interiors]
    for n,e in (('lidL',E[0]),('lidR',E[1])): t.add(plate(disc(*e,r+3),13,22,5),T.gloss(.02,.02,.024),'p:'+n)
    small=[i for i in range(3,18) if G[i].bounds[3]-G[i].bounds[1]<=60]; q=unary_union([G[i] for i in small]).bounds; cut=lambda a: Polygon([(0,0)]+[(240*math.cos(z/20*a-a/2),240*math.sin(z/20*a-a/2)) for z in range(21)])
    F=lambda x,w,e: unary_union([box(x,10,x+75,310),box(x,10,x+w,82),box(x,126 if e else 142,x+w-(0 if e else 4),194 if e else 214)]+([box(x,238,x+w,310)] if e else []))   # COFFEE is too small in the brand's file to trace, so it is drawn on the same measures
    word=[aff.translate(ring(0,0,153,80).difference(cut(1.62)),163,162),ring(428,162,152,80),F(613,166,0),F(828,162,0),F(1037,212,1),F(1298,212,1)]
    for g in T.put([soften(g,9,3) for g in word],w=q[2]-q[0],c=((q[0]+q[2])/2,(q[1]+q[3])/2)): t.glass(g,a,z1=13,top=4)
    for i in range(3,18):
        if i not in small: t.glass(T.S_(G[i],.8,.6),a,z1=20,top=6)
    t.note(L=E[0],R=E[1],r=r).save()
def juicychemistry(): # skincare from plants: the dots are drops
    t=T.Toy('juicychemistry',800,460); G=T.logo('juicychemistry',w=700,c=(400,228),exact=True); g=T.SMOKE; d=(8,17,21); tag=(2,3,4,6,9,12,13,14,15,18,22,25,26,28,29,31)
    for i in (0,1,5,7,10,11,16,19,20,23,24,27,30,34): t.glass(G[i].buffer(.9),g,z1=20,top=6)
    for n,i in enumerate(d): t.glass(disc(*T.mid(G[i]),9.8),g,f'p:drop{n+1}',0,24,9)
    t.words([G[i].buffer(.25) for i in tag],8,T.gloss(.06,.06,.065)); t.save()
def countrybean(): # flavoured coffee: little steel balls rattle in the letters, like beans in a jar
    t=T.Toy('countrybean',1024,300); G=[T.S_(g,1.8,1.4) for g in T.logo('countrybean',w=950,c=(512,150),ref=range(11))][:11]; c=[.015,.013,.115]
    for g in G: t.shell(g,c,wall=7.5,H=32,ledge=2)
    B=[]
    for n,(i,u,w) in enumerate(((0,.16,.5),(2,.13,.55),(4,.42,.62),(7,.16,.26),(9,.86,.5),(10,.14,.6))):
        b=G[i].bounds; q=nearest_points(G[i].buffer(-9.5),Point(b[0]+(b[2]-b[0])*u,b[1]+(b[3]-b[1])*w))[0]; t.add(ball(q.x,q.y,14,6.4),'chrome',f'p:bean{n+1}'); B.append((q.x,q.y))
    t.note(bean=B).save()
def necesera():    # loungewear: both sides give a little
    t=T.Toy('necesera',1024,250); G=[T.S_(g,1,.8) for g in T.logo('necesera',w=930,c=(512,122),exact=True)]; c=T.SMOKE
    for n,i in (('a',0),('b',1)):
        b=G[i].bounds; t.shell(G[i],c,'p:'+n,wall=7.5,H=34,ledge=2); x=b[0]+(b[2]-b[0])*(.42 if n=='a' else .58); y0,y1=(b[1]+44,b[3]-26) if n=='a' else (b[1]+26,b[3]-44); t.coil((x,y0),(x,y1),7.5,'p:'+n,17,1.6); t.collar((x,y0-10),(x,y0+2),9,17,layer='p:'+n); t.collar((x,y1-2),(x,y1+10),9,17,layer='p:'+n)
    for g in G[2:]: t.shell(g,c,wall=6,H=28,ledge=1.4,lip=2)
    t.solo('a','b').save()
def myavni():      # menstrual wellness: a plant that opens
    t=T.Toy('myavni'); G=T.logo('myavni',w=410,c=(262,262),ref=range(16),exact=True); g=[.010,.072,.036]; base=((G[5].bounds[2]+G[10].bounds[0])/2,G[5].bounds[3])
    for n,i in (('left',5),('right',10)): t.glass(G[i].buffer(1),g,'p:'+n,0,16,5)
    t.glass(G[7].buffer(1),g,'p:mid',0,18,5); t.glass(G[9].buffer(.6),g,'p:mid',0,16,5)
    for i in (1,3,11,15): t.shell(T.S_(G[i],1.2,1),g,wall=7,H=28,ledge=2)
    for i in (0,2,4,6,8,12,13,14): t.glass(G[i],g,z1=16,top=5)
    q=G[15].bounds; t.screws(((q[0]+q[2])/2,q[1]+16),((q[0]+q[2])/2,q[3]-16),r=6.5); t.note(base=base).save()
def dressfolk():   # handwoven sarees: the motif turns and the corners fly
    t=T.Toy('dressfolk'); G=T.logo('dressfolk',h=300,c=(256,180),ref=[0,1,2,3],W=9000); c=[.84,.40,.03]; q=T.mid(G[1]); k=300/846; q=(268,180); a=208*k; n=41*k; d=lambda x,y,r:Polygon([(x-r,y),(x,y-r),(x+r,y),(x,y+r)])
    m=box(q[0]-a,q[1]-a,q[0]+a,q[1]+a)
    for i in range(4): m=m.difference(aff.rotate(box(q[0]-n,q[1]-a-1,q[0]+n,q[1]-a+78*k),i*90,origin=q))
    m=T.S_(m,2.5,2).difference(T.S_(d(*q,70*k),2,0)); t.shell(m,c,'p:motif',wall=8,H=34,ledge=2)
    for i in range(4): e=T.around(q,72,i*math.pi/2+math.pi/4); t.screws(e,r=8,z=7,layer='p:motif')
    for i in range(4): e=T.around(q,42,i*math.pi/2+math.pi/4); t.solid(disc(*e,6),T.STEEL,'p:motif',7,16,2)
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
    from trace import pieces
    t=T.Toy('animall',1024,250); W=T.put([g for g in pieces('animall') if g.centroid.y<430],w=930,c=(512,124)); W=sorted(W,key=lambda g:g.bounds[0]); s=[g for g in W if g.bounds[0]<172]; u=unary_union(s).bounds; g=[.007,.205,.172]; k=T.gloss(.008,.13,.11)
    A=T.put(pieces('animall_mark')[:5],h=u[3]-u[1],c=((u[0]+u[2])/2,(u[1]+u[3])/2))
    for n,i in (('left',0),('right',3)): t.shell(T.S_(A[i],1.2,1),g,'p:'+n,wall=6.5,H=30,ledge=1.8)
    egg=lambda q: aff.scale(disc(*T.mid(q),1),(q.bounds[2]-q.bounds[0])/2,(q.bounds[3]-q.bounds[1])/2)
    for n,i in (('eyes',1),('eyes',4),('nose',2)): t.solid(egg(A[i]) if n=='eyes' else A[i].convex_hull.buffer(-3).buffer(3),k,'p:'+n,2,16,5)
    for q in W:
        b=q.bounds
        if q not in s: t.glass(disc(*T.mid(q),(b[2]-b[0]+b[3]-b[1])/4) if b[3]-b[1]<30 else T.S_(q,1,.8),g,z1=20,top=6)
    t.note(L=(A[0].bounds[2],A[0].bounds[3]-4),R=(A[3].bounds[0],A[3].bounds[3]-4)).solo('left','right').save()
def chaika():      # every letter is a key
    from drawn import chaika_faces, chaika as base
    t=T.Toy('chaika',1024,320); A=base()+chaika_faces(); A=T.put(A,w=940,c=(512,158)); t.glass(T.S_(A[0],2,1),[.007,.007,.009],z1=12,top=4)
    for i,f in enumerate(A[1:]): t.solid(T.S_(f,2.2,1.4),T.gloss(.72,.10,.36,rough=.16),f'p:k{i+1}',10,28,4,.45)
    t.save()
def dekorcompany(): # furniture: COMPANY is a drawer, it slides out and shuts
    t=T.Toy('dekorcompany',1024,450); G=[T.S_(g,.7,.6) for g in T.logo('dekorcompany',w=940,c=(512,222),exact=True)]; c=[.125,.020,.014]
    for i in (0,3,5,8,11): t.shell(G[i],c,wall=8,H=34,ledge=2,lip=2)
    for i in (1,2,4,6,7,9,10): t.glass(G[i],c,'p:drawer',0,22,6)
    t.solo('drawer').save()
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
    t=T.Toy('heelium'); G=[T.S_(g,1.2,1) for g in T.logo('heelium',w=440,c=(256,250),exact=True)]; c=[.034,.165,.072]
    for n,i in (('left',1),('right',6)):
        b=G[i].bounds; t.shell(G[i],c,'p:'+n,wall=5.4,H=26,ledge=1.4,lip=2); x=b[0]+(b[2]-b[0])*(.72 if n=='left' else .28); m=G[i].intersection(box(x-1,b[1],x+1,b[3])); y=sorted(q.bounds for q in m.geoms); y=sorted(y,key=lambda q:q[1]); t.coil((x,y[0][3]+1),(x,y[1][1]-1),9,'p:'+n,13,1.6,6)
    t.glass(G[5],c,'p:pole',2,22,6)
    for i in (0,2,3,4,7,8,9): t.glass(G[i],c,z1=18,top=5)
    t.solo('left','right').save()
def ketofy():      # keto snacks: the K is a key
    t=T.Toy('ketofy',1024,360); I=[1,5,10,13,17,19]; G=T.logo('ketofy',w=930,c=(512,176),exact=True); b=G[0].bounds; c=[.62,.195,.005]; sq=soften(box(*b),9,0); K=max([Polygon(r) for r in G[0].interiors],key=lambda g:g.area)
    t.shell(sq,c,wall=13,H=36,ledge=4,bosses=[(*T.mid(K),20,10)]); f=lambda d,r:soften(box(b[0]+d,b[1]+d,b[2]-d,b[3]-d),r,0); t.solid(f(25,4).difference(f(29.5,2)),T.WHITE,'fix',6,14,1.6)
    t.add(plate(T.S_(K.buffer(1),1.5,1),14,30,4.5),T.WHITE,'p:key')
    for i in I: t.shell(T.S_(G[i],1.4,1),T.SMOKE,wall=7,H=30,ledge=1.8)
    t.words([G[i].buffer(.4) for i in range(23) if i not in I+[0]],8); t.note(c=T.mid(K)).save()
def wellversed():  # nutrition: the W is a balance
    t=T.Toy('wellversed',1024,270); G=T.logo('wellversed',w=930,c=(512,128),ref=[i for i in range(34)],exact=True); c=[.010,.31,.275]; big=(0,4,9,12,14,17,20,23,26,30)
    for i in big: t.shell(T.S_(G[i],1.2,1),c,'p:w' if i==0 else 'shell',wall=7,H=32,ledge=2)
    t.words([G[i].buffer(.15) for i in range(34) if i not in big],8,T.gloss(.020,.33,.295)); t.note(c=T.mid(G[0])).solo('w').save()
def knya():        # scrubs for doctors: the four petals open
    t=T.Toy('knya',1024,350); G=[T.S_(g,1.2,1) for g in T.logo('knya',w=930,c=(512,172),exact=True)]; c=[.098,.032,.38]
    for n,i in zip('abcd',(1,3,0,2)): t.shell(G[i],c,'p:'+n,wall=9,H=34,ledge=2.4)
    for i in (4,5,6,7): t.shell(G[i],c,wall=9,H=34,ledge=2.4)
    b=G[4].bounds; t.screws((b[0]+23,b[1]+26),(b[0]+23,b[3]-26),r=8.5); t.solo('a','b','c','d').save()
def mcleodrussel(): # tea: the elephant charges
    t=T.Toy('mcleodrussel',720,480); G=T.logo('mcleodrussel',w=640,c=(360,234),exact=True); big=(0,1,2,4,5,12,15,17,18,19,20,21); a=[.007,.007,.009]
    for i in (8,9): t.shell(T.S_(G[i],1,1),T.SMOKE,wall=7,H=30,ledge=1.8)
    for i in (6,7): t.out.append(G[i]); t.solid(G[i].buffer(.4),T.INK,'fix',0,8,1.6)
    for i in (10,11): t.solid(G[i].buffer(.2),T.gloss(.012,.012,.014),'p:rhino',2,18,2.2,.3)
    for i in big: t.glass(G[i],a,z1=16,top=5)
    t.words([G[i].buffer(.15) for i in (3,13,14,16)],6); q=unary_union([G[10],G[11]]).bounds; t.note(c=((q[0]+q[2])/2,(q[1]+q[3])/2),foot=(q[0]+10,q[3])).save()
def newtonschool(): # Newton: the shield drops
    from shape import svg_paths,path_poly
    t=T.Toy('newtonschool',1024,250); D=[path_poly(d,evenodd=True) for d in svg_paths(T.HERE+'/logos/newtonschool.svg')]; D=T.put(D,w=940,c=(512,100),ref=range(4,len(D))) if 0 else T.put(D,w=940,c=(512,100)); S=D[:4]; a=[.007,.007,.009]
    for i,c in enumerate(([.17,.29,.66],[.13,.58,.68],[.17,.66,.50],[.13,.58,.68])):
        q=S[i]
        for z in S[i+1:]: q=q.difference(z)
        t.glass(q.buffer(.15),c,'p:apple',0,24,4)
    for g in D[4:]: t.glass(g if len(t.o)<14 else g.buffer(.3),a,z1=18,top=5)
    t.note(c=T.mid(S[0])).solo('apple').save()
def parvati():     # ethnic wear: a lotus
    t=T.Toy('parvati',1024,390); G=T.logo('parvati',w=930,c=(512,192),smooth=4,W=9000,sig=8,reach=12); m=[.80,.040,.27]; n=T.gloss(.030,.045,.19); L=[g for g in G if g.bounds[2]<360]; L=[g for g in L if g.bounds[0]<320 and g.centroid.x<300]; mx=(min(g.bounds[0] for g in L)+max(g.bounds[2] for g in L))/2; base=(mx,max(g.bounds[3] for g in L))
    rest=[g for g in G if g not in L]; bar_=[g for g in rest if g.bounds[3]-g.bounds[1]>150 and g.bounds[2]-g.bounds[0]<20]; words=[g for g in rest if g not in bar_ and g.bounds[0]>400]
    for g in L: x=T.mid(g)[0]-mx; t.glass(T.S_(g.buffer(.6),.7,.6),m,'p:'+('mid' if abs(x)<34 else 'left' if x<0 else 'right'),0,20,6)
    for g in bar_: t.out.append(g); t.solid(g.buffer(.4),T.gloss(.25,.25,.27),'fix',0,7,1.4)
    for g in words:
        y=T.mid(g)[1]; h=g.bounds[3]-g.bounds[1]; t.out.append(g); t.solid(g.buffer(.3),T.gloss(.66,.030,.21) if h<40 and 180<y<250 else n,'fix',0,10 if h>34 else 8,1.6,.4)
    t.note(base=base).solo('left','right','mid').save()
def polkapop():    # fizzy drinks: pop. White letters need something behind them, so they sit on the blue of the can
    t=T.Toy('polkapop'); from_=T.logo('polkapop',exact=True,w=372,c=(256,256)); G=from_; W=[g for g in G if g.area>30]; R7=max(G,key=lambda g:g.area); c=T.mid(R7); R=(R7.bounds[2]-R7.bounds[0])/2; k=R/211; P=lambda x,y:(c[0]+(x-562)*k,c[1]+(y-660)*k)
    t.shell(soften(box(28,54,484,458),34,0),[.022,.072,.18],wall=13,H=38,ledge=4); t.screws((56,82),(456,82),(56,430),(456,430),r=8)
    for g in G:
        if g is R7: continue
        t.solid(T.S_(g,.7,.6),T.WHITE,'fix',7,22 if g.bounds[3]-g.bounds[1]>40 else 15,3)
    t.add(plate(disc(*c,R+2),18,24,1),T.INK,'p:pop'); t.add(plate(disc(*c,R+.6),20,36,9),T.WHITE,'p:pop')
    for x,y in ((679,602),(731,654),(664,671),(594,687),(716,723),(647,739),(579,756),(510,771),(631,808),(562,824)): t.add(ball(*P(x,y),35,5.2),T.gloss(.76,.07,.11),'p:fizz')
    a,b=P(854,364),P(718,500); mid_=((a[0]+b[0])/2,(a[1]+b[1])/2); d=((b[0]-a[0]),(b[1]-a[1])); l=math.hypot(*d); u=(-d[1]/l,d[0]/l); q=lambda s:[(a[0]+d[0]*i/24+u[0]*s*l*.215*math.sin(math.pi*i/24)**.8,a[1]+d[1]*i/24+u[1]*s*l*.215*math.sin(math.pi*i/24)**.8) for i in range(25)]
    for s_,col in ((1,[.13,.42,.035]),(-1,[.008,.19,.018])): t.glass(Polygon(q(s_)).buffer(.2),col,'p:leaf',24,38,5)
    t.note(c=c,stem=b).solo('pop').save()
def raisinglobal(): # clothes in autumn colours: the leaf turns
    t=T.Toy('raisinglobal',1024,310); G=T.logo('raisinglobal',w=930,c=(512,152),exact=True); a=Polygon(G[0].exterior); c=T.mid(a); R=(a.bounds[2]-a.bounds[0])/2; p=[.22,.0055,.062]
    t.shell(disc(*c,R),[.145,.004,.042],wall=5.5,H=30,ledge=2,floor=9); L=[Polygon(r) for r in G[0].interiors]+[g for g in getattr(a.convex_hull.difference(a),'geoms',[]) if g.area>200]
    for g in L: t.solid(T.S_(aff.scale(g,.95,.95,origin=c),.7,.4),T.WHITE,'p:leaf',10,24,3)
    for i in (2,3,7,9,11,13,4,5,6,8,10,12): t.glass(T.S_(G[i],.8,.6),p,z1=20,top=6)
    t.glass(G[1],p,z1=16,top=4); t.note(c=c).save()
def sfhealth():    # gym gear: the S pulls apart like a chest expander
    t=T.Toy('sfhealth',1024,320); G=[T.S_(g,1.2,1) for g in T.logo('sfhealth',w=940,c=(512,158),exact=True)]; c=[.66,.022,.012]; a=[.007,.007,.009]
    t.shell(G[1],c,'p:top',wall=9,H=34,ledge=2.4); t.shell(G[0],c,'p:bot',wall=9,H=34,ledge=2.4); t.shell(G[2],T.SMOKE,'p:bot',wall=9,H=34,ledge=2.4)
    for i,l in ((1,'top'),(2,'bot')): q=G[i].buffer(-17); q=max(getattr(q,'geoms',[q]),key=lambda g:g.area); q=q.representative_point(); t.screws((q.x,q.y),r=8,z=8,layer='p:'+l)
    for g in G[3:]: t.glass(g,a,z1=20,top=6)
    t.note(m=T.mid(unary_union(G[:3]))).solo('top','bot').save()
def starstuck():   # make-up: a star is born
    t=T.Toy('starstuck',1024,240); G=T.logo('starstuck',w=940,c=(512,118),exact=True); m=T.mid(G[2])
    for i in (0,1,3,4): q=T.mid(G[i]); n='abcd'[(q[0]>m[0])+2*(q[1]>m[1])]; t.shell(T.S_(G[i],1.2,.8),T.SMOKE,'p:'+n,wall=6,H=28,ledge=1.6)
    t.solid(T.S_(G[2],.6,.4),T.INK,'p:star',6,26,5); tag=(7,8,10,12,14,16,18,20,21,23,25,26)
    t.words([G[i].buffer(.35) for i in range(5,28) if i not in tag],12); t.words([G[i].buffer(.3) for i in tag],8); t.note(c=m).solo('a','b','c','d').save()
def tuna():        # fashion: the arrow shoots up
    from drawn import st
    t=T.Toy('tuna',1024,250); G=T.logo('tuna',w=930,c=(512,122)); A=T.put([unary_union([st(41,(12,179),(144.5,27),(277,179)),st(41,(53.5,271),(190,115)),st(41,(235.5,271),(99,115))])],h=G[0].bounds[3]-G[0].bounds[1],c=T.mid(box(*G[0].bounds)))[0]
    t.shell(T.S_(A,1.4,1),T.SMOKE,'p:up',wall=7,H=32,ledge=2)
    for g in G[1:]: t.glass(T.S_(g,1,.6),[.007,.007,.009],z1=20,top=6)
    t.solo('up').save()
def vsmani():      # filter coffee: the S is the steam
    t=T.Toy('vsmani'); G=[g.buffer(.8) for g in T.logo('vsmani',h=440,c=(256,256),exact=True)]; c=[.87,.43,.010]
    t.glass(G[1],c,'p:v',0,22,6); t.glass(G[4],c,'p:s',0,24,6)
    for i in (0,3,6,9,2,5,7,8): t.glass(G[i],c,z1=20,top=6)
    b=G[4].bounds; t.note(foot=((b[0]+b[2])/2,b[3]),v=(G[1].centroid.x,G[1].bounds[3])).solo('s','v').save()
