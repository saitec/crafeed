# The ant farm: a handmade cutaway set, path traced. farm.py FORMAT(d|m) OUT x0 y0 x1 y1 pxwidth samples   (region in units, y down)
import bpy, bmesh, math, random, sys, numpy as np
from mathutils import noise, Vector, Matrix, Euler
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]; FMT,OUT=a[0],a[1]; X0,Y0,X1,Y1=map(float,a[2:6]); PX=int(a[6]); SPP=int(a[7]); LAY=len(a)>8
wide=FMT=='d'; W,H=(16,41) if wide else (8,60); R=random.Random(11)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=S.collection
P=lambda x,y,z=0:Vector((x,-y,z))   # page coordinates: y down, z towards you
if wide: SEEDS=[(8.3,2.5),(11.0,2.0),(13.9,2.6),(9.5,4.6),(12.5,4.4),(14.9,5.1),(8.2,6.8),(10.9,6.7),(13.5,7.0),(9.7,8.9),(12.6,9.0)]; ANTS=(11.6,14.9,3.7,1.75); TEAM=(11.7,24.4,3.7,2.55); MARK=(11.7,34.6,3.7,3.5); TUN=[[(7.0,12.7),(8.6,13.6),(10,14.6)],[(13.5,14.6),(15,13),(16.6,12.2)],[(9.6,15.8),(8.2,17.6),(6.6,18.3)],[(13.4,15.8),(14.6,17.8),(16.6,18.6)]]
else: SEEDS=[(1.5,9.4),(4.0,9.0),(6.5,9.6),(2.6,11.4),(5.3,11.3),(1.4,13.4),(3.9,13.5),(6.6,13.2),(2.6,15.5),(5.3,15.6),(7.0,15.1)]; ANTS=(4,25.6,3.1,1.65); TEAM=(4,39.2,3.2,2.5); MARK=(4,53.4,3.1,3.0); TUN=[[(1.6,25),(.4,24),(-1,23.6)],[(6.4,26),(7.6,27.4),(9,27.8)]]
HOLES=[(*ANTS,1.9),(*TEAM,2.3),(*MARK,2.5)]
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
rs=np.random.RandomState(4)
def vn(x,y,s=0):
    xi=np.floor(x).astype(int); yi=np.floor(y).astype(int); fx=x-xi; fy=y-yi; fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy)
    h=lambda i,j:(np.abs(np.sin(i*127.1+j*311.7+s*74.7)*43758.5453))%1
    return (h(xi,yi)*(1-fx)+h(xi+1,yi)*fx)*(1-fy)+(h(xi,yi+1)*(1-fx)+h(xi+1,yi+1)*fx)*fy
def height(x,y):
    z=(vn(x*.5,y*.5,1)-.5)*.9+(vn(x*1.3,y*1.3,2)-.5)*.42+(vn(x*3.2,y*3.2,3)-.5)*.2+(vn(x*7,y*7,4)-.5)*.09
    wob=(vn(x*1.1,y*1.1,7)-.5)*.55
    for cx,cy,rx,ry,dp in HOLES:
        q=np.sqrt(((x-cx)/rx)**2+((y-cy)/ry)**2)+wob*.22; low=np.clip((y-cy)/ry,0,1); z-=dp*(1-ss(.62-.30*low,1.0,q)); z+=.34*np.exp(-((q-1.10)/.10)**2)   # a raised lip, floor slopes to you
    for t in TUN:
        d=np.full(x.shape,9.)
        for (ax,ay),(bx,by) in zip(t,t[1:]): vx,vy=bx-ax,by-ay; k=np.clip(((x-ax)*vx+(y-ay)*vy)/(vx*vx+vy*vy),0,1); d=np.minimum(d,np.hypot(x-ax-k*vx,y-ay-k*vy))
        z=np.minimum(z,z*.3-1.15*(1-ss(.26,.62,d+wob*.15))+.0)
    for cx,cy in SEEDS: q=np.hypot((x-cx)/1.0,(y-cy)/1.12)+wob*.25; z=z*(1-.8*(1-ss(.6,1.2,q)))-.62*(1-ss(.55,1.,q)); z+=.12*np.exp(-((q-1.15)/.16)**2)
    return z
# ---------- materials
def nodes(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; T=m.node_tree; b=T.nodes['Principled BSDF']; return m,T,b
def noise_tex(T,scale,detail=8,rough=.6,co='Object'):
    n=T.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=rough; c=T.nodes.new('ShaderNodeTexCoord'); T.links.new(c.outputs[co],n.inputs['Vector']); return n
def ramp(T,src,cols,lo=.3,hi=.7):
    r=T.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(cols): e.new(.5)
    for i,c in enumerate(cols): e[i].position=lo+(hi-lo)*i/(len(cols)-1); e[i].color=(*c,1)
    T.links.new(src,r.inputs[0]); return r
def bump(T,b,src,st,dist=.05,prev=None):
    n=T.nodes.new('ShaderNodeBump'); n.inputs['Strength'].default_value=st; n.inputs['Distance'].default_value=dist; T.links.new(src,n.inputs['Height'])
    if prev: T.links.new(prev.outputs[0],n.inputs['Normal'])
    T.links.new(n.outputs[0],b.inputs['Normal']); return n
def clay(name,c,rough=.42,sss=.16,prints=.35,var=.16):
    m,T,b=nodes(name); n=noise_tex(T,2.2,5); d=[tuple(max(0,v*(1-var)) for v in c),c,tuple(min(1,v*(1+var)+.01) for v in c)]; r=ramp(T,n.outputs[0],d); T.links.new(r.outputs[0],b.inputs['Base Color'])
    b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.18,.08,.05); b.inputs['Subsurface Scale'].default_value=.6; b.inputs['Coat Weight'].default_value=.12; b.inputs['Coat Roughness'].default_value=.3
    q=noise_tex(T,9,4); rr=T.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value=rough-.12; rr.inputs['To Max'].default_value=rough+.18; T.links.new(q.outputs[0],rr.inputs[0]); T.links.new(rr.outputs[0],b.inputs['Roughness'])
    w=noise_tex(T,5,3); b1=bump(T,b,w.outputs[0],prints,.10); f=T.nodes.new('ShaderNodeTexWave'); f.wave_type='RINGS'; f.inputs['Scale'].default_value=11; f.inputs['Distortion'].default_value=3.5; f.inputs['Detail'].default_value=1; tc=T.nodes.new('ShaderNodeTexCoord'); T.links.new(tc.outputs['Object'],f.inputs['Vector']); bump(T,b,f.outputs[1],.05,.02,b1); return m
