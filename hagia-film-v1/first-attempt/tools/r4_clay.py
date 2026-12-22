"""blender -b --python tools/r4_clay.py -- views=south,sw,east,air,film mode=clay|real w=960 spp=24 out=/tmp/clay [gpu]
Renders the building alone from the solved cameras of the photos."""
import sys,os,math,json,time; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/src')
from lib import *
A=dict(a.split('=') for a in sys.argv[sys.argv.index('--')+1:] if '=' in a); gpu='gpu' in sys.argv; mode=A.get('mode','clay'); W=int(A.get('w',960)); out=A.get('out','/tmp/clay'); os.makedirs(out,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=C.scene; sc.world=bpy.data.worlds.new('w'); T=float(A.get('T',66))
for k,v in(('T',T),('haze',0.),('haze_e',0.),('fire',0.),('lights',0.),('shaft',0.),('clouds',0.)): sc[k]=v
sc['haze_col']=(1.,1.,1.); sc.render.fps=FPS; t=time.time()
if mode=='real': build_materials()
class CM(dict):
    def __missing__(s,k):
        m=bpy.data.materials.new(k); m.use_nodes=True; c=dict(lead=(.42,.44,.47),leadd=(.13,.14,.16),glass=(.02,.02,.03),glassx=(.03,.03,.04),slit=(.01,)*3,stone=(.62,.58,.5),minstone=(.5,.46,.4),minbrick=(.42,.24,.17),gold=(.7,.5,.1),marb=(.68,.65,.58)).get(k,(.6,.47,.4)); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8; s[k]=m; return m
if mode!='real': import lib; lib.MATS=MATS=CM(); lib.MB.obj.__globals__['MATS']=MATS
import hagia,shell
for f in(hagia.body,hagia.dome2,hagia.later_parts,hagia.minarets): f(); print(f.__name__,'%.1f'%(time.time()-t),flush=True)
if mode!='real': [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name in('body',) and 0]
g=bpy.data.meshes.new('g'); g.from_pydata([(-2000,-2000,-5),(2000,-2000,-5),(2000,2000,-5),(-2000,2000,-5)],[],[(0,1,2,3)]); m=bpy.data.materials.new('gr'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.16,.17,.12,1); g.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('g',g))
D=json.load(open(R+'/ref/r4/solve.json'))['cams']; H=dict(south=1280,sw=1280,east=1316,air=1282,west=1280)
SUN=dict(south=(-120,40),west=(-150,15),sw=(-165,12),east=(40,35),air=(-60,50),film=(-150,25))
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.sensor_width=36; cd.clip_end=6000; L=bpy.data.lights.new('s','SUN'); so=bpy.data.objects.new('s',L); sc.collection.objects.link(so); L.energy=4; L.angle=.01
sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.45,.6,.85,1); sc.world.node_tree.nodes['Background'].inputs[1].default_value=.55
r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.samples=int(A.get('spp',24)); c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=3; c.transparent_max_bounces=32; r.threads_mode='FIXED'; r.threads=3; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; r.use_persistent_data=True
if gpu:
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices(); [setattr(d,'use',d.type=='OPTIX') for d in p.devices]; c.device='GPU'; r.threads=4
from mathutils import Matrix
def pose(pos,yaw,pit,rol):
    a,p,q=map(math.radians,(yaw,pit,rol)); F=Vector((math.cos(p)*math.cos(a),math.cos(p)*math.sin(a),math.sin(p))); X=Vector((math.sin(a),-math.cos(a),0)); U=X.cross(F); X,U=X*math.cos(q)+U*math.sin(q),U*math.cos(q)-X*math.sin(q); M=Matrix((X,U,-F)).transposed().to_4x4(); M.translation=pos; cam.matrix_world=M
sc.frame_set(1900)
for v in A.get('views','south').split(','):
    if v in D: x,y,z,yaw,pit,rol,f=D[v]; pose(Vector((x,y,z)),yaw,pit,rol); cd.lens=f/1920*36; cd.sensor_fit='HORIZONTAL'; r.resolution_x=W; r.resolution_y=round(W*H[v]/1920)
    else:
        q=dict(film=((-80,-196,45),(0,0,30),36),apse=((92,-40,16),(30,0,22),28),near=((60,-110,42),(10,-15,24),36))[v]; d=Vector(q[1])-Vector(q[0]); pose(Vector(q[0]),math.degrees(math.atan2(d.y,d.x)),math.degrees(math.atan2(d.z,d.xy.length)),0); cd.lens=q[2]; r.resolution_x=W; r.resolution_y=round(W*9/16)
    a,e=SUN.get(v,(-150,25)); so.rotation_euler=(math.radians(90-e),0,math.radians(a+90)); t=time.time(); r.filepath=f'{out}/{v}.png'; bpy.ops.render.render(write_still=True); print('FRAME',v,'%.1f'%(time.time()-t),flush=True)
