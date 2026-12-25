# The meadow, as a handmade set. field.py FORMAT(d|m) OUT pxwidth samples [lay]
import sys
MODE=sys.argv[1]; _a=sys.argv[2:]; FMT_,OUT_,PX_,SPP_=_a[0],_a[1],int(_a[2]),int(_a[3]); LAY_=len(_a)>4
sys.argv=['farm.py',FMT_,OUT_,'0','0','8','8',str(PX_),str(SPP_)]
exec(open('../set/farm.py').read().split('# ---------- ground:')[0].replace("if wide: SEEDS","if 1: SEEDS"))
wide=FMT_=='d'
exec('def ant('+open('../set/farm.py').read().split('def ant(')[1].split('ax,ay,arx')[0]); LAMPS=[]
R=random.Random(5); AD='../../../apps/web/site/img/ad_%s.webp'
CD=12.; NI=MODE=='night'; PO=MODE=='pond' or NI; ZB=-5.3; LENSW=(14. if PO else 8.6) if wide else (7.6 if PO else 4.6); ASP=(.96 if wide else 2.3) if NI else (.62 if wide else 2.0); HOR=dict(hero=(.575,.53),gold=(.79,.80),pond=(.42,.53),garden=(.74,.72),dawn=(.78,.78),night=(.575,.78))[MODE][0 if wide else 1]; CY=(3.06 if wide else 1.7) if NI else (2.6 if wide else 4.5) if PO else 2.0; BH=LENSW*ASP    # camera: distance, width seen at the flowers, shape, horizon
def at(u,v,z=0.): k=(CD-z)/CD; return Vector(((u-.5)*LENSW*k,CY+(HOR-v)*BH*k,z))
for k,c in dict(yel=(.93,.56,.045),pink=(.80,.13,.26),coral=(.88,.24,.10),lil=(.42,.30,.74),whi=(.86,.79,.66),core=(.80,.36,.03),stem=(.16,.30,.045),leaf=(.13,.33,.05)).items(): M[k]=clay(k,c,.48,.28,.42,.13)
M['g0']=clay('g0',(.105,.235,.030),.5,.22,.3,.3); M['g1']=clay('g1',(.18,.31,.035),.5,.22,.3,.3); M['g2']=clay('g2',(.055,.16,.030),.55,.2,.3,.3); M['cot']=clay('cot',(.86,.84,.80),.9,.4,.6,.03); M['hill']=clay('hill',(.10,.25,.045),.8,.1,.8,.3); M['hill2']=clay('hill2',(.14,.30,.10),.8,.1,.8,.3)
def card(name):
    m,T,b=nodes('ad_'+name); i=T.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(AD%name); i.extension='EXTEND'; T.links.new(i.outputs[0],b.inputs['Base Color']); T.links.new(i.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.05 if NI else .10; b.inputs['Roughness'].default_value=.33; b.inputs['Coat Weight'].default_value=.35; b.inputs['Coat Roughness'].default_value=.18; n=noise_tex(T,3,3); bump(T,b,n.outputs[0],.12,.05); M['ad_'+name]=m; return 'ad_'+name
def petal(L,W,cup,seed): # a thumb-pressed petal: thick, creased down the middle, its tip turned up
    def f(q):
        t=min(1,max(0,(q.y+1)/2)); w=(max(0,math.sin(min(1,t*1.12)**.72*math.pi))**.62)*.92+.10; x=q.x*w; z=q.z*.10*(1-.45*t)+cup*(t-.18)**2*1.0-.11*math.exp(-(x*7)**2)*(q.z>0)*t+.16*x*x+.035*math.sin(9*x+seed)*t; return Vector((x*W,(t)*L,z))
    return blob(1,(1,1,1),.05,5,seed,f)
def flower(u,v,z,r,col,ad=None,lean=0,face=0,n=None,leafs=1,tilt=-.12,sc=1):
    h=at(u,v,z); e=empty(h,(tilt,face,lean)); n=n or (15 if ad else 13); core=r*(.575 if ad else .30)
    for ring,(k,off,cup,zz) in enumerate(((1.,0,.20,-.05),(.86,.5,.36,.02))):
        for i in range(n): a=(i+off+R.uniform(-.13,.13))/n*6.283; L=(r-core*.72)*k*R.uniform(.93,1.06); o=link(petal(L,r*(3.6/n)*.80*R.uniform(.92,1.1),cup*r*R.uniform(.6,1.4),R.random()*40),col,e); d=Vector((math.sin(a),math.cos(a),0)); o.location=d*core*.72+Vector((0,0,zz*r)); o.rotation_euler=(R.uniform(-.12,.16),R.uniform(-.16,.16),-a)
    if ad: # a printed ad, domed a little, pressed into a ring of seeds
        im=bpy.data.images.load(AD%ad); iw,ih=im.size; bm=bmesh.new(); uv=bm.loops.layers.uv.new(); N=24; vs={}
        for i in range(N+1):
            for j in range(N*3): q=j/(N*3)*6.283; p=i/N; sx,sy=math.cos(q),math.sin(q); s=(abs(sx)**5+abs(sy)**5)**(-1/5); x,y=sx*s*p,sy*s*p; vs[i,j]=bm.verts.new((x*core*.93,y*core*.93,r*(.13+.075*(1-p*p)-.05*p**14)))
        for i in range(N):
            for j in range(N*3): 
                q=[vs[i,j],vs[i+1,j],vs[i+1,(j+1)%(N*3)],vs[i,(j+1)%(N*3)]]
                if i==0: continue
                f=bm.faces.new(q); f.smooth=True
        c0=bm.faces.new([vs[1,j] for j in range(N*3)]); c0.smooth=True; sc_=min(iw,ih)
        for f in bm.faces:
            for l in f.loops: l[uv].uv=(.5+l.vert.co.x/(core*.93)*.5*sc_/iw,.5+l.vert.co.y/(core*.93)*.5*sc_/ih)
        me=bpy.data.meshes.new('ad'); bm.to_mesh(me); bm.free(); link(bpy.data.objects.new('ad',me),card(ad),e); m_=int(34)
        ball('core',(0,0,0),core*1.02,(1,1,.22),.04,parent=e)
        for j in range(m_): q=j/m_*6.283; sx,sy=math.cos(q),math.sin(q); s=(abs(sx)**5+abs(sy)**5)**(-1/5); ball('core',(sx*s*core*.99,sy*s*core*.99,r*(.14+.02*R.random())),core*.075*R.uniform(.85,1.2),(1,1,1),.12,parent=e,sub=3)
    else:
        ball('core',(0,0,r*.03),core,(1,1,.55),.05,parent=e)
        for j in range(70): t=math.sqrt(j/70); q=j*2.39996; ball('core',(math.cos(q)*t*core*.95,math.sin(q)*t*core*.95,r*.03+core*.55*math.sqrt(max(0,1-t*t*.9))),core*.115,(1,1,1),.1,parent=e,sub=2)
    g=Vector((h.x-lean*2.2+R.uniform(-.15,.15),-.1,z-.25)); mid=(h+g)/2+Vector((R.uniform(-.16,.16)+lean*1.1,0,-.1)); w=r*.085+.018; tube('stem',[g,(g+mid)/2+Vector((R.uniform(-.05,.05),0,0)),mid,(mid+h)/2+Vector((0,0,-.12)),h+Vector((0,0,-r*.10))],lambda k:w*(1.2-.35*k),wob=.25,res=8)
    for s_ in range(leafs): sd=1 if s_%2 else -1; f=.30+.20*s_; p=g+(mid-g)*(f*1.6); o=link(petal(r*1.25,r*.36,.5*r,s_*7+r*9),'leaf'); o.location=p; o.rotation_euler=(.35,-sd*.3,-sd*1.05)
    STEMS.append((g,h,r)); (LAN.append((h,r)) if ad else None); return e
STEMS=[]; LAN=[]
def drop(q): t=(q.y+1)/2; k=max(.05,1-max(0,t)**2.6); return Vector((q.x*(.35+.65*k),q.y*1.16,q.z*(.4+.6*k)))
if MODE=='hero':
    if wide:
        flower(.165,.36,.3,1.02,'yel','g2',.05,.22,leafs=2); flower(.865,.315,-.2,.98,'coral','w2',-.05,-.26,leafs=2); flower(.60,.285,-1.0,.86,'pink','c4',.03,-.06,leafs=2); flower(.375,.245,-2.4,.80,'lil','p1',.02,.10,leafs=1); flower(.985,.60,1.2,.74,'whi','x2',-.04,-.34,leafs=1); flower(.725,.50,-.2,.52,'yel',None,-.05,-.12); flower(.485,.47,-.9,.50,'coral',None,.05,.05); flower(.285,.55,.6,.50,'pink',None,-.06,.16); flower(.03,.56,.9,.56,'whi',None,.08,.3); flower(.79,.15,-3.4,.46,'whi',None,.02,-.1); flower(.05,.17,-3.0,.50,'pink',None,.02,.2); flower(.255,.17,-4.2,.42,'coral',None,-.03,.1); flower(.49,.16,-5.,.44,'yel',None,.0,.0); flower(.955,.12,-4.6,.5,'lil',None,.0,-.2)
    else:
        flower(.29,.315,.2,.98,'yel','g2',.05,.16,leafs=2); flower(.78,.235,-.5,.84,'pink','c4',-.03,-.2,leafs=2); flower(.86,.425,.5,.72,'coral','w2',-.05,-.26,leafs=1); flower(.10,.17,-1.8,.62,'lil','p1',.04,.2); flower(.55,.43,-.6,.42,'whi',None,.03,0); flower(.13,.47,.6,.44,'pink',None,.05,.2); flower(.50,.15,-3,.46,'coral',None,.0,0); flower(.93,.135,-3.4,.42,'yel',None,.0,-.2)
elif MODE=='gold':
    if wide: flower(.045,.835,1.2,.62,'coral','g3',.05,.26); flower(.30,.85,.8,.56,'pink','c8',-.04,.1); flower(.525,.845,.2,.54,'yel','d1',.03,0); flower(.955,.80,.6,.66,'yel','g1',-.05,-.3); flower(.16,.80,-1.2,.36,'whi',None); flower(.41,.80,-2.,.36,'coral',None); flower(.66,.875,.8,.34,'whi',None,.03); flower(.845,.90,1.4,.36,'pink',None,-.04)
    else: flower(.17,.855,.6,.50,'coral','c8',.04,.2); flower(.84,.85,.5,.50,'yel','g1',-.05,-.22); flower(.50,.875,.6,.32,'whi',None); flower(.35,.815,-2,.28,'pink',None); flower(.66,.815,-2,.28,'whi',None)
elif PO:
    fp=lambda u,v,z,r,*a,**k: flower(u,v,ZB+z,r*(1.95 if wide else 1.7),*a,**k)
    if NI and wide: fp(.075,.345,-.9,.84,'coral','w3',.04,.24); fp(.925,.335,-1.,.82,'yel','g7',-.04,-.24); fp(.195,.525,-.8,.74,'pink','x2',-.03,.14); fp(.80,.53,-.8,.74,'lil','n1',.03,-.14); fp(.335,.615,-1.2,.56,'whi','c2'); fp(.665,.615,-1.2,.56,'yel','c1'); fp(.505,.625,-1.,.58,'coral','g6'); fp(.02,.60,-.6,.58,'yel','x1',.04,.3); fp(.985,.585,-.6,.60,'whi','g5',-.05,-.3); fp(.265,.68,-.6,.28,'yel',None); fp(.42,.685,-.7,.26,'pink',None); fp(.59,.69,-.7,.26,'lil',None); fp(.735,.68,-.6,.28,'whi',None)
    elif NI: fp(.16,.62,-.9,.68,'pink','x2',.04,.2); fp(.50,.68,-1.,.62,'coral','g6'); fp(.84,.60,-.9,.70,'yel','c1',-.05,-.2); fp(.33,.755,-.6,.26,'whi',None); fp(.67,.755,-.6,.26,'lil',None)
    fp=lambda u,v,z,r,*a,**k: flower(u,v,ZB+z,r*(2.15 if wide else 1.85),*a,**k)
    if NI: pass
    elif wide: fp(.075,.30,-.9,.80,'whi','x1',.04,.24); fp(.205,.41,-1.2,.66,'pink','c6',-.03,.14); fp(.665,.42,-1.3,.60,'yel','c7',.03,-.1); fp(.965,.40,-.9,.68,'coral','a1',-.05,-.3); fp(.30,.51,-.8,.34,'yel',None); fp(.40,.485,-1.8,.36,'coral',None); fp(.50,.51,-1.,.30,'lil',None); fp(.012,.50,-.7,.38,'lil',None,.05); fp(.58,.50,-2.2,.34,'whi',None)
    else: fp(.20,.50,-1.2,.72,'pink','c6',.04,.2); fp(.52,.575,-1.4,.60,'yel','c7',.0,0); fp(.36,.645,-.9,.30,'whi',None); fp(.05,.64,-.8,.32,'lil',None,.05); fp(.66,.65,-1.2,.28,'coral',None)
elif MODE=='garden':
    FA=['f_apurv','f_drishti','f_manas','f_shah','f_shruti','f_misal']; CO=['yel','coral','lil','whi','pink','yel']
    if wide:
        for i_,(u,v,f_) in enumerate(zip(FA,(.56,.49,.57,.49,.57,.50),range(6))): flower(.085+.166*i_,v,(.4 if i_%2==0 else -.1),.76,CO[i_],u,[.04,.0,-.02,.02,.0,-.04][i_],.24-.096*i_)
        for i_ in range(7): flower([.17,.335,.50,.665,.83,.005,.995][i_],.80+.03*(i_%2),1.0,.32,['pink','whi','coral','lil','whi','pink','lil'][i_])
    else:
        for i_,(u,v) in enumerate(((.2,.44),(.72,.41),(.44,.53),(.86,.56),(.18,.63),(.62,.67))): flower(u,v,[-.8,-1,.0,-.2,.6,.9][i_],.60,CO[i_],FA[i_],0,.2-.4*u)
elif MODE=='dawn':
    if wide: flower(.10,.80,-.8,.42,'whi',None,.03,.1); flower(.045,.86,1.,.50,'lil',None,.05,.2); flower(.215,.865,1.,.46,'pink',None,-.03,.1); flower(.36,.83,-1.,.36,'lil',None); flower(.47,.89,1.2,.36,'whi',None); flower(.965,.84,1.,.54,'whi',None,-.05,-.2); flower(.845,.875,.8,.42,'yel',None); flower(.73,.83,-1.4,.34,'pink',None); flower(.60,.86,.2,.32,'coral',None)
    else: flower(.14,.82,.4,.40,'lil',None,.05,.2); flower(.85,.81,.4,.46,'whi',None,-.05,-.2); flower(.5,.87,.8,.32,'pink',None); flower(.32,.80,-2,.26,'yel',None); flower(.68,.80,-2,.26,'coral',None)
# ---------- ground, tufts, cotton clouds, a painted wall
n=260; bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=n,y_segments=n,size=1); 
def gh(x,z): return (-1.7*min(1,max(0,(z+.75-ZB+.45*noise.noise((x*.55,0,7)))/1.6))**1.5 if PO else 0)+.16*noise.noise((x*.5,z*.5,3))+.05*noise.noise((x*2,z*2,1))-.05
for v in bm.verts: x,z=v.co.x*14,v.co.y*11-4.5; v.co=(x,gh(x,z),z)
me=bpy.data.meshes.new('gr'); bm.to_mesh(me); bm.free(); link(bpy.data.objects.new('gr',me),'g2')
def tuft(mats,seed,blades=11,h=.62):
    r_=random.Random(seed); VV=[];FF=[];MI=[]
    for b in range(blades):
        a=r_.uniform(0,6.28); d=r_.random()**.6*.20; lean=r_.uniform(.05,.42); la=r_.uniform(0,6.28); H=h*r_.uniform(.55,1.15); w=r_.uniform(.022,.040); B=len(VV); S_,K=9,8; ca,sa=math.cos(la+1.57),math.sin(la+1.57)
        for i in range(S_):
            t=i/(S_-1); cx=math.cos(a)*d+math.cos(la)*lean*H*t*t; cz=math.sin(a)*d+math.sin(la)*lean*H*t*t; cy=H*t*(1-.22*lean*t); ww=w*(1-t**2.6)*(.75+.5*math.sin(min(1,t*1.5)*1.57))+.002
            for j in range(K): q=j/K*6.283; p,o=math.cos(q)*ww,math.sin(q)*ww*.42; VV.append((cx+ca*p+math.cos(la)*o,cy,cz+sa*p+math.sin(la)*o))
        for i in range(S_-1):
            for j in range(K): FF.append((B+i*K+j,B+i*K+(j+1)%K,B+(i+1)*K+(j+1)%K,B+(i+1)*K+j)); MI.append(b%len(mats))
    me=bpy.data.meshes.new('tuft'); me.from_pydata(VV,[],FF); [me.materials.append(M[m]) for m in mats]; me.polygons.foreach_set('material_index',MI); me.polygons.foreach_set('use_smooth',[True]*len(FF)); me.update(); return bpy.data.objects.new('tuft',me)
