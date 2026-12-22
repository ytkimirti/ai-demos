"""shared: build the old scene, freeze its clock-driven settings, throw away what a shot does not need"""
import sys,os,math; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/src/old')
import bpy,numpy as np
from mathutils import Vector
import film,birds,city
def build(T,props):
    film.build(); sc=bpy.context.scene; sc.animation_data_clear(); sc.view_settings.exposure=0
    try: sc.view_settings.driver_remove('exposure')
    except Exception: pass
    if sc.animation_data: sc.animation_data_clear()
    sc['T']=float(T); sc['haze_col']=(1.,1.,1.)
    for k,v in props.items(): sc[k]=v
    sc.render.fps=24; f=int(T*30); sc.frame_set(f)
    for o in list(bpy.data.objects):
        if o.type in('LIGHT','CAMERA') or (o.hide_render and o.name in sc.collection.objects): bpy.data.objects.remove(o,do_unlink=True)
        elif o.animation_data and o.animation_data.action and any(True for _ in [0]) and o.type=='MESH': o.animation_data_clear(); o.hide_render=False
    sc.world.use_nodes=True; sc.world.node_tree.nodes.clear(); return sc
def purge(pred):
    n=0
    for o in list(bpy.context.scene.collection.objects):
        if o.type=='MESH' and pred(o): bpy.data.objects.remove(o,do_unlink=True); n+=1
    print('PURGED',n)
def camera(sc):
    cd=bpy.data.cameras.new('c'); c=bpy.data.objects.new('c',cd); sc.collection.objects.link(c); sc.camera=c; cd.sensor_width=36; cd.clip_end=6e4; cd.clip_start=.05; return c,cd
def look(c,t): c.rotation_euler=(Vector(t)-c.location).to_track_quat('-Z','Y').to_euler()
def save(sc,n,F0,F1):
    sc.frame_start=F0; sc.frame_end=F1
    for _ in range(3): bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f'{R}/out/{n}.blend',compress=True); print('SAVED',n,len(bpy.data.objects))
