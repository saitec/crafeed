# meadow.py NAME[_m] [draft] : put a meadow together. Sky, haze that grows with distance, water that mirrors what stands on the bank, and the depth map.
import numpy as np,json,sys,os,re,subprocess
from PIL import Image,ImageFilter
from scipy import ndimage as nd
from comp import tone,load,warm
SITE='../../apps/web/site/'
# sky from the top down to the horizon, taken from the page's own colours; haze at the horizon; sun (x, y, size, strength); clouds; water: deep, shallow
Z=lambda *a:[np.array([int(h[i:i+2],16) for i in(1,3,5)])/255 for h in a]
SKY=dict(garden=(Z('#2f74e0','#4c8fee','#7fb4f6','#c3dcf6'),'#cfe0ee',None,.55),pond=(Z('#2f74e0','#4c8fee','#7fb4f6','#c3dcf6'),'#c6dcea',None,.55),gold=(Z('#fb7f4c','#ff9d58','#ffbf74','#ffdf9e'),'#ffcf8c',(.80,.72,.055,1.),.30),lake=(Z('#fb8a50','#ffa35c','#ffc078','#ffdf9e'),'#ffcf8c',(.56,.60,.050,1.),.30),dawn=(Z('#7f86e8','#ab96e6','#e0a9d2','#ffd3bb'),'#f2c9c4',(.16,.56,.050,1.),.42),night=(Z('#0b0a22','#0d1038','#141b55','#25327a'),'#1b2760',None,.10))
WAT=dict(pond=Z('#0c4a63','#3f97a8'),lake=Z('#5a2f3a','#c98a5c'),night=Z('#050a26','#152259'))
def fbm(h,w,sx,sy,seed,o=5):
    r=np.random.RandomState(seed); a=np.zeros((h,w),np.float32); k=1.
    for i in range(o): n=r.rand(max(2,int(h/sy*2**i)+3),max(2,int(w/sx*2**i)+3)).astype(np.float32); a+=np.asarray(Image.fromarray(n).resize((w,h),Image.BICUBIC))*k; k*=.52
    a-=a.min(); return a/a.max()
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def moon(c): g=(c*[.3,.55,.15]).sum(-1,keepdims=True); return np.clip((g+(c-g)*.50)*[.90,.97,1.08]*.94,0,1) # by moonlight you see shape before colour
def make(S,draft=False):
    name=S.split('_')[0]; ph=S.endswith('_m'); f='m' if ph else 'd'; m=json.load(open(f'out/{S}.json')); W,H=m['W'],m['H']; K=json.loads('{'+re.search(rf'  {name}{f}: \{{(.*)\}}',open('src/layout.js').read())[1]+'}'); hor,wat=K['hor'],K['water']; L={l['name']:l for l in m['layers']}
    stops,hz,sun,cl=SKY[name]; hz=Z(hz)[0]; yy=np.linspace(0,1,H,dtype=np.float32); t=np.clip(yy/hor,0,1); c=np.stack([np.interp(t,[0,.42,.78,1],[s[i] for s in stops]) for i in range(3)],-1); im=np.broadcast_to(c[:,None],(H,W,3)).astype(np.float32).copy(); xx=np.linspace(0,1,W,dtype=np.float32); X,Y=np.meshgrid(xx,yy)
    # thin high cloud, thicker towards the horizon
    q=min(W,H)/1000; n=fbm(H,W,620*q,150*q,7 if name!='pond' else 19); d=sm(.50,.86,n)*sm(.05,.75,Y/hor)*cl; lit=np.clip(c+ (1-c)*.72,0,1)[:,None]; im=im*(1-d[...,None])+(lit if name!='night' else np.clip(c*1.7,0,1)[:,None])*d[...,None]
    if name=='night':
        r=np.random.RandomState(4); st=np.zeros((H,W),np.float32); k=int(W*H/5200)
        for _ in range(k): y,x=int(r.rand()**1.3*hor*H*.95),int(r.rand()*W); st[y,x]=r.rand()**5*2.2+.12
        st=nd.gaussian_filter(st,.55*max(1,W/1300))*3; im+=st[...,None]*np.array([.85,.92,1.])
    if sun:
        sx,sy,sr,sp=sun; asp=H/W; r=np.hypot((X-sx),(Y-sy)*asp)/(1 if not ph else 2.0); g=np.exp(-(r/.20)**2)*.34+np.exp(-(r/.075)**2)*.42; dsk=1-sm(sr*.22,sr*.62,r); w=np.clip(g+dsk,0,1)[...,None]; im=im*(1-w)+np.array([1.,.965,.84])*w
    near=np.zeros((H,W),np.float32); cov=np.zeros((H,W),np.float32); ex=1.0
    def lay(nme,blur,haze,z):
        nonlocal im,near,cov
        l=L.get(nme)
        if not l: return
        c_,A=load(S,l); rgb=tone(c_,ex); rgb=warm(rgb) if name!='night' else moon(rgb); P=np.dstack([rgb*A,A]).astype(np.float32)
        if blur: P=np.dstack([nd.gaussian_filter(P[...,i],blur*W/1920*(2 if ph else 1),mode='nearest') for i in range(4)])
        a=P[...,3:]; col=P[...,:3]
        if np.isscalar(haze): h=np.full((H,1,1),haze,np.float32)
        else: h=np.interp(yy,[hor-.03,hor+.02,hor+.14],haze)[:,None,None]
        col=col*(1-h)+hz*a*h; im=im*(1-a)+col; near[:]=near*(1-a[...,0])+a[...,0]*z; cov[:]=1-(1-cov)*(1-a[...,0])
    lay('far',3.2,(.86,.70,.45),.18); lay('mid',1.3,(.42,.32,.12) if name!='dawn' else (.6,.5,.25),.38)
    if name in('dawn','gold','lake','garden','pond'): # a breath of mist lies on the far grass
        g=np.exp(-((yy-hor-.012)/.030)**2)[:,None,None]*(.42 if name=='dawn' else .26)*(.6+.8*fbm(H,W,500*q,60*q,3)[...,None])*(cov[...,None]); im=im*(1-g)+hz*g
    lay('main',0,.05 if name!='dawn' else .13,.68)
    if wat:
        wl=int(wat*H); b=np.exp(-np.maximum(0,wl-np.arange(H))/(15*q))*(np.arange(H)<=wl+20*q); im*=(1-.62*b)[:,None,None]; n=H-wl; deep,sha=WAT[name]; dy=np.arange(n,dtype=np.float32); per=dy/n
        # small waves: fine and tight far off, long and slow near you
        r1=fbm(n,W,260*q,20*q,11)-.5; r2=fbm(n,W,90*q,7*q,12)-.5; amp=(.15+per)[:,None]; jy=(r1*70*q+r2*22*q)*amp; jx=(r1*46*q+r2*26*q)*amp; gy=np.clip(wl-1-(dy[:,None]*1.04+4+jy),0,wl-1); gx=np.clip(np.arange(W)[None]+jx,0,W-1)
        src=np.dstack([nd.gaussian_filter(im[:wl,:,i],(2.2*q+1,1.2*q)) for i in range(3)]); ref=np.dstack([nd.map_coordinates(src[...,i],[gy,gx],order=1,mode='nearest') for i in range(3)])
        fr=np.interp(per,[0,.35,1],[.86,.66,.40])[:,None,None]; body=(sha*(1-per[:,None,None])+deep*per[:,None,None]); w_=ref*fr*np.array([.90,.97,1.]if name=='pond' else [1,1,1])+body*(1-fr); shade=np.exp(-dy/(n*.05))[:,None,None]*.72; w_=w_*(1-shade)
        gl=sm(.60,.80,fbm(n,W,120*q,6*q,21))*np.interp(per,[0,.15,1],[0,1,.7])[:,None]*(.10 if name!='night' else .05); w_=w_+gl[...,None]*(stops[3] if name!='night' else np.array([.6,.7,1.]))
        A=load(S,L['main'])[1][wl:]*(1-sm(.0,1.,(dy[:,None]+(fbm(n,W,34*q,900*q,31)-.5)*26*q)/(11*q)))[...,None]; w_[:]=w_*(1-A)+im[wl:]*A; im[wl:]=w_; near[wl:]=near[wl:]*A[...,0]+(1-A[...,0])*np.interp(per,[0,1],[.5,.8])[:,None]; cov[wl:]=1
        l=L['pads']; c_,A=load(S,l); col=tone(c_,1.); col=moon(col)*[.55,.50,.62] if name=='night' else col; sh=nd.shift(nd.gaussian_filter(A[...,0],5*q),(9*q,5*q)); below=(yy>wat)[:,None,None]; im=im*(1-sh[...,None]*.42*below); im=im*(1-A)+col*A; near[:]=np.maximum(near,A[...,0]*.8)
    else: lay('front',4.0,0,1.)
    # finishing like film: a little contrast, soft shoulder
    im=np.clip(im,0,1); g=nd.gaussian_filter(im.mean(-1),24*q); im=np.clip(im+(im-g[...,None])*.05,0,1); im8=Image.fromarray((im*255+.5).astype(np.uint8))
    if draft: im8.save(f'out/{S}.jpg',quality=92); return
    o=f'{name}{f}'; im8.save(f'{SITE}img/{o}_l.webp',quality=80 if not ph else 78,method=6)
    zw=720 if not ph else 520; zh=round(zw*H/W/2)*2; N=Image.fromarray((near*255).astype(np.uint8)).resize((zw,zh),1).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.)); O=Image.fromarray(((1-cov)*255).clip(0,255).astype(np.uint8)).resize((zw,zh),1); q2=Image.new('L',(zw,zh*2)); q2.paste(N,(0,0)); q2.paste(O,(0,zh)); q2.convert('RGB').save(f'{SITE}img/{o}_z.webp',quality=80,method=6)
    w=1280 if not ph else 640; im8.resize((w,round(w*H/W)),1).save(f'{SITE}img/{name}{"m" if ph else ""}.webp',quality=72,method=6)
    print(o,im8.size,*[os.path.getsize(f'{SITE}img/{x}.webp')//1024 for x in(o+'_l',o+'_z',name+('m' if ph else ''))],'KB')
if __name__=='__main__':
    for S in sys.argv[1:]:
        if S!='draft': make(S,'draft' in sys.argv)
