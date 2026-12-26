"""python3 look.py out.png a b c : quick look at the 'all' pictures, toned as the site shows them"""
import sys,cv2,numpy as np
from math import ceil
W=np.array([.956,.947,.965],np.float32); srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,1)**(1/2.4)-.055); T=[]
for n in sys.argv[2:]:
    a=cv2.imread(f'out/{n}/l_all.png',-1)[...,:3].astype(np.float32)/65535; p=np.median(np.r_[a[:20,:20].reshape(-1,3),a[-20:,:20].reshape(-1,3)],0); b=(np.clip(srgb(a/p*W[::-1]),0,1)*255).astype(np.uint8); T.append(b)
C=int(__import__("os").environ.get("C",1024)); rows=[]; row=[]; w=0
for b in T:
    if w+b.shape[1]>C*2: rows.append(row); row=[]; w=0
    row.append(b); w+=b.shape[1]
rows.append(row); out=[]
for r in rows:
    h=max(b.shape[0] for b in r); x=np.hstack([cv2.copyMakeBorder(b,0,h-b.shape[0],0,0,cv2.BORDER_CONSTANT,value=(251,249,250)) for b in r]); out.append(cv2.copyMakeBorder(x,0,0,0,C*2-x.shape[1],cv2.BORDER_CONSTANT,value=(251,249,250)))
cv2.imwrite(sys.argv[1],np.vstack(out))
