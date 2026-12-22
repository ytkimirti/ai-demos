"""Look test on this machine: blender -b --python src/look.py -- OUT WxH SPP poses..."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import stage,bpy,time
a=sys.argv[sys.argv.index('--')+1:]; S=stage.build(); r=bpy.context.scene.render; r.resolution_x,r.resolution_y=map(int,a[1].split('x')); c=bpy.context.scene.cycles; c.samples=int(a[2]); c.use_denoising=True; r.threads_mode='FIXED'; r.threads=10; r.use_persistent_data=True
FL=('flat',(-.62,.02,.13),(.35,-1,-.05),(0,0,1)); FR=('flat',(.62,.02,.13),(-.35,-1,-.05),(0,0,1)); base=dict(hands=(FL,FR))
P={'face':dict(base,mouth='grin',cam=((.9,-3.6,2.15),(0,.5,1.92),75,(0,.40,2.),5.6)),'open':dict(base,mouth='open',eyes=(-12,-20),brow=(.8,.8,-8,-8),lid=(48,48),cam=((0,-3.6,2.0),(0,.5,1.9),75,(0,.40,2.),5.6)),'wide':dict(base,mouth='smile',eyes=(10,0),cam=((0,-6.3,1.95),(0,.5,1.55),42,(0,.40,2.),5.6)),'slurp':dict(base,mouth='slurp3',eyes=(0,-30),brow=(1,1,-12,-12),lid=(50,50),cam=((-1.5,-3.2,1.9),(0,.5,1.85),70,(0,.40,2.),5.6)),'rack':dict(base,mouth='worry',drop=9,rack=1,cam=((0,-6.3,1.95),(0,.5,1.75),42,(0,.40,2.),5.6)),
 'chew':dict(base,mouth='chewA',eyes=(10,10),lid=(8,8),brow=(.5,.2,0,0),cam=((1.2,-3.4,1.9),(0,.5,1.85),75,(0,.40,2.),5.6))}
for n in a[3:]:
    t=time.time(); stage.apply(S,P[n]); r.filepath=os.path.abspath(f'{a[0]}/{n}.png'); bpy.ops.render.render(write_still=True); print('FRAME',n,'%.1f'%(time.time()-t),flush=True)
