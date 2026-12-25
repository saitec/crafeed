"""bake -> one image per object: colour (with alpha), normal + height, occlusion + roughness + transmittance, stacked"""
import numpy as np,sys,os,json
from PIL import Image, ImageFilter, ImageChops
O='../pbr/out/'; D='../../../apps/web/site/img/mat/'; os.makedirs(D,exist_ok=True)
g2=lambda v:np.where(v<=.0031308,v*12.92,1.055*np.maximum(v,1e-9)**(1/2.4)-.055)
def rs(x,w,h):
    x=np.atleast_3d(x.astype('f4')); return np.dstack([np.asarray(Image.fromarray(x[...,i]).resize((w,h),Image.LANCZOS if w<x.shape[1] else Image.BICUBIC)) for i in range(x.shape[2])])
def gb(x,r):
    n=int(r*3)+1; k=np.exp(-.5*(np.arange(-n,n+1)/r)**2); k/=k.sum(); f=lambda v:np.convolve(np.pad(v,n,'edge'),k,'valid'); x=np.atleast_3d(x); return np.dstack([np.apply_along_axis(f,1,np.apply_along_axis(f,0,x[...,i])) for i in range(x.shape[2])])
def grow(x,a,bg):  # carry the surface past its edge so small mip levels stay clean
    x=x*(a[...,None]>.5); w=(a>.5).astype('f4')[...,None]; out=x.copy(); have=w.copy()
    for r in(1.5,4,10,30):
        q=gb(w[...,0],r); v=gb(x,r)/np.maximum(q,1e-5); m=(have<.5)&(q>1e-3); out=np.where(m,v,out); have=np.maximum(have,m)
    return np.where(have>.5,out,np.array(bg))
def disc(x,r):
    n=int(r)+1; y,z=np.mgrid[-n:n+1,-n:n+1]; k=np.clip(r+.5-np.hypot(y,z),0,1); k/=k.sum(); K=np.fft.rfft2; s=[x.shape[0]+2*n]*1+[x.shape[1]+2*n]; q=np.fft.rfft2(k,s); return np.dstack([np.fft.irfft2(K(np.pad(x[...,i],((0,2*n),(0,2*n))),s)*q,s)[n:n+x.shape[0],n:n+x.shape[1]] for i in range(x.shape[2])])
def load(n):
    z=np.load(O+n+'.npz'); return {k:np.atleast_3d(z[k].astype('f4')) for k in z}
