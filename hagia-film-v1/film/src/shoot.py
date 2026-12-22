"""blender -b FILE.blend --python shoot.py -- --frames 0,1 --out DIR --res 1920x1080 --spp 48 [--gpu]"""
import bpy,sys,os,time,argparse
p=argparse.ArgumentParser(); a=p.add_argument; a('--frames');a('--out');a('--res',default='1920x1080');a('--spp',type=int,default=48);a('--gpu',action='store_true');a('--dev',default='OPTIX');a('--thr',type=float,default=.02);a('--shot',default='');a('--people',default='');a('--cams',default='');a('--ev',type=float,default=None);o=p.parse_args(sys.argv[sys.argv.index('--')+1:])
sc=bpy.context.scene; r=sc.render; c=sc.cycles; r.resolution_x,r.resolution_y=map(int,o.res.split('x')); r.resolution_percentage=100; c.samples=o.spp; c.use_adaptive_sampling=True; c.adaptive_threshold=o.thr; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; r.use_persistent_data=True; r.image_settings.file_format='PNG'; r.image_settings.color_depth='16' if o.gpu else '8'
if o.gpu:
    pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type=o.dev; pr.get_devices()
    for d in pr.devices: d.use=d.type==o.dev
    c.device='GPU'; c.denoising_use_gpu=True; print('DEVICE',[d.name for d in pr.devices if d.use],flush=True)
else: r.threads_mode='FIXED'; r.threads=4
os.makedirs(o.out,exist_ok=True)
for v in bpy.data.volumes:
    if 'cache/' in v.filepath and o.gpu: v.filepath='/film/cache/'+v.filepath.split('cache/')[-1]
NFR=lambda i:i
if o.people: os.environ['PEOPLE']=o.people
if o.shot: sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import shots; NFR=shots.setup(o.shot)[1]; print('FRAME',0,'0.0s setup')
if o.cams:      # name:frame:x,y,z,tx,ty,tz,lens[,ev]
    import math; from mathutils import Vector
    cd=bpy.data.cameras.new('t'); cm=bpy.data.objects.new('t',cd); sc.collection.objects.link(cm); sc.camera=cm; cd.clip_end=6e4; cd.clip_start=.1; cd.sensor_width=36; r.use_motion_blur=False
    for q in o.cams.split(';'):
        n,f,v=q.split(':'); v=[float(k) for k in v.split(',')]; t=time.time(); sc.frame_set(int(f)); cm.location=v[:3]; cm.rotation_euler=(Vector(v[3:6])-Vector(v[:3])).to_track_quat('-Z','Y').to_euler(); cd.lens=v[6]
        if len(v)>7: sc['ev']=v[7]
        r.filepath=os.path.abspath(f'{o.out}/{n}.png'); bpy.ops.render.render(write_still=True); print('FRAME',n,'%.1fs'%(time.time()-t),flush=True)
    sys.exit()
for f in map(int,o.frames.split(',')):
    t=time.time(); q=NFR(f); sc.frame_set(int(q//1),subframe=float(q%1)); r.filepath=os.path.abspath(f'{o.out}/{f:04d}.png'); bpy.ops.render.render(write_still=True); print('FRAME',f,'%.1fs'%(time.time()-t),flush=True)
