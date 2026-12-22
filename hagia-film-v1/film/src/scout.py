import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
film.build(); sc=bpy.context.scene
for _ in range(2): bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=R+'/out/old.blend',compress=True); print('SAVED',[(o.name,len(o.data.polygons)) for o in sc.collection.objects if o.type=='MESH' and len(o.data.polygons)>3000][:60])