def save(name,m,q=84,fade=None):
    al=np.clip(m['al'][...,0],0,1); n=m['n']/np.maximum(np.linalg.norm(m['n'],axis=2,keepdims=True),1e-4)
    base=grow(g2(np.clip(m['base'],0,1)),al,(.5,.5,.5)); nm=grow(np.dstack([n[...,0]*.5+.5,n[...,1]*.5+.5,m['h'][...,0]]),al,(.5,.5,.5)); mt=grow(np.dstack([m['ao'][...,0],m['ro'][...,0],m['tr'][...,0]]),al,(1,.6,0))
    one=np.ones_like(al); st=np.vstack([np.dstack([base,al]),np.dstack([nm,one]),np.dstack([mt,one])]); im=Image.fromarray((np.clip(st,0,1)*255+.5).astype('u1'),'RGBA'); im.save(D+name+'.webp',quality=q,method=5,alpha_quality=90); print(name,im.size,os.path.getsize(D+name+'.webp')//1024,end='; ')
def size(m,w,h=None):
    H,W=m['al'].shape[:2]; h=h or round(w*H/W); a=m['al']; o={'al':rs(a,w,h)}
    for k in m:
        if k!='al': o[k]=rs(m[k]*a,w,h)/np.maximum(o['al'],2e-3)
    return o
def crop(m,b,sq=None,at=None):
    m={k:v[b[1]:b[3],b[0]:b[2]] for k,v in m.items()}
    if sq:
        w,h=b[2]-b[0],b[3]-b[1]; x,y=at(w,h)
        for k in m: z=np.zeros((sq,sq,m[k].shape[2]),'f4'); z[y:y+h,x:x+w]=m[k]; m[k]=z
    return m
def bbox(m): a=m['al'][...,0]>.01; y=np.where(a.any(1))[0]; x=np.where(a.any(0))[0]; return x[0],y[0],x[-1]+1,y[-1]+1
def blur(m,r):
    a=disc(m['al'],r); return {k:(a if k=='al' else disc(m[k]*m['al'],r)/np.maximum(a,1e-3)) for k in m}
for f in sys.argv[1:] or [x[:-4] for x in sorted(os.listdir(O)) if x.endswith('.npz')]:
    if f=='moon': continue
    m=load(f)
    if f[:2]=='h_': save(f,size(m,640),83)
    elif f[:2]=='d_':
        save(f,size(m,400),83); c={k:np.pad(v,((96,96),(96,96),(0,0))) for k,v in m.items()}; s=size(c,224); save(f+'_b',blur(s,11),70)
    elif f=='bud': save(f,size(m,300),82)
    elif f=='core': save(f,size(m,300),84)
    elif f=='logs': save(f,size(m,800),80)
    elif f=='wing': b=bbox(m); m=crop(m,b); save(f,size(m,200),86)
    elif f=='leaf': b=bbox(m); save(f,crop(m,b,300,lambda w,h:(0,300-h)),84)
    elif f[:5]=='petal': b=bbox(m); q=max(b[2]-b[0],b[3]-b[1]); save(f,size(crop(m,b,q,lambda w,h:((q-w)//2,(q-h)//2)),160),86)
    elif f=='stem':
        m=size(crop(m,(20,0,76,1024)),48,512); m={k:np.pad(v,((0,0),(8,8),(0,0)),mode='edge') for k,v in m.items()}; x=np.arange(64); a=np.clip((np.minimum(x,63-x)-6.5)/2.6,0,1); m['al']=np.broadcast_to(a[None,:,None],(512,64,1)).astype('f4').copy(); save(f,m,90)
    elif f[:6]=='meadow':
        k=f[7:]; H,W=m['al'].shape[:2]; y0=np.where(m['al'][...,0].max(1)>.01)[0][0]; m=crop(m,(0,y0,W,H)); m=size(m,1680); print(k,'aspect',1680/m['al'].shape[0],'rows cut',y0,H)
        m['al']=np.clip(gb(np.clip(m['al'],0,1),1.3 if k=='front' else 1.6),0,1).astype('f4')
        if k=='front': m['h']=1-m['h']
        save(k,m,74)
if len(sys.argv)<2 or 'moon' in sys.argv:
    a=Image.open('moon_a.webp').convert('RGBA').resize((512,512),1); n=np.asarray(Image.open('moon_n.webp').convert('RGB').resize((512,512),1)).astype('f4')/255; A=np.asarray(a).astype('f4')/255; al=A[...,3]
    nm=np.dstack([n[...,0],n[...,1],np.full(al.shape,.5)]); st=np.vstack([np.dstack([grow(A[...,:3],al,(.5,.5,.5)),al]),np.dstack([grow(nm,al,(.5,.5,.5)),np.ones_like(al)]),np.dstack([np.ones_like(al),np.ones_like(al),np.zeros_like(al),np.ones_like(al)])]); Image.fromarray((st*255+.5).clip(0,255).astype('u1'),'RGBA').save(D+'moon.webp',quality=86,method=5)
import shutil
for e in('day','dusk','night'): shutil.copy(O+f'env_{e}.webp',D+f'../env_{e}.webp')
open(D+'../../sky.js','w').write('// Light from three real skies (Poly Haven, CC0), as nine numbers per colour: a sunrise over a meadow, a sunset by the sea, a field at night\nexport const SH = '+json.dumps(json.load(open(O+'sh.json')))+'\n')
