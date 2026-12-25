import bpy,numpy as np,sys
from PIL import Image
d=bpy.utils.resource_path('LOCAL')+'/datafiles/studiolights/world/'
out=[]
for n in ['sunrise','forest','sunset','courtyard','night','city']:
    im=bpy.data.images.load(d+n+'.exr'); w,h=im.size; a=np.array(im.pixels[:]).reshape(h,w,-1)[::-1,:,:3]; l=a@[.2126,.7152,.0722]
    y,x=np.unravel_index(l.argmax(),l.shape); print(n,w,h,'mean',l.mean().round(3),'max',l.max().round(1),'sun at',x/w,y/h)
    e=a/ (l.mean()*2); e=np.clip((e*(2.51*e+.03))/(e*(2.43*e+.59)+.14),0,1)**(1/2.2); out.append(np.array(Image.fromarray((e*255).astype('uint8')).resize((700,350))))
Image.fromarray(np.vstack([np.hstack(out[i:i+2]) for i in(0,2,4)])).save('../sh/hdri.jpg')
