import sys; A=sys.argv[1:]; sys.argv=['x']; exec(open('../pbr/bake.py').read())
def core():
    reset(360,360); cam((0,-20,0),(0,0,0),ortho=1.12); daisy(frame((0,0,0),4,6,0),seed=4,n=0,R0=.5); bake('core',1.12)
def logs():
    reset(900,360); cam((0,-20,2.2),(0,0,0),ortho=4.4); R=random.Random(5)
    bark=solid('dbark','#4a2a18',.9); N=bark.node_tree.nodes; L=bark.node_tree.links; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.2,7,7); L.new(tc.outputs['Object'],mp.inputs[0]); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=3; no.inputs['Detail'].default_value=9; L.new(mp.outputs[0],no.inputs[0]); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=srgb('#1c0f0a'); r.color_ramp.elements[1].color=srgb('#8a5a38'); r.color_ramp.elements[0].position=.36; r.color_ramp.elements[1].position=.66; L.new(no.outputs[0],r.inputs[0]); p=N['Principled BSDF']; L.new(r.outputs[0],p.inputs['Base Color']); b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.9; b.inputs['Distance'].default_value=.06; L.new(no.outputs[0],b.inputs['Height']); L.new(b.outputs[0],p.inputs['Normal'])
    end=solid('dend','#c08a55',.8); N=end.node_tree.nodes; L=end.node_tree.links; tc=N.new('ShaderNodeTexCoord'); w=N.new('ShaderNodeTexWave'); w.wave_type='RINGS'; w.rings_direction='X'; w.inputs['Scale'].default_value=7; w.inputs['Distortion'].default_value=2.4; L.new(tc.outputs['Object'],w.inputs[0]); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=srgb('#8a5630'); r.color_ramp.elements[1].color=srgb('#dcae78'); L.new(w.outputs[0],r.inputs[0]); L.new(r.outputs[0],N['Principled BSDF'].inputs['Base Color'])
    def log(M,l,ra,sd):
        q=random.Random(sd); v=[];f=[];n=40;m=30; ph=[q.uniform(0,6.28) for _ in range(4)]
        for j in range(m+1):
            for i in range(n): a=2*math.pi*i/n; x=(j/m-.5)*l; rr=ra*(1+.05*math.sin(a*3+ph[0]+x*2)+.035*math.sin(a*7+ph[1])+.03*math.sin(x*5+ph[2])); v.append((x,rr*math.cos(a),rr*math.sin(a)))
        for j in range(m):
            for i in range(n): k=(i+1)%n; f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
        obj('l',mesh('l',v,f),bark,M)
        for s in(0,m): c=len(v); vv=v[s*n:s*n+n]+[((s/m-.5)*l,0,0)]; obj('e',mesh('e',vv,[(i,(i+1)%n,n) for i in range(n)]),end,M)
    for z,(ry,rz,y,x) in enumerate(((9,14,.3,0),(-9,-16,-.32,0),(3,62,-.1,.2))): log(Matrix.Translation((x,y,.02*z-.12))@Matrix.Rotation(math.radians(ry),4,'Y')@Matrix.Rotation(math.radians(rz),4,'Z'),3.7 if z<2 else 2.2,.24,z+2)
    bake('logs',4.4,thin=False)
def chai():
    src=ks[ks.index('def chai():'):]; src=src[:src.index("render(S+'out/chai.png')")].replace('reset(700,800,96)','reset(620,700,110)').replace("'#b5651f',.35","'#cf8246',.35"); ns=dict(globals()); exec(src,ns); ns['chai']()
    s=bpy.context.scene; W=s.world.node_tree; e=W.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(bpy.utils.resource_path('LOCAL')+'/datafiles/studiolights/world/sunrise.exr'); m=W.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value=(0,0,math.radians(200)); t=W.nodes.new('ShaderNodeTexCoord'); W.links.new(t.outputs['Generated'],m.inputs[0]); W.links.new(m.outputs[0],e.inputs[0]); hs=W.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=.22; W.links.new(e.outputs[0],hs.inputs['Color']); mu=W.nodes.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; mu.inputs[7].default_value=(1.12,1,.86,1); W.links.new(hs.outputs[0],mu.inputs[6]); W.links.new(mu.outputs[2],W.nodes['Background'].inputs[0]); W.nodes['Background'].inputs[1].default_value=1.9; sun((50,-30,0),3.2,'#ffe2b8',3); render(O+'chai.png')
for a in A: eval(a)
