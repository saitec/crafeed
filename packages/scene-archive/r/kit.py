import sys,time,json; sys.path.insert(0,'../r')
from fl import *
def light(): sun((48,-34,0),3.4); sun((-62,24,0),3.0,'#ffe9cf',8)
def daisies():
    D={'white':(('#ffeccf','#ffffff'),-16,24),'pink':(('#ff5fa6','#ffc6e0'),14,18),'magenta':(('#c4107a','#ff6fbd'),-22,30),'butter':(('#ffb400','#ffe88f'),18,26),'lilac':(('#7a5cff','#d8ccff'),-10,20),'coral':(('#ff4a2a','#ffab92'),20,34)}
    for i,(k,(c,y,p)) in enumerate(D.items()):
        reset(448,448,48); light(); cam((0,-20,0),(0,0,0),ortho=3.0); daisy(frame((0,0,0),y,p,i*13),c,seed=i+1,open_=.06*i); render(S+f'out/d_{k}.png')
    reset(320,320,40); light(); cam((0,-20,0),(0,0,0),ortho=2.4); daisy(frame((0,0,-.4),10,78,0),('#ff8fbd','#fff0f6'),seed=9,n=16,L=1.1,open_=1.15,R0=.3); render(S+'out/bud.png')
def parts():
    g=lambda:solid('stem','#5b9b37',.55)
    reset(96,1024,48); light(); cam((0,-20,0),(0,0,0),ortho=10.7)
    m=g(); N=m.node_tree.nodes; L=m.node_tree.links; no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=9; b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.3; L.new(no.outputs[0],b.inputs['Height']); L.new(b.outputs[0],N['Principled BSDF'].inputs['Normal'])
    tube('s',[(0,0,-7),(0,0,0),(0,0,7)],.3,.3,m); render(S+'out/stem.png')
    for i,(az,el) in enumerate(((-65,18),(58,24),(-40,46),(35,10))):
        reset(448,448,40); light(); cam((0,-20,.0),(0,0,.0),ortho=2.6)
        leaf((-.95 if az<0 else .95,0,-.75),math.radians(az if az<0 else az),math.radians(el+38),2.0,.62,i+3); 
        render(S+f'out/leaf{i}.png')
    cols=[('#ffcf6a','#fffdf2'),('#f0207e','#ffb3da'),('#6a3df0','#d9c8ff'),('#ff5a35','#ffb59b')]
    for i,c in enumerate(cols):
        reset(256,256,40); light(); cam((0,-20,0),(0,0,0),ortho=1.5)
        obj('p',petalmesh('p',L=1.25,W=.36,cup=.22,droop=.25,lift=.2,seed=i,twist=.3),leafmat('q'+c[0],*c),frame((0,0,-.55),25-18*i,20+10*i,8*i)); render(S+f'out/petal{i}.png')
def pluck(ix):
    for i in ix:
        reset(1200,1200,56); light(); cam((0,-20,0),(0,0,0),ortho=4.3)
        kw=dict(seed=5,n=8,L=1.22,W=.80,hw=.74,hh=.72); M=frame((0,0,0),-6,6,2)
        if i<0: adhead(M,S+'ads/w2.png',('#ffcf33','#fffdf2'),petals=False,emit=.6,**kw)
        else: adhead(M,S+'ads/w2.png',('#ffcf33','#fffdf2'),only=i,fringe=False,tilev=False,**kw)
        render(S+f'out/k_{"face" if i<0 else i}.png')
def blades(name,n,h,seed,spread=.5):
    R=random.Random(seed); v=[];f=[];uv=[]
    for _ in range(n):
        x,y=R.gauss(0,spread),R.gauss(0,spread); a=R.uniform(0,6.28); H=h*R.uniform(.5,1.2); w=.018*R.uniform(.8,1.8)*h; b=R.uniform(.05,.6)*H; ba=R.uniform(0,6.28); o=len(v)
        for j in range(6):
            t=j/5; cx=x+math.cos(ba)*b*t*t; cy=y+math.sin(ba)*b*t*t; z=H*(t-.25*(b/H)*t*t); q=w*(1-t**1.6)+.001
            v+= [(cx-math.cos(a)*q,cy-math.sin(a)*q,z),(cx+math.cos(a)*q,cy+math.sin(a)*q,z)]; uv+=[(0,t),(1,t)]
        for j in range(5): k=o+j*2; f.append((k,k+1,k+3,k+2))
    return mesh(name,v,f,uv)
