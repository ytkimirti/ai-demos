import bpy,os,glob; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
for f in sorted(glob.glob(R+'/out/people/p*.blend')):
    with bpy.data.libraries.load(f) as (a,b): b.objects=[n for n in a.objects if n.startswith(('body','cloth'))]
    for o in b.objects: sc.collection.objects.link(o); k=int(''.join(c for c in o.name if c.isdigit())); o.location=(k*1.3,0,0); o['step']=o['step']; print(o.name,len(o.data.shape_keys.key_blocks))
K=0
sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.5,.5,.5,1); bpy.ops.wm.save_as_mainfile(filepath=R+'/out/people.blend',compress=True)
l=bpy.data.lights.new('s','SUN'); l.energy=3; o=bpy.data.objects.new('s',l); sc.collection.objects.link(o); o.rotation_euler=(.8,.3,.5); cd=bpy.data.cameras.new('c'); c=bpy.data.objects.new('c',cd); sc.collection.objects.link(c); sc.camera=c; c.location=(7.8,-17,1.4); c.rotation_euler=(1.55,0,0); cd.lens=36; r=sc.render; r.engine='BLENDER_WORKBENCH' if 0 else 'CYCLES'; sc.cycles.samples=16; sc.cycles.use_denoising=True; r.threads_mode='FIXED'; r.threads=4; r.resolution_x=1920; r.resolution_y=300
for j,e in enumerate((0,.35,.8)):
    for o in sc.objects:
        if o.type=='MESH': K=o.data.shape_keys; K.eval_time=K.key_blocks[0].frame+e*(K.key_blocks[-1].frame-K.key_blocks[0].frame)
    r.filepath=f'{R}/out/pp{j}.png'; bpy.ops.render.render(write_still=True)
