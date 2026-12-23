# the groomer's tools on nothing (alpha), lit like the dog. 1 unit = 1 cm, seen from the front (-y), x right, z up.   blender -b -P tools.py -- <percent> <samples> <out folder> <tool> ...
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));os.environ.setdefault('MAT','.')
from kit import *
H=os.path.dirname(os.path.abspath(__file__));PC,SPP,OUT,*NAMES=sys.argv[sys.argv.index('--')+1:];OUT=os.path.abspath(OUT);PX=60
rad=math.radians;R=lambda *a:tuple(rad(v) for v in a)
def plain(name,col,ro=.5,sp=.4,fine=.0,sc=30.,coat=0.):
    m=M(name);m.set(Base_Color=(*col,1),Roughness=ro,Specular_IOR_Level=sp,Coat_Weight=coat,Coat_Roughness=.2)
    if fine:m.set(Normal=m.bump(m.noise(m.co(),sc,3,.6),fine,.01))
    return m
def turned(o,ax):o.rotation_euler=ax;return o
def smooth(z,pts):
    # half width along the length, soft between the given points
    p=np.array(pts,float);i=np.clip(np.searchsorted(p[:,0],z)-1,0,len(p)-2);t=(z-p[i,0])/(p[i+1,0]-p[i,0]);t=t*t*(3-2*t);return p[i,1]*(1-t)+p[i+1,1]*t
def ring(c,r,w,mat,par,n=72,sq=1.):t=np.arange(n+1)/n*TAU;return rail(np.stack([c[0]+r*np.cos(t),c[1]+0*t,c[2]+r*sq*np.sin(t)],1),w,mat,16,par)
def brush():
    # an oval pin brush of beech, pins away from us into the coat
    g=empty();wd=M('beech');c=wd.co();gr=wd.noise(wd.mp(c,(2.2,.35,2.2)),1.6,5,.6,.5);fi=wd.noise(wd.mp(c,(26,1.,26)),1.,2);sp_=wd.ramp(wd.noise(wd.mp(c,(15,3.,15)),1.5,1),.66,.72)
    k=wd.mix(gr,(.66,.42,.22,1),(.46,.26,.12,1));k=wd.mix(wd.math('MULTIPLY',fi,.35),k,(.34,.18,.08,1));k=wd.mix(wd.math('MULTIPLY',sp_,.35),k,(.26,.13,.06,1));wd.set(Base_Color=k,Roughness=.42,Specular_IOR_Level=.35,Coat_Weight=.25,Coat_Roughness=.3,Normal=wd.bump(fi,.08,.01))
    z=np.concatenate([4.7*np.cos(np.linspace(0,1.95,40)),np.linspace(-2.2,-13.2,50),-13.3-1.3*np.sin(np.linspace(.05,1.56,16))]);w=np.where(z>-1.7,3.1*np.sqrt(np.clip(1-(z/4.7)**2,0,1)),0);j=z<=-1.7;w[j]=smooth(-z[j],[(1.7,2.89),(5.6,1.02),(10.6,1.42),(13.2,1.24),(14.6,1.2)]);w=np.where(z<-13.3,w*np.sqrt(np.clip(1-((z+13.3)/1.31)**2,0,1)),w)
    o=extrude('board',[(a,b) for a,b in zip(w,z)]+[(-a,b) for a,b in zip(w[::-1],z[::-1])],1.35,wd,.52,g);o.rotation_euler=(rad(90),0,0)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1);p=bpy.context.object;p.scale=(2.55,1.05,4.05);p.location=(0,.62,0);p.parent=g;p.data.materials.append(plain('pad',(.018,.052,.42),.55,.3,.05).m);bpy.ops.object.shade_smooth()
    st=metal('pin',(.80,.80,.82),(.16,.24));V=[]
    for i in range(-5,6):
        for q in range(-9,10):
            x,y=i*.52+(q%2)*.26,q*.46
            if (x/2.3)**2+(y/3.75)**2<1:V.append((x,y))
    bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=.042,depth=1.9);a=bpy.context.object;a.data.materials.append(st.m);bpy.ops.object.shade_smooth();bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.085);b=bpy.context.object;b.data.materials.append(st.m);bpy.ops.object.shade_smooth()
    for x,y in V:
        h=.62+1.05*math.sqrt(max(0,1-(x/2.55)**2-(y/4.05)**2))
        for q,d in((a,.8),(b,1.75)):n=q.copy();S.collection.objects.link(n);n.parent=g;n.location=(x,h+d,y);n.rotation_euler=(rad(90),0,0)
    a.hide_render=b.hide_render=True;ring((0,-.62,-13.2),.0,.0,st,g) if 0 else None;turned(g,R(16,-38,34));return 20,20,(4.2,-4.6)
