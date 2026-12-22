import bpy,os,sys,glob,numpy as np
from mathutils import Vector,Matrix
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; av='Male_Adult_05'
bpy.ops.import_scene.fbx(filepath=f'{R}/dl/people/{av}/{av}.fbx'); A=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; m=[o for o in bpy.data.objects if o.type=='MESH'][0]; S=set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=f'{R}/dl/anim/m_hold_bag_idle.fbx'); B=[o for o in bpy.data.objects if o not in S and o.type=='ARMATURE'][0]
for b in A.pose.bones:
    if b.name in B.pose.bones: c=b.constraints.new('COPY_ROTATION'); c.target=B; c.subtarget=b.name
sc.frame_set(60); A.animation_data_clear(); A.matrix_world=B.matrix_world; bpy.context.view_layer.update()
cu={s:[round((A.pose.bones[f'Bip01 {s} Finger{k}2'].matrix.to_quaternion().rotation_difference(A.pose.bones[f'Bip01 {s} Hand'].matrix.to_quaternion())).angle,2) for k in(1,2,3,4)] for s in 'LR'}; print('CURL',cu); s=max('LR',key=lambda q:sum(cu[q])) 
W=lambda n:(A.matrix_world@A.pose.bones[n].head)
gi={g.index:g.name for g in m.vertex_groups}; keep=[]
for v in m.data.vertices:
    w=sum(g.weight for g in v.groups if gi[g.group].startswith((f'Bip01 {s} Hand',f'Bip01 {s} Finger',f'Bip01 {s} Forearm',f'Bip01 {s} ForeTwist'))); keep.append(w>.35)
dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(m.evaluated_get(dg)); me.transform(m.matrix_world); import bmesh; bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not keep[v.index]],context='VERTS')
h=W(f'Bip01 {s} Hand'); e=W(f'Bip01 {s} Forearm'); k1=W(f'Bip01 {s} Finger1'); k4=W(f'Bip01 {s} Finger4'); t=[W(f'Bip01 {s} Finger{k}2') for k in(1,2,3,4)]; mid=[W(f'Bip01 {s} Finger{k}1') for k in(1,2,3,4)]
# grip axis along the knuckles (index to little finger), grip centre between palm and curled fingers
ax=(k1-k4).normalized(); arm=(h-e).normalized(); cen=(sum(t,Vector())/4+(k1+k4)/2+h*.0)/2; arm=(arm-ax*arm.dot(ax)).normalized(); th=ax.cross(arm); M=Matrix((ax,arm,th)).transposed().to_4x4(); M=Matrix.Translation(cen)@M; bm.transform(M.inverted()); bm.to_mesh(me); print('SIDE',s,'len',(h-e).length,'arm',(M.inverted().to_3x3()@(h-e)).normalized())
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
o=bpy.data.objects.new('hand',me); sc.collection.objects.link(o); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
for i,q in enumerate(me.materials):
    f=glob.glob(f'{R}/dl/people/{av}/*body_color*.png'); mm=bpy.data.materials.new('skin'); mm.use_nodes=True; tt=mm.node_tree; p=tt.nodes['Principled BSDF']; im=tt.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(f[0]); tt.links.new(im.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.5; p.inputs['Subsurface Weight'].default_value=.12; p.inputs['Subsurface Radius'].default_value=(.01,.004,.002); me.materials[i]=mm
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=R+'/out/hand.blend',compress=True)
bpy.ops.mesh.primitive_cylinder_add(radius=.009,depth=.24,rotation=(0,1.5708,0))
sc.world=bpy.data.worlds.new('w'); sc.world.use_nodes=True; l=bpy.data.lights.new('s','SUN'); l.energy=3; q=bpy.data.objects.new('s',l); sc.collection.objects.link(q); q.rotation_euler=(.8,.3,.5); cd=bpy.data.cameras.new('c'); c=bpy.data.objects.new('c',cd); sc.collection.objects.link(c); sc.camera=c; r=sc.render; r.engine='CYCLES'; sc.cycles.samples=16; r.threads_mode='FIXED'; r.threads=4; r.resolution_x=r.resolution_y=480
for j,p in enumerate(((0,-.1,.6),(0,-.1,-.6),(.6,-.1,.1))): c.location=p; c.rotation_euler=(Vector((0,-.06,0))-Vector(p)).to_track_quat('-Z','X').to_euler(); q.rotation_euler=c.rotation_euler; r.filepath=f'{R}/out/hh{j}.png'; bpy.ops.render.render(write_still=True)
