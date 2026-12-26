"""The wall of the original cursors, measured and put round any outline.
The magnifier in merins-corner is one round wall, so it shows how that plastic takes the light at every angle. `measure` unrolls it: angle by depth,
split into how much plastic the light went through (t) and how much is plain mirror light (h). `dress` paints it back along an outline, in any colour."""
import os, numpy as np, cv2, shapely
from scipy import ndimage as nd
HERE=os.path.dirname(os.path.abspath(__file__)); FILE=HERE+'/wall.npz'
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,1)**(1/2.4)-.055)
# what one full wall of each plastic lets through, and what a thin floor of it looks like. Measured on the originals, linear light
DEEP=dict(violet=(.105,.012,.42),teal=(.002,.17,.37),blue=(.004,.07,.52),navy=(.004,.028,.27),orange=(.80,.10,.002),caramel=(.88,.17,.004),amber=(.95,.30,.002),pink=(.62,.012,.07),red=(.80,.020,.010),green=(.16,.40,.002),yellow=(.92,.55,.02),clear=(.115,.13,.145),glass=(.17,.27,.32),smoke=(.02,.022,.03))
N,M=720,96   # angles, depths; one depth step is .3 unit
def split(c,T):
    """linear colour -> (t,h) so that c = h + (1-h) * T**t"""
    t=np.linspace(0,2.2,111); base=np.array(T)[None]**t[:,None]; x=c.reshape(-1,1,3); d=1-base; h=np.clip(((x-base)*d).sum(-1)/((d*d).sum(-1)+1e-6),0,1); e=((base+h[...,None]*d-x)**2).sum(-1)+2e-4*h; i=e.argmin(1); return t[i].reshape(c.shape[:-1]),np.take_along_axis(h,i[:,None],1).reshape(c.shape[:-1])
def measure(body):
    a=cv2.cvtColor(cv2.imread(body,-1)[...,:3],cv2.COLOR_BGR2RGB).astype(np.float32)/255; a=a[1024:2048,:1024]; sat=a.max(-1)-a.min(-1); th=np.arange(N)*2*np.pi/N; c0=np.array([454.,376.])
    for _ in range(4):   # the true centre: where every direction meets the edge equally far away
        r=np.linspace(280,360,321); X=c0[0]+r[None]*np.cos(th)[:,None]; Y=c0[1]+r[None]*np.sin(th)[:,None]; s=cv2.remap(sat,X.astype(np.float32),Y.astype(np.float32),1); R=np.array([r[np.where(q>.30)[0].max()] if (q>.30).any() else np.nan for q in s]); ok=(np.abs(np.degrees(th)-46)>24)&np.isfinite(R); A=np.stack([np.cos(th),np.sin(th),np.ones(N)],1); sol=np.linalg.lstsq(A[ok],R[ok],rcond=None)[0]; c0+=sol[:2]
    ok&=np.abs(R-sol[2])<9; F=lambda q:np.stack([np.ones_like(q)]+[f(n*q) for n in (1,2,3) for f in (np.cos,np.sin)],1)   # the photo's ring is not a perfect circle: follow it, smoothly, and ignore the glare
    for _ in range(4): co=np.linalg.lstsq(F(th[ok]),R[ok],rcond=None)[0]; e=np.abs(F(th)@co-R); ok&=e<max(1.2,2.2*np.nanmedian(e[ok]))
    R=F(th)@co; print('centre',c0,'radius',sol[2],'used',ok.mean())
    d=np.arange(M)*.6; X=c0[0]+(R[:,None]-1-d)*np.cos(th)[:,None]; Y=c0[1]+(R[:,None]-1-d)*np.sin(th)[:,None]; w=cv2.remap(a,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_CUBIC); w=np.clip(w,0,1)
    bad=np.abs(np.degrees(th)-46)<23; i=np.where(bad)[0]; p,q=i[0]-1,i[-1]+1; k=((i-p)/(q-p))[:,None,None]; w[i]=w[p]*(1-k)+w[q]*k
    t,h=split(lin(w)/.93,DEEP['violet']); np.savez_compressed(FILE,t=t.astype(np.float32),h=h.astype(np.float32)); return w
_L=None
def wall(d,th,k,tone,seed=0,xy=None):
    global _L
    if _L is None: z=np.load(FILE); _L=(z['t'],z['h'])
    u=np.clip(d/k/.3,0,M-1); v=(th%(2*np.pi))/(2*np.pi)*N; t,h=(nd.map_coordinates(np.concatenate([q,q[:2]]),[v,u],order=1,mode='nearest') for q in _L); h=h**1.12 if tone in ('violet','clear','glass','smoke') else .82*h**1.35; T=np.clip(DEEP[tone] if isinstance(tone,str) else tone,.003,.97); return h[...,None]+(1-h[...,None])*T**t[...,None],t,h
def field(poly,W,H,K,x0=0,y0=0):
    """distance in from the outline and which way the wall faces, for every pixel"""
    X,Y=np.meshgrid(x0+(np.arange(W)+.5)/K,y0+(np.arange(H)+.5)/K); p=shapely.points(X.ravel(),Y.ravel()); b=poly.boundary; shapely.prepare(b); shapely.prepare(poly); d=shapely.distance(b,p); d=np.where(shapely.contains_xy(poly,X.ravel(),Y.ravel()),d,-d).reshape(H,W); return d,X,Y
