import sys; from PIL import Image
I='../../../apps/web/site/img/card_'; out=[]
for k in sys.argv[2:]:
    a=Image.open(I+k+'.webp').convert('RGBA'); b=Image.open(I+k+'_f.webp').convert('RGBA'); q=84*840/630/1.0*1.0; q=840/7.5; b=b.resize((round(11.7*q),round(7*q)),1); m=-1 if k in('necesera','countrybean','myavni') else 1
    s=Image.new('RGBA',(round(12.4*q),round(13*q)),(196,180,212,255)); cx=s.width/2+.4*m*q; cy=5.4*q; s.alpha_composite(a,(round(cx-a.width/2),round(cy-a.height/2))); s.alpha_composite(b,(max(0,round(cx-.4*m*q-b.width/2)),round(cy+3.85*q-b.height/2))); s=s.convert('RGB'); s.thumbnail((620,620)); out.append(s)
S=Image.new('RGB',(sum(o.width for o in out),out[0].height)); x=0
for o in out: S.paste(o,(x,0)); x+=o.width
S.save(sys.argv[1])
