"""Crafeed's own machines: the three layers under an ad, the computer, the sorter, chai, the timer, the flame, the loupe and the mark."""
import toys as T, math, re, numpy as np
from shape import *
from shapely.geometry import Polygon
import shapely.affinity as aff
ORANGE=[.98,.17,.014]; VIOLET=[.22,.045,.80]; LIME=[.13,.62,.04]; BLUE=[.012,.27,.92]; RED=T.gloss(.86,.03,.02); YEL=T.gloss(.96,.62,.01); SKY=T.gloss(.02,.28,.90); PCB=T.gloss(.010,.13,.075,rough=.38); CHIP=T.gloss(.014,.014,.018,rough=.42); COPPER=dict(kind='gold')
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
def board(t,poly,traces=(),z=7):
    t.solid(poly,PCB,'fix',z,z+3,.8)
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
def tooth(x,y,r,n,d,holes=5,hr=.2,phase=0):
    p=gear(x,y,r,n,d,phase=phase,duty=.5)
    for i in range(holes): p=p.difference(disc(*T.around((x,y),r*.56,i*2*math.pi/holes+.2),r*hr))
    return p
def plate_(name,rgb,ribs=()):
    t=T.Toy(name,560,656); t.shell(rr(40,40,520,616,44),rgb,wall=13,H=30,floor=5,ledge=3,ledge_h=14,pr=22,ribs=ribs); t.screws((72,72),(488,72),(72,584),(488,584),r=9.5,z=7); return t
def creative():    # the part people see: tape over a play head, a lens that opens, a play key
    A,B,I=(196,204),(428,132),(404,284); ribs=[((x,60),(x,600),1.6,8) for x in (124,180,236,292,348,404,460)]
    t=plate_('creative',ORANGE,ribs)
    board(t,rr(76,458,300,572,12),[((92,476),(130,476),(150,496),(150,522)),((92,490),(122,490),(138,506),(138,522)),((206,476),(236,476),(258,498),(286,498)),((206,554),(238,554),(254,538),(286,538)),((92,556),(120,556),(134,542),(150,542))]); chip(t,176,526,62,36); cap_(t,262,552,9,SKY); cap_(t,284,556,6,YEL); cap_(t,102,522,11,T.WHITE)
    tape=dict(kind='gloss',rgb=[.10,.035,.012],rough=.3); L,R=(86,410),(474,410)
    for q in (L,R,(476,214)): t.solid(ring(*q,16,5),T.WHITE,'fix',7,25,2.4); t.solid(disc(*q,5.5),T.STEEL,'fix',8,27,2)
    p=[(*T.around(A,109,math.pi*.98),15),(70,330,15),(69,410,15)]+[(*T.around(L,17,a),15) for a in np.linspace(math.pi,math.pi/2,7)]+[(180,427,15),(280,424,15),(380,427,15)]+[(*T.around(R,17,a),15) for a in np.linspace(math.pi/2,0,7)]+[(492,330,15),(493,214,15),(486,176,15),(*T.around(B,55,-.05),15)]
    q=smooth(p,12)[:,:2]; t.solid(LineString(q).buffer(1.6,8),tape,'fix',9,22,.8,vox=.4)
    t.solid(rr(244,428,316,454,5),T.STEEL,'fix',7,24,2); t.solid(rr(262,420,298,432,3),T.gloss(.93,.93,.95),'fix',8,26,1.6)
    wire(t,[(256,454),(250,478),(226,466),(206,480)],RED); wire(t,[(272,454),(268,486),(238,486),(214,500)],YEL); wire(t,[(292,454),(310,480),(330,470),(342,496)],SKY); wire(t,[(404,342),(410,366),(360,380),(318,368),(300,392),(286,424)],T.gloss(.93,.93,.95),2)
    for n,c,k,m in (('reelL',A,107,52),('reelR',B,53,29)):
        u=m/34; sp=disc(*c,m)
        for i in range(3): sp=sp.difference(aff.rotate(rr(c[0]-6*u,c[1]-29*u,c[0]+6*u,c[1]-15*u,4*u),i*120,origin=c))
        t.solid(ring(*c,k,m-1),tape,'p:'+n,9,20,2.4)
        for v in range(3): g=m+(k-m)*(.3+.25*v); t.solid(ring(*c,g+.7,g),T.gloss(.20,.08,.03),'p:'+n,19.6,20.5,.3,vox=.4)
        t.add(plate(sp.difference(gear(*c,13*u**.6,6,4)),9,24,2.6,[(ring(*c,m-3,16*u),1.4,1.2)]),T.WHITE,'p:'+n)
    # the lens: a knurled ring, the blades, the glass
    k=disc(*I,58); 
    for i in range(30): k=k.difference(disc(*T.around(I,59.5,i*math.pi/15),2.6))
    t.solid(k.difference(disc(*I,40)),T.STEEL,'fix',6,24,3); t.solid(ring(*I,41,20),CHIP,'fix',6,14,1)
    for i in range(6): a=i*math.pi/3; t.solid(LineString([T.around(I,40,a),T.around(I,21,a+.9)]).buffer(.9),T.gloss(.25,.25,.28),'fix',13.4,14.6,.3,vox=.35)
    t.add(plate(disc(*I,36),8,22,12),dict(kind='clear',rgb=[.10,.35,.95]),'fix'); t.solid(disc(*I,15),T.BLACK,'fix',6,8,.5)
    for i in range(5): t.solid(disc(430+i*0,474+i*21,6),(RED,YEL,YEL,T.gloss(.93,.93,.95),T.gloss(.93,.93,.95))[i],'fix',7,15,4); t.solid(rr(446,472+i*21,474,476+i*21,2),T.gloss(.93,.93,.95),'fix',5,9,1)
    c=(356,524); t.solid(ring(*c,44,38),T.STEEL,'fix',7,14,2); t.solid(disc(*c,36),T.WHITE,'p:key',10,25,5); t.solid(T.S_(Polygon([(c[0]-11,c[1]-17),(c[0]-11,c[1]+17),(c[0]+19,c[1])]),3,0),RED,'p:key',24,30,2.4)
    t.coil((284,94),(352,94),6.5,'fix',14,1.6); t.collar((270,94),(286,94),8.5,14); t.collar((350,94),(366,94),8.5,14)
    t.note(L=A,R=B,key=c).save()