def soil():
    m,T,b=nodes('soil'); o=T.nodes.new('ShaderNodeObjectInfo'); g=T.nodes.new('ShaderNodeNewGeometry'); n=noise_tex(T,3,9,.7); w=T.nodes.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=.33; w.inputs['Detail'].default_value=4; T.links.new(g.outputs['Position'],w.inputs['Vector'])
    ad=T.nodes.new('ShaderNodeMath'); ad.operation='ADD'; T.links.new(o.outputs['Random'],ad.inputs[0]); T.links.new(n.outputs[0],ad.inputs[1]); a2=T.nodes.new('ShaderNodeMath'); a2.operation='ADD'; T.links.new(ad.outputs[0],a2.inputs[0]); T.links.new(w.outputs[0],a2.inputs[1])
    s=T.nodes.new('ShaderNodeMath'); s.operation='DIVIDE'; T.links.new(a2.outputs[0],s.inputs[0]); s.inputs[1].default_value=3; r=ramp(T,s.outputs[0],[(.013,.0065,.0045),(.044,.021,.012),(.095,.046,.024),(.175,.094,.050)],.3,.72); T.links.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.74; b.inputs['Specular IOR Level'].default_value=.42; bump(T,b,n.outputs[0],.6,.05); return m
def bark():
    m,T,b=nodes('bark'); n=noise_tex(T,1,8,.65,'UV'); mp=T.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(3.,16,1); tc=T.nodes.new('ShaderNodeTexCoord'); T.links.new(tc.outputs['UV'],mp.inputs[0]); T.links.new(mp.outputs[0],n.inputs['Vector']); r=ramp(T,n.outputs[0],[(.045,.019,.010),(.17,.082,.040),(.36,.20,.105)]); T.links.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.55; b.inputs['Subsurface Weight'].default_value=.12; b.inputs['Subsurface Radius'].default_value=(.1,.04,.02); b2=bump(T,b,n.outputs[0],.9,.12); k_=noise_tex(T,3.2,6,.6); bump(T,b,k_.outputs[0],.8,.12,b2); return m
def plain(name,c,rough=.3,metal=0,coat=0,em=None):
    m,T,b=nodes(name); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.05
    if em: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=em
    return m
M=dict(soil=soil(),bark=bark(),stone=clay('stone',(.30,.25,.21),.6,.0,.5,.3),white=plain('white',(.86,.84,.80),.12,0,1),black=plain('black',(.012,.010,.012),.10,0,1),ant=clay('ant',(.33,.060,.026),.34),antd=clay('antd',(.10,.022,.016),.32),band=clay('band',(.045,.047,.055),.5),bulb=plain('bulb',(1,.72,.38),.3,0,0,14),steel=plain('steel',(.72,.70,.68),.27,1),skin1=clay('skin1',(.52,.25,.13),.45,.25),skin2=clay('skin2',(.30,.13,.065),.45,.25),hair=clay('hair',(.022,.014,.014),.5,0,.9),mustard=clay('mustard',(.86,.47,.05),.55),teal=clay('teal',(.03,.27,.30),.55),jean=clay('jean',(.055,.10,.24),.6),red=clay('red',(.62,.045,.03),.38),tongue=clay('tongue',(.55,.10,.09),.4),chai=plain('chai',(.42,.17,.055),.12,0,.6),cream=clay('cream',(.82,.72,.56),.5),green=clay('green',(.16,.40,.05),.4))
for k,c in dict(s0=(.86,.66,.40),s1=(.80,.30,.14),s2=(.42,.20,.13),s3=(.88,.72,.22),s4=(.74,.32,.36)).items():
    m=clay(k,c,.4,.15,.5); T=m.node_tree; b=T.nodes['Principled BSDF']; wv=T.nodes.new('ShaderNodeTexWave'); wv.bands_direction='X'; wv.inputs['Scale'].default_value=1.25; wv.inputs['Distortion'].default_value=1.6; tc=T.nodes.new('ShaderNodeTexCoord'); T.links.new(tc.outputs['Object'],wv.inputs[0]); mx=T.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; src=b.inputs['Base Color'].links[0].from_socket; r=ramp(T,wv.outputs[1],[(0,0,0),(1,1,1)],.55,.8); T.links.new(r.outputs[0],mx.inputs[0]); T.links.new(src,mx.inputs[6]); mx.inputs[7].default_value=(c[0]*.22,c[1]*.15,c[2]*.14,1); T.links.new(mx.outputs[2],b.inputs['Base Color']); M[k]=m
