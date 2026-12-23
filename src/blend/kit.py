# Blender 共用工具（1 單位＝1 公分）。材質資料夾用環境變數 MAT 指定，都是 Poly Haven CC0
import bpy,os,math,numpy as np
from mathutils import Vector,Matrix,Euler
MAT=os.environ['MAT'].rstrip('/')+'/';TAU=math.tau;PI=math.pi
def reset(w,h,spp=96,exp=0,look='AgX - Medium High Contrast'):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES'
    p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
    for d in p.devices:d.use=d.type=='OPTIX'
    c=s.cycles;c.device='GPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.04;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_use_gpu=True
    c.use_light_tree=False;c.max_bounces=8;c.glossy_bounces=6;c.diffuse_bounces=2;c.transmission_bounces=6;c.sample_clamp_indirect=6;c.blur_glossy=.4;c.caustics_reflective=True
    r=s.render;r.resolution_x=w;r.resolution_y=h;r.use_persistent_data=True;r.image_settings.file_format='PNG';r.image_settings.compression=15
    v=s.view_settings;v.view_transform='AgX';v.look=look;v.exposure=exp;return s
class M:
    # 材質：N 是節點產生器，用 link/值 都可以當輸入
    def __init__(s,name):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.b=s.t.nodes['Principled BSDF']
    def n(s,ty,_out=0,_p=None,**k):
        n=s.t.nodes.new('ShaderNode'+ty)
        for a,v in(_p or{}).items():setattr(n,a,v)
        for a,v in k.items():
            i=n.inputs[int(a[1:])] if a[0]=='i' and a[1:].isdigit() else n.inputs[a.replace('_',' ')];s.put(i,v)
        return n.outputs[_out]
    def put(s,i,v):
        if hasattr(v,'links') and hasattr(v,'is_output'):s.t.links.new(v,i)
        else:i.default_value=v
    def set(s,**k):
        for a,v in k.items():s.put(s.b.inputs[a.replace('_',' ')],v)
        return s
    def co(s,w='Object'):return s.t.nodes.new('ShaderNodeTexCoord').outputs[w]
    def mp(s,co,sc=(1,1,1),rot=(0,0,0),loc=(0,0,0)):return s.n('Mapping',Vector=co,Scale=sc,Rotation=rot,Location=loc)
    def noise(s,co,sc,det=4,rough=.55,dist=0):return s.n('TexNoise',Vector=co,Scale=sc,Detail=det,Roughness=rough,Distortion=dist)
    def ramp(s,f,a,b,lo=0.,hi=1.):return s.n('MapRange',Value=f,From_Min=a,From_Max=b,To_Min=lo,To_Max=hi)
    def math(s,op,a,b=0.):return s.n('Math',_p={'operation':op},i0=a,i1=b)
    def mix(s,f,a,b,bl='MIX'):
        n=s.t.nodes.new('ShaderNodeMix');n.data_type='RGBA';n.blend_type=bl;s.put(n.inputs[0],f);s.put(n.inputs[6],a);s.put(n.inputs[7],b);return n.outputs[2]
    def img(s,f,co,data=False,proj='FLAT'):
        n=s.t.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(MAT+f,check_existing=True);n.projection=proj
        if proj=='BOX':n.projection_blend=.25
        if data:n.image.colorspace_settings.name='Non-Color'
        s.put(n.inputs[0],co);return n.outputs[0]
    def bump(s,h,st=.2,d=.01,nrm=None):
        k=dict(Height=h,Strength=st,Distance=d)
        if nrm:k['Normal']=nrm
        return s.n('Bump',**k)
    def nmap(s,c,st=1.):return s.n('NormalMap',Color=c,Strength=st)