def comb():
    g=empty();m=metal('steel',(.80,.81,.83),(.17,.21),.02);bar=box('bar',(17.4,.62,.86),m,.28,5,g,(0,0,.3));x=-8.3;V=[]
    while x<8.31:V.append(x);x+=.385 if x<0 else .232
    bpy.ops.mesh.primitive_cone_add(vertices=12,radius1=.030,radius2=.098,depth=2.9);t=bpy.context.object;t.data.materials.append(m.m);bpy.ops.object.shade_smooth()
    for i,x in enumerate(V):n=t.copy();S.collection.objects.link(n);n.parent=g;n.location=(x,0,-1.4);n.scale=(1,1,1) if x<0 else (.78,.78,1)
    t.hide_render=True;turned(g,R(-38,0,0));return 19,5,(0,-.5)
def shower():
    g=empty();ch=metal('chrome',(.82,.83,.85),(.05,.12),.03);wh=plain('white',(.80,.81,.82),.30,.45,coat=.3);gr=plain('rubber',(.16,.17,.19),.6)
    lathe('bell',[(0,2.7),(.9,2.65),(1.5,2.2),(2.3,1.35),(3.7,.75),(4.35,.45),(4.45,.1),(4.42,-.05)],wh,160,par=g);lathe('band',[(4.42,.12),(4.56,.08),(4.60,-.12),(4.50,-.42),(4.2,-.5),(4.1,-.36)],ch,160,par=g);lathe('face',[(4.2,-.42),(2.,-.50),(0,-.52)],gr,120,par=g)
    n=plain('nub',(.52,.54,.57),.5)
    for k,(r,c) in enumerate(((.8,6),(1.6,12),(2.4,18),(3.2,24),(3.85,30))):
        for i in range(c):a=TAU*(i+.5*(k%2))/c;lathe('nub',[(.0,-.80),(.09,-.80),(.14,-.72),(.16,-.45)],n,12,par=g).location=(r*math.cos(a),r*math.sin(a),0)
    t=np.linspace(0,1,40);P=np.stack([.2+9.5*t**1.2,.0+3.5*t,2.4+3.0*np.sin(t*1.7)+7.5*t**2.2],1);h=rail(P,1.18,wh,40,g);rail(np.stack([np.interp(np.linspace(.62,.70,9),t,P[:,i]) for i in range(3)],1),1.24,ch,64,g)
    turned(g,R(24,-20,0));return 18,15,(4.0,3.6)
def dryer():
    g=empty();b=plain('shell',(.60,.62,.66),.62,.3,.10,60.);dk=plain('dark',(.035,.037,.042),.55,.3,.08,50.);sm=plain('seam',(.10,.10,.11),.8);ac=plain('accent',(.020,.058,.46),.45,.4)
    lathe('body',[(3.05,-7.2),(3.3,-7.0),(3.42,-6.2),(3.62,-2.2),(3.64,-2.12),(3.56,-2.08),(3.56,-1.98),(3.64,-1.94),(3.86,1.6),(4.05,4.6),(4.02,6.3),(3.8,7.1),(3.4,7.4)],b,160,'X',g)
    lathe('nozzle',[(1.9,-11.6),(2.12,-11.7),(2.24,-11.5),(2.5,-9.6),(3.12,-7.4),(3.16,-7.0),(2.9,-6.9)],dk,160,'X',g);lathe('in',[(1.9,-11.6),(2.3,-9.4),(2.7,-7.),(0.,-6.9)],dk,120,'X',g)
    for r in(.7,1.3,1.9,2.5,3.1):lathe('grill',[(r,7.3),(r+.16,7.5),(r+.32,7.3)],dk,120,'X',g)
    lathe('ring',[(3.80,7.05),(3.92,7.0),(3.96,6.6),(4.06,6.5)],ac,120,'X',g)
    z=np.linspace(0,1,60);w=smooth(z,[(0,1.95),(.16,1.52),(.6,1.46),(.92,1.56),(1.,1.25)]);d=w*.86;V=[];n=48
    for a,ww,dd in zip(z,w,d):
        for i in range(n):q=TAU*i/n;V.append((2.4+1.5*a+math.copysign(abs(math.cos(q))**.8,math.cos(q))*ww,math.copysign(abs(math.sin(q))**.8,math.sin(q))*dd,-2.4-10.2*a))
    F=grid(60,n,cv=True).tolist()+[list(range(59*n,60*n))];mesh('grip',V,F,b,par=g,sharp=1.);box('plate',(1.25,.5,3.2),dk,.2,4,g,(2.78,-1.14,-6.6),(0,rad(8.4),0))
    for zz,cc in((-5.8,ac),(-7.3,dk)):box('switch',(.70,.42,.95),cc,.16,4,g,(2.60-(zz+5.8)*.147,-1.42,zz),(rad(8),rad(8.4),0))
    t=np.linspace(0,1,24);rail(np.stack([3.95+.9*t,0*t,-12.4-4.*t],1),.42,dk,20,g);rail([(2.36+.6*a,-1.31-.02*a,-3.2-9.*a) for a in(0,.01)],.01,sm,8,g);turned(g,R(8,7,-20));return 23,23,(-1.0,-4.2)
