"""Every object of the meadow as a material: base colour, normal + height, occlusion + roughness + transmittance."""
import sys, os, time, math
R='../r'; sys.path.insert(0,R)
import fl
from fl import *
import numpy as np, OpenEXR
from PIL import Image
O='../pbr/out/'
ks=open(R+'/kit.py').read(); exec(ks[ks.index('def light()'):ks.index('for a in sys.argv')], globals())
light=lambda:None
hs=open(R+'/heads.py').read(); exec(hs[hs.index('H={'):hs.index('SZ=')], globals())
KIND={}   # material name start -> roughness lo, hi, metal, opaque
def spec(m):
    n=m.name
    if n[0]=='T' and 'Principled BSDF' in m.node_tree.nodes: return .10,.20,0,1,3   # printed ad under a clear coat
    if n=='wing': return .26,.44,.55,0,9
    if n[:2] in('st',) and n not in('stem','stemm') or n[0]=='d': return .55,.85,0,1,20  # pollen
    if n in('stem','stemm'): return .36,.58,0,1,6
    if n[0]=='g': return .34,.58,0,0,5   # blades
    if n=='gnd': return .8,.95,0,1,3
    return .34,.60,0,0,7                 # petals and leaves
def aovs():
    vl=bpy.context.scene.view_layers[0]
    for k in('base','mat'): a=vl.aovs.add(); a.name=k; a.type='COLOR'
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        N=m.node_tree.nodes; L=m.node_tree.links; p=next((x for x in N if x.type=='BSDF_PRINCIPLED'),None)
        if not p: continue
        lo,hi,me,op,sc=spec(m); a=N.new('ShaderNodeOutputAOV'); a.aov_name='base'; q=p.inputs['Base Color']
        if q.links: L.new(q.links[0].from_socket,a.inputs[0])
        else: a.inputs[0].default_value=q.default_value
        tc=N.new('ShaderNodeTexCoord'); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=sc; no.inputs['Detail'].default_value=6; L.new(tc.outputs['UV' if op==0 or lo<.12 else 'Object'],no.inputs[0])
        r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=lo; r.inputs[4].default_value=hi; L.new(no.outputs[0],r.inputs[0])
        c=N.new('ShaderNodeCombineColor'); L.new(r.outputs[0],c.inputs[0]); c.inputs[1].default_value=me; b=N.new('ShaderNodeOutputAOV'); b.aov_name='mat'; L.new(c.outputs[0],b.inputs[0])
def shoot(f,spp):
    s=bpy.context.scene; s.cycles.samples=spp; s.cycles.use_denoising=False; s.cycles.use_adaptive_sampling=False; s.cycles.time_limit=0; q=s.render.image_settings
    try: q.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    q.file_format='OPEN_EXR_MULTILAYER'; s.render.filepath=O+f; bpy.ops.render.render(write_still=True); p=O+f if os.path.exists(O+f) else O+f+'.exr'
    ch={n:c.pixels.astype(np.float32) for q in OpenEXR.File(p,separate_channels=True).parts for n,c in q.channels.items()}; os.remove(p)
    if os.environ.get('SHOW'): print(sorted(ch))
    return lambda *k:np.dstack([next(v for n,v in ch.items() if n.endswith(x)) for x in k])
g2=lambda v:np.where(v<=.0031308,v*12.92,1.055*np.maximum(v,1e-9)**(1/2.4)-.055)
def smooth(a,al,r):   # blur that ignores the empty outside
    from PIL import ImageFilter as F
    f=lambda x:np.asarray(Image.fromarray(x.astype(np.float32)).filter(F.GaussianBlur(r)) if False else gb(x,r))
    return f(a*al)/np.maximum(f(al),1e-3)
def gb(x,r):
    n=int(r*3)+1; k=np.exp(-.5*(np.arange(-n,n+1)/r)**2); k/=k.sum()
    x=np.apply_along_axis(lambda v:np.convolve(np.pad(v,n,'edge'),k,'valid'),0,x); return np.apply_along_axis(lambda v:np.convolve(np.pad(v,n,'edge'),k,'valid'),1,x)
def bake(name,span,spp=48,ao=.7,depth=None,thin=True):
    t=time.time(); s=bpy.context.scene; vl=s.view_layers[0]; s.cycles.max_bounces=0
    vl.use_pass_normal=True; vl.use_pass_position=True; vl.use_pass_ambient_occlusion=True; s.world.light_settings.distance=ao
    aovs(); g=shoot('t_'+name,spp); al=g('Combined.A')[...,0]; d=np.maximum(al,1e-4)
    base=g('base.R','base.G','base.B')/d[...,None]; mat=g('mat.R','mat.G')/d[...,None]; nr=g('Normal.X','Normal.Z','Normal.Y'); nr/=np.linalg.norm(nr,axis=2,keepdims=True)+1e-6
    y=g('Position.Y')[...,0]/d; oc=g('Occlusion.R')[...,0]/d; oc=smooth(np.clip(oc,0,1),al,1.1)
    h=np.clip(.5-y/(span*.4),0,1) if depth is None else np.clip((y-depth[0])/(depth[1]-depth[0]),0,1)
    tr=np.zeros_like(al)
    if thin:   # how much sun gets through all the layers here
        for m in bpy.data.materials:
            if not m.use_nodes or not any(x.type=='BSDF_PRINCIPLED' for x in m.node_tree.nodes): continue
            op=spec(m)[3]; N=m.node_tree.nodes; out=next(x for x in N if x.type=='OUTPUT_MATERIAL'); e=N.new('ShaderNodeEmission' if op else 'ShaderNodeBsdfTransparent'); e.inputs[0].default_value=(0,0,0,1) if op else (.6,.6,.6,1); m.node_tree.links.new(e.outputs[0],out.inputs[0])
        s.render.film_transparent=False; b=s.world.node_tree.nodes['Background']; b.inputs[0].default_value=(1,1,1,1); b.inputs[1].default_value=1; s.cycles.transparent_max_bounces=16; vl.use_pass_ambient_occlusion=False
        g=shoot('t2_'+name,16); w=g('Combined.R')[...,0]; tr=np.clip((w-(1-al))/d,0,1)
    n0=np.array([0,0,-1.]); nr=np.where(al[...,None]>.02,nr,n0)
    np.savez_compressed(O+name,al=al.astype('f2'),base=base.astype('f2'),n=nr.astype('f2'),h=h.astype('f2'),ao=oc.astype('f2'),ro=mat.astype('f2'),tr=tr.astype('f2'))
    a=lambda x:(np.clip(x,0,1)*255).astype('u1'); prev=np.hstack([a(g2(base)*al[...,None]),a(np.dstack([nr[...,0]*.5+.5,nr[...,1]*.5+.5,h])),a(np.dstack([oc*al,mat[...,0]*al,tr]))])
    Image.fromarray(prev).save(O+name+'.png'); print('T',name,round(time.time()-t,1),flush=True)
