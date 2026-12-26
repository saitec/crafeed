"""python3 mend.py envelope ... : takes the seams listed below out of a photograph. Run it once per photograph, and look at it before and after.
A photographed rim sometimes jumps from dark to light in a straight cut, as if two pictures met there. Real plastic never does.
The rim is unrolled along the piece's outline, and at each seam the jump is spread out evenly on both sides, so the shine stays sharp."""
import sys,os,math,cv2,numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
HERE=os.path.dirname(os.path.abspath(__file__))
SEAMS=dict(   # photo pixels: x, y where the seam meets the outline, how deep it goes, how far to spread it
    review=[(515,1037,72,110),(1037,567,72,110)],envelope=[(748,944,38,70),(865,944,60,90),(900,80,92,110)],clapper=[(1774,1436,52,60)],scooter=[(799,1259,60,70)])
def mend(im,seams):
    lab=cv2.cvtColor(im,cv2.COLOR_RGB2LAB); paper=np.median(np.concatenate([lab[:8].reshape(-1,3),lab[-8:].reshape(-1,3)]),0); m=np.linalg.norm(lab-paper,axis=-1)>9; ids,n=nd.label(nd.binary_fill_holes(nd.binary_opening(m,iterations=3))); im=im.copy()
    for x,y,wall,reach in seams:
        k=np.bincount(ids[max(0,y-30):y+31,max(0,x-30):x+31].ravel(),minlength=n+1); k[0]=0; q=ids==k.argmax()
        c=max(cv2.findContours(q.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0].astype(np.float64); c=nd.gaussian_filter1d(c,6,axis=0,mode='wrap'); c=np.r_[c,c[:1]]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; N=int(L[-1]); s=np.linspace(0,L[-1],N,endpoint=False); c=np.stack([np.interp(s,L,c[:,i]) for i in (0,1)],1)
        p=np.linalg.norm(c-[x,y],axis=1).argmin(); at=(p+np.arange(-reach,reach))%N; t=nd.gaussian_filter1d(np.roll(c,-1,0)-np.roll(c,1,0),4,axis=0,mode='wrap'); t/=np.linalg.norm(t,axis=1,keepdims=True); nrm=np.stack([-t[:,1],t[:,0]],1); mid=(c[p]+nrm[p]*12).astype(int); nrm*=1 if q[mid[1],mid[0]] else -1; c0,n0=c[at],nrm[at]
        d=np.arange(wall); S=cv2.remap(im,(c0[:,0]+n0[:,0]*d[:,None]).astype(np.float32),(c0[:,1]+n0[:,1]*d[:,None]).astype(np.float32),cv2.INTER_LINEAR); g=nd.gaussian_filter1d(S.mean(-1),1,axis=1); o=np.arange(reach-22,reach+22); e=np.abs(g[4:,o+2]-g[4:,o-2]).mean(0); z=o[e.argmax()]   # the cut itself, close to where the list says
        u=np.arange(2*reach)-z+.5; lo,hi=np.median(S[:,z-14:z-4],1),np.median(S[:,z+4:z+14],1); r=np.where(u<0,z,2*reach-z); w=.5*np.clip(1-np.abs(u)/r,0,1)**1.4*np.where(u<0,1,-1); T=S+(hi-lo)[:,None]*w[None,:,None]
        a,b=z-6,z+6; f=np.linspace(0,1,b-a+1)[None,:,None]; T[:,a:b+1]=T[:,a-3:a+1].mean(1,keepdims=True)*(1-f)+T[:,b:b+4].mean(1,keepdims=True)*f; D=(T-S)*(np.clip((wall-1-d)/8,0,1)*np.clip(d/3,0,1))[:,None,None]
        ys,xs=np.where(q); dist,i=cKDTree(c0).query(np.stack([xs,ys],1),distance_upper_bound=wall-1.01); ok=np.isfinite(dist)&(i>0)&(i<2*reach-1); ys,xs,dist,i=ys[ok],xs[ok],dist[ok],i[ok]; j=dist.astype(int); f=(dist-j)[:,None]; im[ys,xs]+=(D[j,i]*(1-f)+D[j+1,i]*f).astype(np.float32); print('  seam',x,y,'jump',round(float(np.abs(hi-lo).mean()),3))
    return np.clip(im,0,1)
def swept(im,line,r,clean,fix,k,o):
    """a rod or a bent tube has the same shine all along. Reads that shine where it is clean and lays it over the stretches that are not. line, r, clean and fix in units of the machine; k, o: where the machine lies in the photograph"""
    line=np.array(line,np.float64); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]; s=np.arange(0,L[-1],.25); c=np.stack([np.interp(s,L,line[:,i]) for i in (0,1)],1); t=nd.gaussian_filter1d(np.gradient(c,axis=0),8,axis=0,mode='nearest'); t/=np.linalg.norm(t,axis=1,keepdims=True); n=np.stack([-t[:,1],t[:,0]],1)
    d=np.linspace(-r,r,int(2*r*k)); X=(c[:,None]+n[:,None]*d[None,:,None]+o)*k; S=cv2.remap(im,X[...,0].astype(np.float32),X[...,1].astype(np.float32),cv2.INTER_LINEAR); prof=[np.median(S[(s>=a)&(s<=b)],0) for a,b in clean]; mid=[(a+b)/2 for a,b in clean]
    Y,Xx=np.mgrid[0:im.shape[0],0:im.shape[1]]; q=np.stack([Xx,Y],-1)/k-o; lo,hi=c.min(0)-r,c.max(0)+r; ok=((q>lo)&(q<hi)).all(-1); ys,xs=np.where(ok); dist,i=cKDTree(c).query(q[ys,xs],distance_upper_bound=r); g=np.isfinite(dist); ys,xs,i=ys[g],xs[g],i[g]; e=((q[ys,xs]-c[i])*n[i]).sum(1); w=np.zeros(len(i))
    for a,b in fix: w=np.maximum(w,np.clip((s[i]-a)/3,0,1)*np.clip((b-s[i])/3,0,1))
    f=(e+r)/(2*r)*(len(d)-1); p=np.stack([[np.interp(f,np.arange(len(d)),q_[:,j]) for j in range(3)] for q_ in prof]); u=np.clip((s[i]-mid[0])/max(mid[-1]-mid[0],1e-6),0,1); u=u*u*(3-2*u); new=(p[0]*(1-u)+p[-1]*u).T; out=im.copy(); out[ys,xs]=im[ys,xs]*(1-w[:,None])+new*w[:,None]; return out.astype(np.float32)