def strategy():    # who it is for: one dial, five lamps, three faders
    t=plate_('strategy',VIOLET,[((60,y),(500,y),1.6,8) for y in (108,164,220,276,332,388,444,500,556)]); c=(280,262); S=[math.radians(a) for a in (-162,-126,-90,-54,-18)]; lamps=[T.around(c,152,a) for a in S]
    tr=[]
    for i,q in enumerate(lamps):
        e=(216+i*32,430); m=T.around(c,112,S[i]); tr.append((T.around(c,136,S[i]),m,(m[0],m[1]+ (0 if i==2 else 6))))
    board(t,rr(84,78,476,452,18).difference(disc(*c,82)),[((112,300),(112,360),(150,398),(204,398)),((124,300),(124,354),(158,388),(204,388)),((136,300),(136,348),(166,378),(204,378)),((448,300),(448,360),(410,398),(356,398)),((436,300),(436,354),(402,388),(356,388)),((424,300),(424,348),(394,378),(356,378)),((100,110),(100,200),(116,216),(116,280)),((460,110),(460,200),(444,216),(444,280)),((140,96),(200,96),(212,108),(348,108),(360,96),(420,96))])
    chip(t,280,396,132,40,pins=12); cap_(t,108,430,10,YEL); cap_(t,136,432,8,T.WHITE); cap_(t,452,430,10,RED); cap_(t,424,432,8,T.WHITE)
    for i,(q,a) in enumerate(zip(lamps,S)):
        t.solid(ring(*q,19,14.5),T.STEEL,'fix',9,17,1.8); t.add(plate(disc(*q,14),11,25,8),T.gloss(*((.98,.30,.02),(.97,.62,.02),(.98,.16,.36),(.05,.55,.95),(.25,.75,.10))[i]),f'p:lamp{i+1}')
    t.solid(ring(*c,80,70),T.STEEL,'fix',6,14,2.4)
    for i in range(41): a=math.radians(-190+i*5); t.solid(LineString([T.around(c,88,a),T.around(c,95 if i%5 else 100,a)]).buffer(1.1),T.gloss(.93,.93,.95),'fix',9.6,11,.3,vox=.35)
    k=disc(*c,64)
    for i in range(24): k=k.difference(disc(*T.around(c,66,i*math.pi/12),4))
    t.add(plate(soften(k,1.6,1.6),10,30,5,[(ring(*c,50,24),2.4,3)]),T.WHITE,'p:knob'); t.solid(rr(c[0]-4,c[1]-58,c[0]+4,c[1]-26,4),RED,'p:knob',28,32,1.4); t.add(plate(disc(*c,20),28,34,3),T.spun(*c),'p:knob')
    X=(152,280,408)
    for i,x in enumerate(X):
        t.solid(rr(x-52,508,x+52,516,4),T.BLACK,'fix',5,8,1); t.add(rod((x-56,512),(x+56,512),2.4,13),T.STEEL,'fix'); 
        for k_ in range(9): t.solid(rr(x-49+k_*12.2,530,x-47+k_*12.2,536 if k_%4 else 541,.9),T.gloss(.10,.03,.35),'fix',5,7.4,.4,vox=.35)
        s=x+(-22,14,30)[i]; t.add(plate(rr(s-15,488,s+15,536,6),12,29,4,[(rr(s-9,498+j*8,s+9,501.5+j*8,1.6),1.6,1) for j in range(4)]),(YEL,RED,SKY)[i],f'p:fader{i+1}')
        wire(t,[(x-56,512),(x-74,492),(x-40,470),((204,280,356)[i],420)],(YEL,RED,SKY)[i],2)
    t.note(c=c,x=[x+d for x,d in zip(X,(-22,14,30))],a=[math.degrees(a) for a in S]).save()
