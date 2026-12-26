"""Crafeed's own machines: the three layers under an ad, the computer, the sorter, chai, the calendar, the flame, the loupe and the mark."""
import toys as T, math, re, numpy as np
from shape import *
from shapely.geometry import Polygon
import shapely.affinity as aff
from kit import *
ORANGE=[.98,.17,.014]; VIOLET=[.22,.045,.80]; LIME=[.13,.62,.04]; BLUE=[.012,.27,.92]; RED=T.gloss(.86,.03,.02); YEL=SKY=T.WHITE; PCB=T.gloss(.012,.05,.10,rough=.38); BOARD=dict(orange=(.19,.018,.004),violet=(.045,.010,.20),green=(.004,.075,.022),blue=(.008,.035,.10),clear=(.03,.035,.045)); CHIP=T.gloss(.014,.014,.018,rough=.42); COPPER=dict(kind='gold')
def rr(x0,y0,x1,y1,r): return box(x0+r,y0+r,x1-r,y1-r).buffer(r,48)
def smooth(pts,n=26):
    """a curve through points (centripetal enough for cables)"""
    P=[np.array(p,float) for p in pts]; P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1:i+3]
        for t in np.linspace(0,1,n,endpoint=i==len(P)-3): o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o)
def wire(t,pts,mat,r=2.2,z=12,layer='fix'):
    p=smooth([(*q,z) if len(q)==2 else q for q in pts]); t.add(tube(p,r),mat,layer)
    for e in (p[0],p[-1]): t.add(ball(*e,r*1.5,20),T.STEEL,layer)
def board(t,poly,traces=(),z=9,tone='blue'):
    if t.name=='mac': poly=soften(poly.difference(disc(98,702,23)),5,5)
    t.solid(poly,T.gloss(*BOARD[tone],rough=.24),'fix',z-5,z+3,1.6)
    for q in traces:
        t.solid(LineString(q).buffer(1.15,16),COPPER,'fix',z+2.6,z+3.6,.3,vox=.3)
        for e in (q[0],q[-1]): t.solid(ring(*e,3.4,1.3),COPPER,'fix',z+2.6,z+3.9,.3,vox=.3)
def chip(t,x,y,w,h,z=10,pins=6,side='h'):
    t.solid(rr(x-w/2,y-h/2,x+w/2,y+h/2,2),CHIP,'fix',z,z+7,1.4); t.solid(disc(x-w/2+6,y-h/2+6,1.8),T.BLACK,'fix',z+6.6,z+7.3,.2,vox=.3)
    for i in range(pins):
        for s in (-1,1):
            if side=='h': X=x-w/2+(i+.5)*w/pins; q=rr(X-1.5,y+s*(h/2+3)-3.6,X+1.5,y+s*(h/2+3)+3.6,.8)
            else: Y=y-h/2+(i+.5)*h/pins; q=rr(x+s*(w/2+3)-3.6,Y-1.5,x+s*(w/2+3)+3.6,Y+1.5,.8)
            t.solid(q,T.STEEL,'fix',z,z+2.6,.6,vox=.35)