for i,c in enumerate([(.02,.22,.95),(.10,.36,1.),(.012,.13,.58)]):
    m=clay('b%d'%i,c,.16,.1,.10,.06); m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=1; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Coat Roughness'].default_value=.04; b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=.10; M['b%d'%i]=m
# ---------- shapes
def link(o,m=None,parent=None):
    C.objects.link(o)
    if m: o.data.materials.append(M[m])
    if parent: o.parent=parent
    return o
def blob(r=1,sq=(1,1,1),rough=.05,sub=5,seed=0,shape=None,f=2.2):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1); o=Vector((seed*5.1,seed*2.3,seed))
    for v in bm.verts:
        p=v.co.normalized(); d=1+rough*noise.noise(p*f+o)+rough*.4*noise.noise(p*f*2.7+o); q=p*d
        if shape: q=shape(q)
        v.co=Vector((q.x*sq[0],q.y*sq[1],q.z*sq[2]))*r
    me=bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    return bpy.data.objects.new('b',me)
def ball(m,loc,r,sq=(1,1,1),rough=.05,rot=(0,0,0),parent=None,sub=5,seed=None): o=link(blob(r,sq,rough,sub,R.random()*50 if seed is None else seed),m,parent); o.location=loc; o.rotation_euler=rot; return o
def tube(m,pts,rad,parent=None,res=10,wob=0,ends=True):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=1; cu.bevel_resolution=5; cu.resolution_u=res; cu.use_fill_caps=ends; s=cu.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u=True; s.order_u=3
    for i,(p,q) in enumerate(zip(s.points,pts)): p.co=(*q,1); k=i/(len(pts)-1); p.radius=(rad(k) if callable(rad) else rad)*(1+wob*(R.random()-.5))
    return link(bpy.data.objects.new('t',cu),m,parent)
def empty(loc,rot=(0,0,0),s=1): e=bpy.data.objects.new('e',None); e.location=loc; e.rotation_euler=rot; e.scale=(s,s,s); C.objects.link(e); return e
EYES=[]
def eyes(e,x,y,z,r,look=(0,0),lid=0,lidm=None,gap=1.0,live=None):
    for sx in(-1,1):
        c=Vector((x+sx*r*gap,y,z)); ball('white',c,r,rough=0,parent=e); d=Vector((look[0],look[1],1)).normalized()
        if live is None: ball('black',c+d*r*.62,r*.50,rough=0,parent=e)
        else: EYES.append((e,c,r,lid,live))
        if lid: o=ball(lidm,c+Vector((0,r*.10,-r*.02)),r*1.13,rough=.02,parent=e); cut(o,lid,sx)
def cut(o,lid,sx): # an eyelid: a cap of a slightly larger ball
    bm=bmesh.new(); bm.from_mesh(o.data); r=max(v.co.length for v in bm.verts); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,r*(1-2*lid),0),plane_no=(-sx*.16,1,-.25),clear_inner=True); bm.to_mesh(o.data); bm.free(); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=r*.10
# ---------- ground: a height field with thousands of real clods pressed on to it
pad=1.4; gx0,gx1,gy0,gy1=X0-pad,X1+pad,Y0-pad,Y1+pad; st=.022 if PX/(X1-X0)>60 else .035
xs=np.arange(gx0,gx1,st); ys=np.arange(gy0,gy1,st); gx,gy=np.meshgrid(xs,ys); gz=height(gx,gy); ny,nx=gz.shape
V=np.stack([gx,-gy,gz],-1).reshape(-1,3).astype(np.float32); i=np.arange((ny-1)*(nx-1)); r_,c_=i//(nx-1),i%(nx-1); k=r_*nx+c_; F=np.stack([k,k+nx,k+nx+1,k+1],-1).astype(np.int32)
def quads(name,V,F,smooth=True):
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.full(len(F),smooth)); me.update(); return me
link(bpy.data.objects.new('ground',quads('g',V,F)),'soil')
gyy,gxx=np.gradient(gz,st); area=np.sqrt(1+gxx**2+gyy**2); prob=(area/area.sum()).ravel()
def scatter(n,lo,hi,pw,mat,rough,sub,sq,lift,var=6,fine=0):
    n=int(n*(gx1-gx0)*(gy1-gy0)); idx=rs.choice(prob.size,n,p=prob); px=gx.ravel()[idx]+rs.rand(n)*st; py=gy.ravel()[idx]+rs.rand(n)*st; pz=gz.ravel()[idx]; s=lo+(hi-lo)*rs.rand(n)**pw; A=area.ravel()[idx]; nrm=np.stack([-gxx.ravel()[idx]/A,gyy.ravel()[idx]/A,1/A],-1); pos=np.stack([px,-py,pz],-1)+nrm*(s*lift)[:,None]
    u=rs.normal(size=(n,3)); u/=np.linalg.norm(u,axis=1)[:,None]; v=rs.normal(size=(n,3)); v-=u*(u*v).sum(1)[:,None]; v/=np.linalg.norm(v,axis=1)[:,None]; w=rs.randint(0,var,n)
    for k in range(var):
        q=np.where(w==k)[0]; h=s[q][:,None]/2; a_,b_,p_=u[q]*h,v[q]*h,pos[q]; VV=np.stack([p_-a_-b_,p_+a_-b_,p_+a_+b_,p_-a_+b_],1).reshape(-1,3); e=bpy.data.objects.new('em',quads('em',VV,np.arange(len(VV)).reshape(-1,4),False)); C.objects.link(e); e.instance_type='FACES'; e.use_instance_faces_scale=True; e.show_instancer_for_render=False
        o=link(blob(1,sq,rough,sub,k*3+1,f=1.6),mat,e)
