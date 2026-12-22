"""blender -b --python tools/pick.py -- FRAME x,y [x,y..] : what is under a pixel (0..1, y down)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../src')
import bpy,film; from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; film.build(); s=bpy.context.scene; s.render.resolution_x,s.render.resolution_y=1920,1080; s.frame_set(int(a[0])); d=bpy.context.evaluated_depsgraph_get(); c=s.camera.evaluated_get(d); fr=c.data.view_frame(scene=s)
for q in a[1:]:
    x,y=map(float,q.split(',')); X=[v.x for v in fr];Y=[v.y for v in fr]; v=c.matrix_world.to_3x3()@Vector((min(X)+x*(max(X)-min(X)),max(Y)-y*(max(Y)-min(Y)),fr[0].z)); o=c.matrix_world.translation.copy()
    for _ in range(200):
        ok,l,n,i,ob,m=s.ray_cast(d,o,v.normalized())
        if not ok: break
        me=ob.data; mt=me.materials[me.polygons[i].material_index].name if me.materials else ''; print('PICK',q,ob.name,mt,[round(k,1) for k in l],flush=True)
        pass
        o=l+v.normalized()*.01