def plant(objs,N,x0,x1,z0,z1,s0,s1,pw=1.,seed=1):
    rr=np.random.RandomState(seed)
    for k,o in enumerate(objs):
        m=N//len(objs); x=x0+(x1-x0)*rr.rand(m); z=z0+(z1-z0)*rr.rand(m)**pw; s=s0+(s1-s0)*rr.rand(m); q=rr.rand(m)*6.283; VV=[]
        for i in range(m): c=Vector((x[i],gh(x[i],z[i]),z[i])); a=Vector((math.cos(q[i]),rr.uniform(-.10,.10),math.sin(q[i])))*s[i]/2; b=Vector((math.sin(q[i]),rr.uniform(-.10,.10),-math.cos(q[i])))*s[i]/2; VV+=[c-a-b,c+a-b,c+a+b,c-a+b]
        e=bpy.data.objects.new('em',quads('em',np.array(VV),np.arange(len(VV)).reshape(-1,4),False)); C.objects.link(e); e.instance_type='FACES'; e.use_instance_faces_scale=True; e.show_instancer_for_render=False; C.objects.link(o); o.parent=e; o.rotation_euler=(math.pi/2,0,0)
def quads(name,V,F,smooth=True): # (again: the first copy lives in the part of farm.py that is not loaded)
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32)); me.update(); return me
hw=LENSW*.62
if PO: hw=LENSW*.95; plant([tuft(['g0','g1','g2'],i) for i in range(5)],3800,-hw,hw,ZB+.05,ZB-2.4,1.1,2.1,seed=2); plant([tuft(['g0','g2','g1'],i+9,9) for i in range(4)],2600,-hw*1.2,hw*1.2,ZB-2.4,-11,1.3,2.1,seed=3)
else:
    plant([tuft(['g0','g1','g2'],i) for i in range(5)],2600,-hw,hw,3.6,-1.5,.85,1.5,seed=2); plant([tuft(['g0','g2','g1'],i+9,9) for i in range(4)],3400,-hw*1.6,hw*1.6,-1.5,-9,.9,1.6,seed=3)
    plant([tuft(['g1','g0'],i+20,8,.9) for i in range(3)],60,-hw*.6,hw*.6,6.6,4.8,.8,1.2,seed=4) # out of focus, right by the lens