scatter(230,.030,.085,1.6,'soil',.9,3,(1,.85,.8),.15); scatter(34,.08,.20,2.2,'soil',.8,4,(1,.85,.8),.05); scatter(1.6,.2,.36,1.5,'soil',.7,5,(1,.85,.75),-.15); scatter(2.6,.04,.15,2.4,'stone',.35,4,(1,.8,.62),.12)
zat=lambda x,y: float(height(np.array([[x]]),np.array([[y]]))[0,0])
# bigger stones
for _ in range(int(W*H/16)):
    x,y=R.random()*W,1+R.random()*(H-2)
    if any(((x-c[0])/(c[2]+.5))**2+((y-c[1])/(c[3]+.5))**2<1 for c in HOLES) or any(math.hypot(x-a_,y-b_)<1.25 for a_,b_ in SEEDS) or not(gx0<x<gx1 and gy0<y<gy1): continue
    ball('stone',P(x,y,zat(x,y)+.02),.16+.34*R.random()**2,(1,.75,.62),.35,(R.random()*.6,R.random()*.6,R.random()*6))
# ---------- roots
def path(pts,n=26,amp=.16):
    o=[]
    for i in range(n+1):
        t=i/n*(len(pts)-1); k=min(int(t),len(pts)-2); f=t-k; p=[pts[max(0,k-1)],pts[k],pts[k+1],pts[min(len(pts)-1,k+2)]]; q=[.5*((2*p[1][j])+(-p[0][j]+p[2][j])*f+(2*p[0][j]-5*p[1][j]+4*p[2][j]-p[3][j])*f*f+(-p[0][j]+3*p[1][j]-3*p[2][j]+p[3][j])*f**3) for j in(0,1)]
        q[0]+=(R.random()-.5)*amp; q[1]+=(R.random()-.5)*amp; o.append(q)
    return o
def root(pts,r0,r1,n=26,amp=.16,out=.5,hairs=1,side=None):
    q=path(pts,n,amp); line=[P(x,y,(-1.75*min(1,max(0,1.15-math.hypot((x-MARK[0])/MARK[2],(y-MARK[1])/MARK[3]))*2.2) if math.hypot((x-MARK[0])/MARK[2],(y-MARK[1])/MARK[3])<1.15 else zat(x,y)*(.55 if zat(x,y)<-.6 else 1))+(r0+(r1-r0)*i/n)*out) for i,(x,y) in enumerate(q)]
    if not any(gy0-2<p[1]<gy1+2 for p in q): return q
    tube('bark',line,lambda k:(r0+(r1-r0)*k)*.62,wob=1.0,res=8)
    if r0>.1: # smaller strands twist round the big one
        for s_ in range(3): ph=R.random()*6; tube('bark',[p+Vector((math.sin(i*.55+ph)*r0*1.1,0,math.cos(i*.55+ph)*r0*.9)) for i,p in enumerate(line)],lambda k,b_=R.uniform(.16,.34):(r0+(r1-r0)*k)*b_,wob=.9,res=6)
    for _ in range(int(n*.8*hairs)):
        i=R.randrange(1,n); x,y=q[i]; a=math.pi/2+R.uniform(-1.4,1.4); L=R.uniform(.4,1.5); h=[]; s=R.uniform(.018,.05)*min(1,r0*5)
        for j in range(7): h.append(P(x,y,max(zat(x,y),-.3)+.05+.10*math.sin(j))); a+=R.uniform(-.6,.6); x+=math.cos(a)*L/6; y+=math.sin(a)*L/6
        tube('bark',h,lambda k:s*(1-.8*k),wob=.3,res=5)
    return q
mx,my,mrx,mry=MARK
if wide:
    root([(7.9,-1),(7.5,3),(7.2,7.5),(7.35,11.5),(7.5,15),(7.3,20),(7.35,24.5),(7.6,28.5),(8.8,31.2),(10.4,33.2)],.20,.30,48); root([(15.7,-1),(15.6,4),(15.7,8.4),(15.5,12),(15.7,16),(15.75,20.6),(15.8,25),(15.4,28.6),(14.4,31.6),(12.9,33.4)],.16,.27,48)
    WET=root([(11.6,-1),(11.9,3.2),(11.5,5.6),(11.8,8),(11.3,10.8),(9.4,12.1),(7.9,13.9),(8.1,16.6),(10.2,18.4),(12.4,19.6),(14.6,21.2),(15.55,23.6),(15.3,26.2),(13.6,28.6),(12.2,30.4),(11.8,32.6)],.19,.26,60)
else:
    root([(.35,-1),(.3,5),(.2,12),(.45,18),(.3,24),(.35,31),(.25,39),(.35,46),(1.2,50.2),(2.9,52.2)],.13,.20,60); root([(7.7,-1),(7.75,5),(7.7,12),(7.6,18),(7.75,25),(7.6,32),(7.75,39),(7.6,46),(6.8,50.2),(5.1,52.2)],.12,.19,60)
    WET=root([(4.3,7.4),(4.6,10),(3.9,12.4),(4.4,14.6),(4,17)],.12,.10,20)
