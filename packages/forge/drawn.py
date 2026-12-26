"""Logos whose files are small and wobbly, drawn again with a ruler and a compass on top of the original (units: the logo is 1600 wide).
python3 drawn.py checks how much of each drawing covers its file."""
import math, numpy as np, shapely.affinity as aff
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
U=lambda *a: unary_union([x for x in a])
def st(w,*p,cap=2,join=2): return LineString(p).buffer(w/2,32,cap_style=cap,join_style=join,mitre_limit=8)
def el(x,y,a,b=None): return aff.scale(Point(x,y).buffer(1,96),a,b or a)
def rb(x0,y0,x1,y1,r): return box(x0+r,y0+r,x1-r,y1-r).buffer(r,48)
def bowl(x0,y0,x1,y1): r=(y1-y0)/2; return U(box(x0,y0,x1-r,y1),el(x1-r,y0+r,r))
def arc(x,y,r,a,b,n=60): return [(x+r*math.cos(t),y+r*math.sin(t)) for t in np.linspace(math.radians(a),math.radians(b),n)]
def spline(P,n=16):
    P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); out=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for t in np.linspace(0,1,n,endpoint=False): out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return out+[P[-1]]
def beco():
    wedge=Polygon([(1042,178)]+arc(1042,178,300,-30,30,9))
    return [U(box(0,9,140,353),bowl(90,9,256,181),bowl(90,165,269,353)).difference(bowl(74,73,175,144)).difference(bowl(73,209,192,291)),
        U(box(325,9,396,351),box(325,9,814,72),box(325,149,790,211),box(325,285,814,351)), el(1042,178,175).difference(el(1042,178,107)).difference(wedge), el(1418,177,182,177).difference(el(1418,177,110))]
def tuna():
    return [U(st(41,(12,179),(144.5,27),(277,179)),st(41,(53.5,271),(206,97)),st(41,(235.5,271),(83,97))), U(box(456,15,633,52),box(525,15,562,276)),
        st(35,(785.5,17),(785.5,194),*arc(857.5,194,72,180,0,40),(929.5,17)), U(box(1110,18,1144,277),box(1254,18,1290,277),Polygon([(1110,18),(1148,18),(1290,277),(1252,277)])),
        Polygon([(1480,16),(1518,16),(1600,278),(1562,278),(1542,215),(1456,215),(1436,278),(1398,278)],[[(1499,72),(1532,180),(1467,180)]])]
def heelium():
    L=U(st(68,(742,159),(445,159),*arc(445,310,151,270,90,50)),box(94,428,742,502)); e=lambda x:U(box(x,707,x+37,986),box(x,707,x+155,739),box(x,817,x+148,848),box(x,955,x+155,986))
    return [L,aff.scale(L,-1,1,origin=(809.5,0)),box(785,0,827,558),U(box(0,707,37,986),box(174,707,212,986),box(20,819,190,854)),e(286),e(506),U(box(726,707,763,986),box(726,955,847,986)),box(895,707,932,986),
        st(35,(1031,707),(1031,884),*arc(1115.5,884,84.5,180,0,40),(1200,707)),Polygon([(1348,702),(1445,899),(1546,702),(1600,986),(1563,986),(1531,818),(1445,986),(1357,818),(1329,986),(1292,986)])]
def vsmani():
    w=28; r=dict(cap=1,join=1); S=spline([(1010,60),(985,32),(926,14),(866,48),(846,117),(881,189),(962,261),(1061,342),(1160,438),(1194,540),(1180,657),(1115,765),(1016,828),(935,842),(836,819),(737,745),(692,650),(680,549),(690,500)])
    return [st(w,(234,186),(455,688),(677,186),**r),st(w,*S,**r),U(st(w,(8,609),(112,609),(112,1199),**r),st(w,(8,1201),(130,1201),**r),st(w,(112,612),(318,1095),(505,880),(505,1199),**r)),
        U(st(w,(645,1199),(760,962),(868,1199),**r),st(w,(700,1118),(812,1118),**r)),st(w,(995,1199),(995,940),(1283,1199),(1283,735),**r),U(st(w,(1402,609),(1588,609),**r),st(w,(1402,1199),(1588,1199),**r),st(w,(1495,609),(1495,1199),**r)),
        U(st(20,*arc(568,1384,28,60,390,40),(536,1444),*arc(560,1482,38,215,-20,30),(652,1448),**r),st(20,(545,1408),(648,1530),**r)),st(20,*arc(880,1442,90,-48,-312,50),**r),el(1088,1405,66).difference(el(1088,1405,46)),rb(1027,1514,1141,1543,8)]
