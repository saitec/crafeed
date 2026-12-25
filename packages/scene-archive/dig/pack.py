from PIL import Image,ImageDraw
import os
o='../../../apps/web/site/img/'
Image.open('tile_c.png').convert('RGB').save(o+'dig_c.webp',quality=80,method=6); Image.open('tile_n.png').convert('RGB').save(o+'dig_n.webp',quality=76,method=6)
for f,g in(('kit_c','dig_kit'),('kit_n','dig_kit_n')): Image.open(f+'.png').convert('RGBA').save(o+g+'.webp',quality=82,method=6)
print({f:os.path.getsize(o+f)//1024 for f in os.listdir(o) if f.startswith('dig')})
S=Image.new('RGB',(1600,1000),'#555'); t=Image.open('tile_c.png').convert('RGB').resize((400,400),1)
for a in(0,1):
  for b in(0,1): S.paste(t,(a*400,b*400))
S.paste(Image.open('tile_n.png').convert('RGB').resize((400,400),1),(800,0)); i=Image.open('kit_c.png'); i.thumbnail((800,800)); S.paste(i,(800,420),i); S.save('v.png')
