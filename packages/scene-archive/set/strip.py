# the grass strip that crosses section joins, made to repeat sideways; and the clay daisies as stickers
from PIL import Image; import numpy as np,os
O='../../../apps/web/site/img/'
t=np.asarray(Image.open('wturf.png').convert('RGBA')).astype(np.float32); a=t[...,3:]/255; t=np.concatenate([t[...,:3]*a,a*255],-1)
n=160; w=t.shape[1]; k=np.linspace(0,1,n)[None,:,None]; k=k*k*(3-2*k); L,Rr=t[:,:n],t[:,w-n:]; out=t[:,:w-n].copy(); out[:,:n]=L*k+Rr*(1-k)
al=out[...,3:]; rgb=np.where(al>0,out[...,:3]/np.maximum(al/255,1e-3),0); im=Image.fromarray(np.concatenate([rgb,al],-1).clip(0,255).astype(np.uint8)); im.save(O+'front.webp',quality=82,method=6)
h=Image.open('wheads.png').convert('RGBA'); s=h.width/3.9
for i,c in enumerate(['white','pink','magenta','butter','lilac','coral']):
    x,y=h.width/2+(i%3-1)*1.3*s,h.height/2-(.65-(i//3)*1.3)*s; r=.64*s; h.crop((int(x-r),int(y-r),int(x+r),int(y+r))).resize((256,256),1).save(O+f'd_{c}.webp',quality=86,method=6)
for f in ('front','d_white','d_coral'): print(f,os.path.getsize(O+f+'.webp')//1024)
b=Image.open('wbits.png').convert('RGBA'); s=b.width/3.9; at=lambda x0,y0,x1,y1: b.crop((int(b.width/2+x0*s),int(b.height/2-y1*s),int(b.width/2+x1*s),int(b.height/2-y0*s)))
def fit(i,n,w,h):
    i=i.crop(i.getbbox()); i.thumbnail((w,h),1); i.save(O+n+'.webp',quality=88,method=6)
fit(at(-1.6,-1.74,-.3,.4),'bud',300,460); st=at(.8,-1.8,1.2,1.4); st=st.crop(st.getbbox()); st.resize((40,560),1).save(O+'kstem.webp',quality=88)
for n,x in ((0,-1.45),(1,-.72),(3,.02)): fit(at(x-.37,1.1,x+.36,1.75).rotate(180,expand=True),f'petal{n}',160,160)
