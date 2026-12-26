"""python3 pack.py beco petsy ... : renders -> one sheet per machine (site/machines/<name>.webp, a half-size .s.webp, a still) and sheets.json.
After merins-corner's pack.py, for cells of any shape."""
import sys, os, json, glob, cv2, numpy as np
from scipy import ndimage as nd
from PIL import Image
from dress import dress, FLOORC, screws
import shoot, icons
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=HERE+'/../../apps/web/site/machines'; os.makedirs(OUT,exist_ok=True); LIST=OUT+'/sheets.json'
W=np.array([.956,.947,.965],np.float32); PAGE=np.array([250,249,251])/255
srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,1)**(1/2.4)-.055)
raw=lambda p:cv2.imread(p,-1)[...,:3][...,::-1].astype(np.float32)/65535
mask=lambda p:cv2.imread(p,-1)[...,3].astype(np.float32)/65535
def paper_of(a): n=max(8,min(a.shape[:2])//40); return np.median(np.concatenate([a[:n,:n].reshape(-1,3),a[-n:,:n].reshape(-1,3),a[:n,-n:].reshape(-1,3),a[-n:,-n:].reshape(-1,3)]),0)
def bleed(rgb,m):
    """carry the plastic's own colour out past its edge, so no paper white rides along in dark mode"""
    good=nd.binary_erosion(m>.985); good=good if good.any() else m>.5; i=nd.distance_transform_edt(~good,return_distances=False,return_indices=True); out=rgb[i[0],i[1]]; b=cv2.GaussianBlur(out,(0,0),1.2); return np.where(good[...,None],rgb,np.where((m>.02)[...,None],out,b))
def crop(rgb,m,pad=6):
    ys,xs=np.where(m>.004); x0,y0,x1,y1=max(0,xs.min()-pad),max(0,ys.min()-pad),min(m.shape[1],xs.max()+1+pad),min(m.shape[0],ys.max()+1+pad); x0-=x0%2; y0-=y0%2; x1+=x1%2; y1+=y1%2; r=rgb[y0:y1,x0:x1]; q=m[y0:y1,x0:x1]; return np.dstack([bleed(r,q),q]),(x0,y0)
def shelves(items,w):
    x=y=h=0; pos={}
    for k in sorted(items,key=lambda k:-items[k][0].shape[0]):
        H,a=items[k][0].shape[:2]
        if x+a>w: x=0; y+=h+8; h=0
        pos[k]=(x,y); x+=a+8; h=max(h,H)
    return pos,y+h
def ground(m,W_,H_,x0,y0,x1,y1):
    """a little plain shade under the coloured light: one tight, one long"""
    w,h=x1-x0,y1-y0; c=np.zeros((h,w),np.float32); q=cv2.resize(m.astype(np.float32),(W_,H_),interpolation=cv2.INTER_AREA); a,b,cc,d=max(0,x0),max(0,y0),min(W_,x1),min(H_,y1); c[b-y0:d-y0,a-x0:cc-x0]=q[b:d,a:cc]; o=np.ones_like(c)
    for dx,dy,sg,k in ((4,5,4,.12),(20,27,20,.13)): o*=1-k*cv2.GaussianBlur(cv2.warpAffine(c,np.float32([[1,0,dx],[0,1,dy]]),(w,h)),(0,0),sg)
    return cv2.resize(o,(w//2,h//2),interpolation=cv2.INTER_AREA)[...,None]**np.array([1.04,1.02,.92],np.float32)
def glow(s,cases,x0,y0,x1,y1):
    """light that went through the plastic lands on the table right beside it: a bright rim of its own colour, low and to the right"""
    from PIL import ImageDraw
    w,h=x1-x0,y1-y0
    for c in cases:
        F=FLOORC.get(c['tone']) if isinstance(c['tone'],str) else np.clip(np.array(c['tone'])**.45,.02,.95)
        if F is None: F=(.86,.88,.90) if c['tone'] in ('clear','glass') else (.62,.63,.66)
        F=np.array(F,np.float32); F=F+(1-F)*.16; im=Image.new('L',(w,h),0); d=ImageDraw.Draw(im)
        for i,q in enumerate(c['poly']): d.polygon([(x-x0,y-y0) for x,y in q],fill=0 if i else 255)
        m=np.asarray(im,np.float32)/255; mv=lambda dx,dy,g: cv2.GaussianBlur(cv2.warpAffine(m,np.float32([[1,0,dx],[0,1,dy]]),(w,h)),(0,0),g); a=np.clip(.80*mv(10,13,2.8)+.20*mv(20,25,7),0,1); Y,X=np.mgrid[0:h,0:w]
        a=a*(.80+.20*np.sin(X/27+1.3*np.sin(Y/33)))*c.get('floor',1)**.3; a=cv2.resize(a.astype(np.float32),s.shape[1::-1],interpolation=cv2.INTER_AREA)[...,None]*.78; s=s*(1-a)+srgb(F)*a
    return s
def inner(c,m,K):
    """the top left wall shades the floor of the case"""
    w=cv2.warpAffine(m.astype(np.float32),np.float32([[1,0,11*K],[0,1,14*K]]),m.shape[::-1]); w=cv2.GaussianBlur(w,(0,0),8*K); e=np.clip((cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5)/K-9)/9,0,1); return c*(1-.30*(1-w)*e)[...,None]**np.array([.8,1.15,1.05],np.float32)
def save(a,p,q,aq): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8),'RGBA').save(p,quality=q,method=6,exact=True,alpha_quality=aq)
def looker(t):
    """gives look(render, name, mask): a piece as it goes on the page. The walls and floors of its cases dressed, then the paper's white"""
    d=f'{HERE}/out/{t}'; S=json.load(open(d+'/scene.json')); b=raw(d+'/l_body.png'); pa=paper_of(b); K=b.shape[1]/S['cell'][0]; C=S.get('cases',[]); mine=lambda n:[c for c in C if (c['layer']=='p:'+n if n else not c['layer'].startswith('p:'))]
    def look(a,n,m):
        q=mine(n); return screws(np.clip(srgb(dress(a/pa,K,q,mask(d+f'/s_{"p_"+n if n else "body"}.png'),len(t))*W),0,1) if q else inner(np.clip(srgb(a/pa*W),0,1),m,K) if not n or n in S['solo'] else np.clip(srgb(a/pa*W),0,1),K,[z[1:] for z in S.get('screws',[]) if (z[0]=='p:'+n if n else not z[0].startswith('p:'))])
    return look,S,b,K,mine
