# python3 pack.py daisy|daisy_m|blossom|blossom_m
# pack.py : trim every layer, lay them on one sheet per picture, write the sheet, the still and the map
import numpy as np,json,sys,os
from PIL import Image,ImageFilter
from scipy import ndimage as nd
from comp import tone,load
def warm(c): # the hearts and buds: lift the yellow and push it towards orange, leave petals and leaves alone
    r,g,b=c[...,0],c[...,1],c[...,2]; mx=np.maximum(np.maximum(r,g),1e-3); w=np.clip(((np.minimum(r,g)-b)/mx-.38)/.25,0,1)*np.clip((r-g*.98)/(mx*.05),0,1); w=w[...,None]
    y=np.power(np.clip(c,0,1),.66)*np.array([1.05,.90,.55]); return np.clip(c*(1-w)+y*w,0,1)
SITE='../../apps/web/site/'; old={}
p=SITE+'fieldset.js'
if os.path.exists(p): old=json.loads(open(p).read().split('FIELD = ')[1])
ex=1.05
for S in sys.argv[1:]:
    ph=S.endswith('_m'); name='daisy' if S.startswith('daisy') else 'dusk'; m=json.load(open(f'out/{S}.json')); W,H=m['W'],m['H']; ww=4.40 if ph else 10.59; pcs=[]
    cut=H
    if name=='daisy': # nothing shows through the blurred front from here down
        f=next(l for l in m['layers'] if l['name']=='front'); A=load(S,f)[1][...,0]; q5=np.percentile(A,5,axis=1); mn=A.mean(1); ok=np.where((mn>.93)&(q5>.6))[0]; solid=int(ok[0]) if len(ok) else int(H*.8); cut=min(H,solid+int(H*.10)); print(S,'hidden below',round(cut/H,3))
    for l in m['layers']:
        c,A=load(S,l); rgb=tone(c,ex); rgb=warm(rgb) if name=='daisy' else rgb; a=A[...,0]; n=l['name']; far=n in('back','front'); a=np.where(a<.012,0,a); k=1
        if n!='front': a[max(0,cut-l['y']):]=0
        if far: # smooth on purpose: these are out of focus
            k=3; pm=np.dstack([rgb*a[...,None],a]); pm=np.dstack([nd.gaussian_filter(pm[...,i],3.2 if n=='back' else 7,mode='nearest') for i in range(4)])
            h,w=pm.shape[0]//k*k,pm.shape[1]//k*k; pm=pm[:h,:w].reshape(h//k,k,w//k,k,4).mean((1,3)); a=pm[...,3]; rgb=pm[...,:3]/np.maximum(a,1e-4)[...,None]; a=np.where(a<.012,0,a)
        if n=='front' and name=='daisy': # and make it whole there, so no gap shows sky
            yy=((np.arange(a.shape[0])+.5)*k+l['y']-solid)/(H*.08); g=np.clip(yy,0,1); g=(g*g*(3-2*g))[:,None]; i=nd.distance_transform_edt(a<.5,return_distances=False,return_indices=True); w=np.clip(a/.5,0,1)[...,None]; rgb=rgb*w+rgb[i[0],i[1]]*(1-w); a=np.maximum(a,g)
        ys,xs=np.where(a>0)
        if not len(ys): continue
        y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; a=a[y0:y1,x0:x1]; rgb=np.clip(rgb[y0:y1,x0:x1],0,1); i=nd.distance_transform_edt(a<.25,return_distances=False,return_indices=True); rgb=rgb[i[0],i[1]] # colour carried out past the edge
        z=dict(back=.22,bush=.42,tuft=.72,front=1.5).get(n,.6); q=dict(b=[(l['x']+x0*k)/W,(l['y']+y0*k)/H,(x1-x0)*k/W,(y1-y0)*k/H],z=z)
        if l.get('foot'):
            q.update(f=l['foot'],n=l['neck'],r=l['r']/ww)
            if name=='daisy':
                if n[0]=='b': q['quiet']=1
                else:
                    cy,cx=l['neck'][1]*H-l['y']-y0,l['neck'][0]*W-l['x']-x0; R=q['r']*W; yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]; d=np.hypot(yy-cy,xx-cx)/R; s=(d>.62)&(d<.9)&(a>.9); q['c']=[round(float(v),3) for v in np.clip(np.percentile(rgb[s],70,axis=0)*1.03,0,1)]
        P_=np.dstack([rgb,a])
        if ph and not far: # as many pixels as a phone can show, no more
            t=np.dstack([rgb*a[...,None],a]); sz=(max(1,round(t.shape[1]*.8)),max(1,round(t.shape[0]*.8))); t=np.dstack([np.asarray(Image.fromarray(t[...,j].astype(np.float32)).resize(sz,Image.LANCZOS)) for j in range(4)]); a2=np.clip(t[...,3],0,1); r2=np.clip(t[...,:3]/np.maximum(a2,1e-3)[...,None],0,1); i=nd.distance_transform_edt(a2<.25,return_distances=False,return_indices=True); P_=np.dstack([r2[i[0],i[1]],a2])
        N=40 if far else 14; P_[...,3]=np.round(P_[...,3]*N)/N # a soft layer needs many steps of see-through, a crisp edge a few
        pcs.append((P_,q))
    # shelves
    SW=2048 if ph else 4096
    def lay():
        x=y=h=0; pos={}
        for i in sorted(range(len(pcs)),key=lambda i:-pcs[i][0].shape[0]):
            ih,iw=pcs[i][0].shape[:2]; f=1
            if x+iw+8>SW: x=0; y+=h+8; h=0
            pos[i]=(x,y); x+=iw+8; h=max(h,ih)
        return pos,y+h
    pos,SH=lay(); SH=(SH+7)//8*8; sh=np.zeros((SH,SW,4),np.float32); out=[]
    for i,(im,q) in enumerate(pcs):
        x,y=pos[i]; h,w=im.shape[:2]; sh[y:y+h,x:x+w]=im; q['u']=[x/SW,y/SH,w/SW,h/SH]; out.append({k:([round(float(v),5) for v in x] if isinstance(x,list) else x if isinstance(x,int) else round(float(x),5)) for k,x in q.items()})
    r8=(sh*255+.5).astype(np.uint8); Image.fromarray(r8).save(f'{SITE}img/{name}_{"m" if ph else "d"}.webp',quality=72,alpha_quality=100,method=6)
    # the still, with real holes, half size
    full=np.zeros((H,W,4),np.float32)
    for im,q in pcs:
        bw,bh=round(q['b'][2]*W),round(q['b'][3]*H); t=np.dstack([im[...,:3]*im[...,3:],im[...,3]]); 
        if t.shape[:2]!=(bh,bw): t=np.dstack([np.asarray(Image.fromarray(t[...,j]).resize((bw,bh),Image.BICUBIC)) for j in range(4)])
        x,y=round(q['b'][0]*W),round(q['b'][1]*H); t=t[:H-y,:W-x]; v=full[y:y+t.shape[0],x:x+t.shape[1]]
        if q['z']>1 and name=='daisy': g=(np.clip(((np.arange(t.shape[0])+y)/H-.55)/.45,0,1)); g=.55*g*g*(3-2*g); g=g[:,None,None]; t[...,:3]=t[...,:3]*(1-g)+np.array([.07,.42,.58])*t[...,3:]*g
        v[:]=t+v*(1-t[...,3:])
    A=full[...,3:]; f=np.dstack([np.clip(full[...,:3]/np.maximum(A,1e-4),0,1),np.clip(A[...,0],0,1)]); im=Image.fromarray((f*255+.5).astype(np.uint8)).resize((800,1600) if ph else (1600,1000),Image.LANCZOS); im.save(f'{SITE}img/{name}{"m" if ph else ""}.webp',quality=70,alpha_quality=75,method=6)
    old.setdefault(name,{})['m' if ph else 'd']=dict(a=H/W,l=out); print(S,'sheet',SW,SH,len(pcs),os.path.getsize(f'{SITE}img/{name}_{"m" if ph else "d"}.webp')//1024,'KB still',os.path.getsize(f'{SITE}img/{name}{"m" if ph else ""}.webp')//1024)
    open(p,'w').write('// where every flower stands in its picture and on its sheet (0..1), written by the script that baked them\nexport const FIELD = '+json.dumps(old,separators=(',',':'))+'\n')