def sales():       # coins come down the chute and the last stack grows
    t=plate_('sales',LIME,[((60,y),(500,y),1.6,8) for y in (108,164,220,276,332,388,444,500,556)]); W=T.gloss(.93,.93,.95); base=566; X=(124,214,304,414); N=(3,5,8,11)
    t.solid(rr(80,base,480,base+12,5),T.STEEL,'fix',6,20,2)
    for x,n in zip(X[:3],N): 
        for i in range(n): d=((i*7)%5-2)*1.1; t.solid(rr(x-34+d,base-14-i*14.4,x+34+d,base-1-i*14.4,4.5),T.BRASS,'fix',7,24,4,vox=.45)
    for i in range(6): d=((i*7)%5-2)*1.1; t.solid(rr(X[3]-34+d,base-14-i*14.4,X[3]+34+d,base-1-i*14.4,4.5),T.BRASS,'fix',7,24,4,vox=.45)
    x=X[3]; t.solid(rr(x-34,base-14-6*14.4,x+34,base-1-6*14.4,4.5),T.BRASS,'p:coin',9,26,4,vox=.45)
    # two rails take the coin to its stack
    for s in (-1,1): t.add(rod((x+s*44,190),(x+s*44,base-2),3,14),T.STEEL,'fix'); t.collar((x+s*44,184),(x+s*44,200),6.5,14); t.collar((x+s*44,base-14),(x+s*44,base),6.5,14)
    g=(176,176); t.solid(tooth(*g,74,22,9,6,.17),T.WHITE,'p:gearA',8,17,2.6); t.add(plate(disc(*g,21),16,22,3),T.spun(*g),'p:gearA'); g2=(292,152); t.solid(tooth(*g2,47,14,9,4,.2,phase=.30),YEL,'p:gearB',8,17,2.6); t.add(plate(disc(*g2,14),16,22,3),T.spun(*g2),'p:gearB')
    t.solid(disc(*g,8),T.STEEL,'cap',20,27,2.4); t.solid(disc(*g2,6),T.STEEL,'cap',20,27,2.4)
    b=(418,112); t.solid(ring(*b,46,40),T.STEEL,'fix',6,12,2); t.add(plate(disc(*b,40),9,30,15),T.BRASS,'p:bell'); t.solid(disc(*b,6),T.STEEL,'p:bell',28,36,3)
    h=(326,232); k=bar(h,(376,150),4.4).union(disc(376,150,10)); t.solid(soften(k,1,4),W,'p:hammer',14,22,2.4); t.add(screw(*h,20,8),T.STEEL,'p:hammer')
    board(t,rr(84,268,360,384,10),[((100,286),(150,286),(166,302),(166,318)),((100,366),(140,366),(154,352),(154,346)),((214,318),(214,300),(230,284),(340,284)),((226,346),(226,360),(238,372),(340,372))],6); chip(t,190,332,62,28,9,7); cap_(t,300,326,14,SKY,7,18); cap_(t,332,328,9,RED,7,15); cap_(t,112,326,9,T.WHITE,7,13)
    t.coil((250,316),(250,350),8,'fix',14,2,8); wire(t,[(340,284),(366,262),(352,240),(330,246)],RED,2); wire(t,[(340,372),(360,400),(364,350),(369,300)],YEL,2); wire(t,[(100,286),(76,250),(86,200),(116,214)],SKY,2)
    t.note(A=g,B=g2,bell=b,hinge=h,coin=(x,base-7-6*14.4),step=14.4).save()