for i in range(150): # little buds everywhere
    x,z=R.uniform(-hw*1.5,hw*1.5),R.uniform(-10,ZB-.6 if PO else 1.5); ball(R.choice(['yel','pink','coral','lil','whi','whi']),(x,gh(x,z)+R.uniform(.45,.85),z),R.uniform(.05,.10),(1,.8,1),.2,sub=3)
for x,y,z,s,m in ((-7,-3.0,-12,5.6,'hill'),(3.5,-3.6,-13,6.0,'hill2'),(11,-3.0,-11.5,5.4,'hill')): ball(m,(x,y,z),s,(1.35,1,.7),.06,sub=6)
def cloud(u,v,z,s):
    c=at(u,v,z); 
    for i in range(15): t=i/14*2-1; q=s*(.62-.30*t*t)*R.uniform(.75,1.15); ball('cot',c+Vector((t*s*1.55,abs(R.gauss(0,.16))*s+(q-s*.5)*.55,R.uniform(-.25,.25)*s)),q,(1.05,.85,.8),.30,sub=5)
    tube('band',[c+Vector((0,.4*s,0)),c+Vector((0,14,0))],.012)
CL=(((.08,.40,-11,1.2),(.42,.52,-13,1.0),(.93,.30,-12,1.),(.62,.44,-14,.8)) if wide else ((.1,.42,-11,.9),(.9,.52,-13,.9)),((.17,.13,-11,1.7),(.36,.33,-13,1.3),(.57,.30,-14,1.1)) if wide else ((.16,.32,-12,1.5),(.62,.42,-14,1.3)))
for a in (((.985,.10,-11,1.0),(.02,.60,-12,.8)) if wide else ((.95,.05,-11,.6),)) if MODE=='gold' else () if NI else CL[MODE=='pond'] if MODE in('pond','dawn') else (((.30,.075,-11,1.15),(.70,.055,-12,.95),(1.0,.33,-13,1.25),(.0,.36,-13,1.1),(.52,.40,-14,.8)) if wide else ((.25,.055,-11,.9),(.88,.09,-12,.9),(.5,.29,-13,.9))): cloud(*a)
m,T,b=nodes('wall'); g_=T.nodes.new('ShaderNodeNewGeometry'); sp=T.nodes.new('ShaderNodeSeparateXYZ'); T.links.new(g_.outputs['Position'],sp.inputs[0]); mr=T.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=0; mr.inputs['From Max'].default_value=9; nn=noise_tex(T,.7,6,.6); mp=T.nodes.new('ShaderNodeMath'); mp.operation='MULTIPLY_ADD'; mp.inputs[1].default_value=2.2; T.links.new(nn.outputs[0],mp.inputs[0]); T.links.new(sp.outputs['Y'],mp.inputs[2]); T.links.new(mp.outputs[0],mr.inputs[0]); r_=ramp(T,mr.outputs[0],dict(gold=[(1.,.30,.05),(1.,.50,.05),(1.,.58,.07),(1.,.42,.06)],dawn=[(1.,.62,.36),(.92,.46,.42),(.55,.36,.66),(.27,.24,.62)],night=[(.10,.12,.42),(.030,.045,.26),(.014,.020,.15),(.012,.014,.12)]).get(MODE,[(.62,.60,.42),(.17,.43,.72),(.030,.165,.56),(.012,.075,.37)]),.05,1.); T.links.new(r_.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.7; bump(T,b,nn.outputs[0],.4,.1); M['wall']=m
bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=2,y_segments=2,size=30); me=bpy.data.meshes.new('w'); bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new('w',me),'wall'); o.location=(0,4,-17)
# ---------- what only this set has
SPOTS={}
if MODE=='gold':
    M['suny']=clay('suny',(1.,.44,.02),.42,.35,.5,.1); b_=M['suny'].node_tree.nodes['Principled BSDF']; b_.inputs['Emission Color'].default_value=(1,.50,.06,1); b_.inputs['Emission Strength'].default_value=.22
    c=at(.805 if wide else .74,.735 if wide else .765,-6.2); e=empty(c,(-.04,-.16 if wide else -.1,.06),1.28 if wide else .80); ball('suny',(0,0,0),1,(1,1,.42),.05,parent=e,sub=6)
    for i in range(17): q=i/17*6.283; o=link(petal(.72 if i%2 else .52,.20,.05,i),'suny',e); o.location=(math.sin(q)*.96,math.cos(q)*.96,-.05); o.rotation_euler=(0,0,-q)
    eyes(e,0,.16,.36,.17,(-.5,.1),.24,'suny',1.05,live=0); tube('black',[Vector((-.26,-.20,.41)),Vector((-.05,-.36,.43)),Vector((.26,-.17,.41))],.030,e); [ball('coral',(sx*.50,-.14,.34),.12,(1,.8,.3),0,parent=e) for sx in(-1,1)]; tube('band',[c+Vector((0,1,0)),c+Vector((0,14,0))],.012); SPOTS['sun']=c
