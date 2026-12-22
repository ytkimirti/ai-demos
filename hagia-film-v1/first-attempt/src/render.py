"""blender -b --python src/render.py -- --start N --end M --step S --frames a,b --out DIR --res 1920x1080 --spp 96 --gpu"""
import sys,os,time,argparse; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,film
p=argparse.ArgumentParser(); a=p.add_argument
a('--start',type=int,default=0);a('--end',type=int,default=2039);a('--step',type=int,default=1);a('--frames');a('--out',default='out/frames');a('--res',default='1920x1080');a('--spp',type=int,default=96);a('--gpu',action='store_true');a('--dev',default='OPTIX');a('--threads',type=int,default=4);a('--noblur',action='store_true');a('--save');a('--thr',type=float,default=.03)
o=p.parse_args(sys.argv[sys.argv.index('--')+1:]); t=time.time(); film.build(); sc=bpy.context.scene; r=sc.render; print('BUILD %.0fs'%(time.time()-t),'tris',sum(len(m.polygons) for m in bpy.data.meshes),flush=True)
r.resolution_x,r.resolution_y=map(int,o.res.split('x')); c=sc.cycles; c.samples=o.spp; c.adaptive_threshold=o.thr; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; r.image_settings.file_format='PNG'; r.use_motion_blur=not o.noblur
if o.gpu:
    pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type=o.dev; pr.get_devices()
    for d in pr.devices: d.use=d.type==o.dev
    print('DEVICE',[(d.name,d.type) for d in pr.devices if d.use],flush=True); assert any(d.use for d in pr.devices),'no GPU found'
    c.device='GPU'; c.denoiser='OPTIX' if o.dev=='OPTIX' else 'OPENIMAGEDENOISE'
else: r.threads_mode='FIXED'; r.threads=o.threads
if o.save: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(o.save))
os.makedirs(o.out,exist_ok=True)
for f in ([int(x) for x in o.frames.split(',')] if o.frames else range(o.start,o.end+1,o.step)):
    fp=os.path.abspath(f'{o.out}/{f:04d}.png')
    if os.path.exists(fp): continue
    fire,dust=f<285,720<f<936; c.samples=min(o.spp,24 if fire else 40) if fire or dust else o.spp; c.volume_bounces=1 if fire or dust else 2; c.volume_step_rate=1.6 if fire or dust else 1.; c.transparent_max_bounces=64 if fire else 160   # volumes converge fast
    t=time.time(); sc.frame_set(f); r.filepath=fp; bpy.ops.render.render(write_still=True); print('FRAME',f,'%.1fs'%(time.time()-t),flush=True)
