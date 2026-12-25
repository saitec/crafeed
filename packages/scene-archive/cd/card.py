# card.py KEY PX SPP : one brand card as a real object. Thick pressed card, logo raised out of it, photo sunk into a window, flowers in the brand's colour
# growing round one corner. Two pictures: the card (with the flowers' shadows on it) and the flowers alone, so the page can slide one over the other.
import bpy,bmesh,sys,math,random,numpy as np
from mathutils import Vector,Matrix,noise
from PIL import Image,ImageFilter
KEY,PX,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); D='../cd/'
B=dict(cosmix=('5146c4','ffffff','8f7ff0','f4b9ff'),necesera=('ffb9d2','3d0d2a','ff6fa6','fff1f6'),dressfolk=('ff7a54','3a0f14','f2502c','ffc3a0'),countrybean=('ffc629','3a2204','ffab12','fff3cf'),oddgiraffe=('c9156f','ffffff','f04a9c','ffc1dd'),myavni=('fff6e6','24493b','ffffff','ffd9a8'),petsy=('e5332a','ffffff','ff5c46','ffd0c2'))[KEY]
lin=lambda h:tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(0,2,4))
R=random.Random(KEY); bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=S.collection
def mat(n,c,rough=.5,sss=0,coat=0,bump=.25,sc=30,var=.10):
    m=bpy.data.materials.new(n); m.use_nodes=True; T=m.node_tree; b=T.nodes['Principled BSDF']; t=T.nodes.new('ShaderNodeTexCoord'); q=T.nodes.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=1.3; q.inputs['Detail'].default_value=4; T.links.new(t.outputs['Object'],q.inputs['Vector'])
    r=T.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7; r.color_ramp.elements[0].color=(*[v*(1-var) for v in c],1); r.color_ramp.elements[1].color=(*[min(1,v*(1+var)) for v in c],1); T.links.new(q.outputs[0],r.inputs[0]); T.links.new(r.outputs[0],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=rough; b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.3,.18,.14); b.inputs['Subsurface Scale'].default_value=.35; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.3
    f=T.nodes.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=sc; f.inputs['Detail'].default_value=6; T.links.new(t.outputs['Object'],f.inputs['Vector']); u=T.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=bump; u.inputs['Distance'].default_value=.03; T.links.new(f.outputs[0],u.inputs['Height']); T.links.new(u.outputs[0],b.inputs['Normal']); return m
# ---- the card, as one relief 7.5 x 10
W,H=7.5,10.; nx=900 if PX>400 else 500; ny=round(nx*(H+.1)/(W+.1)); x=np.linspace(-W/2-.05,W/2+.05,nx); y=np.linspace(-H/2-.05,H/2+.05,ny); X,Y=np.meshgrid(x,y)
box=lambda cx,cy,w,h,r: (lambda a,b: np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r)(np.abs(X-cx)-w/2+r,np.abs(Y-cy)-h/2+r)
ss=lambda a,b,v:(lambda k:k*k*(3-2*k))(np.clip((v-a)/(b-a),0,1))
d=box(0,0,W,H,.62); wx,wy,ww,wh=0,-1.28,6.86,6.86; e=box(wx,wy,ww,wh,.44); L=Image.open(D+f'l_{KEY}.png').split()[-1]; lw,lh=7.5,2.4; ly=3.55
def look(im,U,V):
    a=np.asarray(im).astype(np.float32)/255; h,w=a.shape; u=np.clip(U*(w-1),0,w-1); v=np.clip(V*(h-1),0,h-1); i=u.astype(int); j=v.astype(int); i2=np.minimum(i+1,w-1); j2=np.minimum(j+1,h-1); fu,fv=u-i,v-j; return a[j,i]*(1-fu)*(1-fv)+a[j,i2]*fu*(1-fv)+a[j2,i]*(1-fu)*fv+a[j2,i2]*fu*fv
U=(X/lw)+.5; V=.5-(Y-ly)/lh; inn=(U>0)&(U<1)&(V>0)&(V<1); lg=look(L.filter(ImageFilter.GaussianBlur(2.2)),U,V)*inn
edge=np.clip(-d/.20,0,1); Z=.34*np.sqrt(1-(1-edge)**2)-.34; Z+=.10*ss(.10,.75,lg); Z-=.30*(1-ss(-.10,.02,e)); Z+=.07*np.exp(-((e-.10)/.09)**2)*(d<-.05)
Z+=np.array([[0]]) ; keep=d<.012
me=bpy.data.meshes.new('card'); idx=np.arange(nx*ny).reshape(ny,nx); q=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1); ok=keep[:-1,:-1]&keep[:-1,1:]&keep[1:,1:]&keep[1:,:-1]; f=q[ok]
me.vertices.add(nx*ny); me.vertices.foreach_set('co',np.stack([X,Y,Z],-1).astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype=np.int32)); me.polygons.foreach_set('loop_total',np.full(len(f),4,np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(f),bool)); me.update(calc_edges=True)
# one material: card stock, logo colour where the logo is, photo in the window. Which is where comes from pictures laid over the front
def img(n,arr):
    f=D+f'm_{KEY}_{n}.png'; Image.fromarray((np.clip(arr,0,1)*255).astype(np.uint8)).save(f); im=bpy.data.images.load(f); im.colorspace_settings.name='Non-Color'; return im