def mac():         # the computer the results run on
    t=T.Toy('mac',800,900); O=rr(56,40,744,770,64); F=soften(rr(120,740,680,848,26),4,4); body=soften(O.union(F),0,10); scr=rr(132,112,668,520,26); W=T.gloss(.93,.93,.95)
    t.shell(body,[.05,.47,.90],wall=17,H=44,floor=5,ledge=4,ledge_h=20,pr=30,vox=.7) if False else t.shell(body,[.05,.47,.90],wall=17,H=44,floor=5,ledge=4,ledge_h=20,pr=30)
    t.add(plate(scr.buffer(20),6,30,8,[(scr.buffer(7),9,6)]),T.WHITE,'fix'); t.solid(scr,CHIP,'fix',18,25,3)
    # what a tube needs, down both sides
    for s in (-1,1):
        X=lambda x:400+s*x
        for i,(m,d) in enumerate(((RED,0),(YEL,6),(SKY,12))): wire(t,[(X(300-d),150),(X(302-d),260),(X(296-d),380),(X(304-d),500),(X(270-d*2),566+d),(X(214-d*3),584+d*1.4)],m,2.3,13+i)
        t.screws((X(306),100),(X(306),706),r=11,z=7)
    board(t,rr(96,592,392,722,12),[((112,612),(170,612),(186,628),(186,644)),((112,626),(160,626),(174,640),(174,644)),((112,704),(150,704),(166,688),(166,682)),((250,644),(250,622),(262,610),(376,610)),((262,644),(262,630),(270,622),(376,622)),((264,682),(264,694),(276,706),(376,706)),((252,682),(252,700),(268,716),(330,716))]); chip(t,216,663,110,36,pins=10); chip(t,320,664,46,30,pins=5)
    cap_(t,364,652,11,SKY,8,20); cap_(t,364,682,9,YEL,8,17); cap_(t,116,664,10,RED,8,16)
    # transformer
    t.solid(rr(420,586,480,646,6),T.STEEL,'fix',6,20,2.4); 
    for i in range(9): t.add(tube([(430,594+i*5.6,22),(450,594+i*5.6,27),(470,594+i*5.6,22)],2.5),COPPER,'fix')
    # speaker
    c=(450,692); t.solid(disc(*c,34),T.BLACK,'fix',6,14,3); t.solid(ring(*c,37,33),T.STEEL,'fix',6,18,2); t.add(plate(disc(*c,13),12,22,6),T.spun(*c),'p:cone')
    # the drive, and a disk half way in
    d=rr(510,572,700,604,8); t.solid(d,CHIP,'cap',30,42,3); t.solid(rr(524,584,686,591,3),T.BLACK,'cap',41,43,.6); t.solid(disc(690,622,5),T.gloss(.25,.85,.12),'p:led',22,28,2.5)
    k=rr(530,560,680,712,8).difference(rr(530,700,541,713,.5)); t.add(plate(k,10,20,2.4,[(rr(552,628,658,700,5),1.4,1)]),T.gloss(.98,.33,.012),'p:disk'); t.solid(rr(560,634,650,694,3),W,'p:disk',18,20.4,.6); t.solid(rr(566,558,644,612,3),T.STEEL,'p:disk',18,22.5,1)
    for x in (524,686): t.add(rod((x,604),(x,724),3,14),T.STEEL,'fix'); t.collar((x,714),(x,728),6.5,14)
    # air holes and a tilt foot
    for i in range(18): t.solid(rr(206+i*22.2,66,213+i*22.2,84,3.4),W,'fix',5,9,1.6)
    w1,w2=(232,800),(568,800); 
    for n,q in (('wheelA',w1),('wheelB',w2)): t.solid(tooth(*q,27,12,6,4,.2),W,'p:'+n,8,20,2.6); t.add(plate(disc(*q,8),18,24,2.4),T.spun(*q),'p:'+n)
    t.add(rod((266,800),(534,800),4,15),T.STEEL,'fix'); t.coil((300,800),(500,800),11,'fix',15,2.2)
    t.note(screen=[132,112,668,520],cone=c,A=w1,B=w2).save()