for i,(x,y) in enumerate(SEEDS): # each seed hangs on a thin root of its own
    fx=min([p for p in WET if abs(p[1]-(y-.9))<1.4] or [(x+1,y-1.4)],key=lambda p:abs(p[0]-x)); root([(fx[0],fx[1]),((fx[0]+x)/2,(fx[1]+y)/2-.55),(x+.05,y-.86)],.07,.035,12,.10,.6,.5)
# ---------- the seeds: they flopped, and they look it
def drop(q): t=(q.y+1)/2; k=max(.05,1-max(0,t)**2.6); return Vector((q.x*(.35+.65*k),q.y*1.16,q.z*(.4+.6*k)))
RG=random.Random(3)
for i,(x,y) in enumerate(SEEDS):
    e=empty(P(x,y,zat(x,y)+.42),(-.16,RG.uniform(-.22,.22),RG.uniform(-.42,.42)),.80 if wide else .74); link(blob(1,(.80,.86,.56),.045,6,i+3,drop),'s%d'%(i%5),e); L=[(0,-.3),(.4,.1),(-.4,-.1),(.2,-.4),(-.3,.2),(0,.3)][i%6]
    eyes(e,0,-.02,.50,.175,L,[.42,.58,.34,.5,.66,.38][i%6],'s%d'%(i%5),1.03,live=i)
    if i%3==0: tube('black',[Vector((-.12,-.38,.51)),Vector((0,-.33,.53)),Vector((.12,-.38,.51))],.016,e)      # a small sad mouth
    elif i%3==1: tube('black',[Vector((-.10,-.36,.52)),Vector((.10,-.36,.52))],.016,e)
    else: ball('black',(0,-.37,.50),.045,(1,1.1,.5),0,parent=e)
# ---------- the agents: clay ants with a headlamp
LAMPS=[]
def ant(x,y,s,flip,rot=0,z=None,look=(.4,0),carry=None,phase=0,gait=0):
    e=empty(P(x,y,(zat(x,y) if z is None else z)+.55*s),(.10,(-.42 if flip>0 else .42),rot),s); e.scale=(s*flip,s,s)
    ball('antd',(-.98,.10,0),.52,(1.25,.86,.88),.05,(0,0,.22),e); ball('ant',(-.22,.0,0),.30,(1.15,.9,.9),.05,(0,0,0),e); ball('ant',(.42,.26,.02),.44,(1.02,.95,.95),.05,(0,0,.1),e)
    for k,(bx,ax) in enumerate([(-.40,-.95),(-.22,-.18),(-.04,.50)]):
        for sd in(-1,1): ph=phase+k*2.1+(sd>0)*3.14; dx=.16*math.sin(ph)*gait; up=.14*max(0,math.cos(ph))*gait; tube('antd',[Vector((bx,-.08,sd*.16)),Vector(((bx+ax)/2+dx*.5,.10+up,sd*.48)),Vector((ax*.9+dx,-.34+up,sd*.60)),Vector((ax+.06+dx,-.60+up,sd*.62))],.052,e,wob=.2)
    for sd in(-1,1): tube('antd',[Vector((.52,.62,sd*.14)),Vector((.70,1.0,sd*.24)),Vector((1.02,1.10,sd*.30+.02))],lambda k:.036,e); ball('antd',(1.05,1.11,sd*.30+.02),.066,parent=e)
    he=empty((.50,.27,.02),(0,.95,0)); he.parent=e; eyes(he,0,-.0,.36,.150,(look[0]*.7,look[1]),.26,'ant',.98,live=100+len(LAMPS)); tube('black',[Vector((-.13,-.24,.375)),Vector((0,-.30,.395)),Vector((.13,-.24,.375))],.015,he)
    tube('band',[Vector((.45*math.sin(q),.20,.45*math.cos(q))) for q in np.linspace(-3.1,3.1,18)],.055,he); o=ball('steel',(0,.24,.47),.125,(1,1,.6),0,parent=he); ball('bulb',(0,.24,.54),.082,(1,1,.55),0,parent=he)
    if carry: b=link(blob(.36,(.80,.86,.56),.1,5,carry,drop),'s%d'%(carry%5),e); b.location=(-.35,.78,.0); b.rotation_euler=(0,0,1.2)
    LAMPS.append((e,he,s,flip)); return e
ax,ay,arx,ary=ANTS
ANTL=[(ax-1.75,ay+.88,.86,1,.03,(.5,.1),2),(ax+.35,ay+1.0,.96,-1,-.02,(.2,-.2),0),(ax+2.1,ay+.60,.74,1,.05,(.1,.4),3)] if wide else [(ax-1.55,ay+.92,.98,1,.03,(.5,.1),2),(ax+1.25,ay+.90,1.0,-1,-.02,(.2,-.2),0)]
for x,y,s,f,r,l,c in ANTL: ant(x,y,s,f,r,-1.05,l,c)
if wide:
    for x,y,s,f,r in [(14.95,12.85,.50,-1,-.62),(8.35,17.55,.50,1,.62),(14.7,18.0,.48,1,-.75)]: ant(x,y-.10,s,f,r,-.78)
