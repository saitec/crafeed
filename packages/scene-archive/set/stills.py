# still pictures shown before the 3D starts, and instead of it where there is no WebGL
from PIL import Image; import os
O='../../../apps/web/site/img/'; T=0
for n,s in dict(hero='hero',gold='gold',pond='pond',garden='garden',dawn='dawn',night='night').items():
    for f,w in(('',1280),('m',640)):
        c=[f"{s}{'M' if f else ''}{q}.png" for q in 'FD']; src=next((x for x in c if os.path.exists(x)),None)
        if not src: print('missing',c); continue
        i=Image.open(src).convert('RGB'); w=min(w,i.width); i.resize((w,round(w*i.height/i.width)),1).save(O+n+f+'.webp',quality=70,method=6); T+=os.path.getsize(O+n+f+'.webp')
for s,n,w in(('full','dig',1280),('fullm','digm',640)):
    src=next((x for x in(s+'.png','draft'+('m' if n=='digm' else '')+'.png') if os.path.exists(x)),None); i=Image.open(src).convert('RGB'); w=min(w,i.width); i.resize((w,round(w*i.height/i.width)),1).save(O+n+'.webp',quality=70,method=6); T+=os.path.getsize(O+n+'.webp'); print(n,src)
print(T//1024,'KB')
w=Image.open('wheel.png').convert('RGBA').resize((720,720),1); s=Image.open('wstem.png').convert('RGBA').resize((720,720),1); b=Image.new('RGBA',(900,900)); b.alpha_composite(s,(90,330)) if 1 else 0; b.alpha_composite(w,(90,40)); b.save(O+'bloom.webp',quality=82,method=6)
