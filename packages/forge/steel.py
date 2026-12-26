"""python3 steel.py : the metal in these machines is silver. Every gold bit in a photograph (coins, circuit lines, lamps, the bell) turns to steel. Changes photos/ in place, run once after a new photograph, then pack.py."""
import os, numpy as np, cv2
from PIL import Image
P=os.path.dirname(os.path.abspath(__file__))+'/photos/'
# parts of the picture to look in, 0 to 1: x0,y0,x1,y1, how bright the steel is, and whether everything in it turns (True) or only what is yellow
LINE,COIN=.84,1
WHERE=dict(strategy=[(0,0,.72,.7,LINE,False),(.27,.86,.7,.96,COIN,False)],sales=[(.09,.32,.44,.48,LINE,False),(.104,.56,.565,.722,COIN,False),(.32,.81,.6,.945,COIN,False)],creative=[(.09,.58,.36,.705,LINE,False)],
           advert=[(.392,.386,.467,.484,COIN,True),(.825,.805,.915,.835,COIN,True)],mac=[(0,0,1,1,LINE,False)],sorter=[(0,0,1,1,LINE,False)],piggy=[(0,0,1,1,.88,False)])
def steel(p,where):
    im=Image.open(p); al=im.getchannel('A') if im.mode=='RGBA' else None; a=np.asarray(im.convert('RGB'),np.float32)/255; H,W=a.shape[:2]; m=np.zeros((H,W),np.float32); k=np.ones((H,W),np.float32); hsv=cv2.cvtColor(a,cv2.COLOR_RGB2HSV); h,s=hsv[...,0],hsv[...,1]
    yellow=np.clip((h-26)/6,0,1)*np.clip((66-h)/6,0,1)*np.clip((s-.16)/.14,0,1)
    for x0,y0,x1,y1,b,every in where: q=np.s_[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]; m[q]=1 if every else yellow[q]; k[q]=b
    m=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3))),(0,0),.8)[...,None]; g=a@np.float32([.35,.5,.15]); g=(np.clip((g-.5)*1.25+.58,0,1)*k)[...,None]*np.float32([.985,.99,1.0])
    o=Image.fromarray((np.clip(a*(1-m)+g*m,0,1)*255+.5).astype(np.uint8)); al and o.putalpha(al); o.save(p,quality=95,method=6)
if __name__=='__main__':
    import sys
    for n in sys.argv[1:] or WHERE: steel(P+n+'.webp',WHERE[n])