# ---------- the humans
def person(x,y,s,skin,top,leg,face,kind):
    e=empty(P(x,y,-1.0),(.08,face,0),s); link(blob(1,(.50,.66,.42),.05,5,s*9),top,e).location=(0,.62,0)
    for sd in(-1,1): tube(leg,[Vector((sd*.22,.25,0)),Vector((sd*.26,-.25,.03)),Vector((sd*.27,-.72,.0))],.18,e,wob=.12); ball('band',(sd*.29,-.84,.12),.21,(.9,.62,1.35),.05,parent=e)
    ball(skin,(0,1.68,.03),.54,(.96,1,.93),.03,parent=e); ball(skin,(0,1.50,.54),.095,(1,.95,1),.05,parent=e)
    for sd in(-1,1): ball(skin,(sd*.53,1.62,0),.12,(.6,1,.8),.05,parent=e)
    eyes(e,0,1.72,.44,.145,(.45 if kind=='can' else -.55,-.35),.20,skin,1.0)
    for sd in(-1,1): tube('hair',[Vector((sd*.27,1.98+(.03 if sd>0 else 0),.45)),Vector((sd*.14,2.03,.50)),Vector((sd*.05,1.98,.52))],.032,e)
    tube('tongue' if kind=='can' else 'black',[Vector((-.15,1.32,.50)),Vector((0,1.26,.525)),Vector((.17,1.34,.49))],.026,e)
    if kind=='can': # curly hair in a bun
        for j in range(64): q=R.uniform(-.2,3.4); t=R.uniform(.0,1.25); d=Vector((math.sin(t)*math.cos(q*2),math.cos(t),math.sin(t)*math.sin(q*2)-.25)); ball('hair',Vector((0,1.76,-.04))+d*.57,R.uniform(.10,.17),rough=.25,parent=e,sub=3)
        ball('hair',(0,2.52,-.06),.30,rough=.3,parent=e)
    else:
        for j in range(34): q=R.uniform(0,6.28); t=R.uniform(0,1.15); d=Vector((math.sin(t)*math.cos(q),math.cos(t),math.sin(t)*math.sin(q)-.22)); b=Vector((0,1.72,-.02))+d*.50; tube('hair',[b,b+d*.12+Vector((.10,.05,.02)),b+d*.16+Vector((.24,.0,.05))],lambda k:.085*(1-.7*k),e)
        tube('band',[Vector((-.30,1.72,.60)),Vector((-.29,1.72,.60))],.01,e)
        for sd in(-1,1): tube('black',[Vector((sd*.148+.185*math.cos(q),1.72+.185*math.sin(q),.585)) for q in np.linspace(0,6.283,20)],.022,e)
        tube('black',[Vector((-.03,1.75,.60)),Vector((.03,1.75,.60))],.02,e)
    return e
tx,ty,trx,try_=TEAM; fl=ty+try_*.70; ps=1.24 if wide else 1.12
p1=person(tx-(1.75 if wide else 1.55),fl-.86*ps+.1,ps,'skin1','mustard','jean',.38,'can'); p2=person(tx+(1.95 if wide else 1.75),fl-.90*ps+.15,ps*.97,'skin2','teal','band',-.42,'chai')
def arm(e,sk,top,a,b,c): tube(top,[Vector(a),Vector(b),Vector(c)],.145,e,wob=.1); d=(Vector(c)-Vector(b)).normalized(); ball(sk,Vector(c)+d*.12,.165,rough=.06,parent=e)
arm(p1,'skin1','mustard',(.40,.95,.05),(.74,.72,.42),(1.02,.98,.62)); arm(p1,'skin1','mustard',(-.40,.95,.05),(-.10,.55,.62),(.62,.70,.76))
arm(p2,'skin2','teal',(-.40,.95,.05),(-.62,.42,.36),(-.44,.26,.76)); arm(p2,'skin2','teal',(.40,.95,.05),(.70,.52,.18),(.52,.20,.50))
# watering can, enamel red, held by the first one
can=empty((1.32,.98,.70),(0,-.25,-.42),.62); can.parent=p1
def lathe(m,prof,parent,seg=64,loc=(0,0,0)):
    VV=[];FF=[]
    for i,(r,y) in enumerate(prof):
        for j in range(seg): q=j/seg*6.28318; VV.append((r*math.cos(q),y,r*math.sin(q)))
    for i in range(len(prof)-1):
        for j in range(seg): a_=i*seg+j; b_=i*seg+(j+1)%seg; FF.append((a_,b_,b_+seg,a_+seg))
    me=bpy.data.meshes.new('l'); me.from_pydata(VV,[],FF); [setattr(p,'use_smooth',True) for p in me.polygons]; o=link(bpy.data.objects.new('l',me),m,parent); o.location=loc; return o
