from PIL import Image, ImageFilter, ImageChops
import os,sys,json,shutil
S='../'; O=S+'r/out/'; D='../../../apps/web/site/img/'; A=S+'src/assets/'
def sv(im,n,q=84): im.save(D+n+'.webp',quality=q,method=5,alpha_quality=88)
def op(n): return Image.open(O+n+'.png').convert('RGBA')
def blur(im,r):  # premultiplied, so edges stay clean
    p=im.convert('RGBa').filter(ImageFilter.GaussianBlur(r)); return p.convert('RGBA')
do=sys.argv[1:] or ['small','heads','pluck','mead','dom']
if 'small' in do:
    st=op('stem').crop((19,0,77,1024)); t=st.resize((48,512),1); t.save(D+'kstem.webp',quality=88); q=Image.new('RGBA',(64,512)); q.paste(t,(8,0)); al=Image.new('L',(64,512),0); al.paste(255,(8,0,56,512)); q.paste(t.crop((0,0,1,512)).resize((8,512)),(0,0)); q.paste(t.crop((47,0,48,512)).resize((8,512)),(56,0)); q.putalpha(al.filter(ImageFilter.GaussianBlur(1.6))); q.save(D+'stem.webp',quality=88)
    lf=op('leaf0'); b=lf.getbbox(); sq=Image.new('RGBA',(300,300)); sq.paste(lf.crop(b),(0,300-(b[3]-b[1]))); sv(sq,'leaf'); print('leaf',b)
    for i in range(4): p=op(f'petal{i}'); b=p.getbbox(); m=max(b[2]-b[0],b[3]-b[1]); q=Image.new('RGBA',(m,m)); q.paste(p.crop(b),((m-b[2]+b[0])//2,(m-b[3]+b[1])//2)); sv(q.resize((160,160),1),f'petal{i}')
    sv(op('bud'),'bud')
    for k in 'white pink magenta butter lilac coral'.split():
        d=op('d_'+k); sv(d.resize((360,360),1),'d_'+k); c=Image.new('RGBA',(640,640)); c.paste(d,(96,96)); sv(blur(c.resize((224,224),1),9),'d_'+k+'_blur',70)
    sv(op('moon').crop((16,16,884,884)).resize((640,640),1),'moon',82)
if 'heads' in do:
    for f in sorted(os.listdir(O)):
        if f.startswith('h_'): sv(op(f[:-4]).resize((680,680),1),f[:-4],82)
        if f.startswith('m_'): sv(op(f[:-4]).resize((208,208),1),f[:-4],60)
if 'pluck' in do:
    P=[]; W=1200
    for f in sorted(os.listdir(O)):
        if not f.startswith('k_') or f=='k_face.png': continue
        im=op(f[:-4]); a=im.getchannel('A').filter(ImageFilter.GaussianBlur(16)).point(lambda v:int(v*.34)); a=ImageChops.offset(a,6,12); sh=Image.new('RGBA',im.size,(96,52,0,0)); sh.putalpha(a); sh.alpha_composite(im); b=im.getbbox(); b=(max(0,b[0]-24),max(0,b[1]-20),min(W,b[2]+34),min(W,b[3]+44)); sv(sh.crop(b),f[:-4],82); P.append(dict(i=int(f[2:-4]),x=round(b[0]/W*100,2),y=round(b[1]/W*100,2),w=round((b[2]-b[0])/W*100,2),h=round((b[3]-b[1])/W*100,2)))
    P.sort(key=lambda p:p['i']); sv(op('k_face'),'k_face',88)
    open(D+'../petals.js','w').write('// Where each petal sits, in percent of the flower\nexport const PETALS = '+json.dumps(P)+'\n')
if 'mead' in do:
    for k,h in(('back',900),('front',560)):
        im=op('meadow_'+k); print(k,im.size,im.getbbox()); im=im.crop((0,im.getbbox()[1],im.width,im.height)); a=im.getchannel('A').filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(2.2 if k=='front' else 7)); p=im.convert('RGBa').filter(ImageFilter.GaussianBlur(2.2)).convert('RGBA'); im.paste(p,mask=ImageChops.invert(im.getchannel('A').point(lambda v:255 if v>250 else 0))); im.putalpha(a); sv(im,k,76)
if 'dom' in do:
    for i in [f'g{j}' for j in range(1,9)]+[f'w{j}' for j in range(1,5)]: sv(Image.open(S+f'r/ads/{i}.png').convert('RGB'),'ad_'+i,84)
    for f in os.listdir(A):
        n,e=os.path.splitext(f)
        if n in('countryBean','perfora','necesera','phool','sleepy_owl','juicy','dressfolk','beco','petsy','wellversed','gudhgrams'):
            im=Image.open(A+f).convert('RGBA'); b=im.getchannel('A').getbbox(); im=im.crop(b); h=110; sv(im.resize((max(1,int(im.width*h/im.height)),h),1),'l_'+n,90); print(n,im.size)
        if n in('apurv','misal','shah','Drishti','shruti','manas'):
            im=Image.open(A+f).convert('RGBA'); bg=Image.new('RGBA',im.size,(255,240,214,255)); bg.alpha_composite(im); w=min(im.size); x=(im.width-w)//2; sv(bg.convert('RGB').crop((x,0,x+w,w)).resize((224,224),1),'p_'+n.lower(),84)
    shutil.copy(A+'Asset-1.svg',D+'logo.svg'); shutil.copy(A+'Asset-3.svg',D+'logo-light.svg')
if 'chai' in do: c=op('chai'); sv(c.crop(c.getbbox()).resize((lambda b:(360,int(360*(b[3]-b[1])/(b[2]-b[0]))))(c.getbbox()),1),'chai',86)
if 'light' in do:
    for f in sorted(os.listdir(O)):
        if f.startswith('n_') and f.endswith('.png'): Image.open(O+f).convert('RGB').save(D+f[:-4]+'.webp',quality=86,method=5)
    a=op('moon_a'); sv(a,'moon_a',80); Image.open(O+'moon_n.png').convert('RGB').save(D+'moon_n.webp',quality=88,method=5)
    w=op('wing'); b=w.getbbox(); print('wing',w.size,b); sv(w.crop(b).resize((150,int(150*(b[3]-b[1])/(b[2]-b[0]))),1),'wing',88)
