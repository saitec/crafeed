"""Every Crafeed machine: its outline, its plastic and what is inside.  python3 toys.py beco petsy ...
Units: one unit is one pixel of a 512 cell. Wide words get a wide cell. Layers: shell, fix (baked in), cap (on top), p:name (moves), p:ink (words, light in the dark)."""
import sys, json, os, math, numpy as np
from shape import *
from shapely.geometry import Polygon
import shapely.affinity as aff
HERE=os.path.dirname(os.path.abspath(__file__))
STEEL=dict(kind='steel',rgb=[.66,.645,.62]); WIRE=dict(kind='steel',rgb=[.33,.32,.30],rough=.24); WHITE=dict(kind='white'); INK=dict(kind='gloss',rgb=[.012,.012,.015],rough=.2); BLACK=dict(kind='rubber',rgb=[.035,.035,.04]); BRASS=dict(kind='gold')
SMOKE=[.016,.016,.020] # for the brands whose logo is black: dark enough to read, clear enough to see the springs
gloss=lambda *c,**k:dict(kind='gloss',rgb=list(c),**k); clear=lambda c:dict(kind='clear',rgb=list(c))
def spun(x,y): return dict(kind='spun',at=[float(x),float(y)])
def around(c,r,a): return (c[0]+r*math.cos(a),c[1]+r*math.sin(a))
class Toy:
    def __init__(s,name,W=512,H=512): s.name=name; s.dir=f'{HERE}/out/{name}'; os.makedirs(s.dir,exist_ok=True); s.o=[]; s.box={}; s.out=[]; s.at={}; s.info={}; s.cell=[W,H]; s.solos=[]
    def add(s,m,mat,layer='fix',up=0):
        if isinstance(mat,str): mat=dict(kind=mat)
        v,n,t=m; v=v+np.float32([0,0,up]) if up else v; f=f'o{len(s.o)}.npz'; np.savez(f'{s.dir}/{f}',v=v,n=n,t=t); s.o.append(dict(mesh=f,mat=mat,layer=layer))
        if layer.startswith('p:'):
            b=[v[:,0].min()-2,v[:,1].min()-2,v[:,0].max()+2,v[:,1].max()+2]; k=layer[2:]; a=s.box.get(k); s.box[k]=[float(x) for x in (b if a is None else [min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3])])]
        return s
    def shell(s,poly,rgb,layer='shell',up=0,**k):
        k={**dict(wall=9,H=32,floor=6,ledge=2.5,ledge_h=15,pr=1.5,lip=3),**k}
        for g in getattr(poly,'geoms',[poly]):
            s.out.append(g); s.add(shell(g,**k),dict(clear(rgb),case=1),layer,up)
            # the brand's colour is what a full wall lets through; dress.py puts the measured wall on it
            s.info.setdefault('cases',[]).append(dict(layer=layer,tone=[round(float(c),4) for c in rgb],k=round((k['wall']+k['ledge'])/21,3),floor=0,poly=[[[round(x,2),round(y,2)] for x,y in q.coords] for q in (g.exterior,*g.interiors)]))
        return s
    def glass(s,poly,rgb,layer='shell',z0=0,z1=20,top=6,vox=.45,**k):
        """a solid piece of clear plastic, for lines too thin to be hollow"""
        for g in getattr(poly,'geoms',[poly]): s.out.append(g); s.add(plate(g,z0,z1,min(top,(z1-z0)*.6),vox=vox,**k),clear(rgb),layer)
        return s
    def solid(s,poly,mat,layer='fix',z0=6,z1=15,top=2,vox=.4,**k):
        for g in getattr(poly,'geoms',[poly]): s.add(plate(g,z0,z1,top,vox=vox,**k),mat,layer)
        return s
    def words(s,polys,z1=9,mat=INK):
        for g in polys: s.out.append(g); s.solid(g,mat,'p:ink',0,z1,1.6,.4)
        return s
    def screws(s,*xy,r=7,z=6,layer='fix'):
        r*=1.14; s.info.setdefault('screws',[]).extend([layer,round(float(x),2),round(float(y),2),round(float(r),2),round(.35+i*1.1,2)] for i,(x,y) in enumerate(xy))
        for i,(x,y) in enumerate(xy): s.add(plate(disc(x,y,r*.8),z-.6,z+1.9,.3),BLACK,layer); s.add(screw(x,y,z,r,turn=.35+i*1.1),dict(kind='steel',rgb=[.50,.475,.43],rough=.33),layer)
        return s
    def collar(s,a,b,r,z,mat=WHITE,layer='fix'): return s.add(lathe(a,b,[(0,r-1.6),(.12,r),(.88,r),(1,r-1.6)],z),mat,layer)
    def coil(s,a,b,R,layer,z=16,wire=1.4,turns=None,tail=0,mat=WIRE): return s.add(spring(a,b,R,wire,turns or max(4,math.dist(a,b)/(wire*4.6)),z,tail),mat,layer)
    def wheel(s,c,r,layer,z0=8,h=8,holes=5,hr=.18,mat=WHITE):
        p=disc(*c,r)
        for i in range(holes): p=p.difference(disc(*around(c,r*.6,i*2*math.pi/holes+.3),r*hr))
        return s.add(plate(p,z0,z0+h,2.4,[(ring(*c,r*.86,r*.34),1.6,1.6)]),mat,layer)
    def note(s,**k): s.at.update({a:([round(float(x),2) for x in v] if np.ndim(v)==1 else [[round(float(x),2) for x in q] for q in v] if np.ndim(v)==2 else round(float(v),4)) for a,v in k.items()}); return s
    def solo(s,*n): s.solos+=n; return s
    def save(s):
        W,H=s.cell; s.box={k:[math.floor(b[0]),math.floor(b[1]),math.ceil(b[2]),math.ceil(b[3])] for k,b in s.box.items()}; b=unary_union(s.out).bounds
        cast={n:[(s.box[n][0]-70)//4*4,(s.box[n][1]-70)//4*4,-(-(s.box[n][2]+92)//4)*4,-(-(s.box[n][3]+96)//4)*4] for n in s.solos}
        json.dump(dict(objects=s.o,boxes=s.box,cell=s.cell,bounds=[round(v,1) for v in b],at=s.at,solo=s.solos,cast=cast,**s.info),open(s.dir+'/scene.json','w')); print(s.name,len(s.o),'objects',list(s.box),[round(v) for v in b],flush=True)
def logo(k,w=None,h=None,c=(256,256),ref=None,**q):
    """the pieces of a customer's logo, scaled so that the pieces in ref are w wide (or h high) and centred on c"""
    from drawn import DRAWN
    from trace import pieces
    G=DRAWN[k]() if k in DRAWN and not q.get('exact') else pieces(k,**q); return put(G,w,h,c,ref)
def put(G,w=None,h=None,c=(256,256),ref=None):
    x0,y0,x1,y1=unary_union([G[i] for i in ref] if ref else G).bounds; m=w/(x1-x0) if w else h/(y1-y0); return [aff.affine_transform(g,[m,0,0,m,c[0]-m*(x0+x1)/2,c[1]-m*(y0+y1)/2]) for g in G]
def name(G):
    """only the brand's name: the small print under it can't be read at this size, so it stays home"""
    y=min(g.bounds[1] for g in G)+max(g.bounds[3]-g.bounds[1] for g in G); return [g for g in G if g.centroid.y<y]
S_=lambda g,a=1.4,b=1.2: soften(g,a,b)
mid=lambda g:(g.centroid.x,g.centroid.y)
def box_of(g): return g.bounds
from customers import *
from crafeed import *
from icons import *
from big import *
if __name__=='__main__':
    for n in sys.argv[1:]: globals()[n]()