def polkapop():
    B=el(765,739,378); near=el(765,739,393); P=lambda x0,y0,x1,y1,st_,yb,h:U(box(x0,y0,x0+st_,y1),bowl(x0,y0,x1,yb)).difference(bowl(*h))
    A=[P(0,443,480,1039,152,880,(152,580,332,747)).difference(near),P(1117,444,1600,1040,143,882,(1260,584,1446,747)).difference(near),B,
       P(5,12,270,326,89,240,(94,86,183,166)),el(471,167,169,168).difference(el(471,170,81,87)),U(box(690,9,774,326),box(690,249,907,326)),box(951,9,1037,327),Polygon([(1152,9),(1239,9),(1144,152),(1182,214),(1118,273),(1051,152)]),
       Polygon([(1400,4),(1460,4),(1580,326),(1492,326),(1424,172),(1354,326),(1284,326)])]
    lf=Polygon(spline([(1066,437),(1086,340),(1160,248),(1298,205)])+spline([(1298,205),(1286,300),(1222,385),(1066,437)])); A.append(lf)
    return A+[el(x,y,15) for x,y in ((671,941),(764,1031),(791,911),(820,790),(886,1007),(918,884),(947,760),(976,633),(1040,856),(1068,726))]
def chaika_faces():
    w=lambda:Polygon([(147,141)]+arc(147,141,260,-37,37,9)); a=lambda x:Polygon([(x+110,6),(x+168,6),(x+280,271),(x+214,271),(x+192,232),(x+82,232),(x+60,271),(x,271)],[[(x+139,97),(x+168,167),(x+108,167)]])
    return [el(147,141,138).difference(el(147,141,76)).difference(w()),U(box(305,6,370,271),box(488,6,548,271),box(305,109,548,172)),a(582),box(888,6,950,271),U(box(1002,6,1062,271),Polygon([(1062,107),(1160,6),(1233,6),(1140,118),(1250,271),(1172,271),(1096,170),(1062,205)])),a(1267)]
def chaika():
    F=[f.buffer(6,join_style=2) for f in chaika_faces()]; return [unary_union([aff.translate(f,t,t) for f in F for t in np.linspace(0,46,24)])]
DRAWN=dict(beco=beco,tuna=tuna,heelium=heelium,vsmani=vsmani,polkapop=polkapop,chaika=chaika)
if __name__=='__main__':
    import cv2; from trace import pieces; L=[]
    for k,f in DRAWN.items():
        G=pieces(k); u=unary_union(G).bounds; s=1600/(u[2]-u[0]); T=aff.affine_transform(unary_union(G),[s,0,0,s,-u[0]*s,-u[1]*s]); D=unary_union(f())
        if k in('polkapop','chaika'): T=unary_union([Polygon(g.exterior) if k=='chaika' or g.area<2e4 or 387*.9<g.bounds[0]<400 else g for g in T.geoms])
        print(k,'overlap',round(D.intersection(T).area/D.union(T).area,3)); h=int(T.bounds[3])+10; im=np.full((h,1610,3),255,np.uint8)
        for P,c in ((T.difference(D),(80,80,255)),(D.difference(T),(255,140,60)),(D.intersection(T),(190,190,190))):
            for g in getattr(P,'geoms',[P]):
                if hasattr(g,'exterior'): m=np.zeros((h,1610),np.uint8); cv2.fillPoly(m,[np.round(np.array(r.coords)).astype(np.int32) for r in [g.exterior,*g.interiors]],1); im[m>0]=c
        L.append(cv2.resize(im,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    a,b=np.vstack([L[0],L[1],L[5],L[2]]),np.vstack([L[3],L[4]]); m=max(len(a),len(b)); cv2.imwrite('out/n0.png',np.hstack([cv2.copyMakeBorder(x,0,m-len(x),0,8,cv2.BORDER_CONSTANT,value=(255,)*3) for x in (a,b)]))