m=mat('card',lin(B[0]),.62,.05,.0,.30,26,.05); T=m.node_tree; b=T.nodes['Principled BSDF']; tc=T.nodes.new('ShaderNodeTexCoord')
def over(im,cx,cy,w,h,ext='CLIP'):
    p=T.nodes.new('ShaderNodeMapping'); p.vector_type='TEXTURE'; p.inputs['Location'].default_value=(cx-w/2,cy-h/2,0); p.inputs['Scale'].default_value=(w,h,1); T.links.new(tc.outputs['Object'],p.inputs[0]); t=T.nodes.new('ShaderNodeTexImage'); t.image=im; t.extension=ext; T.links.new(p.outputs[0],t.inputs[0]); return t
def mix(fac,a,bb):
    n=T.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; T.links.new(fac,n.inputs[0]); T.links.new(a,n.inputs[6]) if hasattr(a,'node') else setattr(n.inputs[6],'default_value',a); T.links.new(bb,n.inputs[7]) if hasattr(bb,'node') else setattr(n.inputs[7],'default_value',bb); return n.outputs[2]
big=L.resize((3000,960),1); la=over(img('logo',np.asarray(big).astype(np.float32)/255),0,ly,lw,lh); N2=1200; g=np.linspace(-1,1,N2)*ww/2; GX,GY=np.meshgrid(g,g); a1,b1=np.abs(GX)-ww/2+.42,np.abs(GY)-wh/2+.42; wd=np.hypot(np.maximum(a1,0),np.maximum(b1,0))+np.minimum(np.maximum(a1,b1),0)-.42; win=over(img('win',np.clip(-wd/.012-.6,0,1).astype(np.float32)),wx,wy,ww,wh)
ph=over(bpy.data.images.load(D+f'p_{KEY}.png'),wx,wy,ww,wh,'EXTEND'); base=b.inputs['Base Color'].links[0].from_socket
if KEY=='myavni': pass
c1=mix(la.outputs[0],base,(*lin(B[1]),1)); c2=mix(win.outputs[0],c1,ph.outputs[0]); T.links.new(c2,b.inputs['Base Color'])
em=mix(win.outputs[0],(0,0,0,1),ph.outputs[0]); T.links.new(em,b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.34
rr=T.nodes.new('ShaderNodeMapRange'); T.links.new(win.outputs[0],rr.inputs[0]); rr.inputs[3].default_value=.62; rr.inputs[4].default_value=.42; T.links.new(rr.outputs[0],b.inputs['Roughness'])
me.materials.append(m); card=bpy.data.objects.new('card',me); C.objects.link(card)
# ---- flowers: every petal its own bent sheet of clay
def petal(L_,W_,cup,curl,seed,tip=.0):
    n,k=17,9; bm=bmesh.new(); g=[]
    for i in range(n):
        u=i/(n-1); w=W_*(math.sin(math.pi*min(1,u*.93+.07)**.80)**.72)*(1-tip*u*u*.4); row=[]
        for j in range(k):
            v=j/(k-1)*2-1; z=cup*w*(v*v)*.9+curl*(u**2.0)*L_ - .10*L_*math.sin(u*math.pi)*0; z+=.035*L_*noise.noise(Vector((u*2.4+seed*3.1,v*1.3,seed))) + .02*W_*math.cos(v*9+seed)*u; row.append(bm.verts.new((v*w,u*L_,z-.07*W_*math.exp(-(v/.16)**2)*(1-u*.7))))
        g.append(row)
    for i in range(n-1):
        for j in range(k-1): bm.faces.new((g[i][j],g[i][j+1],g[i+1][j+1],g[i+1][j]))
    me=bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    return me
P=[mat('pa',lin(B[2]),.40,.35,.10,.14,14,.16),mat('pb',lin(B[3]),.42,.40,.10,.12,14,.10),mat('pc',tuple(v*.62 for v in lin(B[2])),.42,.3,.1,.14,14,.12)]; Y1=mat('heart',(.80,.40,.035),.45,.25,.1,.2,20,.2); Y2=mat('heart2',(.36,.13,.03),.5,.2,0,.2,20); G=[mat('leaf',(.045,.19,.045),.42,.2,.12,.25,10,.3),mat('leaf2',(.10,.30,.07),.42,.25,.1,.25,10,.3)]
FL=[]
def add(me,m,M,solid=.045):
    me.materials.clear(); me.materials.append(m); o=bpy.data.objects.new('f',me); o.matrix_world=M; C.objects.link(o)
    if solid: s=o.modifiers.new('s','SOLIDIFY'); s.thickness=solid; s.offset=0; bv=o.modifiers.new('u','SUBSURF'); bv.levels=bv.render_levels=1
    FL.append(o); return o
def ball(r):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=r); me=bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    return me
def flower(x,y,z,r,tilt,kind):
    M=Matrix.Translation((x,y,z))@Matrix.Rotation(tilt[0],4,'X')@Matrix.Rotation(tilt[1],4,'Y')@Matrix.Rotation(R.random()*6,4,'Z'); rings=[(15,1.,.17,.10,0),(13,.84,.17,.30,.13),(10,.62,.16,.62,.25)] if kind==0 else [(12,1.,.24,.16,0),(10,.78,.22,.46,.12)]; cm=(P[0],P[1],P[2])[kind if kind<2 else 0]
    for q,(n,s,w,curl,up) in enumerate(rings):
        for i in range(n):
            a=(i+.5*(q%2)+R.uniform(-.16,.16))/n*math.tau; add(petal(r*s*R.uniform(.93,1.06),r*w*R.uniform(.9,1.1),.35,curl*R.uniform(.7,1.2),R.random()*40,.5),cm if not(kind==0 and q==2 and R.random()<.4) else P[1],M@Matrix.Rotation(a,4,'Z')@Matrix.Translation((0,r*.13,up*r+R.uniform(0,.03)))@Matrix.Rotation(R.uniform(-.2,.2),4,'Y'))
    h=r*.27; add(ball(h),Y2,M@Matrix.Translation((0,0,r*.10))@Matrix.Diagonal((1,1,.75,1)),0)
    for i in range(95):
        t=(i+.5)/95; ph=i*2.39996; rr=h*math.sqrt(t)*.98; zz=math.sqrt(max(0,1-t*.96))*h*.75; add(ball(r*.032*R.uniform(.85,1.2)),Y1 if t>.18 else Y2,M@Matrix.Translation((rr*math.cos(ph),rr*math.sin(ph),r*.10+zz)),0)