def tex(name,f,sc,rot=0,proj='FLAT',tint=None,sat=1,val=1,bump=1.,rough=(.0,1.),co='Object',**k):
    m=M(name);c=m.mp(m.co(co),(sc,)*3,(0,0,rot));d=m.img(f+'_d.jpg',c,0,proj)
    d=m.n('HueSaturation',Color=d,Saturation=sat,Value=val,Hue=.5,Fac=1.)
    if tint:d=m.mix(1.,d,(*tint,1),'MULTIPLY')
    r=m.ramp(m.img(f+'_r.jpg',c,1,proj),0,1,*rough);m.set(Base_Color=d,Roughness=r,Normal=m.nmap(m.img(f+'_n.jpg',c,1,proj),bump) if proj=='FLAT' else m.bump(m.img(f+'_h.jpg',c,1,proj),.5*bump,.02),**k);return m
def metal(name,col,ro=(.05,.14),scr=.05,uv=False,brush=0,patina=0):
    # 拋光金屬：指紋和霧氣讓亮度不均勻，細刮痕讓反光有方向
    m=M(name);c=m.co('Object');sm=m.noise(c,1.7,5,.62,.6);r=m.ramp(sm,.36,.68,*ro)
    a=m.noise(m.mp(c,(260,9,11),(.3,.2,.4)),1,2);b=m.noise(m.mp(c,(8,300,12),(.1,.5,-.7)),1,2);d=m.noise(m.mp(c,(12,14,240),(.9,.1,.2)),1,2)
    h=m.math('ADD',m.math('ADD',a,b),d);nn=m.bump(h,scr,.0012);base=(*col,1)
    if patina:
        g=m.t.nodes.new('ShaderNodeNewGeometry').outputs['Pointiness'];k=m.ramp(g,.47,.505,patina,0.);base=m.mix(k,(*col,1),(col[0]*.16,col[1]*.14,col[2]*.13,1));r=m.math('ADD',r,m.math('MULTIPLY',k,.25))
    m.r,m.base,m.nn=r,base,nn;m.set(Base_Color=base,Metallic=1.,Roughness=r,Normal=nn);return m
def steel(name,col=(.62,.63,.65),ro=(.27,.34),ax=0,fine=.05):
    # 用過的鋼：順著同一個方向的細研磨紋，加幾條深一點的刮痕
    m=M(name);c=m.co();v=lambda a,b,z:(a,b,z) if ax==0 else (b,a,z) if ax==1 else (z,b,a);g=m.noise(m.mp(c,v(3,230,230)),1,3,.6);g2=m.noise(m.mp(c,v(.7,46,46)),1,2);w=m.noise(m.mp(c,(.35,.35,.35)),1,2,.4)
    sc=m.noise(m.mp(c,(1.1,75,9),(0,0,.7)),1,0);sc=m.ramp(sc,.70,.76);sc2=m.ramp(m.noise(m.mp(c,(70,1.3,9),(0,0,.35)),1,0),.71,.77);sc=m.math('MAXIMUM',sc,sc2)
    r=m.math('ADD',m.ramp(w,.3,.7,*ro),m.ramp(g2,.3,.7,-.035,.035));nn=m.bump(m.math('SUBTRACT',m.math('ADD',g,m.math('MULTIPLY',g2,.4)),m.math('MULTIPLY',sc,.5)),fine,.002);m.r,m.base,m.nn=r,(*col,1),nn;m.set(Base_Color=m.base,Metallic=1.,Roughness=r,Normal=nn);return m
def stamp(m,png,at,size,co='UV'):
    # 刻字：在 UV（公分）的位置壓出凹字，字溝暗一點
    c=m.mp(m.co(co),(1/size[0],1/size[1],1),loc=(.5-at[0]/size[0],.5-at[1]/size[1],0));n=m.t.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(png);n.image.colorspace_settings.name='Non-Color';n.extension='CLIP';m.put(n.inputs[0],c);k=n.outputs[0]
    m.set(Base_Color=m.mix(k,m.base,(.05,.045,.04,1)),Roughness=m.math('ADD',m.r,m.math('MULTIPLY',k,.3)),Normal=m.bump(m.math('SUBTRACT',1.,k),1.,.012,m.nn));return m
