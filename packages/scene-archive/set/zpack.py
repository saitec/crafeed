# how near everything is, as one grey picture per set (white is nearest), plus where the eyes sit in it
import json,os,re,numpy as np,OpenEXR
from PIL import Image,ImageFilter
O='../../../apps/web/site/'
def near(s,w,grow):
    f=OpenEXR.File(s+'_.exr'); z=None
    for p in f.parts:
        for k,c in p.channels.items():
            if 'z' in k.lower() or k in('V','Y'): z=np.asarray(c.pixels,np.float32)
    if z.ndim==3: z=z[...,0]
    z=np.where((z<1e4)&(z>0),z,np.nan); d=1/z; hi=np.nanpercentile(d,99.6); lo=np.nanpercentile(d,.5); d=np.nan_to_num((d-lo)/(hi-lo),nan=0).clip(0,1)**(1 if 'dig' in s else .65)
    i=Image.fromarray((d*255).astype(np.uint8)); i=i.resize((w,round(w*i.height/i.width/2)*2),0 if 'dig' not in s else 1).filter(ImageFilter.MaxFilter(3 if 'dig' in s else grow)).filter(ImageFilter.GaussianBlur(.7)); return i,z
def save(s,n,w,grow=13):
    i,z=near(s,w,grow); i.convert('RGB').save(O+'img/'+n+'_z.webp',quality=86,method=6); a=np.asarray(i)/255.; print(n,i.size,os.path.getsize(O+'img/'+n+'_z.webp')//1024,'KB z',np.nanmin(z).round(2),np.nanmedian(z).round(2),np.nanmax(z).round(2),'mean',a.mean().round(2)); return a
def at(a,x,y): h,w=a.shape; X,Y=int(x*w),int(y*h); q=a[max(0,Y-2):Y+3,max(0,X-2):X+3]; return round(float(np.median(q)) if q.size else 0,3)
P=json.load(open('places.json'))
for n in P:
    for k in 'dm':
        a=save('Z'+n+('M' if k=='m' else ''),n+k,720 if k=='d' else 520); q=P[n][k]; q['eyes']=[[*e[:6],at(a,e[0],e[1])] for e in q['eyes']]; q['stems']=[[*s[:5],at(a,min(.999,max(0,s[2])),min(.999,max(0,s[3])))] for s in q['stems']]; h=[s[5] for s in q['stems'][:5]]; q['piv']=round(float(np.median(h))*.8,3); print('  heads',h,'piv',q['piv'])
open(O+'places.js','w').write('// where the flowers, eyes and water ended up in each picture (0..1, the last number is how near), written by the script that built the sets\nexport const PLACES = '+json.dumps(P,separators=(',',':'))+'\n')
t=open(O+'digset.js').read(); m=re.search(r'SET = (\{.*\})',t,re.S); D=json.loads(m[1])
for k in 'dm':
    a=save('Zdig'+('M' if k=='m' else ''),'dig'+('m' if k=='m' else ''),640 if k=='d' else 400); D[k]['eyes']=[[*e[:6],at(a,e[0],e[1])] for e in D[k]['eyes']]; print('  eyes',[e[6] for e in D[k]['eyes']][:12])
open(O+'digset.js','w').write(t[:m.start(1)]+json.dumps(D,separators=(',',':'))+t[m.end(1):])
