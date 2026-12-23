# shape only: front and three quarters, grey
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));os.environ.setdefault('MAT','.')
from kit import *
A=sys.argv[sys.argv.index('--')+1:];S=reset(420,460,24,.0);S.view_settings.view_transform='Standard';S.view_settings.look='None';H=os.path.dirname(os.path.abspath(__file__));d=np.load(H+'/build/body.npz')
g=M('g');g.set(Base_Color=(.5,.48,.46,1),Roughness=.8);k=M('k');k.set(Base_Color=(.02,.02,.02,1),Roughness=.3)
mesh('skin',d['hP'],d['hT'],g);mesh('body',d['bP'],d['bT'],g);R=Matrix(d['HR'].tolist());root=empty('h',tuple(map(float,d['HC'])));root.rotation_euler=R.to_euler()
o=mesh('nose',d['noseP'],d['noseT'],k,par=root);o.location=Vector(map(float,d['NOSE']))
for s in(1,-1):
    V=d['lidP'].copy();V[:,0]*=s;T=d['lidT'] if s>0 else d['lidT'][:,::-1];o=mesh('lid',V,T,k,par=root);o.location=(s*float(d['EYE'][0]),float(d['EYE'][1]),float(d['EYE'][2]));o.rotation_euler=(0,0,s*float(d['EZ']))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=float(d['ER']));b=bpy.context.object;b.parent=root;b.location=o.location;b.data.materials.append(k.m);bpy.ops.object.shade_smooth()
S.world=bpy.data.worlds.new('w');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.4,.45,.6,1);S.world.node_tree.nodes['Background'].inputs[1].default_value=.5
soft((-50,-50,40),(0,0,0),40,40,26000);c=cam(165,0)
for i,a in enumerate((0,38,80)):
    a=math.radians(a);look(c,(95*math.sin(a),-95*math.cos(a),2),(0,0,-1));shot(H+f'/build/grey{i}.png')