def mesh(name,V,F,mat=None,uv=None,smooth=True,par=None,sharp=None):
    e=bpy.data.meshes.new(name);V=np.asarray(V,np.float32);F=np.asarray(F,np.int32) if not isinstance(F,list) else F
    if isinstance(F,list):e.from_pydata(V.tolist(),[],F)
    else:
        n=len(F);k=F.shape[1];e.vertices.add(len(V));e.vertices.foreach_set('co',V.ravel());e.loops.add(n*k);e.loops.foreach_set('vertex_index',F.ravel());e.polygons.add(n);e.polygons.foreach_set('loop_start',np.arange(n)*k);e.update(calc_edges=True)
    if uv is not None:
        l=e.uv_layers.new(name='uv');ix=np.empty(len(e.loops),np.int32);e.loops.foreach_get('vertex_index',ix);l.data.foreach_set('uv',np.asarray(uv,np.float32)[ix].ravel())
    e.polygons.foreach_set('use_smooth',np.full(len(e.polygons),smooth));e.validate();o=bpy.data.objects.new(name,e);bpy.context.scene.collection.objects.link(o)
    if mat:e.materials.append(mat.m if isinstance(mat,M) else mat)
    if par:o.parent=par
    if sharp:e.set_sharp_from_angle(angle=sharp)
    return o
def grid(nu,nv,cu=False,cv=False):
    # nu×nv 頂點格子的四邊形
    a=np.arange(nu if cu else nu-1);b=np.arange(nv if cv else nv-1);i,j=np.meshgrid(a,b,indexing='ij');i,j=i.ravel(),j.ravel();I,J=(i+1)%nu,(j+1)%nv;return np.stack([i*nv+j,I*nv+j,I*nv+J,i*nv+J],1)
def lathe(name,pr,mat,n=128,axis='Z',par=None,sharp=.6,**k):
    # pr＝[(半徑,高度)…]
    p=np.array(pr,float);t=np.arange(n)/n*TAU;V=np.stack([np.outer(np.cos(t),p[:,0]),np.outer(np.sin(t),p[:,0]),np.tile(p[:,1],(n,1))],2).reshape(-1,3);L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];uv=np.stack([np.repeat(t/TAU,len(p)),np.tile(L,n)],1)
    if axis=='X':V=V[:,[2,0,1]]
    if axis=='Y':V=V[:,[1,2,0]]
    F=grid(n,len(p),cu=True);o=mesh(name,V,F,mat,uv,par=par,sharp=sharp);return o
def box(name,s,mat,r=.1,seg=4,par=None,at=(0,0,0),rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name=name;o.scale=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    b=o.modifiers.new('b','BEVEL');b.width=r;b.segments=seg;b.limit_method='NONE';bpy.ops.object.modifier_apply(modifier='b');bpy.ops.object.shade_smooth();o.data.set_sharp_from_angle(angle=1.2)
    for f in o.data.polygons:f.use_smooth=max(abs(v) for v in f.normal)<.9999   # 大平面不要被倒角帶歪
    o.data.materials.append(mat.m if isinstance(mat,M) else mat);o.location=at;o.rotation_euler=rot;o.parent=par;return o
def extrude(name,pts,d,mat,r=.03,par=None,axis='Z'):
    # 平面輪廓拉厚度，邊緣倒角
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='2D';c.fill_mode='BOTH';s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for i,p in enumerate(pts):s.points[i].co=(*p,0,1)
    s.use_cyclic_u=True;c.extrude=d/2-r;c.bevel_depth=r;c.bevel_resolution=3;o=bpy.data.objects.new(name,c);bpy.context.scene.collection.objects.link(o);c.materials.append(mat.m if isinstance(mat,M) else mat);o.parent=par;return o
def empty(name='e',at=(0,0,0),par=None):
    o=bpy.data.objects.new(name,None);bpy.context.scene.collection.objects.link(o);o.location=at;o.parent=par;return o
def world(f,st=1.,rot=0.,sat=1.):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;t=w.node_tree;e=t.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(MAT+f);m=t.nodes.new('ShaderNodeMapping');m.inputs['Rotation'].default_value=(0,0,rot);c=t.nodes.new('ShaderNodeTexCoord');h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat
    t.links.new(c.outputs['Generated'],m.inputs[0]);t.links.new(m.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],h.inputs['Color']);t.links.new(h.outputs[0],t.nodes['Background'].inputs[0]);t.nodes['Background'].inputs[1].default_value=st;return m