def coll_of(fn,name):
    before=set(bpy.data.objects); fn(); c=bpy.data.collections.new(name)
    for o in set(bpy.data.objects)-before: bpy.context.collection.objects.unlink(o); c.objects.link(o)
    return c
def meadow(which,k=1.0,lim=80):
    fg=which=='front'; W,HH=(2400,640) if fg else (2400,1000); W=int(W*k); HH=int(HH*k)
    s=reset(W,HH,24); light(); s.cycles.max_bounces=2; s.cycles.time_limit=lim; T0=time.time()
    R=random.Random(4 if fg else 8); mats=[leafmat('gA','#1f5a1c','#7cc043',trans=.4,ridges=2),leafmat('gB','#2b6a24','#a8d34e',trans=.4,ridges=2),leafmat('gC','#184d25','#4fa548',trans=.4,ridges=2)]
    cl=[blades(f'b{i}',70,1.0,i) for i in range(6)]
    for i,m in enumerate(cl): m.materials.append(mats[i%3])
    hill=lambda x,y:.9*math.sin(x*.045+1)*max(0,min(1,(y-6)/30))+.035*max(0,y-4)+.5*math.sin(x*.11+y*.07)*min(1,y/30)
    cols=[('#ffeccf','#ffffff'),('#ff5fa6','#ffc6e0'),('#c4107a','#ff6fbd'),('#ffb400','#ffe88f'),('#7a5cff','#d8ccff'),('#ff4a2a','#ffab92')]
    C=[]
    for i,c in enumerate(cols):
        def mk(c=c,i=i):
            daisy(frame((0,0,0),R.uniform(-20,20),30+6*i,0),c,seed=i+1,n=15); tube('t',[(0,.1,-.05),(.1,.2,-1.5),(0,.1,-5)],.05,.07,solid('stemm','#4f9133'))
        C.append(coll_of(mk,f'D{i}'))
    def inst(c,p,sc):
        o=bpy.data.objects.new('i',None); o.instance_type='COLLECTION'; o.instance_collection=c; o.location=p; o.scale=(sc,)*3; o.rotation_euler=(R.uniform(-.15,.15),R.uniform(-.2,.2),R.uniform(-.7,.7)); bpy.context.collection.objects.link(o)
    if not fg:
        v=[];f=[];n=80
        for j in range(n+1):
            for i in range(n+1): x=(i/n-.5)*2; y=2+(j/n)**2*150; X=x*(12+y*.8); v.append((X,y,hill(X,y)))
        for j in range(n):
            for i in range(n): k=j*(n+1)+i; f.append((k,k+1,k+n+2,k+n+1))
        obj('g',mesh('g',v,f),solid('gnd','#3f8f35',.95),Matrix())
        for _ in range(9000):
            y=3+R.random()**1.7*60; x=R.uniform(-1,1)*(5+y*.75); q=R.uniform(.7,1.4)*(1 if y<20 else 1.3)
            obj('b',cl[R.randrange(6)],None,Matrix.Translation((x,y,hill(x,y)-.05))@Matrix.Rotation(R.uniform(0,6.3),4,'Z')@Matrix.Diagonal((q,q,q,1)))
        for _ in range(620):
            y=5+R.random()**1.5*50; x=R.uniform(-1,1)*(5+y*.75); k=.18 if y<14 else .24
            inst(C[min(5,int(abs(R.gauss(0,1.7))))],(x,y,hill(x,y)+R.uniform(.7,1.45)),k*R.uniform(.8,1.3))
        cam((0,-6,2.1),(0,20,2.5),lens=42,fstop=.10,focus=11)
    else:
        for _ in range(900):
            y=R.uniform(-1,4); x=R.uniform(-9,9); q=R.uniform(.8,1.5)*1.3
            obj('b',cl[R.randrange(6)],None,Matrix.Translation((x,y,-1.5+.0*y))@Matrix.Rotation(R.uniform(0,6.3),4,'Z')@Matrix.Diagonal((q,q,q,1)))
        for _ in range(46):
            x=R.uniform(-8,8); inst(C[min(5,int(abs(R.gauss(0,1.9))))],(x,R.uniform(-1,3.5),R.uniform(-.6,.35)),R.uniform(.22,.36))
        cam((0,-11,.4),(0,1.5,.05),lens=36,fstop=.05,focus=9.5)
    print('built',time.time()-T0,flush=True); render(S+f'out/meadow_{which}{"" if k>.5 else "_t"}.png')