def cap_(t,x,y,r,mat,z=8,h=14): t.solid(disc(x,y,r),mat,'fix',z,z+h,2); t.solid(disc(x,y,r-2.4),T.STEEL,'fix',z+h-1,z+h+.6,.4,vox=.35)
def mac():         # the computer the results run on
    t=T.Toy('mac',800,900); O=rr(56,40,744,770,64); F=soften(rr(120,740,680,848,26),4,4); body=soften(O.union(F),0,10); scr=rr(132,112,668,520,26); W=T.gloss(.93,.93,.95)
    case(t,body,'blue',wall=24,H=50,ledge=8,ledge_h=24,pr=30)
    t.add(plate(scr.buffer(20),6,30,8,[(scr.buffer(7),9,6)]),T.WHITE,'fix'); t.solid(scr,CHIP,'fix',18,25,3)
    # what a tube needs, down both sides
    for s in (-1,1):
        X=lambda x:400+s*x
        for i,(m,d) in enumerate(((RED,0),(INKW,7))): wire(t,[(X(300-d),150),(X(302-d),260),(X(296-d),380),(X(304-d),500),(X(270-d*2),566+d),(X(214-d*3),584+d*1.4)],m,2.3,13+i)
        t.screws((X(302),102),(X(302),702),r=13,z=9)
    board(t,rr(96,592,392,722,12),[((112,612),(170,612),(186,628),(186,644)),((112,626),(160,626),(174,640),(174,644)),((112,704),(150,704),(166,688),(166,682)),((250,644),(250,622),(262,610),(376,610)),((262,644),(262,630),(270,622),(376,622)),((264,682),(264,694),(276,706),(376,706)),((252,682),(252,700),(268,716),(330,716))],tone='blue'); chip(t,216,663,110,36,pins=10); chip(t,320,664,46,30,pins=5)
    cap_(t,364,652,11,SKY,8,20); cap_(t,364,682,9,YEL,8,17); cap_(t,116,664,10,RED,8,16)
    # transformer
    t.solid(rr(420,586,480,646,6),T.STEEL,'fix',6,20,2.4); 
    for i in range(9): t.add(tube([(430,594+i*5.6,22),(450,594+i*5.6,27),(470,594+i*5.6,22)],2.5),COPPER,'fix')
    # speaker
    c=(450,692); t.solid(disc(*c,34),T.BLACK,'fix',6,14,3); t.solid(ring(*c,37,33),T.STEEL,'fix',6,18,2); t.add(plate(disc(*c,13),12,22,6),T.spun(*c),'p:cone')
    # the drive, and a disk half way in
    d=rr(510,572,700,604,8); t.solid(d,CHIP,'cap',30,42,3); t.solid(rr(524,584,686,591,3),T.BLACK,'cap',41,43,.6); t.solid(disc(690,622,5),T.gloss(.25,.85,.12),'p:led',22,28,2.5)
    k=rr(530,560,680,712,8).difference(rr(530,700,541,713,.5)); t.add(plate(k,10,20,2.4,[(rr(552,628,658,700,5),1.4,1)]),RED,'p:disk'); t.solid(rr(560,634,650,694,3),W,'p:disk',18,20.4,.6); t.solid(rr(566,558,644,612,3),T.STEEL,'p:disk',18,22.5,1)
    for x in (524,686): t.add(rod((x,604),(x,724),3,14),T.STEEL,'fix'); t.collar((x,714),(x,728),6.5,14)
    # air holes and a tilt foot
    for i in range(18): t.solid(rr(206+i*22.2,66,213+i*22.2,84,3.4),W,'fix',5,9,1.6)
    w1,w2=(232,800),(568,800); 
    for n,q in (('wheelA',w1),('wheelB',w2)): wheel(t,q,25,13,'p:'+n,z0=9,z1=25,m=3.85)
    t.add(rod((266,800),(534,800),4,15),T.STEEL,'fix'); t.coil((300,800),(500,800),11,'fix',15,2.2)
    t.note(screen=[132,112,668,520],cone=c,A=w1,B=w2).save()
def loupe():       # the glass you look through
    t=T.Toy('loupe'); c=(214,214); R=158; a=math.pi/4; p=lambda r:T.around(c,r,a)
    case(t,ring(*c,R,R-34),'blue',wall=9,H=40,ledge=3,ledge_h=20); t.solid(ring(*c,R-16,R-19),T.STEEL,'fix',9,16,1.2)
    t.solid(ring(*c,R-32,R-40),T.STEEL,'fix',4,24,2.4)
    h=soften(LineString([p(R+30),p(R+112)]).buffer(21,cap_style='round'),2,2); case(t,h,'blue',wall=9,H=40,ledge=3,ledge_h=20)
    t.collar(p(R-4),p(R+30),13,17,T.STEEL); t.collar(p(R+10),p(R+18),16,17); t.coil(p(R+42),p(R+100),8,'p:spring',17,2); t.solid(disc(*p(R+112),8),RED,'fix',8,24,3)
    t.note(c=c,r=R-40,a=p(R+42),b=p(R+100)).save()
def mark():        # Crafeed: one long feed, folded once
    t=T.Toy('mark'); G=[path_poly(d,.02) for d in re.findall(r'<path class="cls-[275]" d="([^"]+)"',open(T.HERE+'/../../apps/web/site/img/logo.svg').read())]+[Polygon([(172.96,46.55),(108.03,111.47),(0,3.45),(129.83,3.45)])]; G=T.put(G,h=404,c=(256,250)); G=sorted(G,key=lambda g:g.bounds[1]); order=G
    names=[]
    for i,g in enumerate(order):
        g=T.S_(g.buffer(-1.2),5,3); n='abc'[i]; names.append(n); case(t,g,('blue','navy','blue')[i],'p:'+n,wall=17,ledge=5,H=42,ledge_h=20,pr=3)
    for i,g in enumerate(order):
        q=inset(g,30); q=max(getattr(q,'geoms',[q]),key=lambda u:u.area); m=q.centroid if q.contains(q.centroid) else q.representative_point(); n='abc'[i]; c=(m.x,m.y); r=min(27,g.exterior.distance(m)-25)
        if r>9: t.add(plate(disc(*c,r),10,30,5,[(ring(*c,r*.82,r*.46),5,3)]),NY,'p:'+n); t.add(plate(disc(*c,r*.36),27,34,3),T.spun(*c),'p:'+n)
        t.note(**{n:c})
    t.solo(*names).save()