def soft(at,to,w,h,power,col=(1,1,1),spread=PI,grad=.0,name='L'):
    # 柔光箱；grad＞0 時邊緣漸暗，金屬上的反光才不會是死白一塊
    l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=w;l.size_y=h;l.energy=power;l.color=col;l.spread=spread;o=bpy.data.objects.new(name,l);bpy.context.scene.collection.objects.link(o);o.location=at;o.rotation_euler=(Vector(to)-Vector(at)).to_track_quat('-Z','Y').to_euler()
    if grad:
        l.use_nodes=True;t=l.node_tree;e=t.nodes['Emission'];g=t.nodes.new('ShaderNodeNewGeometry');v=t.nodes.new('ShaderNodeVectorMath');v.operation='LENGTH';sb=t.nodes.new('ShaderNodeVectorMath');sb.operation='SUBTRACT';sb.inputs[1].default_value=(.5,.5,0);cb=t.nodes.new('ShaderNodeCombineXYZ');sx=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(g.outputs['Parametric'],sx.inputs[0]);t.links.new(sx.outputs[0],cb.inputs[0]);t.links.new(sx.outputs[1],cb.inputs[1]);t.links.new(cb.outputs[0],sb.inputs[0]);t.links.new(sb.outputs[0],v.inputs[0]);r=t.nodes.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHERSTEP';r.inputs[1].default_value=.12;r.inputs[2].default_value=.62;r.inputs[3].default_value=1.6;r.inputs[4].default_value=1.6*(1-grad);t.links.new(v.outputs['Value'],r.inputs[0]);t.links.new(r.outputs[0],e.inputs['Strength'])
    return o
def cam(lens=100,fstop=.4):
    c=bpy.data.cameras.new('c');c.lens=lens;c.sensor_width=36;c.sensor_fit='AUTO';c.clip_start=.1;c.clip_end=500;o=bpy.data.objects.new('c',c);bpy.context.scene.collection.objects.link(o);bpy.context.scene.camera=o
    if fstop:c.dof.use_dof=True;c.dof.aperture_fstop=fstop;c.dof.aperture_blades=0
    return o
def look(o,at,to,focus=None,roll=0):
    o.location=at;q=(Vector(to)-Vector(at)).to_track_quat('-Z','Y');o.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler();o.data.dof.focus_distance=(Vector(focus or to)-Vector(at)).dot((Vector(to)-Vector(at)).normalized())
def shot(path,f=None):
    s=bpy.context.scene
    if f is not None:s.frame_set(f)
    s.render.filepath=path;bpy.ops.render.render(write_still=True)