def moon():
    reset(900,900,64,world='#223066',strength=.08); sun((62,-40,0),4.2,'#fff3da',1); cam((0,-20,0),(0,0,0),ortho=2.08)
    o=obj('m',ico('mo',1,6),None,Matrix()); m=bpy.data.materials.new('moon'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; p=N['Principled BSDF']; p.inputs['Roughness'].default_value=1; p.inputs['Specular IOR Level'].default_value=0
    tc=N.new('ShaderNodeTexCoord'); n1=N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=1.7; n1.inputs['Detail'].default_value=9; L.new(tc.outputs['Object'],n1.inputs[0]); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.40; r.color_ramp.elements[1].position=.60; r.color_ramp.elements[0].color=srgb('#b5a98f'); r.color_ramp.elements[1].color=srgb('#fff6e2'); L.new(n1.outputs[0],r.inputs[0]); L.new(r.outputs[0],p.inputs['Base Color'])
    last=None
    for sc,st in((3.2,.35),(8,.28),(19,.2)):
        v=N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=sc; L.new(tc.outputs['Object'],v.inputs['Vector']); q=N.new('ShaderNodeValToRGB'); e=q.color_ramp.elements; e[0].position=.0; e[0].color=(.25,)*3+(1,); e[1].position=.36; e[1].color=(.6,)*3+(1,); x=q.color_ramp.elements.new(.27); x.color=(1,1,1,1); x=q.color_ramp.elements.new(.2); x.color=(.3,)*3+(1,)
        L.new(v.outputs['Distance'],q.inputs[0]); b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=st; b.inputs['Distance'].default_value=.12/sc*3; L.new(q.outputs[0],b.inputs['Height'])
        if last: L.new(last.outputs[0],b.inputs['Normal'])
        last=b
    L.new(last.outputs[0],p.inputs['Normal']); o.data.materials.append(m); render(S+'out/moon.png')
def chai():
    reset(700,800,96); light(); cam((0,-9,4.2),(0,0,.05),lens=100)
    def lathe(name,prof,flutes=0,amp=0,n=140):
        v=[];f=[]
        for j,(r,z,fl) in enumerate(prof):
            for i in range(n):
                a=2*math.pi*i/n; q=r*(1-(amp*fl*abs(math.sin(a*flutes/2)) if flutes else 0)); v.append((q*math.cos(a),q*math.sin(a),z))
        for j in range(len(prof)-1):
            for i in range(n): k=(i+1)%n; f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
        return mesh(name,v,f)
    g=bpy.data.materials.new('glass'); g.use_nodes=True; N=g.node_tree.nodes; L=g.node_tree.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); mx=N.new('ShaderNodeMixShader'); tr=N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.93,.96,.97,1); gl=N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.04; lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.42; mr=N.new('ShaderNodeMapRange'); mr.inputs[3].default_value=.06; mr.inputs[4].default_value=.75; L.new(lw.outputs['Facing'],mr.inputs[0]); L.new(mr.outputs[0],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(gl.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0])
    bpy.context.scene.cycles.transparent_max_bounces=16
    obj('g',lathe('g',[(.0,-1,0),(.66,-1,0),(.68,-.9,1),(.74,-.2,1),(.80,.35,1),(.86,.6,0),(.90,1,0),(.86,1,0),(.80,.5,0),(.70,-.3,0),(.62,-.8,0),(0,-.8,0)],14,.07),g,Matrix())
    t=solid('tea','#b5651f',.35); t.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.3
    obj('t',lathe('t',[(0,-.79,0),(.60,-.79,0),(.69,-.3,0),(.79,.5,0),(.815,.64,0),(.80,.665,0),(.74,.655,0),(0,.655,0)]),t,Matrix())
    fo=solid('foam','#dca367',.8); R=random.Random(2)
    for i in range(170):
        a=R.uniform(0,6.28); q=.79-abs(R.gauss(0,.06)); s=R.uniform(.25,.85); obj('fo',ico('bub',.045),fo,Matrix.Translation((q*math.cos(a),q*math.sin(a),.655))@Matrix.Diagonal((s,s,s*.5,1)))
    render(S+'out/chai.png')
for a in sys.argv[1:]:
    t=time.time(); eval(a); print('T',a,round(time.time()-t),flush=True)