lathe('red',[(0,-.55),(.50,-.55),(.54,-.50),(.53,.0),(.50,.46),(.53,.50),(.50,.53),(.46,.48),(.47,-.45),(0,-.47)],can); tube('red',[Vector((.46,-.30,0)),Vector((.85,-.08,0)),Vector((1.18,.42,0)),Vector((1.30,.60,0))],lambda k:.12-.05*k,can); lathe('steel',[(0,.0),(.22,.02),(.24,.06),(.07,-.24)],can,40,(1.36,.72,0)).rotation_euler=(0,0,-.62)
tube('red',[Vector((-.48,.34,0)),Vector((-.86,.36,0)),Vector((-.86,-.24,0)),Vector((-.50,-.32,0))],.055,can)
# a sprout that is worth it: two leaves, and a bud
sx,sy=(tx+.18,fl+.16); tube('green',[P(sx,sy+.15,-.75),P(sx+.03,sy-.35,-.62),P(sx-.02,sy-.85,-.6)],lambda k:.07-.02*k)
for sd,rz in((1,.5),(-1,-.35)): o=link(blob(.42,(1.15,.42,.10),.08,5,sd+4),'green'); o.location=P(sx+sd*.42,sy-.92-.08*sd,-.55); o.rotation_euler=(.5,0,rz)
for q in range(6): o=link(blob(.17,(.55,1.1,.3),.06,4,q),'s4'); o.location=P(sx-.02+.10*math.cos(q*1.05),sy-1.08-.02*(q%2),-.6+.10*math.sin(q*1.05)); o.rotation_euler=(math.sin(q*1.05)*.4,0,-math.cos(q*1.05)*.4)
# a glass of chai in the other hand
g=empty((-.47,.50,.94),(.12,0,.04),.36); g.parent=p2; gm=plain('glass',(1,1,1),.03); gm.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=1; M['glass']=gm
lathe('glass',[(0,-.62),(.46,-.62),(.50,-.55),(.60,.62),(.55,.62),(.45,-.48),(0,-.48)],g); lathe('chai',[(0,-.46),(.44,-.46),(.535,.38),(0,.38)],g); lathe('cream',[(0,.385),(.53,.385),(.53,.40),(0,.41)],g)
# ---------- the seed of it all: the Crafeed mark, thick glazed ceramic
A_=[(0.5996,0.5905),(0.0094,0.0003),(-0.9727,0.9823),(0.2075,0.9823)]; arc=[(-.097+.4925*math.cos(q),-.59+.4925*math.sin(q)) for q in np.linspace(-.92,.78,14)]
B_=[(0.0094,0.0002),(-0.9727,-0.9819),(0.2076,-0.9819)]+arc; C_=[(0.0095,0.0004),(0.1857,-0.1759),(0.2513,-0.2417),(0.2513,-0.9383),(0.5996,-0.5899)]+[(.4289+.5382*math.cos(q),.5382*math.sin(q)) for q in np.linspace(-.785,.785,12)]+[(0.5997,0.5906)]
mk=empty(P(mx,my+(.15 if wide else .1),-.35),(.04,-.36,.02),1.55 if wide else 1.38)
for i,(pg,z) in enumerate(((A_,.10),(B_,.10),(C_,-.12))):
    n=len(pg); me=bpy.data.meshes.new('k'); me.from_pydata([(x,y,-.17) for x,y in pg]+[(x,y,.17) for x,y in pg],[],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(a_,a_+n,(a_+1)%n+n,(a_+1)%n) for a_ in range(n)])
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new('k',me),'b%d'%i,mk); o.location=(0,0,z); o.scale=(.985,.985,1)
    q=o.modifiers.new('r','REMESH'); q.mode='VOXEL'; q.voxel_size=.016; q.use_smooth_shade=True; q=o.modifiers.new('s','SMOOTH'); q.iterations=9; q.factor=.5
for q in np.linspace(-2.5,2.5,11): # roots growing out of it
    d=Vector((math.sin(q),math.cos(q))); rr=mrx*.98; ex,ey=mx+d.x*rr*R.uniform(.92,1.12),my-d.y*mry*R.uniform(.9,1.12); p0=(mx+.25+d.x*.30,my-d.y*.35); n=9; pts=[]
    for j in range(n): f=j/(n-1); x=p0[0]+(ex-p0[0])*f+R.uniform(-.14,.14); y=p0[1]+(ey-p0[1])*f+R.uniform(-.14,.14); pts.append(P(x,y,-.55*(1-f)+ (zat(x,y)+.12)*f if f>.6 else -1.25-.35*math.sin(f*3)))
    tube('bark',pts,lambda k,b_=R.uniform(.08,.17):b_*(1-.45*k),wob=.35)
# ---------- light. Each kind of light is its own layer, mixed live on the page
S.render.engine='CYCLES'; S.cycles.device='CPU'; vl=S.view_layers[0]
for n in('lamp','work','glow'): vl.lightgroups.add(name=n)
def light(kind,loc,e,c,size,grp,to=None,parent=None,spot=None):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=c
    if kind=='AREA': l.shape='DISK'; l.size=size
    else: l.shadow_soft_size=size
    if spot: l.spot_size=spot; l.spot_blend=.9
    o=bpy.data.objects.new('l',l); o.location=loc; C.objects.link(o); o.lightgroup=grp
    if to is not None: o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if parent: o.parent=parent
    return o
warm,cool=(1,.66,.36),(.62,.76,1)
light('AREA',P(W*.72,-3.5,5),900,(1,.90,.72),4,'lamp',P(W*.66,5,0))                         # sun over the grass
for cx,cy,sc in ([(10.6,2.6,1),(13,7.2,1),(11.6,13.6,1),(11.7,22.6,1.15),(11.7,32,.55)] if wide else [(4,9,.8),(4,14.5,.8),(4,24.5,.8),(4,38,.9),(4,52,.45)]):
    light('AREA',P(cx-3.4,cy-4.6,7.6),440*sc,(1,.78,.55),1.5,'lamp',P(cx+.5,cy+1.2,-.6)); light('AREA',P(cx+5,cy+.5,3.2),95*sc,cool,1.4,'lamp',P(cx,cy+1,-.8))       # key from upper left, a cool edge from the right