# how much of a wall's depth the light meets in the floor. The colour follows from that: thin is pale and bright, deep is saturated
# the floor of each plastic, sampled from the originals (teal, orange, green, pink) and matched to them for the rest
FLOORC=dict(teal=(.19,.66,.74),orange=(.98,.37,.035),caramel=(.99,.44,.05),amber=(.99,.60,.05),green=(.50,.75,.085),pink=(.90,.34,.48),red=(.93,.17,.12),violet=(.54,.38,.90),blue=(.20,.50,.92))
THIN=dict(red=.46,orange=.55,amber=.50,yellow=.45,green=.50,smoke=.26,caramel=.62,clear=.12,glass=.07,blue=.27,navy=.36,violet=.20,teal=.29,pink=.24)
def dress(img,K,cases,cover=None,seed=0):
    """img: linear, paper = 1. cover: 1 where something solid lies on top of the plastic"""
    H,W=img.shape[:2]; out=img.copy(); L=np.array([.2126,.7152,.0722])
    for c in cases:
        poly=shapely.Polygon(c['poly'][0],c['poly'][1:]); tone,k=c['tone'],c['k']; x0,y0,x1,y1=poly.bounds; a,b,p,q=max(0,int((x0-2)*K)),max(0,int((y0-2)*K)),min(W,int((x1+2)*K)+1),min(H,int((y1+2)*K)+1)
        d,X,Y=field(poly,p-a,q-b,K,a/K,b/K); s=cv2.GaussianBlur(d.astype(np.float32),(0,0),1.6*K*k); gy,gx=np.gradient(s); th=np.arctan2(-gy,-gx); th=th+.10*np.sin(X/61+Y/47+seed)+.05*np.sin(X/23-Y/31+2*seed)
        free=1-(cover[b:q,a:p] if cover is not None else 0); px=out[b:q,a:p]; ss=lambda e0,e1,v:(lambda u:u*u*(3-2*u))(np.clip((v-e0)/(e1-e0),0,1))
        if c.get('floor'):
            # the floor keeps every shade, rib and glint of the render and takes the measured colour; light gathers towards the far corner, as it does in the originals
            zone=(d>25*k)&(free>.98); lum=(px*L).sum(-1).astype(np.float32)
            if zone.sum()>200:
                r=np.clip(lum/max(1e-3,np.median(lum[zone])),.02,4); soft_=cv2.GaussianBlur(r,(0,0),5*K); r=r*np.clip(r/np.maximum(soft_,.05),.5,1.8)**(.9 if k>1 else .45)   # ribs and collars a bit crisper than they were filmed
                far=((X-x0)/(x1-x0)*.45+(Y-y0)/(y1-y0)*.55); cloud=.5+.25*np.sin(X/38+1.7*np.sin(Y/53+seed))+.25*np.sin(Y/44+1.3*np.sin(X/61+2*seed))
                # shade under the near wall, light pooling by the far one
                own=FLOORC.get(tone) if isinstance(tone,str) else None; t0=1. if own else THIN[tone]; turn_=np.cos(th-np.pi*.25); lit,shy=np.clip(turn_,0,1),np.clip(-turn_,0,1); pool=np.clip(.5+.5*np.sin(X/31+Y/58+1.4*np.sin(Y/41+seed))*np.sin(Y/37-X/73+seed),0,1)**1.6; t=t0*(1.16-.40*far-.12*cloud-.34*pool*(.4+far))+(.22 if own else .8)*t0*np.exp(-np.clip(d-22*k,0,None)/(7*k))+t0*(.55*shy*np.exp(-np.clip(d-24*k,0,None)/(15*k))-.40*lit*np.exp(-((d-36*k)/(9*k))**2)); t=np.maximum(t,.28*t0); T=np.array(own or DEEP[tone]); base=T**t[...,None]
                dk=np.clip(r,.03,1); f=T**(t*(1+1.5*(1/dk**.8-1)).clip(1,3.4))[...,None]*(dk**.34)[...,None]; f=f+(1-f)*(1-np.exp(-1.15*np.clip(r-1,0,None)))[...,None]   # shade is more colour, not more grey
                m=(ss(16*k,24*k,d)*free*c['floor'])[...,None]; px=px*(1-m)+f*m
        w,_,_=wall(np.clip(d,0,None),th,k,tone); m=((1-ss(20.5*k,24.5*k,d))*(d>-1.5/K)*free)[...,None]; px=px*(1-m)+w*m
        if c.get('floor'):   # the step between wall and floor: a fine bright edge, a soft shade behind it
            g=lambda at,w_:np.exp(-((d-at*k)/(w_*k))**2)*free; face=np.clip(np.cos(th-np.pi*.25),0,1); px=px*(1-(.16*g(29.5,2.2))[...,None]); rim=np.array(FLOORC.get(tone,(.9,.9,.92)) if isinstance(tone,str) else tone)**.45; px=px+(rim-px)*((.10+.42*face)*(.6+.4*np.sin(X/29+Y/37+seed))*g(26.6,1.1))[...,None]
        out[b:q,a:p]=px
    return out
if __name__=='__main__': measure(HERE+'/../../apps/web/site/machines/cursors/body.webp')
