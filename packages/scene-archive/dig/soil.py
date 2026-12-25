# soil tile (wraps on both axes) and a sheet of stones and seeds: colour+occlusion and normals, orthographic
import numpy as np, bpy, bmesh, random, math, sys
from mathutils import noise, Vector
mode=sys.argv[-1]; R=random.Random(5)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=32; S.cycles.use_denoising=False; S.view_settings.view_transform='Standard'
W=bpy.data.worlds.new('w'); S.world=W; W.light_settings.distance=.10 if mode=='tile' else .5; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
def mat(name,cols,scale=6,rand=.5,stripe=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; T=m.node_tree; N=T.nodes; L=T.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); ao=N.new('ShaderNodeAmbientOcclusion'); ao.samples=8; ao.inputs['Distance'].default_value=.05 if mode=='tile' else .35
    tc=N.new('ShaderNodeTexCoord'); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale; nz.inputs['Detail'].default_value=9; nz.inputs['Roughness'].default_value=.68; at=N.new('ShaderNodeAttribute'); at.attribute_name='lc'; at2=N.new('ShaderNodeAttribute'); at2.attribute_name='rnd'; L.new(at.outputs['Vector'] if mode=='tile' else tc.outputs['Object'],nz.inputs['Vector'])
    oi=N.new('ShaderNodeObjectInfo'); ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; sx=N.new('ShaderNodeSeparateColor'); L.new(oi.outputs['Color'],sx.inputs[0]); L.new(at2.outputs['Fac'] if mode=='tile' else sx.outputs[0],ad.inputs[0]); ad.inputs[1].default_value=rand; 
    src=nz.outputs['Fac']
    if stripe:
        wv=N.new('ShaderNodeTexWave'); wv.bands_direction='X'; wv.inputs['Scale'].default_value=stripe; wv.inputs['Distortion'].default_value=2.2; wv.inputs['Detail'].default_value=4; wv.inputs['Detail Scale'].default_value=.6; L.new(tc.outputs['Object'],wv.inputs['Vector']); mm=N.new('ShaderNodeMix'); mm.inputs[0].default_value=.62; L.new(src,mm.inputs[2]); L.new(wv.outputs['Fac'],mm.inputs[3]); src=mm.outputs[0]
    sb=N.new('ShaderNodeMath'); sb.operation='SUBTRACT'; L.new(src,sb.inputs[0]); sb.inputs[1].default_value=rand/2; L.new(sb.outputs[0],ad.inputs[2])
    r=N.new('ShaderNodeValToRGB'); el=r.color_ramp.elements
    while len(el)<len(cols): el.new(.5)
    for i,c in enumerate(cols): el[i].position=.22+.56*i/(len(cols)-1); el[i].color=(*c,1)
    L.new(ad.outputs[0],r.inputs[0]); pw=N.new('ShaderNodeMath'); pw.operation='POWER'; L.new(ao.outputs['AO'],pw.inputs[0]); pw.inputs[1].default_value=1.25
    mx=N.new('ShaderNodeVectorMath'); mx.operation='SCALE'; L.new(r.outputs[0],mx.inputs[0]); L.new(pw.outputs[0],mx.inputs['Scale']); L.new(mx.outputs[0],e.inputs[0]); L.new(e.outputs[0],o.inputs[0]); return m
def blob(name,seed,rough,sub=5,sq=(1,1,1),fine=.3,shape=None):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1); o=Vector((seed*7.3,seed*3.1,seed*1.7))
    for v in bm.verts:
        p=v.co.normalized(); d=1+rough*noise.noise(p*1.3+o)+rough*.55*noise.noise(p*2.9+o)+rough*fine*noise.noise(p*7+o)+rough*fine*.5*noise.noise(p*16+o); q=p*d
        if shape: q=shape(q)
        v.co=Vector((q.x*sq[0],q.y*sq[1],q.z*sq[2]))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth=True
    return me
