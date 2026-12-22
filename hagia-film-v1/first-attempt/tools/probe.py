import sys; sys.path.insert(0,'src')
import bpy,film; from mathutils import Vector
film.build(); sc=bpy.context.scene
def ray(f,u,v):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); cam=sc.camera.evaluated_get(dg); fr=cam.data.view_frame(scene=sc); tr,br,bl,tl=fr
    p=bl+(br-bl)*u+(tl-bl)*(1-v); o=cam.matrix_world.translation; d=(cam.matrix_world@p-o).normalized(); T=f/30
    for _ in range(12):
        h,l,n,i,ob,_m=sc.ray_cast(dg,o,d)
        if not h: print(f,u,v,'sky'); return
        me=ob.evaluated_get(dg).data; po=me.polygons[i]; m=me.materials[po.material_index].name; ta=me.attributes['ta'].data[po.vertices[0]].value if 'ta' in me.attributes else None; tb=me.attributes['tb'].data[po.vertices[0]].value if 'tb' in me.attributes else None
        print(f,u,v,ob.name,m,[round(x,1) for x in l],ta,tb,[round(x,2) for x in n]); o=l+d*.02
sc.render.resolution_x,sc.render.resolution_y=1920,1080
ray(660,.045,.52); ray(660,.93,.52)
sc.frame_set(396)
import numpy as np
for o in bpy.data.objects:
    if o.type=='MESH' and 'ta' in o.data.attributes and len(o.data.vertices):
        n=len(o.data.vertices); z=np.empty(n*3,'f'); o.data.vertices.foreach_get('co',z); z=z.reshape(-1,3); ta=np.empty(n,'f'); tb=np.empty(n,'f'); o.data.attributes['ta'].data.foreach_get('value',ta); o.data.attributes['tb'].data.foreach_get('value',tb); k=(z[:,2]>36)&(np.hypot(z[:,0],z[:,1])<45)&(ta<13)&(tb>13)
        if k.sum(): print(o.name,k.sum(),z[k][:3],ta[k][:3],tb[k][:3])