def half(sg):
    g=empty();m=metal('steel',(.80,.81,.83),(.17,.21),.02);dk=metal('dark',(.30,.31,.33),(.2,.3));ru=plain('rubber',(.020,.058,.46),.6)
    # cutting edge almost straight, back of the blade a soft curve, then the shank swings out to the ring
    K=np.array([(-.10,9.9),(.16,9.5),(.40,7.4),(.62,4.6),(.80,2.0),(.86,.4),(.80,-.9),(.98,-2.4),(1.55,-4.1),(1.75,-4.7),(1.30,-4.9),(.72,-3.9),(.30,-2.5),(-.10,-1.2),(-.46,-.5),(-.52,.3),(-.36,1.2),(-.22,3.0),(-.15,6.0)]);n_=len(K);P=[]
    for i in range(n_):
        a,b,c_,d=K[i-1],K[i],K[(i+1)%n_],K[(i+2)%n_]
        for t in np.arange(8)/8:P.append(.5*((2*b)+(c_-a)*t+(2*a-5*b+4*c_-d)*t*t+(3*b-a-3*c_+d)*t**3))
    P=np.array(P);P[:,0]*=sg
    o=extrude('blade',[tuple(p) for p in(P if sg<0 else P[::-1])],.26,m,.07,g);o.rotation_euler=(rad(90),0,0);o.location=(0,.14*sg,0);c=(2.35*sg,.14*sg,-6.0);ring(c,1.62,.27,m,g,96,1.18);ring(c,1.36,.13,ru,g,96,1.20)
    if sg>0:t=np.linspace(0,1,24);rail(np.stack([3.3+1.7*np.sin(t*1.7),.14+0*t,-7.2-2.6*t],1),.21,m,20,g)
    if sg<0:lathe('screw',[(0,-.42),(.30,-.42),(.40,-.34),(.42,-.1)],dk,48,'Y',g).location=(0,0,.0);box('slot',(.52,.06,.08),plain('sl',(.02,.02,.02),.8),.02,2,g,(0,-.42,0),(0,.5,0))
    turned(g,R(0,0,-8));return 12,21,(0,-.4)
def tuft():
    # what falls: three little locks
    hm=M('hair');inf=hm.t.nodes.new('ShaderNodeHairInfo');h=hm.t.nodes.new('ShaderNodeBsdfHairPrincipled');h.model='CHIANG';h.parametrization='COLOR';hm.put(h.inputs['Color'],hm.mix(inf.outputs['Random'],(.955,.905,.82,1),(.87,.735,.56,1)));h.inputs['Roughness'].default_value=.38;hm.t.links.new(h.outputs[0],hm.t.nodes['Material Output'].inputs[0])
    g=np.random.RandomState(4);n,m=170,12;P=[]
    for k in range(3):
        t=np.linspace(0,1,m);a0,b0=(1.2,-1.6,2.3)[k],(.3,.9,-.6)[k];c=np.stack([np.sin(a0*t)*1.5/abs(a0)*1.2,.3*np.sin(b0*t),(1-np.cos(a0*t))*1.0+t*.5],1);c-=c.mean(0)
        o=g.randn(n,3)*A3((.16,.12,.16));e=(1-.62*t[None,:,None]**1.2);L=.75+.35*g.rand(n);P.append(c[None]*L[:,None,None]+o[:,None]*e+np.cumsum(g.randn(n,m,3)*.018,1)+np.array([(k-1)*4.2,0,0]))
    P=np.concatenate(P).astype(np.float32);hc=bpy.data.hair_curves.new('t');hc.add_curves([m]*len(P));hc.position_data.foreach_set('vector',P.ravel());a=hc.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',(.011*(1-.6*np.linspace(0,1,m)**2)*np.ones((len(P),m))).astype(np.float32).ravel());hc.materials.append(hm.m);S.collection.objects.link(bpy.data.objects.new('t',hc));return 12.6,4.2,(0,0)
A3=lambda a:np.array(a,float)
for nm in NAMES:
    S=reset(100,100,int(SPP),0.);S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA';v=S.view_settings;v.view_transform='Khronos PBR Neutral';v.look='None';S.cycles_curves.shape='RIBBONS'
    w,h,(cx,cz)={'brush':brush,'comb':comb,'shower':shower,'dryer':dryer,'scA':lambda:half(-1),'scB':lambda:half(1),'tuft':tuft}[nm]()
    S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=round(w*PX),round(h*PX),int(PC)
    S.world=bpy.data.worlds.new('w');S.world.use_nodes=True;B=S.world.node_tree.nodes['Background'];B.inputs[0].default_value=(.55,.64,.88,1);B.inputs[1].default_value=.50
    soft((-48,-52,34),(0,0,0),40,40,52000,(1,.955,.89),grad=.5);soft((44,30,34),(0,0,0),22,52,52000,(1,.95,.88),grad=.4);soft((46,-60,-6),(0,0,0),60,60,20000,(.86,.92,1));soft((-8,-40,60),(0,0,0),50,14,16000,(1,.98,.95),grad=.4)
    c=cam(50,0);c.data.type='ORTHO';c.data.ortho_scale=max(w,h);look(c,(cx,-120,cz),(cx,0,cz));shot(f'{OUT}/t-{nm}.png');print('render s',nm,flush=True)
