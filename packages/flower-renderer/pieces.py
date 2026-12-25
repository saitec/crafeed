# pieces.py : cut the small things out and save them for the page. Card flowers, single flowers, a bud, loose petals.
import numpy as np,json,os,sys
from PIL import Image
from comp import tone,load,warm
O='../../apps/web/site/img/'
def cut(S,w,h,fade=False,ang=0):
    m=json.load(open(f'out/{S}.json')); c,A=load(S,m['layers'][0]); rgb=warm(tone(c)); a=A[...,0].copy()
    if fade: H,W=a.shape; f=np.clip(np.minimum(np.arange(W),np.arange(W)[::-1])/34,0,1); a*=f*f*(3-2*f)
    i=[Image.fromarray(((rgb[...,k]*a).astype(np.float32))).resize((w,h),1) for k in range(3)]+[Image.fromarray(a.astype(np.float32)).resize((w,h),1)]; P=np.dstack([np.asarray(x) for x in i]); a=np.clip(P[...,3:],0,1); return Image.fromarray((np.dstack([np.clip(P[...,:3]/np.maximum(a,1e-3),0,1)*(a>.002),a])*255+.5).astype(np.uint8))
def save(i,n,q): i.save(f'{O}{n}.webp',quality=q,method=6); print(n,i.size,os.path.getsize(f'{O}{n}.webp')//1024,'KB')
if 'cards' in sys.argv:
    for k in ('cosmix','necesera','dressfolk','countrybean','oddgiraffe','myavni','petsy'):
        i=cut(f'x_card-{k}',1130,676,True); save(i,f'card_{k}_f',80); save(i.resize((640,383),1),f'cardm_{k}_f',78)
if 'bits' in sys.argv:
    for k in ('white','pink','magenta','coral','lilac','butter'): save(cut(f'x_one-{k}',400,400),f'd_{k}',82)
    save(cut('x_bud',239,444),'bud',82)
    for n,k in (('petal0','white'),('petal1','pink'),('petal3','coral'),('petal_gold','butter')): save(cut(f'x_petal-{k}',160,160),n,84)