def edge(im,box,r,k,o,depth=.24):
    """white on a white page needs an edge: a thin soft shade just inside the outline of a rounded bar"""
    Y,X=np.mgrid[0:im.shape[0],0:im.shape[1]]; x,y=X/k-o[0],Y/k-o[1]; a,b,c,d=box; qx,qy=np.abs(x-(a+c)/2)-(c-a)/2+r,np.abs(y-(b+d)/2)-(d-b)/2+r; h=np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r; v=np.where(h<1.5,depth*np.exp(np.minimum(h,0)/2.4),0); return (im*(1-v[...,None]*np.array([1,.98,.93]))).astype(np.float32)
def lounger(im):
    from icons import turned_,smooth
    import shoot; c=shoot.cells('lounger'); _,W,at=shoot.layout(c); k=im.shape[1]/W; o=np.array(at[''],float)-np.array(c[''][:2]); _,p=turned_((330,100),-8)
    im=swept(im,[p(394,120),p(394,454)],13.6,[(125,280)],[(0,75),(102,298)],k,o)
    B=np.array([170,378]); u=np.array([-math.cos(math.radians(52)),-math.sin(math.radians(52))]); v=np.array([-u[1],u[0]]); line=smooth([B+218*u,B+30*u,B+7*u+7*v,B+30*v,B+162*v,B+180*v+(8,6),B+180*v+(40,58)],8)[:,:2]
    return swept(im,line,22.6,[(70,140),(300,350)],[(120,325)],k,o)
def shop(im):
    import shoot; c=shoot.cells('shop'); _,W,at=shoot.layout(c); return edge(im,(54,50,458,82),16,im.shape[1]/W,np.array(at[''],float)-np.array(c[''][:2]))
MORE=dict(lounger=lounger,shop=shop)
if __name__=='__main__':
    for n in sys.argv[1:]:
        f=f'{HERE}/photos/{n}.webp'; print(n); im=mend(cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB).astype(np.float32)/255,SEAMS.get(n,[])); im=MORE[n](im) if n in MORE else im; cv2.imwrite(f,cv2.cvtColor((im*255+.5).astype(np.uint8),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_WEBP_QUALITY,95])
