# comp.py SET OUT : tone each layer like film and lay them over each other
import numpy as np,json,sys
from PIL import Image
def tone(c,ex=1.0,sat=1.10):
    c=c*ex/.6; i=np.array([[.59719,.35458,.04823],[.07600,.90834,.01566],[.02840,.13383,.83777]]); o=np.array([[1.60475,-.53108,-.07367],[-.10208,1.10813,-.00605],[-.00327,-.07276,1.07602]])
    c=c@i.T; c=(c*(c+.0245786)-.000090537)/(c*(.983729*c+.4329510)+.238081); c=np.clip(c@o.T,0,1); l=(c@np.array([.2126,.7152,.0722]))[...,None]; c=np.clip(l+(c-l)*sat,0,1); return np.where(c<.0031308,12.92*c,1.055*np.maximum(c,1e-6)**(1/2.4)-.055)
def warm(c): # the hearts and buds: lift the yellow and push it towards orange, leave petals and leaves alone
    r,g,b=c[...,0],c[...,1],c[...,2]; mx=np.maximum(np.maximum(r,g),1e-3); w=np.clip(((np.minimum(r,g)-b)/mx-.38)/.25,0,1)*np.clip((r-g*.98)/(mx*.05),0,1); w=w[...,None]
    y=np.power(np.clip(c,0,1),.66)*np.array([1.05,.90,.55]); return np.clip(c*(1-w)+y*w,0,1)
def load(S,l):
    a=np.fromfile(f'out/{S}_{l["name"]}.raw',np.float32).reshape(l['h'],l['w'],4)[::-1]; A=np.clip(a[...,3:],0,1); return a[...,:3]/np.maximum(A,1e-4)*(A>1e-3),A
if __name__=='__main__':
    S=sys.argv[1]; m=json.load(open(f'out/{S}.json')); W,H=m['W'],m['H']; ex=float(sys.argv[3]) if len(sys.argv)>3 else 1.
    y=np.linspace(0,1,H)[:,None,None]; c0,c1=[np.array(x)/255. for x in (((72,140,220),(112,170,232)) if S.startswith('daisy') else ((52,74,138),(92,112,176)))]; im=np.broadcast_to(c0+(c1-c0)*y,(H,W,3)).copy()
    for l in m['layers']:
        c,A=load(S,l); s=np.s_[l['y']:l['y']+l['h'],l['x']:l['x']+l['w']]; h,w=im[s].shape[:2]; im[s]=im[s]*(1-A[:h,:w])+tone(c,ex)[:h,:w]*A[:h,:w]
    Image.fromarray((im*255+.5).astype(np.uint8)).save(sys.argv[2],quality=93)