def chai():        # cutting chai in a glass you can see through
    t=T.Toy('chai'); x0,x1,x2,x3=136,376,172,340; y0,y1=96,452; g=soften(Polygon([(x0,y0),(x1,y0),(x3,y1),(x2,y1)]),16,0)
    side=lambda y,d:(x0+(x2-x0)*(y-y0)/(y1-y0)+d,x1+(x3-x1)*(y-y0)/(y1-y0)-d)
    case(t,g,'glass',wall=16,H=46,ledge=5,ledge_h=20,pr=10)
    for k in range(1,6):
        u=k/6; a=(x0+13+(x1-x0-26)*u,y0+30); b=(x2+13+(x3-x2-26)*u,y1-52); t.glass(bar(a,b,3.4),[.8,.88,.92],'cap',38,45,3,.5)
    l,r=side(176,21); l2,r2=side(414,21); tea=soften(Polygon([(l,176),(r,176),(r2,414),(l2,414)]),12,0); t.solid(tea,dict(kind='clear',tint=[.62,.22,.035],rgb=[.70,.36,.12],rough=.03),'p:tea',9,26,5)
    B=[]
    for i,(x,rad) in enumerate(((168,7),(184,10),(205,8),(222,12),(246,9),(266,11),(288,8),(306,11),(326,9),(341,6))): t.solid(disc(x,177+(i%3)*2,rad),T.gloss(.93,.70,.42),'p:foam',14,29,min(6,rad*.8))
    for i,(x,y,rad) in enumerate(((206,300,5),(292,352,4),(258,250,6))): t.add(ball(x,y,20,rad,24),T.gloss(.96,.78,.5),f'p:bub{i+1}'); B.append((x,y))
    for i,x in enumerate((206,256,306)): s=[(x+math.sin(q/9)*(4+q*.09),80-q) for q in range(0,68)]; t.glass(unary_union([disc(a,b,1.4+5.2*math.sin(math.pi*(q+3)/74)**.8) for q,(a,b) in enumerate(s)]),[.80,.88,.93],f'p:steam{i+1}',2,14,5)
    t.info['quiet']=['steam1','steam2','steam3']; t.note(c=(256,300),top=(256,177),bub=B).save()
def calendar():    # Monday, every week. Turn the page and it's Monday again
    from lettering import words
    t=T.Toy('calendar').solo('page'); case(t,rr(44,82,468,478,46),'violet',wall=22,H=46,screws=((96,426),(416,426)))
    L=words('MON',100,(0,0),760); L=unary_union(L); x0,y0,x1,y1=L.bounds; k=238/(x1-x0)
    def page(y,z,layer):
        t.solid(rr(88,y,424,y+206,24).difference(unary_union([disc(x,y+32,15) for x in (164,348)])),NY,layer,z,z+9,3)
        t.solid(aff.translate(aff.scale(aff.translate(L,-(x0+x1)/2,-(y0+y1)/2),k,k,origin=(0,0)),256,y+124),RED,layer,z+8,z+17,3.5,vox=.4)
    page(118,10,'fix'); page(112,26,'p:page')
    for x in (164,348): t.add(tube([(x,146-46*(1-math.cos(a))-4,20+34*math.sin(a)) for a in np.linspace(-.35,math.pi+.35,40)],8.5),ST,'cap')   # the two rings
    m=8.8; n=(14,9); q1=(212,389); q2,f2=meshed(q1,14,m,9,0); r=[m*k_/2 for k_ in n]
    for i,(q,f) in enumerate(((q1,0),(q2,f2))): wheel(t,q,r[i],n[i],f'p:g{i+1}',z0=10,z1=28,m=m,phase=f)
    t.note(hinge=(256,140),g=(q1,q2),r=r,n=n).save()
