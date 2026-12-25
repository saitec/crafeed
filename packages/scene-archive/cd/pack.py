# the card faces, drawn flat: brand colour, printed logo, photo. No bevel and no baked shadow. The edge, the corners and the shadow are made on the page
import sys,os,numpy as np; from PIL import Image,ImageFilter,ImageDraw
D='../cd/'; O='../../../apps/web/site/img/'; W,H=840,1120; q=W/7.5
B=dict(cosmix=('5146c4','ffffff'),necesera=('ffb9d2','3d0d2a'),dressfolk=('ff7a54','3a0f14'),countrybean=('ffc629','3a2204'),oddgiraffe=('c9156f','ffffff'),myavni=('fff6e6','24493b'),petsy=('e5332a','ffffff'))
hx=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],np.float32)
def soft(im):
    a=np.asarray(im).astype(np.float32).copy(); h,w=a.shape[:2]; f=np.clip(np.minimum(np.arange(w),np.arange(w)[::-1])/34,0,1); g=np.clip(np.arange(h)[::-1]/20,0,1); a[...,3]*=f*f*(3-2*f)*g[:,None]; return Image.fromarray(a.astype(np.uint8))
for k in sys.argv[1:]:
    c,ink=map(hx,B[k]); y=np.linspace(0,1,H)[:,None,None]; A=np.broadcast_to(c,(H,W,3)).copy()
    m=.34*q; n=round(W-2*m); L=Image.open(D+f'l_{k}.png').split()[-1]; bb=L.getbbox(); top=round(H-m-n); s=1500/7.5; L=L.crop(bb); lw,lh=round((bb[2]-bb[0])/1500*W),round((bb[3]-bb[1])/1500*W); L=np.asarray(L.resize((lw,lh),1)).astype(np.float32)[...,None]/255; x0,y0=round((W-lw)/2),round((top-lh)/2+m*.12)
    A[y0:y0+lh,x0:x0+lw]=A[y0:y0+lh,x0:x0+lw]*(1-L)+ink*L
    P=Image.open(D+f'p_{k}.png').convert('RGB'); P=P.crop((0,130,870,1000)) if k=='dressfolk' else P
    P=P.crop((45,45,955,955)) if k=='myavni' else P
    M=Image.new('L',(n*4,n*4)); ImageDraw.Draw(M).rounded_rectangle((0,0,n*4-1,n*4-1),.30*q*4,255); M=np.asarray(M.resize((n,n),1)).astype(np.float32)[...,None]/255; x=round(m); A[top:top+n,x:x+n]=A[top:top+n,x:x+n]*(1-M)+np.asarray(P.resize((n,n),1)).astype(np.float32)*M
    Image.fromarray(A.clip(0,255).astype(np.uint8)).save(O+f'card_{k}.webp',quality=88,method=6)
    if os.path.exists(D+k+'_b.png'): soft(Image.open(D+k+'_b.png').resize((1130,676),1)).save(O+f'card_{k}_f.webp',quality=84,method=6)
    print(k,*[os.path.getsize(O+f'card_{k}{x}.webp')//1024 for x in('','_f')])
