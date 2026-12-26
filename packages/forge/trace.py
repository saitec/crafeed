"""A customer's logo file -> its exact outlines, one polygon for every separate piece, left to right."""
import os, subprocess, numpy as np, cv2, shapely, shapely.affinity as aff
from shapely.geometry import Polygon
from shapely.ops import unary_union
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=os.path.join(HERE,'logos/')
def fair(c, reach=26, sig=22, flat=5.0, bend=38):
    """Wobbles out, corners kept: straight runs become straight, curves become even."""
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; n=int(d[-1]/2)
    if n<4*reach//2: return c
    t=np.linspace(0,d[-1],n,endpoint=False); p=np.c_[np.interp(t,d,c[:,0]),np.interp(t,d,c[:,1])]; r=reach//2
    a=p-np.roll(p,r,0); b=np.roll(p,-r,0)-p; turn=np.degrees(np.abs(np.arctan2(a[:,0]*b[:,1]-a[:,1]*b[:,0],(a*b).sum(1))))
    top=np.array([turn[i]>=bend and turn[i]>=max(turn[(i+j)%n] for j in range(-r,r+1)) for i in range(n)]); C=[]
    for i in np.where(top)[0]:
        if not C or i-C[-1]>r//2: C.append(int(i))
    g=np.exp(-.5*(np.arange(-3*sig//2,3*sig//2+1)/(sig/2))**2); g/=g.sum(); h=len(g)//2
    def run(q):
        e=q[-1]-q[0]; l=np.hypot(*e)
        if l>8:
            dev=np.abs((q[:,0]-q[0,0])*e[1]-(q[:,1]-q[0,1])*e[0])/l
            if dev.max()<flat: return np.array([q[0],q[-1]])
        m=min(h,len(q)-1); k=g[h-m:h+m+1]/g[h-m:h+m+1].sum()
        P=np.vstack([2*q[0]-q[m:0:-1],q,2*q[-1]-q[-2:-m-2:-1]]) if m else q
        return np.c_[np.convolve(P[:,0],k,'valid'),np.convolve(P[:,1],k,'valid')] if m else q
    if not C:
        P=np.vstack([p[-h:],p,p[:h]]); return np.c_[np.convolve(P[:,0],g,'valid'),np.convolve(P[:,1],g,'valid')]
    out=[]
    for i,s0 in enumerate(C):
        e=C[(i+1)%len(C)]; e+=n*(e<=s0); out.append(run(p[np.arange(s0,e+1)%n])[:-1])
    out=np.vstack(out); return out if len(out)>3 else c
def pieces(k, W=3200, file=None, smooth=3.0, least=60, exact=False, **q):
    """exact: the brand's own big or vector file, so its outline is taken as it is. Otherwise a small old picture, and the wobbles are taken out"""
    if exact: W,smooth=6400,1.4
    f=file or [SRC+k+e for e in ('.svg','.webp') if os.path.exists(SRC+k+e)][0]; os.makedirs(HERE+'/out',exist_ok=True); t=f'{HERE}/out/_{k}{W if exact else ""}.png'
    if not os.path.exists(t): subprocess.run(['node',HERE+'/raster.cjs',f,t,str(W)],check=True)
    a=cv2.imread(t,-1); a=a[...,3] if a.shape[2]==4 and a[...,3].min()<250 else 255-cv2.cvtColor(a[...,:3],cv2.COLOR_BGR2GRAY)
    a=cv2.copyMakeBorder(a,8,8,8,8,cv2.BORDER_CONSTANT); g=cv2.GaussianBlur(a.astype(np.float32),(0,0),smooth)
    from skimage.measure import find_contours
    P=Polygon()
    R=[Polygon(c[:,::-1] if exact else fair(c[:,::-1],**q)).buffer(0) for c in find_contours(g,120) if len(c)>12]; R=[r for r in R if r.area>least]
    for r in sorted(R,key=lambda r:-r.area): P=P.symmetric_difference(r)
    P=P.buffer(0).simplify(.35 if exact else .12); G=[g for g in getattr(P,'geoms',[P]) if g.area>least]
    return sorted(G,key=lambda g:g.bounds[0])
if __name__=='__main__':
    import sys
    for k in sys.argv[1:]:
        k,x=k.rstrip('!'),k.endswith('!'); G=pieces(k,exact=x); U=unary_union(G).bounds; s=1600/(U[2]-U[0]); im=np.full((int((U[3]-U[1])*s)+20,1620,3),255,np.uint8); q=lambda c:np.round((np.array(c)-[U[0],U[1]])*s+10).astype(np.int32)
        for g in G: cv2.fillPoly(im,[q(g.exterior.coords)]+[q(i.coords) for i in g.interiors],(190,190,190),cv2.LINE_AA)
        for i,g in enumerate(G): x,y=q([g.representative_point().coords[0]])[0]; cv2.putText(im,str(i),(int(x)-10,int(y)+10),0,.8,(0,0,230),2)
        cv2.imwrite(f'{HERE}/out/_n_{k}.png',im); print(k,len(G),im.shape)