def loupe():       # the glass you look through
    t=T.Toy('loupe'); c=(214,214); R=158; a=math.pi/4; p=lambda r:T.around(c,r,a)
    t.shell(ring(*c,R,R-30),BLUE,wall=7,H=34,ledge=2,floor=6); t.solid(ring(*c,R-17,R-20),T.STEEL,'fix',8,15,1.2)
    t.solid(ring(*c,R-28,R-36),T.STEEL,'fix',4,24,2.4)
    h=soften(LineString([p(R+30),p(R+112)]).buffer(21,cap_style='round'),2,2); t.shell(h,BLUE,wall=7,H=34,ledge=2)
    t.collar(p(R-4),p(R+30),13,17,T.STEEL); t.collar(p(R+10),p(R+18),16,17); t.coil(p(R+42),p(R+100),8,'p:spring',17,2); t.solid(disc(*p(R+112),7),YEL,'fix',8,24,3)
    t.note(c=c,r=R-36,a=p(R+42),b=p(R+100)).save()
def mark():        # Crafeed: one long feed, folded once
    t=T.Toy('mark'); G=[path_poly(d,.02) for d in re.findall(r'<path class="cls-[275]" d="([^"]+)"',open(T.HERE+'/../../apps/web/site/img/logo.svg').read())]+[Polygon([(172.96,46.55),(108.03,111.47),(0,3.45),(129.83,3.45)])]; G=T.put(G,h=404,c=(256,250)); G=sorted(G,key=lambda g:g.bounds[1]); order=G
    C=([.012,.27,.98],[.008,.13,.50],[.07,.38,.98]); names=[]
    for i,(g,col) in enumerate(zip(order,C)):
        g=T.S_(g.buffer(-1.2),5,3); n='abc'[i]; names.append(n); t.shell(g,col,'p:'+n,wall=11,H=34+i*0,ledge=3,ledge_h=15)
    # a belt drive inside: one motor, three rollers
    for i,g in enumerate(order):
        q=inset(g,24); q=max(getattr(q,'geoms',[q]),key=lambda u:u.area); m=q.representative_point(); m=q.centroid if q.contains(q.centroid) else m; n='abc'[i]; c=(m.x,m.y)
        r=min(30,g.exterior.distance(m)-16); t.solid(tooth(*c,r,12,5,4,.2),T.WHITE,'p:'+n,8,20,2.6); t.add(plate(disc(*c,r*.36),19,25,2.6),T.spun(*c),'p:'+n); t.note(**{n:c})
    t.solo(*names).save()
def chai():        # cutting chai in a glass you can see through
    t=T.Toy('chai'); x0,x1,x2,x3=136,376,172,340; y0,y1=96,452; g=soften(Polygon([(x0,y0),(x1,y0),(x3,y1),(x2,y1)]),16,0)
    side=lambda y,d:(x0+(x2-x0)*(y-y0)/(y1-y0)+d,x1+(x3-x1)*(y-y0)/(y1-y0)-d)
    t.shell(g,[.62,.80,.88],wall=13,H=40,floor=5,ledge=3,ledge_h=16,pr=10)
    for k in range(1,6):
        u=k/6; a=(x0+13+(x1-x0-26)*u,y0+30); b=(x2+13+(x3-x2-26)*u,y1-52); t.glass(bar(a,b,3.4),[.66,.84,.92],'cap',30,37,3,.5)
    l,r=side(176,21); l2,r2=side(414,21); tea=soften(Polygon([(l,176),(r,176),(r2,414),(l2,414)]),12,0); t.solid(tea,dict(kind='clear',rgb=[.60,.20,.030],rough=.03),'p:tea',9,26,5)
    B=[]
    for i,(x,rad) in enumerate(((168,7),(184,10),(205,8),(222,12),(246,9),(266,11),(288,8),(306,11),(326,9),(341,6))): t.solid(disc(x,177+(i%3)*2,rad),T.gloss(.93,.70,.42),'p:foam',14,29,min(6,rad*.8))
    for i,(x,y,rad) in enumerate(((206,300,5),(292,352,4),(258,250,6))): t.add(ball(x,y,20,rad,24),T.gloss(.96,.78,.5),f'p:bub{i+1}'); B.append((x,y))
    for i,x in enumerate((206,256,306)): s=[(x+math.sin(q/9)*(4+q*.09),80-q) for q in range(0,68)]; t.glass(unary_union([disc(a,b,1.4+5.2*math.sin(math.pi*(q+3)/74)**.8) for q,(a,b) in enumerate(s)]),[.80,.88,.93],f'p:steam{i+1}',2,14,5)
    t.info['quiet']=['steam1','steam2','steam3']; t.note(c=(256,300),top=(256,177),bub=B).save()
