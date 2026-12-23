# blender -b -P shot.py -- <state> <frame> <percent> <samples> <out.png>      the dog on nothing (alpha).   Also writes <out>-s.png: when each strand gives way (r), how freely it moves (g), how near it is (b)
import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));os.environ.setdefault('MAT','.')
from kit import *
ST,FR,PC,SPP,OUT=sys.argv[sys.argv.index('--')+1:][:5];OUT=os.path.abspath(OUT);H=os.path.dirname(os.path.abspath(__file__));b=np.load(H+'/build/body.npz');t0=time.time()
RAD=float(os.environ.get('RAD','.0065'))
# frames, all seen by the same camera: left, right, bottom, top in cm (at the depth of the head), pixels per cm.  A head and chest, E the ear, F the whole dog, B like A but coarser, W wider for the blown coat, X the eyes
X0,X1,Z0,Z1,PX={'A':(-13.5,13.5,-18.,10.5,90.),'W':(-16.,13.5,-18.,10.5,90.),'E':(-11.,0.,-8.5,4.5,160.),'F':(-13.5,13.5,-37.,10.5,46.),'B':(-13.5,13.5,-18.,10.5,60.),'X':(-4.2,4.2,-1.7,1.9,90.)}[FR];W,HH,CX,CY=round((X1-X0)*PX),round((Z1-Z0)*PX),-X0*PX,(Z1-1.2)*PX;SHUT=FR=='X'
S=reset(W,HH,int(SPP),0.);S.render.resolution_percentage=int(PC);S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA';v=S.view_settings;v.view_transform='Khronos PBR Neutral';v.look='None'
c=S.cycles;c.max_bounces=10;c.diffuse_bounces=4;c.glossy_bounces=4;c.transmission_bounces=9;c.transparent_max_bounces=8;c.sample_clamp_indirect=6;c.adaptive_threshold=.03;S.cycles_curves.shape='RIBBONS'
# ---------- hair: white with a little pigment; half of it a plain soft scatter, which stands for the hundreds of bounces inside white fur
hm=M('hair');at=lambda n:hm.n('Attribute',2,_p={'attribute_name':n});dirt,warm,rnd=at('dirt'),at('warm'),at('rnd')
inf=hm.t.nodes.new('ShaderNodeHairInfo');ic=inf.outputs['Intercept']
WET=ST in('wet','suds','foam');WHITE,CREAM,GREY=((.56,.485,.39,1),(.50,.40,.29,1),(.42,.35,.27,1)) if WET else {'short':((.74,.52,.33,1),(.60,.39,.22,1),(.46,.31,.21,1)),'long':((.85,.67,.47,1),(.70,.50,.32,1),(.55,.41,.29,1))}.get(ST,((.955,.905,.82,1),(.87,.735,.56,1),(.66,.575,.455,1)))
col=hm.mix(warm,WHITE,CREAM);col=hm.mix(dirt,col,GREY);col=hm.mix(hm.math('MULTIPLY',at('mat'),.8),col,(.56,.47,.35,1))
col=hm.mix(hm.ramp(ic,.0,.5,.45 if WET else .24,0.),col,hm.mix(.55,col,(.42,.31,.22,1)))                                    # deeper and warmer towards the skin
col=hm.n('HueSaturation',Color=col,Hue=.5,Saturation=1.,Value=hm.ramp(rnd,0,1,.90,1.06),Fac=1.)
h=hm.t.nodes.new('ShaderNodeBsdfHairPrincipled');h.model='CHIANG';h.parametrization='COLOR'
for k,q in dict(Color=col,Roughness=.20 if WET else .38,Radial_Roughness=.35 if WET else .60,Coat=.3 if WET else 0.,IOR=1.55,Offset=.035,Random_Roughness=.2,Random=rnd).items():hm.put(h.inputs[k.replace('_',' ')],q)
df=hm.t.nodes.new('ShaderNodeBsdfDiffuse');hm.put(df.inputs[0],col);mx=hm.t.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.15 if WET else .42;hm.t.links.new(h.outputs[0],mx.inputs[1]);hm.t.links.new(df.outputs[0],mx.inputs[2]);hm.t.links.new(mx.outputs[0],hm.t.nodes['Material Output'].inputs[0])
D=np.load(H+f'/build/hair-{'shut' if SHUT and ST!='before' else 'wet' if WET else ST}.npz');LD=dict(np.load(H+'/build/lid.npz')) if SHUT else None
if SHUT and ST=='before':LD['dirt']=np.where(LD['mat']>0,LD['dirt'],.06+.34*LD['rnd'])                    # as dull as the coat round it
D={k:np.concatenate([D[k],LD[k]]) if SHUT else D[k] for k in('P','dirt','warm','rnd','sv','len','mat','rf')};P=D['P'];n,m=P.shape[:2];hc=bpy.data.hair_curves.new('coat');hc.add_curves([m]*n);hc.position_data.foreach_set('vector',P.ravel())
tp=np.linspace(0,1,m);rad=RAD*(1-.62*tp**2.2)*(.75+.5*D['rnd'])[:,None]*D['rf'][:,None]*np.ones((n,m));a=hc.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',rad.astype(np.float32).ravel())
for k in('dirt','warm','rnd','sv','len','mat'):a=hc.attributes.new(k,'FLOAT','CURVE');a.data.foreach_set('value',D[k].astype(np.float32))
hc.materials.append(hm.m);os.environ.get('BARE') or S.collection.objects.link(bpy.data.objects.new('coat',hc))
# ---------- skin: pink grey under the coat, black where a dog is black (rims, lips, round the nose)
sk=M('skin');g=sk.mix(at('k') if 0 else sk.n('Attribute',2,_p={'attribute_name':'k'}),(.33,.27,.235,1) if WET else (.40,.33,.26,1) if ST=='before' else (.42,.29,.20,1) if ST=='short' else (.50,.36,.25,1) if ST=='long' else (.76,.69,.59,1),(.018,.014,.014,1));sk.set(Base_Color=g,Roughness=sk.ramp(sk.n('Attribute',2,_p={'attribute_name':'k'}),0,1,.7,.55),Specular_IOR_Level=.18)
HR,HC=b['HR'],b['HC']
def skin(nm,V,T):
    o=mesh(nm,V,T,sk);p=(V-HC)@HR;q=np.abs(p);e=np.sqrt(((q[:,0]-b['EYE'][0])/.88)**2+((p[:,2]-b['EYE'][2]+.02)/.62)**2);lip=np.exp(-((p[:,2]+3.08-.040*np.minimum(q[:,0],2.3)**2)/.105)**2)*(p[:,1]<-4.2)*(.86-.76*np.clip((q[:,0]-.5)/1.2,0,1));ns=np.exp(-((np.linalg.norm(p-b['NOSE'],axis=1)-.9)/.35).clip(0)**2)
    ph=np.exp(-(p[:,0]/.45)**4)*(p[:,1]<-6.)*(p[:,2]<-1.2)*(p[:,2]>-3.05);ew_=.25 if SHUT else 1.;k=np.maximum.reduce([ph,.62*ew_*np.clip((2.0-e)/.9,0,1)*(p[:,1]<-2.),ew_*np.clip((1.16-e)/.20,0,1)*(p[:,1]<-2.),lip,ns]).astype(np.float32);a=o.data.attributes.new('k','FLOAT','POINT');a.data.foreach_set('value',k);return o
