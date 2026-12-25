# places.py SUFFIX : pack every set that has been rendered with that suffix, and write places.js
import subprocess,json,os,sys,numpy as np
suf=sys.argv[1]; O='../../../apps/web/site/'; out={}
src=open('pack.py').read().split("L=layer('lamp')")[0].replace("src,name,w=sys.argv[1],sys.argv[2],int(sys.argv[3])","src,name,w=SRC")
HOR=dict(hero=(.575,.53),gold=(.79,.80),pond=(.42,.53),garden=(.74,.72),dawn=(.78,.78),night=(.575,.78)); WAT=dict(pond=(.665,.755),night=(.755,.865))
for n in HOR:
    for k,f in enumerate('dm'):
        s=f"{n}{'M' if f=='m' else ''}{suf}"
        if not os.path.exists(s+'_.exr'): s=f"{n}{'M' if f=='m' else ''}D"
        if not os.path.exists(s+'_.exr'): print('missing',s); continue
        ns=dict(SRC=(s,n+f,0),__name__='x'); sys.argv=['x','','','0']; exec(src,ns); L=ns['layer']('lamp'); W=ns['layer']('work'); w=L.shape[1]; ns['save'](L,n+f+'_l',w,83); ns['save'](W,n+f+'_w',w*5//8//2*2,78)
        j=json.load(open(s+'.json')); out.setdefault(n,{})[f]=dict(aspect=j['aspect'],hor=HOR[n][k],water=WAT.get(n,(0,0))[k],stems=j['stems'],eyes=j.get('eyes',[]))
json.dump(out,open('places.json','w')); open(O+'places.js','w').write('// where the flowers, eyes and water ended up in each picture (0..1), written by the script that built the sets\nexport const PLACES = '+json.dumps(out,separators=(',',':'))+'\n')