def leaf(x,y,z,l,a,seed): add(petal(l,l*.24,.5,.22,seed,.9),G[seed%2],Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(-.15,4,'X'))
MX=-1 if KEY in('necesera','countrybean','myavni') else 1
for i,(x,y,l,a) in enumerate([(-3.4,-4.4,2.8,.55),(-3.0,-4.7,2.9,-.75),(-4.0,-4.4,2.4,1.35),(-1.5,-5.0,2.4,-1.25),(-3.8,-3.6,2.5,.15),(3.2,-4.7,2.2,-.7),(2.9,-4.8,2.0,.5),(-3.7,-5.1,2.1,2.2),(-2.4,-5.1,1.9,-1.8)]): leaf(MX*x,y,.12+.05*(i%3),l,MX*(a+R.uniform(-.15,.15)),i)
for x,y,z,r,(t,q),k in [(-3.25,-4.2,.95,1.9,(-.18,-.16),0),(-1.15,-5.05,.65,1.22,(.10,.16),1),(-4.15,-2.15,.50,1.08,(-.12,-.30),1),(3.45,-4.7,.60,1.24,(.05,.25),0),(2.15,-5.25,.42,.78,(.2,.05),1),(-4.4,-5.35,.45,.9,(.2,-.2),2)]: flower(MX*x,y,z,r,(t,MX*q),k)
# ---- light: one big cool window high on the left, a warm one low on the right, a soft room
def area(loc,size,power,col):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=power; l.color=col; o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=(Vector((0,-1,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); C.objects.link(o)
area((-9,10,13),6.5,2100,(1,.985,.955)); area((11,-3,7),4,420,(1,.80,.62)); area((3,12,4),4,340,(.86,.92,1)); w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.80,.86,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.52; S.world=w
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=bpy.data.objects.new('c',cam); C.objects.link(co); S.camera=co
S.render.engine='CYCLES'; S.cycles.samples=SPP; S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'; S.cycles.max_bounces=5; S.cycles.sample_clamp_indirect=4; S.render.film_transparent=True; S.view_settings.view_transform='Standard'; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.threads_mode='FIXED'; S.render.threads=4
def shoot(out,cx,cy,w,h,front):
    for o in FL: o.visible_camera=front
    card.visible_camera=not front; co.location=(cx,cy,20); cam.ortho_scale=max(w,h); S.render.resolution_x=round(PX*w/W); S.render.resolution_y=round(PX*h/W); S.render.filepath=D+out; bpy.ops.render.render(write_still=True)
import time; t=time.time(); shoot(f'{KEY}_a.png',0,0,W,H,False); shoot(f'{KEY}_b.png',-.4*MX,-3.85,11.7,7.0,True); print(KEY,round(time.time()-t))
