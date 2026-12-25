# sky.py : the sky behind the first screen. A sun just out of frame, thin high cloud. Small on purpose, it is all soft
import numpy as np
from PIL import Image
from meadow import fbm,sm,SITE
for f,W,H in(('d',800,500),('m',400,800)):
    y,x=np.mgrid[0:H,0:W].astype(np.float32); y/=H; x/=W; asp=H/W; q=max(W,H)/1000
    c=np.stack([np.interp(y,[0,.30,.62,1],s) for s in((.145,.26,.46,.60),(.41,.55,.71,.80),(.84,.905,.955,.965))],-1)
    n=fbm(H,W,760*q,150*q,23 if f=='d' else 8,6); d=sm(.48,.86,n)*sm(.0,.35,y)*.62; im=c*(1-d[...,None])+(c+(1-c)*.86)*d[...,None]
    r=np.hypot(x-.13,(y+.05)*asp); g=(np.exp(-(r/.46)**2)*.34+np.exp(-(r/.17)**2)*.30)[...,None]; im=im*(1-g)+np.array([1.,.968,.88])*g
    im+=(np.random.RandomState(1).rand(H,W,1)-.5)/255; Image.fromarray((np.clip(im,0,1)*255+.5).astype(np.uint8)).save(f'{SITE}img/sky_{f}.webp',quality=86,method=6)