def head(k,sz=680):
    ad,a,b,y,p,r=H[k]; reset(sz,sz); cam((0,-20,0),(0,0,0),ortho=3.9); sd=list(H).index(k)+2; n=12+sd%4
    adhead(frame((0,0,0),y,p,r),S+f'ads/{ad}.png',(a,b),seed=sd,n=n,L=1.12,W=.50*13/n,hw=.70,hh=.68); bake('h_'+k,3.9)
D={'white':(('#ffeccf','#ffffff'),-16,24),'pink':(('#ff5fa6','#ffc6e0'),14,18),'magenta':(('#c4107a','#ff6fbd'),-22,30),'butter':(('#ffb400','#ffe88f'),18,26),'lilac':(('#7a5cff','#d8ccff'),-10,20),'coral':(('#ff4a2a','#ffab92'),20,34)}
def dais(k,sz=448):
    i=list(D).index(k); c,y,p=D[k]; reset(sz,sz); cam((0,-20,0),(0,0,0),ortho=3.0); daisy(frame((0,0,0),y,p,i*13),c,seed=i+1,open_=.06*i); bake('d_'+k,3.0)
def bits():
    reset(320,320); cam((0,-20,0),(0,0,0),ortho=2.4); daisy(frame((0,0,-.4),10,78,0),('#ff8fbd','#fff0f6'),seed=9,n=16,L=1.1,open_=1.15,R0=.3); bake('bud',2.4)
    reset(96,1024); cam((0,-20,0),(0,0,0),ortho=10.7); m=solid('stem','#5b9b37',.55); N=m.node_tree.nodes; L=m.node_tree.links; no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=9; b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.3; L.new(no.outputs[0],b.inputs['Height']); L.new(b.outputs[0],N['Principled BSDF'].inputs['Normal'])
    tube('s',[(0,0,-7),(0,0,0),(0,0,7)],.3,.3,m); bake('stem',10.7)
    reset(448,448); cam((0,-20,.0),(0,0,.0),ortho=2.6); leaf((-.95,0,-.75),math.radians(-65),math.radians(56),2.0,.62,3); bake('leaf',2.6)
    cols=[('#ffcf6a','#fffdf2'),('#f0207e','#ffb3da'),('#6a3df0','#d9c8ff'),('#ff5a35','#ffb59b')]
    for i,c in enumerate(cols):
        reset(256,256); cam((0,-20,0),(0,0,0),ortho=1.5); obj('p',petalmesh('p',L=1.25,W=.36,cup=.22,droop=.25,lift=.2,seed=i,twist=.3),leafmat('q'+c[0],*c),frame((0,0,-.55),25-18*i,20+10*i,8*i)); bake(f'petal{i}',1.5)
def plk(ix):
    for i in ix:
        reset(1200,1200); cam((0,-20,0),(0,0,0),ortho=4.3); kw=dict(seed=5,n=8,L=1.22,W=.80,hw=.74,hh=.72); M=frame((0,0,0),-6,6,2)
        if i<0: adhead(M,S+'ads/w2.png',('#ffcf33','#fffdf2'),petals=False,emit=.6,**kw)
        else: adhead(M,S+'ads/w2.png',('#ffcf33','#fffdf2'),only=i,fringe=False,tilev=False,**kw)
        bake(f'k_{"face" if i<0 else i}',4.3,spp=32)
def mead(which):
    src=ks[ks.index('def meadow('):ks.index('def moon():')]; src=src[:src.index("print('built'")]+'pass\n'; ns=dict(globals()); exec(src,ns); ns['meadow'](which,.65); bake('meadow_'+which,8,spp=22,ao=.8,depth=(0,60) if which=='back' else (-3,5),thin=which=='front')
def wing():
    s=open(R+'/norm.py').read(); s=s[s.index('def wing():'):s.index('for a in sys.argv')].replace("render(S + 'out/wing.png'); print('T wing', flush=True)",'pass'); ns=dict(globals()); ns['sun']=lambda *a,**k:None; exec(s,ns); ns['wing'](); bake('wing',2.2)
for a in sys.argv[1:]: eval(a)
