"""One look for everything: see-through plastic that keeps its hue, white nylon, steel, one red part, and gears that really mesh."""
import toys as T, math, numpy as np
from shapely.geometry import Polygon, LineString
from shape import *
NY=dict(kind='white',rgb=[.76,.75,.725]); ST=T.STEEL; RED=T.gloss(.62,.014,.012,rough=.40)
def pl(floor,wall):
    """what the thin floor and the tall wall should look like, turned into a skin tint and a depth tint"""
    floor=[f**1.12*.94 for f in floor]; wall=[w*.62 for w in wall]; V=[min(.97,max(.02,(w/f)**(1/2.2))) for f,w in zip(floor,wall)]; return [min(.99,f/v**.42) for f,v in zip(floor,V)],V
# measured on the original cursors (linear light): floor, wall
PL={n:pl(*q) for n,q in dict(teal=((.14,.56,.65),(.002,.16,.32)), blue=((.17,.46,.86),(.006,.09,.50)), navy=((.08,.22,.62),(.004,.03,.25)), orange=((.97,.29,.012),(.72,.095,.002)), caramel=((.80,.35,.10),(.42,.10,.012)), amber=((.98,.42,.03),(.80,.28,.002)),
    pink=((.90,.24,.36),(.60,.025,.085)), red=((.92,.11,.055),(.58,.010,.006)), violet=((.45,.27,.82),(.13,.030,.46)), green=((.27,.60,.10),(.05,.24,.008)), yellow=((.99,.84,.28),(.90,.55,.05)), clear=((.74,.77,.79),(.36,.40,.43)), glass=((.80,.87,.90),(.46,.60,.68)), smoke=((.30,.32,.35),(.05,.055,.065)), grey=((.62,.65,.70),(.17,.185,.215))).items()}
INKW=T.gloss(.03,.03,.04,rough=.3) # a black wire
def mat(c): f,v=PL[c]; return dict(kind='clear',tint=f,rgb=v)
def case(t,poly,c,layer='shell',wall=21,H=44,up=0,screws=(),r=17.5,ribs=(),bosses=(),vox=None,floor=1,pale=None,fringe=0,**_):
    """a tray in one plastic. screws sit in their own collars, clear of the wall. floor: how much its floor takes the measured colour. ribs and bosses are drawn later, by dress.py, so their edges stay sharp. pale: a floor colour of its own. fringe: a little blue along its edges"""
    for g in getattr(poly,'geoms',[poly]):
        t.out.append(g); t.add(tray(g,k=wall/21,H=H,floor=7,vox=vox),mat(c),layer,up)
        t.info.setdefault('cases',[]).append(dict(layer=layer,tone=c,k=round(wall/21,3),floor=min(1,floor),pale=pale,**(dict(fringe=fringe) if fringe else {}),ribs=[[*map(float,a),*map(float,b),float(w)] for a,b,w,_ in ribs],bosses=[[float(q) for q in b[:3]] for b in bosses],poly=[[[round(x,2),round(y,2)] for x,y in q.coords] for q in (g.exterior,*g.interiors)]))
    if screws: t.screws(*screws,r=r,z=12+up,layer='fix' if layer=='shell' else layer)
def lump(t,poly,c,layer,z0,z1,top=7,**k):
    for g in getattr(poly,'geoms',[poly]): t.out.append(g); t.add(plate(g,z0,z1,top,vox=.5,**k),mat(c),layer)
def cup(t,a,b,r,z,layer='fix',m=None): t.add(lathe(a,b,[(0,r-2.6),(.03,r-1.5),(.09,r-.4),(.16,r),(.84,r),(.91,r-.4),(.97,r-1.5),(1,r-2.6)],z),m or NY,layer) # a turned nylon collar
def screw_(t,*q,r=14.5,z=9,layer='fix'): t.screws(*q,r=r,z=z,layer=layer)
def nylon(t,poly,layer,z0,z1,top=4,dish=()): t.solid(poly,NY,layer,z0,z1,top,vox=.45,dish=dish)
def wheel(t,c,r,n,layer,z0=10,z1=28,m=None,phase=0,hub=.34,win=5):
    """a thick nylon gear: raised rim, sunk web, a boss, a turned steel cap. win: how many windows in the web, so the plastic behind it shows"""
    p=cog(r,n,m,c,phase); rf=r-(m or 2*r/n)*.86; a,b=r*(hub+.10),rf-r*.17
    for i in range(win if r>38 else 0):
        w=ring(*c,b,a).intersection(Polygon([c]+[T.around(c,r*1.2,(i+e+phase)*2*math.pi/win) for e in np.linspace(-.5,.5,12)])).difference(unary_union([LineString([c,T.around(c,r*1.2,(i+e+phase)*2*math.pi/win)]).buffer(r*.075) for e in (-.5,.5)])); p=p.difference(soften(w,r*.055,0))
    t.add(plate(p,z0,z1,2.6,[(ring(*c,rf-r*.11,r*hub),(z1-z0)*.38,3)]),NY,layer)
    t.add(plate(disc(*c,r*hub),z1-2,z1+3,2.4),NY,layer); t.add(plate(disc(*c,r*hub*.62),z1+1,z1+7,2.4),T.spun(*c),layer)
R=lambda g,a=3,b=3: soften(g,a,b)
def meshed(cA,n1,m,n2,deg,p1=0):
    """where the second gear goes and how it is turned, so its teeth fall into the first one's gaps"""
    a=math.radians(deg); s1,s2=2*math.pi/n1,2*math.pi/n2; u=a/s1-p1; return T.around(cA,m*(n1+n2)/2+.6,a),((a+math.pi)/s2+u-.5)%1