for cx,cy,rx,ry,dp in HOLES[:2]: # a bare bulb on a wire in each room
    b=P(cx+(-.15 if cy==ANTS[1] else .35),cy-ry*(.46 if cy==ANTS[1] else .60),-.9); tube('band',[P(b.x,-(b.y)-1.6,-.9),b+Vector((0,.2,0))],.025); lathe('steel',[(0,.36),(.09,.35),(.12,.20),(.38,.02),(.40,-.02),(.36,-.01),(.10,.17),(0,.2)],empty(b),48); o=ball('bulb',b+Vector((0,.02,0)),.14,rough=0); o.lightgroup='lamp'; light('POINT',b-Vector((0,.16,0)),360,warm,.16,'lamp')
bpy.context.view_layer.update()
for e,he,s,f in LAMPS: # each headlamp, aimed the way the head looks and a little down
    mw=he.matrix_world; p0=mw@Vector((0,.26,.80)); p1=mw@Vector((.2,-1.7,2.4)); light('SPOT',p0,2100*s*s,(1,.76,.44),.05,'work',to=p1,spot=1.35)
for o in C.objects:
    if o.type=='MESH' and o.data.materials and o.data.materials[0]==M['bulb'] and not o.lightgroup: o.lightgroup='work'
light('AREA',P(mx-3.6,my-3.4,4.6),330,(.74,.86,1),1.3,'glow',P(mx,my,-.4)); light('AREA',P(mx+3.4,my+.6,2.2),60,(1,.62,.34),.8,'glow',P(mx,my,-.4)); light('POINT',P(mx-.2,my+.2,-1.5),420,(.12,.36,1),.4,'glow')
light('AREA',P(W*.5,H+3,4),520,(1,.50,.20),6,'lamp',P(W*.5,H-2,0))                          # and the far side
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.045,.050,.075,1); w.node_tree.nodes['Background'].inputs[1].default_value=.38; w.lightgroup='lamp'
# ---------- lens
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); C.objects.link(co); S.camera=co; D=74; co.location=((X0+X1)/2,-(Y0+Y1)/2,D)
bw,bh=X1-X0,Y1-Y0; co.location=(W/2,-(Y0+Y1)/2,D); cam.sensor_fit='HORIZONTAL'; cam.sensor_width=36; cam.lens=36*D/bw; cam.shift_x=((X0+X1)/2-W/2)/bw
cam.dof.use_dof=True; cam.dof.focus_distance=D+.35; cam.dof.aperture_fstop=cam.lens/1000/(2*3.6)*1.0; cam.clip_end=500
S.render.resolution_x=PX; S.render.resolution_y=round(PX*bh/bw); S.cycles.samples=SPP; S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'; S.cycles.max_bounces=5; S.cycles.diffuse_bounces=3; S.cycles.sample_clamp_indirect=4; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.03; S.render.use_persistent_data=False; vl.cycles.denoising_store_passes=True
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.35
if __name__=='__main__':
    from bpy_extras.object_utils import world_to_camera_view as w2c
    bpy.context.view_layer.update(); f=lambda v:[round(q,4) for q in (lambda c:(c.x,1-c.y))(w2c(S,co,v))]
    import json; json.dump(dict(seeds=[f(P(x,y,.2)) for x,y in SEEDS],mark=f(P(mx,my,0)),spout=f(can.matrix_world@Vector((1.36,.70,0))),sprout=f(P(sx,sy-1.1,-.5)),ants=[f(e.matrix_world.translation) for e,*_ in LAMPS],lamps=[f(P(cx+(-.15 if cy==ANTS[1] else .35),cy-ry*(.46 if cy==ANTS[1] else .60)+.15,-.9)) for cx,cy,rx,ry,dp in HOLES[:2]],eyes=[(lambda m:[*f(m@c),round((m.to_3x3()@Vector((0,r,0))).length/W,5),round(math.atan2((m.to_3x3()@Vector((0,1,0))).x,(m.to_3x3()@Vector((0,1,0))).y),3),lid,live])(e.matrix_world@Matrix.Translation((0,0,0))) for e,c,r,lid,live in EYES],root=[f(P(x,y,.1)) for x,y in WET],aspect=(Y1-Y0)/(X1-X0)),open('../set/'+OUT+'.json','w'))
    if LAY:
        vl.use_pass_normal=True; T=bpy.data.node_groups.new('comp','CompositorNodeTree'); S.compositing_node_group=T; rl=T.nodes.new('CompositorNodeRLayers'); go=T.nodes.new('NodeGroupOutput'); T.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); T.links.new(rl.outputs['Image'],go.inputs[0]); print([x.name for x in rl.outputs])
        fo=T.nodes.new('CompositorNodeOutputFile'); fo.directory='../set/'; fo.file_name=OUT+'_'; fo.format.media_type='MULTI_LAYER_IMAGE'; fo.format.file_format='OPEN_EXR_MULTILAYER'; fo.format.color_depth='16'
        for n in('lamp','work','glow'):
            d=T.nodes.new('CompositorNodeDenoise'); T.links.new(rl.outputs['Combined_'+n],d.inputs['Image']); T.links.new(rl.outputs['Denoising Normal'],d.inputs['Normal']); T.links.new(rl.outputs['Denoising Albedo'],d.inputs['Albedo']); fo.file_output_items.new('RGBA',n); T.links.new(d.outputs[0],fo.inputs[n])
    S.render.filepath='../set/'+OUT; print('BUILT',flush=True); bpy.ops.render.render(write_still=True)
