import sys; from PIL import Image
D='../cd/'; out=[]
for k in sys.argv[2:]:
    a=Image.open(D+k+'_a.png'); b=Image.open(D+k+'_b.png'); p=a.width/7.5; s=Image.new('RGBA',(round(11.4*p),round(12.6*p)),(190,170,205,255)); cx=s.width/2+.4*p; cy=5.2*p
    s.alpha_composite(a,(round(cx-a.width/2),round(cy-a.height/2))); s.alpha_composite(b,(round(cx-.4*p-b.width/2),round(cy+3.6*p-b.height/2))); out.append(s.convert('RGB'))
h=min(o.height for o in out); S=Image.new('RGB',(sum(o.width for o in out),h)); x=0
for o in out: S.paste(o,(x,0)); x+=o.width
S.save(sys.argv[1])