def layers(t): look,S,b,K,_=looker(t); d=f'{HERE}/out/{t}'; return {n:(look(raw(d+f'/l_{"p_"+n if n else "body"}.png'),n,m),m,K) for n in ['']+list(S['boxes']) for m in [mask(d+f'/m_{"p_"+n if n else "body"}.png')]}
CLEAR={'review':([(206,206,149),(320,320,17)],(.20,.17,.32))}   # glass with no colour of its own: circles, in units of the machine, and the colour the night has in it: hardly any
SOLID={'piggy':[(454,285,40,52),(346,238,34,34)]}   # parts of a case that are not floor
ROOM={'shop':(311,223,415,449)}   # somebody left the light on in there
LIT=('scooter','pencil')   # hardly any clear floor, and better left bright
def night(c,m,K,t):
    """a clear floor is clear: on a dark page the night shows behind it. Finds the pale floors of a case and gives the dark, coloured layer that is laid over them by night"""
    hi=c.max(-1); sat=(hi-c.min(-1))/np.maximum(hi,.02); far=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5)/K; f=np.clip((sat-.05)/.05,0,1)*np.clip((.62-sat)/.12,0,1)*np.clip((hi-.60)/.12,0,1)*np.clip((far-8)/6,0,1); tint=None; a,b=(cv2.cvtColor(c.astype(np.float32),cv2.COLOR_RGB2LAB)[...,i] for i in (1,2)); w=f>.6; d=np.array([a[w].mean(),b[w].mean()]) if w.any() else np.ones(2); f=f*np.clip((((a*d[0]+b*d[1])/np.maximum(np.hypot(a,b)*np.hypot(*d),1e-3))-.80)/.12,0,1)   # one colour only: a gold coin is not a pink floor
    f=f.astype(np.float32)
    for x,y,rx,ry in SOLID.get(t,[]): cv2.ellipse(f,(round(x*K),round(y*K)),(round(rx*K),round(ry*K)),0,0,360,0,-1)
    if t in ROOM: a,b,c_,d_=(round(v*K) for v in ROOM[t]); f[b:d_,a:c_]=0
    if t in LIT: return None
    if t in CLEAR:
        rings,tint=CLEAR[t]; Y,X=np.mgrid[0:m.shape[0],0:m.shape[1]]
        for x,y,r in rings: f=np.maximum(f,np.clip((r*K-np.hypot(X-x*K,Y-y*K))/(3*K),0,1))
        f=f*(1-.9*np.clip((hi-.925)/.05,0,1))   # the window still shines in it
    e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*round(3.5*K)+1,)*2); f=cv2.morphologyEx(cv2.morphologyEx(f.astype(np.float32),cv2.MORPH_CLOSE,e),cv2.MORPH_OPEN,e); n,ids,st,_=cv2.connectedComponentsWithStats((f>.35).astype(np.uint8)); f=f*np.isin(ids,[i for i in range(1,n) if st[i,4]>3000*K*K]); f=cv2.GaussianBlur(f.astype(np.float32),(0,0),2*K)
    if (f>.5).sum()<1200*K*K: return None
    q=(c*(f>.6)[...,None]).sum((0,1))/(f>.6).sum(); q=np.array(tint) if tint else q-.93*q.min(); return np.broadcast_to((q/q.max()*(.20 if tint else .50)).astype(np.float32),c.shape),f*(.86 if tint else .74)