skin('head',b['hP'],b['hT']);skin('body',b['bP'],b['bT'])
root=empty('h',tuple(map(float,HC)));root.rotation_euler=Matrix(HR.tolist()).to_euler()
# nose: fine leather, wet only here and there
nm=M('nose');co=nm.co();ve=nm.n('TexVoronoi',0,_p={'feature':'DISTANCE_TO_EDGE'},Vector=nm.mp(co,(1,1,1)),Scale=15.,Randomness=.95);pe=nm.ramp(ve,0.,.16);wt=nm.ramp(nm.noise(co,1.6,3,.6),.46,.62)
nm.set(Base_Color=nm.mix(pe,(.004,.0035,.004,1),(.020,.017,.018,1)),Roughness=nm.math('ADD',nm.ramp(wt,0,1,.50,.30),nm.math('MULTIPLY',nm.noise(co,30.,2),.10)),Coat_Weight=nm.ramp(wt,0,1,.0,.35),Coat_Roughness=.24,Normal=nm.bump(nm.math('ADD',nm.math('MULTIPLY',pe,.7),nm.math('MULTIPLY',nm.noise(co,42.,3),.3)),.26,.030),Specular_IOR_Level=.40)
NO=o=mesh('nose',b['noseP']*.88,b['noseT'],nm,par=root);o.location=tuple(map(float,b['NOSE']))
# eyes: dark brown, a black pupil that is hardly to be seen, one window in them
lm=M('lid');lm.set(Base_Color=(.010,.008,.008,1),Roughness=.30,Coat_Weight=.5,Coat_Roughness=.12,Normal=lm.bump(lm.noise(lm.co(),9.,4),.25,.02))
em=M('eye');X,Y,Z=xyz(em);r=((X*X+Z*Z).f('POWER',.5)/float(b['ER']));no=E(em,em.noise(em.co(),7.,4,.6));iris=em.mix((r+no*.10).ss(.36,.80).o,(.052,.022,.010,1),(.020,.009,.005,1));em.set(Base_Color=em.mix(r.ss(.42,.52).o,(.0015,.0012,.0012,1),iris),Roughness=.12,Specular_IOR_Level=.5,Coat_Weight=1.,Coat_Roughness=.015,Coat_IOR=1.38)
EO=[];lk=M('shut');lk.set(Base_Color=lk.mix(lk.ramp(lk.n('Attribute',2,_p={'attribute_name':'ln'}),.7,1.5),(.034,.024,.020,1),(.90,.84,.74,1)),Roughness=.7)
for s in(1,-1):
    V,T=(LD['gP'],LD['gT'][:,::-1]) if SHUT else (b['lidP'],b['lidT']);V=V.copy();V[:,0]*=s;o=mesh('lid',V,T if s>0 else T[:,::-1],lk if SHUT else lm,par=root)
    if SHUT:a=o.data.attributes.new('ln','FLOAT','POINT');a.data.foreach_set('value',LD['ln'])
    at_=(s*float(b['EYE'][0]),float(b['EYE'][1]),float(b['EYE'][2]))
    if not SHUT:o.location=at_;o.rotation_euler=(0,0,s*float(b['EZ']))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=48,radius=float(b['ER']));q=bpy.context.object;q.parent=root;q.location=at_;q.rotation_euler=(-.03,0,-.02);q.data.materials.append(em.m);bpy.ops.object.shade_smooth();q.hide_render=SHUT;EO+=[q,o]