class E:
    # 節點算式：E(m,socket) 可以直接 + - * /，f() 是單一運算，ss() 是平滑階梯
    def __init__(s,m,o):s.m,s.o=m,o
    def _b(s,op,b,r=0):
        b=b.o if isinstance(b,E) else b;return E(s.m,s.m.math(op,*((b,s.o) if r else (s.o,b))))
    def __add__(s,b):return s._b('ADD',b)
    def __mul__(s,b):return s._b('MULTIPLY',b)
    def __sub__(s,b):return s._b('SUBTRACT',b)
    def __rsub__(s,b):return s._b('SUBTRACT',b,1)
    def __truediv__(s,b):return s._b('DIVIDE',b)
    __radd__,__rmul__=__add__,__mul__
    def f(s,op,b=0.):return s._b(op,b)
    def sin(s):return s.f('SINE')
    def ss(s,a,b):
        n=s.m.t.nodes.new('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';s.m.put(n.inputs[0],s.o)
        for i,v in enumerate((a,b,0.,1.)):s.m.put(n.inputs[i+1],v.o if isinstance(v,E) else v)
        return E(s.m,n.outputs[0])
def un(v):return v.o if isinstance(v,E) else v
def xyz(m,v=None):
    q=m.t.nodes.new('ShaderNodeSeparateXYZ');m.put(q.inputs[0],v or m.co());return [E(m,o) for o in q.outputs]
def vec(m,a,b=0.,c=0.):
    q=m.t.nodes.new('ShaderNodeCombineXYZ');[m.put(i,un(v)) for i,v in zip(q.inputs,(a,b,c))];return q.outputs[0]
def nz(m,v,sc=1.,det=4,ro=.55,dist=0.):return E(m,m.noise(v,sc,det,ro,dist))
def mixc(m,f,a,b,bl='MIX'):
    c=lambda q:q if not isinstance(q,tuple) or len(q)==4 else (*q,1);return m.mix(un(f),c(a),c(b),bl)
def val(m,v=0.):
    n=m.t.nodes.new('ShaderNodeValue');n.outputs[0].default_value=v;return n
def pix(f):
    # 讀圖成 numpy（上下和 UV 一致）
    im=bpy.data.images.load(f);im.colorspace_settings.name='Non-Color';w,h=im.size;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im);return a.reshape(h,w,4)
def samp(a,u,v):
    # 雙線性取樣，會重複
    h,w=a.shape[:2];x=(np.asarray(u)%1)*w-.5;y=(np.asarray(v)%1)*h-.5;i,j=np.floor(x).astype(int),np.floor(y).astype(int);fx,fy=x-i,y-j;g=lambda p,q:a[q%h,p%w]
    return (g(i,j)*(1-fx)+g(i+1,j)*fx)*(1-fy)+(g(i,j+1)*(1-fx)+g(i+1,j+1)*fx)*fy
def rail(P,r,mat,n=12,par=None,name='管'):
    # 沿著點走的圓管
    P=np.asarray(P,float);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);up=np.array([0,0,1.]) if abs(T[0,2])<.9 else np.array([1.,0,0]);V=[]
    for p,t in zip(P,T):
        a=np.cross(up,t);a/=np.linalg.norm(a)+1e-9;b=np.cross(t,a);up=b;th=np.arange(n)/n*TAU;V.append(p+r*(np.cos(th)[:,None]*a+np.sin(th)[:,None]*b))
    F=grid(len(P),n,cv=True).tolist();N=len(P);F+=[list(range(n))[::-1],[(N-1)*n+i for i in range(n)]];return mesh(name,np.concatenate(V),F,mat,sharp=.9,par=par)
lr=lambda a,b,t:a+(b-a)*t
em=lambda t:(lambda t:t*t*t*(t*(6*t-15)+10))(min(1,max(0,t)))
sg=lambda a,b,t:em((t-a)/(b-a))
def run(A,frame,N,OUT,SC,BX=None,first=0):
    # 共用收尾：BX＝(x0,x1,y0,y1) 時，第 first 格以外只算那一塊
    import time;T=[]
    for f in (range(N) if A[4]=='all' else map(int,A[4:])):
        p=f'{OUT}/{SC}_{f:04d}.png'
        if A[4]=='all' and os.path.exists(p):continue
        t=time.time();r=bpy.context.scene.render;r.use_border=r.use_crop_to_border=bool(BX) and f!=first
        if BX:r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=BX
        frame(f);shot(p);T.append(time.time()-t)
    print('秒',np.round(T,1).tolist()[:9])