def pack(t):
    look,S,b,K,mine=looker(t); d=f'{HERE}/out/{t}'; w,h=S['cell']; items={}; solo=S['solo']; bm=mask(d+'/m_body.png'); C=S.get('cases',[]); shot=f'{HERE}/photos/{t}.webp'
    if os.path.exists(shot):   # the photograph takes the place of the render, piece by piece
        film=cv2.cvtColor(cv2.imread(shot),cv2.COLOR_BGR2RGB).astype(np.float32)/255; cell=shoot.cells(t); _,wide,at=shoot.layout(cell); drawn=look; brand=f'def {t}(' in open(HERE+'/customers.py').read()
        def look(a,n,m): q=drawn(a,n,m); f=shoot.cut(film,at[n],cell[n],wide,a.shape,K,m) if n in cell else q; return shoot.hue(f,q,m,K) if brand and n in cell else f
    body=look(b,'',bm); has=(bm>.004).any(); dusk=night(body,bm,K,t) if os.path.exists(shot) and t in icons.ICONS else None
    if has: items['body']=crop(body,bm)
    if dusk: items['night']=crop(*dusk)
    if os.path.exists(d+'/m_cap.png'): items['cap']=crop(body,mask(d+'/m_cap.png'))
    for n in S['boxes']: m=mask(d+f'/m_p_{n}.png'); q=look(raw(d+f'/l_p_{n}.png'),n,m); items[n]=crop(q,m)
    sh={}
    for n in ['']+solo:
        x0,y0,x1,y1=S['cast'][n] if n else (-64,-64,w+64,h+64); s=raw(d+f'/l_shadow{"_"+n if n else ""}.png'); s=cv2.GaussianBlur(srgb(np.clip(s/paper_of(s),0,1)),(0,0),.7); q=s.min(-1,keepdims=True); s=s**(1-.60*(1-(s.max(-1,keepdims=True)-q)/np.maximum(1-q,.02))); far=cv2.GaussianBlur(cv2.warpAffine(s,np.float32([[1,0,11],[0,1,15]]),s.shape[1::-1],borderValue=(1,1,1)),(0,0),11); g=far.mean(-1,keepdims=True)*.72+far*.28; s=np.clip(s,0,1)**.92*g**.22; M=[mask(d+f'/m_p_{n}.png')] if n else [bm]+[mask(d+f'/m_p_{k}.png') for k in S['boxes'] if k not in solo+S.get('quiet',[])]
        s=np.clip(glow(s*ground(np.maximum.reduce(M),w,h,x0,y0,x1,y1),mine(n) if n else [c for c in C if c['layer'][2:] not in solo],x0,y0,x1,y1),0,1); sh[n]=(s,(x0,y0)); items['shadow'+('_'+n if n else '')]=(np.dstack([s,np.ones(s.shape[:2],np.float32)]),(x0*K,y0*K))
    least=max(a.shape[1] for a,_ in items.values()); (pos,H),WW=min(((shelves(items,x),x) for x in range(-(-least//64)*64,2049,64)),key=lambda q:(q[0][1]*q[1],q[1])); H+=H%2; A=np.zeros((H,WW,4),np.float32)
    for k,(a,_) in items.items(): x,y=pos[k]; A[y:y+a.shape[0],x:x+a.shape[1]]=a
    e=A.sum(-1)==0
    if e.any(): i=nd.distance_transform_edt(e,return_distances=False,return_indices=True); A[...,:3]=A[...,:3][i[0],i[1]]
    save(A,f'{OUT}/{t}.webp',88,94); save(cv2.resize(A,(WW//2,H//2),interpolation=cv2.INTER_AREA),f'{OUT}/{t}.s.webp',86,92)
    U=np.maximum.reduce([bm]+[mask(d+f'/m_p_{n}.png') for n in S['boxes']]+([mask(d+'/m_cap.png')] if os.path.exists(d+'/m_cap.png') else []))>.5; gx,gy=np.where(U.any(0))[0],np.where(U.any(1))[0]; edge=[round(float(v)/K,1) for v in (gx[0],gy[0],gx[-1]+1,gy[-1]+1)]   # where the thing really ends, parts and all
    man=dict(cell=[w,h],size=[round(WW/K,2),round(H/K,2)],sprites={k:[round(float(v),2) for v in (pos[k][0]/K,pos[k][1]/K,items[k][0].shape[1]/K,items[k][0].shape[0]/K,items[k][1][0]/K,items[k][1][1]/K)] for k in items},bounds=edge,solo=solo,at=S['at'],k=round(K,3))
    # the still: the machine at rest with its own coloured shadow, for first paint and for browsers without WebGL 2
    rgb,al=body.copy(),bm.copy()
    for n in S['boxes']: 
        m=mask(d+f'/m_p_{n}.png'); q=look(raw(d+f'/l_p_{n}.png'),n,m); m=m[...,None]*S.get('faint',{}).get(n,1); rgb=rgb*(1-m)+q*m; al=np.maximum(al,m[...,0])
    if 'cap' in items: m=mask(d+'/m_cap.png')[...,None]; rgb=rgb*(1-m)+body*m; al=np.maximum(al,m[...,0])
    sw,shh=(w+128)//2,(h+128)//2; s=np.ones((shh,sw,3),np.float32)
    for q,(x0,y0) in sh.values(): 
        x,y=(x0+64)//2,(y0+64)//2; a0,b0=max(0,x),max(0,y); a1,b1=min(sw,x+q.shape[1]),min(shh,y+q.shape[0]); s[b0:b1,a0:a1]*=q[b0-y:b1-y,a0-x:a1-x]
    yy,xx=np.mgrid[0:shh,0:sw]*2.; fd=np.clip(np.minimum.reduce([xx,yy,w+127-xx,h+127-yy])/54,0,1); s=np.clip(s*1.02,0,1)**((fd*fd*(3-2*fd))[...,None]); k=min(1,(480 if w==h else 760)/(w+128)); N=(round((w+128)*k),round((h+128)*k))
    if os.environ.get('BIG'):   # the same picture, as big as it was filmed, to look at closely
        g=cv2.resize(s,None,fx=2*K,fy=2*K,interpolation=cv2.INTER_CUBIC)*PAGE; e=round(64*K); u=g[e:e+rgb.shape[0],e:e+rgb.shape[1]]; u[:]=u*(1-al[...,None])+rgb*al[...,None]; Image.fromarray((np.clip(g,0,1)*255).astype(np.uint8)).save(d+'/big.png')
    s=cv2.resize(s,N,interpolation=cv2.INTER_CUBIC); mn=s.min(-1,keepdims=True); sa=np.clip(1-mn,0,1); sp=(s-mn)*PAGE; can=np.zeros((h+128,w+128,4),np.float32); can[64:64+h,64:64+w]=cv2.resize(np.dstack([rgb*al[...,None],al]).astype(np.float32),(w,h),interpolation=cv2.INTER_AREA); can=cv2.resize(can,N,interpolation=cv2.INTER_AREA)
    P=can[...,:3]+sp*(1-can[...,3:]); a=can[...,3:]+sa*(1-can[...,3:]); save(np.dstack([P/np.maximum(a,1e-4),a]),f'{OUT}/{t}.still.webp',82,85); print(t,WW,H,[os.path.getsize(f'{OUT}/{t}{x}.webp')//1024 for x in ('','.s','.still')],'KB',flush=True); return man
if __name__=='__main__':
    man=json.load(open(LIST)) if os.path.exists(LIST) else {}
    for t in sys.argv[1:]: man[t]=pack(t)
    json.dump(dict(sorted(man.items())),open(LIST,'w'),separators=(',',':'))