# ---------- the blue paper behind, and light like in a small photo room
bg=M('paper');wn=bg.t.nodes.new('ShaderNodeTexCoord').outputs['Window'];wx,wy,_=xyz(bg,wn);cx=(1.02 if FR=='m' else .56);rr=(((wx-.42)*1.1)*((wx-.42)*1.1)+((wy-.40)*(wy-.40))).f('POWER',.5);e_=bg.t.nodes.new('ShaderNodeEmission');bg.put(e_.inputs[0],bg.mix((rr+E(bg,bg.noise(wn,2.2,3,.5))*.10).ss(.05,.95).o,(.545,.640,.905,1),(.375,.468,.775,1)));bg.t.links.new(e_.outputs[0],bg.t.nodes['Material Output'].inputs[0]);bg.m.cycles.emission_sampling='NONE'
pl=mesh('paper',[(-150,60,-120),(150,60,-120),(150,60,120),(-150,60,120)],[[0,1,2,3]],bg,smooth=False);pl.visible_camera=False
S.world=bpy.data.worlds.new('w');S.world.use_nodes=True;B=S.world.node_tree.nodes['Background'];B.inputs[0].default_value=(.55,.64,.88,1);B.inputs[1].default_value=.55;S.world.cycles_visibility.glossy=False
key=soft((-48,-52,34),(0,0,-2),46,46,76000,(1,.955,.89),name='key');rim=soft((44,34,34),(0,0,0),26,52,74000,(1,.93,.84),name='rim');fill=soft((52,-60,4),(0,0,-4),60,60,28000,(.86,.92,1),name='fill')
win=soft((-17,-72,17),(0,-3,0),32,42,74000,(1,.98,.95),name='window');low=soft((12,-60,-34),(0,-3,0),38,12,3600,(.95,.97,1),name='low')
chest=soft((-22,-76,-20),(0,0,-15),56,46,84000,(1,.965,.91),name='chest')
def pane(l):
    # rounded corners and a fade: a window in the eye, not a white square
    l=l.data;l.use_nodes=True;t=l.node_tree;N=t.nodes.new;K=t.links.new;g=N('ShaderNodeNewGeometry');s=N('ShaderNodeSeparateXYZ');K(g.outputs['Parametric'],s.inputs[0])
    def mt(op,*a):
        n=N('ShaderNodeMath');n.operation=op
        for i,v in enumerate(a):
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            else:K(v,n.inputs[i])
        return n.outputs[0]
    d=mt('POWER',mt('ADD',*[mt('POWER',mt('ABSOLUTE',mt('MULTIPLY_ADD',s.outputs[i],2.,-1.)),4.) for i in(0,1)]),.25);r=N('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';K(d,r.inputs[0])
    for i,v in enumerate((1.,.30,0.,1.)):r.inputs[i+1].default_value=v
    K(mt('MULTIPLY',r.outputs[0],mt('MULTIPLY_ADD',s.outputs[1],.6,.4)),t.nodes['Emission'].inputs['Strength'])
pane(win);pane(low)
# the window is seen by eyes and nose only, the big lamps are not seen by the eyes
ce=bpy.data.collections.new('eyes');[ce.objects.link(o) for o in EO+[NO]];win.light_linking.receiver_collection=low.light_linking.receiver_collection=ce
cn=bpy.data.collections.new('noteyes');[cn.objects.link(o) for o in EO]
for l in(key,fill,chest):l.light_linking.receiver_collection=cn
cr=bpy.data.collections.new('norim');[cr.objects.link(o) for o in EO+[NO]];rim.light_linking.receiver_collection=cr
for o in cr.collection_objects:o.light_linking.link_state='EXCLUDE'
for o in cn.collection_objects:o.light_linking.link_state='EXCLUDE'
# ---------- camera: far enough to be kind to a face, shifted instead of turned
DI=92.;big=max(W,HH);cm_=cam(50,0);cm_.data.sensor_width=36;cm_.data.lens=36*DI*PX/big;look(cm_,(0,-DI,1.2),(0,0,1.2));cm_.data.shift_x=(W/2-CX)/big;cm_.data.shift_y=(CY-HH/2)/big
cm_.data.dof.use_dof=True;cm_.data.dof.focus_distance=DI-4.6;cm_.data.dof.aperture_fstop=1.6
if ST in('suds','foam'):
    # suds: white lumps, froth on them, clear bubbles with a bright rim on top
    fo=M('froth');ff=fo.t.nodes.new('ShaderNodeLayerWeight');ff.inputs[0].default_value=.5;fo.set(Base_Color=fo.mix(fo.ramp(ff.outputs['Facing'],.15,.85),(.36,.38,.41,1),(.76,.76,.76,1)),Roughness=.35,Specular_IOR_Level=.35)
    # a film: clear in the middle, bright at the rim, the lamps on it
    bm=M('bubble');t=bm.t;N=t.nodes.new;K=t.links.new;lw=N('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;fc=E(bm,lw.outputs['Facing']);tr=N('ShaderNodeBsdfTransparent');gl=N('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.17;di=N('ShaderNodeBsdfDiffuse');di.inputs[0].default_value=(.95,.96,.98,1)
    a1=N('ShaderNodeMixShader');bm.put(a1.inputs[0],(fc*fc*fc*.75+.03).o);K(tr.outputs[0],a1.inputs[1]);K(di.outputs[0],a1.inputs[2]);bm.put(gl.inputs[0],bm.mix((fc*fc*.6+.22).o,(0,0,0,1),(.95,1,1,1)));a2=N('ShaderNodeAddShader');K(a1.outputs[0],a2.inputs[0]);K(gl.outputs[0],a2.inputs[1]);K(a2.outputs[0],t.nodes['Material Output'].inputs[0]);c.transparent_max_bounces=28
    co_=M('core');co_.set(Base_Color=(.42,.44,.47,1),Roughness=.8,Specular_IOR_Level=.1);U=np.load(H+'/build/suds.npz')
    for nn,rr_,mm in(('core','coreR',co_),('froth','frothR',fo),('bub','bubR',bm)):
        pc=bpy.data.pointclouds.new(nn);pc.resize(len(U[nn]));(pc.attributes.get('position') or pc.attributes.new('position','FLOAT_VECTOR','POINT')).data.foreach_set('vector',U[nn].astype(np.float32).ravel());(pc.attributes.get('radius') or pc.attributes.new('radius','FLOAT','POINT')).data.foreach_set('value',U[rr_].astype(np.float32));pc.materials.append(mm.m);S.collection.objects.link(bpy.data.objects.new(nn,pc))
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=1);bpy.ops.object.shade_smooth();q=bpy.context.object;q.data.materials.append(bm.m);me=q.data;bpy.data.objects.remove(q)
    for p_,r_ in zip(U['film'],U['filmR']):o=bpy.data.objects.new('film',me);o.location=p_.tolist();o.scale=(float(r_),)*3;S.collection.objects.link(o)
cm=None
if ST in('done','short','long'):
    # cotton scarf in the blue of the site, hem sewn by hand
    U=np.load(H+('/build/scarf-short.npz' if ST=='short' else '/build/scarf.npz'));cm=M('scarf');o=mesh('scarf',U['P'],U['T'],cm)
    for k,q in(('su',U['uv'][:,0]),('st',U['uv'][:,1]),('ed',U['edge'])):a=o.data.attributes.new(k,'FLOAT','POINT');a.data.foreach_set('value',q.astype(np.float32))
    su,ed_=[E(cm,cm.n('Attribute',2,_p={'attribute_name':k})) for k in('su','ed')];co=cm.co();wv=E(cm,cm.noise(co,3.,4,.6));dash=((su*2.6).f('FRACT')).ss(.62,.58)*((ed_-.34).f('ABSOLUTE')).ss(.050,.030)
    # white dots, every second row moved by half
    st_=E(cm,cm.n('Attribute',2,_p={'attribute_name':'st'}))/1.3;rw=(st_.f('FLOOR')*.5).f('FRACT');da=(su/1.3+rw).f('FRACT')-.5;db=st_.f('FRACT')-.5;dash=dash+(da*da+db*db).f('POWER',.5).ss(.175,.150)*ed_.ss(.62,.74)
    cm.set(Base_Color=cm.mix(dash.o,cm.mix(wv.o,(.013,.040,.36,1),(.028,.085,.56,1)),(.78,.78,.76,1)),Roughness=.88,Specular_IOR_Level=.25,Sheen_Weight=.25,Normal=cm.bump(cm.math('ADD',cm.math('MULTIPLY',cm.noise(co,34.,2),.5),cm.math('MULTIPLY',(ed_-.34).f('ABSOLUTE').ss(.0,.10).o,1.)),.35,.03))
    q=o.modifiers.new('t','SOLIDIFY');q.thickness=.07;q.offset=-1
fl=None
if 0:fl=mesh('floor',[(-70,-60,-34.5),(70,-60,-34.5),(70,59,-34.5),(-70,59,-34.5)],[[0,1,2,3]],bg,smooth=False);fl.data.materials[0]=M('floor').m;fl.is_shadow_catcher=True;pl.hide_render=True;B.inputs[1].default_value=.8
if ST=='suds':
    for o in list(S.objects):
        if o.type in('MESH','CURVES') and o.name.split('.')[0]!='film':o.is_holdout=True
print('ready',round(time.time()-t0,1),flush=True);t0=time.time();shot(OUT);print('render s',round(time.time()-t0,1),flush=True)
# ---------- the same view once more as numbers (only the depth is used)
if FR!='A' or ST not in('before','wet','combed'):sys.exit()
def flat(m,f):
    t=m.t;e=t.nodes.new('ShaderNodeEmission');t.links.new(f(m),e.inputs[0]);t.links.new(e.outputs[0],t.nodes['Material Output'].inputs[0])
def three(m,a,b_):
    q=m.t.nodes.new('ShaderNodeCombineXYZ');y=m.t.nodes.new('ShaderNodeSeparateXYZ');m.t.links.new(m.t.nodes.new('ShaderNodeNewGeometry').outputs['Position'],y.inputs[0])
    for i,v_ in enumerate((a,b_,m.math('MULTIPLY',m.math('SUBTRACT',6.,y.outputs[1]),1/18.))):
        if isinstance(v_,float):q.inputs[i].default_value=v_
        else:m.t.links.new(v_,q.inputs[i])
    return q.outputs[0]
flat(hm,lambda m:three(m,at('sv'),m.math('MULTIPLY',m.math('MULTIPLY',ic,at('len')),1/6.)))
for m in [sk,nm,lm,lk,em]+([cm] if cm else []):flat(m,lambda m:three(m,.5,0.))
if ST in('suds','foam'):
    for m in(fo,co_):flat(m,lambda m:three(m,m.math('MULTIPLY',m.t.nodes.new('ShaderNodePointInfo').outputs['Random'],.9),0.))
    flat(bm,lambda m:three(m,.45,0.))
if fl:fl.hide_render=True
v.view_transform='Raw';v.exposure=0;v.gamma=1;c.use_denoising=False;c.samples=32
shot(OUT.replace('.png','-s.png'))
