"""Words in the site's own typeface, as outlines the forge can mould."""
import os
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon
import shapely.affinity as aff, numpy as np
FONT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../apps/web/site/fonts/gabarito.woff2')
def words(s,size,c,weight=600,n=10):
    """the letters of s, size units tall (cap to baseline is about .7 of it), centred on c"""
    f=TTFont(FONT); f=instantiateVariableFont(f,{'wght':weight}) if 'fvar' in f else f; G=f.getGlyphSet(); C=f.getBestCmap(); x=0; out=[]
    for ch in s:
        g=C[ord(ch)]; pen=DecomposingRecordingPen(G); G[g].draw(pen); loops=[]; p=None
        for op,a in pen.value:
            if op=='moveTo': loops.append([a[0]]); p=a[0]
            elif op=='lineTo': loops[-1].append(a[0]); p=a[0]
            elif op=='qCurveTo':
                on=[p,*a[:-1],a[-1]]; q=list(a[:-1]); ends=[((q[i][0]+q[i+1][0])/2,(q[i][1]+q[i+1][1])/2) for i in range(len(q)-1)]+[a[-1]]
                for m,e in zip(q,ends):
                    for t in np.linspace(0,1,n+1)[1:]: loops[-1].append(((1-t)**2*p[0]+2*t*(1-t)*m[0]+t*t*e[0],(1-t)**2*p[1]+2*t*(1-t)*m[1]+t*t*e[1]))
                    p=e
            elif op=='curveTo':
                a1,a2,e=a
                for t in np.linspace(0,1,n+1)[1:]: loops[-1].append(tuple((1-t)**3*p[i]+3*t*(1-t)**2*a1[i]+3*t*t*(1-t)*a2[i]+t**3*e[i] for i in (0,1)))
                p=e
        shape=None
        area=lambda l:sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(l,l[1:]+l[:1])); loops=sorted((l for l in loops if len(l)>2),key=lambda l:-abs(area(l)))
        for l in loops: q=Polygon(l).buffer(0); shape=q if shape is None else (shape.union(q) if area(l)*area(loops[0])>0 else shape.difference(q))   # a hole runs the other way round
        if shape is not None: out+=[aff.translate(q,x) for q in getattr(shape,'geoms',[shape])]
        x+=G[g].width
    k=size/f['head'].unitsPerEm; b=[min(q.bounds[0] for q in out),min(q.bounds[1] for q in out),max(q.bounds[2] for q in out),max(q.bounds[3] for q in out)]
    return [aff.affine_transform(q,[k,0,0,-k,c[0]-k*(b[0]+b[2])/2,c[1]+k*(b[1]+b[3])/2]) for q in out]