if PO:
    m,T,b=nodes('water'); b.inputs['Base Color'].default_value=(.004,.055,.062,1); b.inputs['Roughness'].default_value=.05; b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.02; b.inputs['IOR'].default_value=1.5; n1=noise_tex(T,.9,3); n2=noise_tex(T,3.2,3); bb=bump(T,b,n1.outputs[0],.25,.12); bump(T,b,n2.outputs[0],.07,.05,bb); M['water']=m
    bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=2,y_segments=2,size=14); me=bpy.data.meshes.new('wa'); bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new('wa',me),'water'); o.rotation_euler=(-math.pi/2,0,0); WY=-.42; o.location=(0,WY,8.2)
    if not NI:
        tk=1.75 if wide else 1.45; zt=ZB-1.5; tx=at(.835 if wide else .84,.5,zt).x; top=at(.8,.04,zt).y; tube('bark',[Vector((tx-.1,-.8,zt)),Vector((tx+.02,.6,zt-.05)),Vector((tx-.05,top*.4,zt)),Vector((tx+.2,top*.75,zt-.1)),Vector((tx+.05,top+1,zt-.2))],lambda k:.58*tk*(1.45-1.1*min(1,k*3) if k<.33 else .95),wob=.16,res=16)
        for i in range(7): q=i*.9+.3; tube('bark',[Vector((tx,.7,zt)),Vector((tx+math.cos(q)*.8*tk,.05,zt+.1+math.sin(q)*.45*tk)),Vector((tx+math.cos(q)*1.4*tk,-.3,zt+.15+math.sin(q)*.7*tk))],lambda k:.25*tk*(1-.7*k),wob=.3)
        for i in range(30 if wide else 22): q=R.random()*6.28; d=R.random()**.5*(2.3 if wide else 1.5)*tk; ball(['leaf','hill','stem'][i%3],(tx+math.cos(q)*d,top+R.uniform(-.75,.8)*tk-.06*d*d,zt-.4+math.sin(q)*1.2*tk),R.uniform(.5,.95)*tk,(1,.85,1),.30,(0,0,R.random()*3))
        for k_i,(dx,yy,s_) in enumerate(((-1.0,.46,.66),(-.62,1.62,.58))): ant(tx+(dx+.10)*tk,-yy*tk,s_*tk,-1,.12 if k_i==0 else -.10,zt-.55*tk,(.2,.0),None,1+k_i)
    else:
        for ax_,s_,f_ in (((-4.6,.95,1),(4.2,.9,-1)) if wide else ((-.2,.8,1),)): ant(ax_,-(gh(ax_,ZB-.2)+.62*s_),s_,f_,.02,ZB-.75*s_,(.3,.1),2 if f_>0 else None,1)
    def duck(x,z,s,face):
        e=empty((x,WY+.20*s,z),(0,face,.03),s); ball('whi',(0,.10,0),.52,(1.25,.72,.80),.04,parent=e); ball('whi',(-.60,.34,0),.22,(1.1,.8,.6),.05,(0,0,.6),e); ball('whi',(.42,.72,0),.33,(1,1,.95),.03,parent=e); ball('yel',(.76,.66,0),.17,(1.25,.42,1.05),.05,parent=e); ball('whi',(-.05,.20,.36),.30,(1.25,.62,.35),.05,(0,0,.15),e)
        h=empty((.42,.74,0),(0,.75,0)); h.parent=e; eyes(h,0,.06,.27,.085,(0,-.6),.95 if NI else .2,'whi',1.25,live=None if NI else 50+len(EYES)); return e
    DK=((-2.7,.9,1.0,-.30),(-.5,2.2,.86,-.05),(1.9,-.9,.62,2.99)) if wide else ((-1.2,.6,.95,-.25),(.75,2.4,.80,2.9)); [duck(*d_) for d_ in DK]
    for i in range(26): # lily pads, a notch cut out of each
        x,z=R.uniform(-hw*.62,hw*.62),R.uniform(-3.6,5); 
        if any(math.hypot(x-d_[0],z-d_[1])<1.6 for d_ in DK): continue
        r=R.uniform(.34,.68); N=40; a0=R.random()*6.28; pts=[(0,0,0)]+[(math.cos(a0+.22+j/N*5.85)*r*(1+.03*math.sin(j*1.3)),.028*r*4*(j%2*.15+.5)*0+.02,math.sin(a0+.22+j/N*5.85)*r) for j in range(N+1)]; me=bpy.data.meshes.new('pad'); me.from_pydata(pts,[],[(0,j+2,j+1) for j in range(N)]); me.update(); o=link(bpy.data.objects.new('pad',me),R.choice(['leaf','stem','leaf'])); o.location=(x,WY+.035,z); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.045; q=o.modifiers.new('b','BEVEL'); q.width=.012; q.segments=2
        if i%4==1:
            for ring in(0,1):
                for j in range(9): p_=link(petal(r*.62*(1-.2*ring),r*.17,.3*r,j+i),R.choice(['whi','pink'] if i%8==1 else ['whi'])); a_=j/9*6.283+ring*.35; p_.location=(x+math.sin(a_)*.05*r,WY+.07,z+math.cos(a_)*.05*r); p_.rotation_euler=(.95-.45*ring,0,0); p_.rotation_mode='YXZ'; p_.rotation_euler=(.95-.45*ring,a_,0)
            ball('core',(x,WY+.13,z),r*.16,rough=.2,sub=3)