def flame():       # roast my ads
    t=T.Toy('flame'); W=T.gloss(.93,.93,.95)
    out=Polygon(smooth([(256,34),(300,110),(364,168),(404,262),(384,362),(312,416),(256,424),(196,414),(130,364),(112,270),(150,190),(176,216),(190,226),(196,170),(212,104),(250,40)],30)[:,:2]).buffer(0); out=T.S_(out,7,5)
    case(t,out,'orange',wall=20,H=44,pr=6)
    f=lambda k,dy: aff.scale(Polygon(smooth([(262,150),(300,220),(342,280),(338,356),(290,396),(256,400),(214,394),(172,352),(176,290),(204,262),(222,272),(232,214),(258,156)],24)[:,:2]).buffer(0),k,k,origin=(256,400+dy))
    lump(t,T.S_(f(.90,-4),5,4),'yellow','p:mid',12,30,9); t.solid(T.S_(f(.52,-12),4,3),dict(kind='white',rgb=[.80,.72,.50]),'p:core',30,46,9)
    nylon(t,rr(156,428,356,480,18),'fix',4,32,7); t.solid(rr(178,422,334,436,5),CHIP,'fix',4,24,2)
    for i in range(7): t.solid(disc(196+i*20,429,4.2),T.BRASS,'fix',20,28,2)
    k=(256,455); t.add(plate(disc(*k,19),28,44,5),RED,'p:knob'); nylon(t,rr(253,438,259,453,2.6),'p:knob',42,47,1.6); t.note(base=(256,404),knob=k).save()
def sorter():      # every ball is an ad; most fall to the sides, a few land in the middle
    t=T.Toy('sorter',1100,700); O=rr(40,40,1060,660,70); W=T.gloss(.93,.93,.95); case(t,O,'blue',wall=28,H=54,screws=((100,100),(1000,100),(100,600),(1000,600)),r=19)
    P=[]; 
    for j in range(5):
        y=236+j*56; n=9 if j%2 else 10
        for i in range(n):
            x=550+(i-(n-1)/2)*92; P.append((x,y)); t.solid(disc(x,y,9.5),W,'fix',5,26,4,vox=.45); t.solid(disc(x,y,3.6),T.STEEL,'fix',25,28,1.4,vox=.35)
    X=(300,472,628,800)
    for x in X: t.solid(rr(x-6,506,x+6,628,6),W,'fix',5,28,4)
    t.solid(rr(486,612,614,628,6),T.STEEL,'fix',5,26,3)
    for s in (-1,1): q=bar((550+s*240,84),(550+s*46,176),6.5); t.solid(q,W,'fix',5,28,4)
    g=(550,150)
    p=disc(*g,22); 
    for i in range(4): p=p.union(bar(g,T.around(g,44,i*math.pi/2+.4),6))
    t.solid(soften(p,2,6),RED,'p:gate',9,24,3); t.add(plate(disc(*g,9),23,29,2.6),T.spun(*g),'p:gate')
    B=(('ba',[.02,.30,.95]),('bb',[.98,.33,.015]),('bc',[.96,.10,.36]),('bd',[.30,.70,.03]))
    for i,(n,c) in enumerate(B): t.add(ball(520+i*20,110,18,13),T.gloss(*c,rough=.12),'p:'+n)
    t.add(ball(550,592,18,13),T.STEEL,'p:gold'); t.info['quiet']=[n for n,_ in B]+['gold']
    t.note(pegs=P,div=[[x,506,628] for x in X],gate=g,ball=[[520+i*20,110] for i in range(4)],gold=(550,592),funnel=[[310,84,504,176],[790,84,596,176]],wall=[58,58,1042,628]).save()
def coin():        # every customer lives in one of these: white resin, a steel race, balls that run round it
    t=T.Toy('coin'); c=(256,256); W=T.gloss(.90,.905,.92)
    case(t,disc(*c,226),'glass',wall=12,H=38,ledge=2,ledge_h=12,pr=20)
    t.solid(ring(*c,214,210),T.STEEL,'fix',5,20,1.9); t.solid(ring(*c,187,183),T.STEEL,'fix',5,20,1.9); t.solid(ring(*c,210,187),T.gloss(.50,.52,.56),'fix',5,7,.6)
    t.solid(disc(*c,183),W,'fix',5,14,3); t.solid(ring(*c,183,171),W,'fix',11,31,5.6)
    b=(256,57.5); t.solid(disc(*b,11.4),T.STEEL,'p:ball',8,31,11.3); t.solid(disc(256,57.5,11.4),dict(kind='clear',rgb=[.98,.22,.01]),'p:gem',8,31,11.3)
    t.info['quiet']=['ball','gem']; t.note(c=c,r=198.5,floor=171,ball=b).save()
OURS=("coin",'mac','loupe','mark','chai','calendar','flame','sorter')
def rail():        # what the layers slide along: one steel rod, screwed to the page at both ends
    t=T.Toy('rail',1400,120); t.add(rod((52,60),(1348,60),8,17),T.STEEL,'fix')
    for x,s in ((70,1),(1330,-1)): t.out.append(rr(x-42,18,x+42,102,26)); nylon(t,rr(x-42,18,x+42,102,26),'fix',4,30,9); t.screws((x-s*12,60),r=16,z=29); cup(t,(x+s*34,60),(x+s*56,60),17,18,'fix')
    t.save()