def timer():       # thirty minutes, every Monday
    t=T.Toy('timer'); c=(256,268); R=206; W=T.gloss(.93,.93,.95)
    t.solid(rr(232,28,280,66,8),T.STEEL,'fix',6,26,3); t.add(plate(rr(224,16,288,44,9),8,32,5,[(rr(233+i*9.4,20,236+i*9.4,40,1.4),1.6,1) for i in range(6)]),RED,'p:crown')
    t.shell(disc(*c,R),[.42,.10,.86],wall=15,H=36,floor=5,ledge=3,ledge_h=16)
    P=Polygon([c]+[T.around(c,R-24,a) for a in np.linspace(-math.pi/2,math.pi/2,80)]); t.solid(P.buffer(-1),T.clear([.98,.42,.02]),'fix',6,10,2)
    for i in range(60):
        a=i*math.pi/30-math.pi/2; big=i%5==0; t.solid(LineString([T.around(c,R-28,a),T.around(c,R-(50 if big else 38),a)]).buffer(2.6 if big else 1.1),W if i<=30 else T.STEEL,'fix',9,13,.8,vox=.4)
    g=((188,226),(308,336),(182,342)); r=(62,54,40); n=(20,17,13); m=(T.WHITE,YEL,SKY)
    for i in range(3): t.solid(tooth(*g[i],r[i],n[i],8,(6,5,4)[i],.17),m[i],f'p:g{i+1}',(9,8,14)[i],(17,14,20)[i],2.4); t.add(plate(disc(*g[i],r[i]*.28),(16,13,19)[i],(22,18,24)[i],2.4),T.spun(*g[i]),f'p:g{i+1}')
    for q in g: t.solid(disc(*q,4.5),T.STEEL,'cap',22,27,2)
    h=soften(Polygon([(c[0]-7,c[1]+26),(c[0]+7,c[1]+26),(c[0]+4,c[1]-150),(c[0],c[1]-158),(c[0]-4,c[1]-150)]),2,0); t.solid(h,RED,'p:hand',25,30,1.8); t.solid(disc(*c,17),RED,'p:hand',25,33,3); t.add(plate(disc(*c,9),32,38,3),T.spun(*c),'cap')
    t.note(c=c,g=g,r=r,n=n).save()
def flame():       # roast my ads
    t=T.Toy('flame'); W=T.gloss(.93,.93,.95)
    out=Polygon(smooth([(256,34),(300,110),(364,168),(404,262),(384,362),(312,416),(256,424),(196,414),(130,364),(112,270),(150,190),(176,216),(190,226),(196,170),(212,104),(250,40)],30)[:,:2]).buffer(0); out=T.S_(out,7,5)
    t.shell(out,[.97,.13,.010],wall=13,H=38,ledge=3,pr=6)
    f=lambda k,dy: aff.scale(Polygon(smooth([(262,150),(300,220),(342,280),(338,356),(290,396),(256,400),(214,394),(172,352),(176,290),(204,262),(222,272),(232,214),(258,156)],24)[:,:2]).buffer(0),k,k,origin=(256,400+dy))
    t.glass(T.S_(f(.97,0),5,4),[.98,.50,.010],'p:mid',9,26,8); t.glass(T.S_(f(.55,-8),4,3),[.99,.86,.35],'p:core',20,33,7)
    t.solid(rr(160,430,352,478,16),T.STEEL,'fix',4,30,4); t.solid(rr(178,422,334,436,5),CHIP,'fix',4,24,2)
    for i in range(7): t.solid(disc(196+i*20,429,4.2),T.BRASS,'fix',20,28,2)
    k=(256,455); t.add(plate(gear(*k,19,14,2.6),28,42,4,[(rr(253,438,259,452,2),2,1)]),RED,'p:knob'); t.note(base=(256,404),knob=k).save()