def put(me,m,x,y,z,s,rot): ob=bpy.data.objects.new('o',me); ob.location=(x,y,z); ob.scale=(s,s,s); ob.rotation_euler=rot; S.collection.objects.link(ob); return ob
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; co.location=(.5,.5,6)
if mode=='tile':
    cam.ortho_scale=1; S.render.resolution_x=S.render.resolution_y=1024
    soil=mat('s',[(.020,.011,.007),(.058,.032,.018),(.118,.066,.036),(.19,.115,.066)],3.2,.5); stone=mat('p',[(.10,.075,.055),(.23,.18,.135),(.40,.33,.26)],2.4,.55); straw=mat('t',[(.16,.10,.045),(.36,.25,.12)],3,.4)
    clods=[blob('c%d'%i,i+1,.75,5,(1,.85,.8),.75) for i in range(9)]; peb=[blob('p%d'%i,i+30,.28,4,(1,.8,.6),.12) for i in range(5)]
    for m in clods: m.materials.append(soil)
    for m in peb: m.materials.append(stone)
    from mathutils import Euler
    def arr(me):
        v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); f=np.empty(len(me.polygons)*3,np.int32); me.polygons.foreach_get('vertices',f); return v.reshape(-1,3),f.reshape(-1,3)
    small=[arr(blob('cs%d'%i,i+1,.75,2,(1,.85,.8),.5)) for i in range(9)]; med=[arr(blob('cm%d'%i,i+1,.75,4,(1,.85,.8),.6)) for i in range(9)]; big=[arr(blob('cb%d'%i,i+1,.7,6,(1,.85,.8),.45)) for i in range(9)]; pebs=[arr(p) for p in peb]
    bag={}
    def wrap(kind,m,x,y,z,s_,rot,pad):
        v,f=m; c=R.random(); q=v@np.array(Euler(rot).to_matrix(),np.float32).T*s_; o=np.array([R.random()*9,R.random()*9,R.random()*9],np.float32)
        for i in(-1,0,1):
            for j in(-1,0,1):
                if -pad<x+i<1+pad and -pad<y+j<1+pad: bag.setdefault(kind,[]).append((q+np.array([x+i,y+j,z],np.float32),f,c,v+o))
    A=lambda:(R.random()*6.3,R.random()*6.3,R.random()*6.3)
    for k in range(15000): s_=.0032+.008*R.random()**2; wrap('s',R.choice(small),R.random(),R.random(),-.012+.018*R.random(),s_,A(),.03)
    for k in range(1500): s_=.011+.017*R.random()**2; wrap('s',R.choice(med),R.random(),R.random(),-.016+.012*R.random(),s_,A(),.05)
    for k in range(80): s_=.026+.026*R.random()**2; wrap('s',R.choice(big),R.random(),R.random(),-.024,s_,A(),.08)
    for k in range(230): s_=.004+.011*R.random()**2.5; wrap('p',R.choice(pebs),R.random(),R.random(),.002,s_,A(),.04)
    for kind,l in bag.items():
        n=0; F=[]
        for v,f,c,lc in l: F.append(f+n); n+=len(v)
        V=np.concatenate([a[0] for a in l]); F=np.concatenate(F); LC=np.concatenate([a[3] for a in l]); C=np.concatenate([np.full(len(a[0]),a[2],np.float32) for a in l])
        me=bpy.data.meshes.new(kind); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.update()
        me.attributes.new('lc','FLOAT_VECTOR','POINT').data.foreach_set('vector',LC.astype(np.float32).ravel()); me.attributes.new('rnd','FLOAT','POINT').data.foreach_set('value',C)
        me.materials.append(soil if kind=='s' else stone); S.collection.objects.link(bpy.data.objects.new(kind,me)); print(kind,len(V),flush=True)
    bpy.ops.mesh.primitive_plane_add(size=3,location=(.5,.5,-.02)); bpy.context.object.data.materials.append(soil)
    for k in range(70): # bits of old straw and hair roots
        cu=bpy.data.curves.new('h','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0009+.0011*R.random(); sp=cu.splines.new('NURBS'); sp.points.add(5); a=R.random()*6.3; x=y=0
        for p in sp.points: p.co=(x,y,.010+.008*R.random(),1); a+=R.uniform(-.7,.7); x+=.018*math.cos(a); y+=.018*math.sin(a)
        sp.use_endpoint_u=True; cu.materials.append(straw); px,py=R.random(),R.random()
        for i in(-1,0,1):
            for j in(-1,0,1):
                if -.12<px+i<1.12 and -.12<py+j<1.12: o=bpy.data.objects.new('h',cu); o.location=(px+i,py+j,.004); S.collection.objects.link(o)
else:
    S.render.film_transparent=True; cam.ortho_scale=8; S.render.resolution_x=1536; S.render.resolution_y=768; co.location=(4,2,12)
    st=mat('p',[(.075,.055,.045),(.20,.155,.125),(.38,.31,.25)],1.7,.35)
    for i in range(4): me=blob('S%d'%i,i+11,.40,7,(.84,.68,.5),.11); me.materials.append(st); put(me,None,i*2+1,3,0,.92,(R.random()*.4,R.random()*.4,R.random()*6))
    husk=mat('h',[(.10,.055,.03),(.42,.27,.15),(.82,.66,.45)],3,.05,1.25)
    def drop(q): t=(q.y+1)/2; k=max(.06,(1-max(0,t)**2.4))*1.0; return Vector((q.x*(.55+.45*k)*(.35+.65*k),q.y*1.12,q.z*(.4+.6*k)))
    for i in range(4): me=blob('D%d'%i,i+51,.12+.05*i,7,(.72,.86,.52),.35,drop); me.materials.append(husk); put(me,None,i*2+1,1,0,.94,(0,(-.35,.3,.1,-.15)[i],0))
S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.filepath='//x' and f'../dig/{mode}_c.png'; bpy.ops.render.render(write_still=True)
# normals, as colour
S.view_settings.view_transform='Raw'; S.cycles.samples=16; m=bpy.data.materials.new('n'); m.use_nodes=True; T=m.node_tree; T.nodes.clear(); g=T.nodes.new('ShaderNodeNewGeometry'); a=T.nodes.new('ShaderNodeVectorMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=a.inputs[2].default_value=(.5,.5,.5); e=T.nodes.new('ShaderNodeEmission'); o=T.nodes.new('ShaderNodeOutputMaterial'); T.links.new(g.outputs['Normal'],a.inputs[0]); T.links.new(a.outputs[0],e.inputs[0]); T.links.new(e.outputs[0],o.inputs[0]); S.view_layers[0].material_override=m; S.render.filepath='//x' and f'../dig/{mode}_n.png'; bpy.ops.render.render(write_still=True)
