"""HDRI -> 9 irradiance coefficients + a stack of GGX-prefiltered reflections (log encoded), the split-sum way."""
import bpy,numpy as np,json
from PIL import Image
d=bpy.utils.resource_path('LOCAL')+'/datafiles/studiolights/world/'
O='../pbr/out/'
# name: file, turn (so its sun stands where the page's sun is), clamp on the raw sun, which the page adds back as a real light
ENV={'day':('sunrise',30),'dusk':('sunset',22),'night':('night',0)}
def dirs(w,h):
    v,u=np.mgrid[0:h,0:w]; th=(v+.5)/h*np.pi; ph=(u+.5)/w*2*np.pi-np.pi   # u=.5 looks at -z (into the screen), x right, y up
    return np.dstack([np.sin(th)*np.sin(ph),np.cos(th),-np.sin(th)*np.cos(ph)]),np.sin(th)
def down(a,k): h,w,_=a.shape; return a.reshape(h//k,k,w//k,k,3).mean((1,3))
def sample(a,D):
    h,w,_=a.shape; u=(np.arctan2(D[...,0],-D[...,2])/(2*np.pi)+.5)*w-.5; v=np.arccos(np.clip(D[...,1],-1,1))/np.pi*h-.5
    x0=np.floor(u).astype(int); y0=np.floor(v).astype(int); fx=(u-x0)[...,None]; fy=(v-y0)[...,None]; g=lambda x,y:a[np.clip(y,0,h-1),x%w]
    return (g(x0,y0)*(1-fx)+g(x0+1,y0)*fx)*(1-fy)+(g(x0,y0+1)*(1-fx)+g(x0+1,y0+1)*fx)*fy
W=256; ROUGH=[.06,.2,.38,.6,.95]; out={}
for name,(f,turn) in ENV.items():
    im=bpy.data.images.load(d+f+'.exr'); w,h=im.size; a=np.array(im.pixels[:],dtype=np.float32).reshape(h,w,-1)[::-1,:,:3]
    lum=a@np.array([.2126,.7152,.0722]); y,x=np.unravel_index(lum.argmax(),lum.shape)
    want=.5+turn/360; a=np.roll(a,int(round((want-x/w)*w)),1) if name!='night' else a
    med=np.median(a@np.array([.2126,.7152,.0722])); a=np.minimum(a,med*24); a=a/(a.mean()*1)      # mean radiance 1; exposure is the page's job
    a=down(a,2); D,s=dirs(512,256); dw=s*(2*np.pi/512)*(np.pi/256); X,Y,Z=D[...,0],D[...,1],D[...,2]
    B=[.282095*np.ones_like(X),.488603*Y,.488603*Z,.488603*X,1.092548*X*Y,1.092548*Y*Z,.315392*(3*Z*Z-1),1.092548*X*Z,.546274*(X*X-Y*Y)]; A=[np.pi]+[2.094395]*3+[.785398]*5
    out[name]=[[round(float(v),4) for v in (a*(b*dw)[...,None]).sum((0,1))*k/np.pi] for b,k in zip(B,A)]
    rows=[]; rng=np.random.default_rng(3)
    for i,r in enumerate(ROUGH):
        ww=W>>min(i,2); hh=ww//2; N,_=dirs(ww,hh); up=np.where(np.abs(N[...,1:2])<.99,np.array([0,1.,0]),np.array([1.,0,0])); T=np.cross(up,N); T/=np.linalg.norm(T,axis=2,keepdims=True); Bt=np.cross(N,T); acc=np.zeros((hh,ww,3)); wt=np.zeros((hh,ww,1)); al=r*r; n=24 if i==0 else 160
        src=a if i<2 else down(a,2 if i<4 else 4)
        for j in range(n):
            e1=(j+.5)/n; e2=(j*.6180339887)%1; c=np.sqrt((1-e1)/(1+(al*al-1)*e1)); sn=np.sqrt(1-c*c); p=2*np.pi*e2; Hh=T*(sn*np.cos(p))+Bt*(sn*np.sin(p))+N*c; L=2*c*Hh-N; nl=2*c*c-1
            if nl<=0: continue
            acc+=sample(src,L)*nl; wt+=nl
        q=acc/wt; full=np.zeros((hh,W+4,3)); q=np.concatenate([q[:,-2:],q,q[:,:2]],1); full[:,:ww+4]=q; rows.append(full)
    m=np.concatenate(rows,0); enc=np.log2(1+m*8)/np.log2(1+64*8); im=Image.fromarray((np.clip(enc,0,1)*255+.5).astype('u1')); im.save(O+f'env_{name}.webp',quality=92,method=6); print(name,im.size,'max',m.max(),__import__('os').path.getsize(O+f'env_{name}.webp'))
    im.save(O+f'env_{name}.png')
json.dump(out,open(O+'sh.json','w')); print(out)