# ---------- light
vl=S.view_layers[0]; S.render.engine='CYCLES'
for n in('lamp','work'): vl.lightgroups.add(name=n)
def area(loc,to,e,c,size,grp='lamp'):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.color=c; l.shape='DISK'; l.size=size; o=bpy.data.objects.new('l',l); o.location=loc; C.objects.link(o); o.lightgroup=grp; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
k_=1 if wide else .8
flag=plain('flag',(.004,.004,.004),.9); M['flag']=flag; bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=1); me=bpy.data.meshes.new('f'); bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new('f',me),'flag'); o.location=(-1.2,6.6 if MODE=='hero' else 60,6.6); o.scale=(4.6,1.7,1); o.rotation_euler=(1.25,0,0); o.visible_camera=False  # a black card that keeps the key off the front grass, where the words go
if NI:
    area((-2,16,-8),(0,0,-3),1500,(.42,.58,1),3.5); area((7,12,8),(0,2,-5),700,(.34,.48,1),4); area((0,12,-9),(0,6,-17),260,(.55,.66,1),7)
    for h,r in LAN:
        l=bpy.data.lights.new('l','POINT'); l.energy=95*r*r/2; l.color=(1,.66,.32); l.shadow_soft_size=.35*r; o=bpy.data.objects.new('l',l); o.location=h+Vector((0,.1*r,r*1.05)); C.objects.link(o); o.lightgroup='work'; o.visible_camera=False
    for e,he,s_,f_ in LAMPS:
        bpy.context.view_layer.update(); mw=he.matrix_world; p0=mw@Vector((0,.26,.80)); l=bpy.data.lights.new('l','SPOT'); l.energy=900*s_*s_; l.color=(1,.80,.5); l.shadow_soft_size=.05; l.spot_size=1.; l.spot_blend=.9; o=bpy.data.objects.new('l',l); o.location=p0; o.rotation_euler=((mw@Vector((.2,-1.,3.)))-p0).to_track_quat('-Z','Y').to_euler(); C.objects.link(o); o.lightgroup='work'
    st_=plain('star',(1,.93,.8),.5,0,0,9); M['star']=st_
    for i in range(120): ball('star',at(R.random()*1.3-.15,R.random()*.62-.05,-16.4),R.uniform(.010,.026)*(1 if R.random()<.93 else 1.8),rough=0,sub=2)
