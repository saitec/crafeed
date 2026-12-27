"""python3 shoot.py petsy ... : lays every loose piece of a machine side by side in shells/<name>.webp, ready to be photographed as real plastic.
The photograph comes back as photos/<name>.webp, same layout, same size. pack.py cuts it up again with the machine's own masks, so everything still moves.
How to have the photograph taken: README.md, "The photograph"."""
import os, sys, json, cv2, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); GAP=26
def layout(cells):
    """cells: {name:(x0,y0,x1,y1)} in units of the machine. Gives the paper size and where each piece lies on it"""
    best=None; names=sorted(cells,key=lambda n:-(cells[n][3]-cells[n][1]))
    for W,H in ((1,1),(3,2),(2,3),(16,9),(9,16)):
        lo,hi=100,6000
        def fit(w):
            x=y=GAP; row=0; at={}
            for n in names:
                a,b,c,d=cells[n]; cw,ch=c-a,d-b
                if x+cw+GAP>w: x=GAP; y+=row+GAP; row=0
                if x+cw+GAP>w: return None
                at[n]=(x,y); x+=cw+GAP; row=max(row,ch)
            return at if y+row+GAP<=w*H/W else None
        for _ in range(24):
            m=(lo+hi)/2; lo,hi=(lo,m) if fit(m) else (m,hi)
        long=max(hi,hi*H/W)
        if best is None or long<best[0]*.97: best=(long,(W,H),hi,fit(hi))
    return best[1],best[2],best[3]
def cells(t):
    d=f'{HERE}/out/{t}'; S=json.load(open(d+'/scene.json')); o={}
    for n in ['']+list(S['boxes']):
        m=cv2.imread(d+f'/m_{"p_"+n if n else "body"}.png',-1)[...,3]>200; K=m.shape[1]/S['cell'][0]; ys,xs=np.where(m)
        if len(xs): o[n]=tuple(int(v) for v in (xs.min()//K-2,ys.min()//K-2,xs.max()//K+3,ys.max()//K+3))
    return o
def cut(photo,at,cell,width,shape,K,mask):
    """one piece out of the photograph, laid back exactly where the render had it, or None if it came back a different shape"""
    s=photo.shape[1]/width; (x,y),(a,b,_,_)=at,cell; M=np.float32([[s/K,0,(x-a)*s],[0,s/K,(y-b)*s]]); out=cv2.warpAffine(photo,M,shape[1::-1],flags=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP if s/K<1.3 else cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE); return out
def hue(photo,drawn,mask,K):
    """a brand keeps its own colour: turns the photograph's hue back to the render's, area by area. Light, shine and depth stay the photograph's"""
    lab=lambda a:cv2.cvtColor(np.clip(a,0,1).astype(np.float32),cv2.COLOR_RGB2LAB); P,D=lab(photo),lab(drawn); z=lambda q:cv2.merge([cv2.GaussianBlur(q[...,i]*mask*(np.hypot(q[...,1],q[...,2])>14),(0,0),14*K) for i in (1,2)])
    p,d=z(P),z(D); t=np.arctan2(d[...,1],d[...,0])-np.arctan2(p[...,1],p[...,0]); t=(t+np.pi)%(2*np.pi)-np.pi; t=np.where(np.minimum(np.hypot(p[...,0],p[...,1]),np.hypot(d[...,0],d[...,1]))>1,np.clip(t,-.9,.9)*np.where(np.abs(np.arctan2(d[...,1],d[...,0])-1.45)<.4,.3,1),0).astype(np.float32);   # a dark yellow is an amber, never an olive
    c,s=np.cos(t),np.sin(t); u,v=P[...,1],P[...,2]
    return np.clip(cv2.cvtColor(cv2.merge([P[...,0],c*u-s*v,s*u+c*v]),cv2.COLOR_LAB2RGB),0,1)
if __name__=='__main__':
    import pack; os.makedirs(HERE+'/shells',exist_ok=True)
    for t in sys.argv[1:]:
        c=cells(t); R,W,at=layout(c); N=2880 if t in ('feed','play','knight','tag','sorter') else 2048; S=N/max(R)*R[0]/W; s=N/(W*max(1,R[1]/R[0])); w,h=round(W*s),round(W*s*R[1]/R[0]); im=np.ones((h,w,3),np.float32)*pack.PAGE
        for n,(q,m,K) in pack.layers(t).items():
            if n not in c: continue
            (x,y),(a,b,x1,y1)=at[n],c[n]; M=np.float32([[K/s,0,(a-x)*K],[0,K/s,(b-y)*K]]); g=lambda v:cv2.warpAffine(v,M,(w,h),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP); mm=np.clip(g(m),0,1)[...,None]; box=np.zeros((h,w,1)); box[int((y-4)*s):int((y+y1-b+4)*s),int((x-4)*s):int((x+x1-a+4)*s)]=1; mm=mm*box; im=im*(1-mm)+np.clip(g(q.astype(np.float32)),0,1)*mm
        cv2.imwrite(f'{HERE}/shells/{t}.webp',(im[...,::-1]*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90]); print(t,f'{R[0]}:{R[1]}',(w,h),list(c),flush=True)