def sorter():      # every ball is an ad; most fall to the sides, a few land in the middle
    t=T.Toy('sorter',1100,700); O=rr(40,40,1060,660,70); W=T.gloss(.93,.93,.95); t.shell(O,[.62,.74,.94],wall=16,H=36,floor=5,ledge=4,ledge_h=17,pr=40); t.screws((82,82),(1018,82),(82,618),(1018,618),r=12,z=7)
    P=[]; 
    for j in range(5):
        y=236+j*56; n=9 if j%2 else 10
        for i in range(n):
            x=550+(i-(n-1)/2)*92; P.append((x,y)); t.solid(disc(x,y,9.5),W,'fix',5,26,4,vox=.45); t.solid(disc(x,y,3.6),T.STEEL,'fix',25,28,1.4,vox=.35)
    X=(300,472,628,800)
    for x in X: t.solid(rr(x-6,506,x+6,628,6),W,'fix',5,28,4)
    t.solid(rr(486,612,614,628,6),T.BRASS,'fix',5,26,3); 
    for s in (-1,1): q=bar((550+s*240,84),(550+s*46,176),6.5); t.solid(q,W,'fix',5,28,4)
    g=(550,150)
    p=disc(*g,22); 
    for i in range(4): p=p.union(bar(g,T.around(g,44,i*math.pi/2+.4),6))
    t.solid(soften(p,2,6),RED,'p:gate',9,24,3); t.add(plate(disc(*g,9),23,29,2.6),T.spun(*g),'p:gate')
    # its motor and the wiring
    board(t,rr(92,120,238,204,10),[((106,136),(150,136),(160,146)),((106,188),(150,188),(160,178)),((196,146),(210,132),(226,132))],6); chip(t,172,163,46,26,9,5); cap_(t,116,163,10,YEL,7,15); cap_(t,220,176,8,SKY,7,14)
    board(t,rr(862,120,1008,204,10),[((994,136),(950,136),(940,146)),((994,188),(950,188),(940,178))],6); chip(t,928,163,46,26,9,5); cap_(t,984,163,10,RED,7,15)
    wire(t,[(226,132),(268,112),(300,70),(400,66),(520,68),(548,128)],RED,2.4,10); wire(t,[(220,190),(262,170),(290,86),(400,78),(508,80),(538,130)],YEL,2.4,10); wire(t,[(874,150),(836,116),(790,70),(690,66),(590,70),(560,130)],SKY,2.4,10)
    B=(('ba',[.02,.30,.95]),('bb',[.98,.33,.015]),('bc',[.96,.10,.36]),('bd',[.30,.70,.03]))
    for i,(n,c) in enumerate(B): t.add(ball(520+i*20,110,18,13),T.gloss(*c,rough=.12),'p:'+n)
    t.add(ball(550,592,18,13),dict(kind='gold'),'p:gold'); t.info['quiet']=[n for n,_ in B]+['gold']
    t.note(pegs=P,div=[[x,506,628] for x in X],gate=g,ball=[[520+i*20,110] for i in range(4)],gold=(550,592),funnel=[[310,84,504,176],[790,84,596,176]],wall=[58,58,1042,628]).save()
def frame():       # an empty case; css stretches it round the real ads (border-image)
    t=T.Toy('frame'); t.shell(rr(40,40,472,472,46),[.70,.83,.95],wall=13,H=32,floor=5,ledge=3,ledge_h=15,pr=24); t.save()
def coin():        # every customer lives in one of these: white resin, a steel race, balls that run round it
    t=T.Toy('coin'); c=(256,256); W=T.gloss(.90,.905,.92)
    t.shell(disc(*c,226),[.80,.88,.95],wall=11,H=36,floor=5,ledge=2,ledge_h=12,pr=20)
    t.solid(ring(*c,214,210),T.STEEL,'fix',5,20,1.9); t.solid(ring(*c,187,183),T.STEEL,'fix',5,20,1.9); t.solid(ring(*c,210,187),T.gloss(.50,.52,.56),'fix',5,7,.6)
    t.solid(disc(*c,183),W,'fix',5,14,3); t.solid(ring(*c,183,171),W,'fix',11,31,5.6)
    b=(256,57.5); t.solid(disc(*b,11.4),T.STEEL,'p:ball',8,31,11.3); t.solid(disc(256,57.5,11.4),dict(kind='clear',rgb=[.98,.22,.01]),'p:gem',8,31,11.3)
    t.info['quiet']=['ball','gem']; t.note(c=c,r=198.5,floor=171,ball=b).save()
OURS=("coin",'frame','creative','strategy','sales','mac','loupe','mark','chai','timer','flame','sorter')