elif PO:
    area((8,13,7),(0,1.5,-5),4600,(1,.80,.55),3.4); area((-12,8,4),(0,2,-5),620,(.62,.76,1),5); area((9,10,-13),(0,1,-5),2600,(1,.70,.36),3,'work'); area((0,14,-9),(0,5,-17),1500,(1,.93,.82),7); area((-9,5,-10),(-4,4,-17),500,(1,.72,.42),3)
elif MODE in('hero','garden'):
    area((5.5*k_,8.5,6.5),(0,2.6,-.5),1500,(1,.80,.55),2.2); area((-7*k_,5,5),(0,2.4,0),170,(.62,.76,1),3.5); area((7,7.5,-7),(0,2,0),1500,(1,.70,.36),2.4,'work')      # big warm key, a cool side, a low sun from behind
    area((0,12,-9),(0,4,-17),900,(1,.93,.82),6); area((9,5,-10),(3,4,-17),420,(1,.72,.42),3)                                                                          # the painted wall, brighter where the sun would be
elif MODE=='gold':
    area((-5,8,6.5),(0,1.5,0),820,(1,.66,.36),2.4); area((6,5,5),(0,1.,0),160,(1,.50,.34),3); sx=SPOTS['sun']; area((sx.x,sx.y+.5,-4.5),(sx.x-1.5,.3,3),800,(1,.55,.18),2.2,'work'); area((sx.x-1,sx.y+4.6,-1.5),sx,75,(1,.78,.45),1.4)
    area((0,10,-8),(0,4.5,-17),2300,(1,.84,.60),6); area((sx.x,2,-10),(sx.x,3,-17),380,(1,.72,.34),3)
