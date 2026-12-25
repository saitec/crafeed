import json,sys
d,m=[json.load(open(f+'.pack.json')) for f in sys.argv[1:3]]
for k,n,r in((d,'dig',[.062,.062,.05,.036,.036,.036]),(m,'digm',[.14,.14])): k['name']=n; k['antr']=r[:len(k['ants'])]; k['eyes']=[e for e in k['eyes'] if e[2]>.0008]
open('../../../apps/web/site/digset.js','w').write('// where everything in the set ended up in the picture (0..1), written by the script that built it\nexport const SET = '+json.dumps(dict(d=d,m=m),separators=(',',':'))+'\n')