elif MODE=='dawn':
    area((-6,8,6),(0,1.5,0),900,(1,.76,.62),2.4); area((6,5,5),(0,1,0),240,(.66,.66,1),3.4); area((-6,5,-6),(0,.5,1),1100,(1,.62,.42),2.4,'work'); area((0,11,-8),(0,5,-17),1100,(1,.86,.84),6); area((-7,2,-10),(-6,2,-17),700,(1,.66,.42),3)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.30,.42,.62,1); w.node_tree.nodes['Background'].inputs[1].default_value=.028 if NI else .10; w.lightgroup='lamp'
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); C.objects.link(co); S.camera=co; co.location=(0,CY,CD); cam.sensor_fit='HORIZONTAL'; cam.sensor_width=36; cam.lens=36*CD/LENSW; cam.shift_y=(HOR-.5)*ASP; cam.dof.use_dof=True; cam.dof.focus_distance=CD-.35 if not PO else CD+3.6; cam.dof.aperture_fstop=cam.lens/1000/(2*(.085 if not PO else .10))
S.render.resolution_x=PX_; S.render.resolution_y=round(PX_*ASP); S.cycles.samples=SPP_; S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.cycles.sample_clamp_indirect=4; S.cycles.adaptive_threshold=.03; vl.cycles.denoising_store_passes=True
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.0
D='../set/'
if LAY_:
    T=bpy.data.node_groups.new('comp','CompositorNodeTree'); S.compositing_node_group=T; rl=T.nodes.new('CompositorNodeRLayers'); go=T.nodes.new('NodeGroupOutput'); T.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); T.links.new(rl.outputs['Image'],go.inputs[0]); fo=T.nodes.new('CompositorNodeOutputFile'); fo.directory=D; fo.file_name=OUT_+'_'; fo.format.media_type='MULTI_LAYER_IMAGE'; fo.format.file_format='OPEN_EXR_MULTILAYER'; fo.format.color_depth='16'
    for n in('lamp','work'):
        d=T.nodes.new('CompositorNodeDenoise'); T.links.new(rl.outputs['Combined_'+n],d.inputs['Image']); T.links.new(rl.outputs['Denoising Normal'],d.inputs['Normal']); T.links.new(rl.outputs['Denoising Albedo'],d.inputs['Albedo']); fo.file_output_items.new('RGBA',n); T.links.new(d.outputs[0],fo.inputs[n])
from bpy_extras.object_utils import world_to_camera_view as w2c
import json; bpy.context.view_layer.update(); f=lambda v:[round(q,4) for q in (lambda c:(c.x,1-c.y))(w2c(S,co,v))]
json.dump(dict(eyes=[(lambda m:[*f(m@c),round((m.to_3x3()@Vector((0,r,0))).length/LENSW*CD/(CD-(m@c).z),5),round(math.atan2((m.to_3x3()@Vector((0,1,0))).x,(m.to_3x3()@Vector((0,1,0))).y),3),lid,live])(e.matrix_world.copy()) for e,c,r,lid,live in EYES],stems=[[*f(g),*f(h),round(r/LENSW*CD/(CD-h.z),4)] for g,h,r in STEMS],aspect=ASP),open(D+OUT_+'.json','w'))
S.render.filepath=D+OUT_; print('BUILT',flush=True); bpy.ops.render.render(write_still=True)
