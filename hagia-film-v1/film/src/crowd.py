"""Standing people of 562: Rocketbox bodies (MIT), posed, with a real cloth simulation of a paenula (hole for the head) or a veil over the head. Saves out/crowd.blend"""
import bpy,os,math,sys,random,glob
import numpy as np
from mathutils import Vector,Matrix,noise
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=70
COL=bpy.data.collections.new('people'); 
def mat(nm,colr,img=None):
    m=bpy.data.materials.new(nm); m.use_nodes=True; t=m.node_tree; p=t.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=.9; p.inputs['Specular IOR Level'].default_value=.15
    A=lambda k,**kw:(lambda n:[setattr(n,a,b) for a,b in kw.items()] and n or n)(t.nodes.new(k))
    if img: i=A('ShaderNodeTexImage'); i.image=bpy.data.images.load(img); t.links.new(i.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.55; return m
    o=A('ShaderNodeTexCoord'); n=A('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=5; n.inputs['Detail'].default_value=8; t.links.new(o.outputs['Object'],n.inputs['Vector']); w=A('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=420; w.inputs['Detail'].default_value=2; t.links.new(o.outputs['Object'],w.inputs['Vector'])
    mx=A('ShaderNodeMix',data_type='RGBA'); mx.inputs[6].default_value=(*[c*.45 for c in colr],1); mx.inputs[7].default_value=(*[min(1,c*1.35) for c in colr],1); t.links.new(n.outputs[0],mx.inputs[0])
    uv=A('ShaderNodeAttribute',attribute_name='rad'); bd=A('ShaderNodeMapRange'); bd.inputs[1].default_value=.905; bd.inputs[2].default_value=.91; b2=A('ShaderNodeMapRange'); b2.inputs[1].default_value=.965; b2.inputs[2].default_value=.97; ml=A('ShaderNodeMath',operation='SUBTRACT'); t.links.new(uv.outputs['Fac'],bd.inputs[0]); t.links.new(uv.outputs['Fac'],b2.inputs[0]); t.links.new(bd.outputs[0],ml.inputs[0]); t.links.new(b2.outputs[0],ml.inputs[1])
    m2=A('ShaderNodeMix',data_type='RGBA'); m2.inputs[7].default_value=(.42,.27,.07,1) if sum(colr)<.5 else (.16,.03,.04,1); t.links.new(ml.outputs[0],m2.inputs[0]); t.links.new(mx.outputs[2],m2.inputs[6]); t.links.new(m2.outputs[2],p.inputs['Base Color']); p.inputs['Sheen Weight'].default_value=.35; p.inputs['Sheen Roughness'].default_value=.4
    bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.002; t.links.new(w.outputs[0],bp.inputs['Height']); t.links.new(bp.outputs[0],p.inputs['Normal']); p.subsurface_method if 0 else None; return m
SP=[('Male_Adult_08',0,(.33,.24,.15)),('Female_Adult_04',1,(.10,.13,.20)),('Male_Adult_05',0,(.27,.055,.04)),('Male_Adult_12',0,(.40,.35,.27)),('Female_Adult_10',1,(.34,.29,.21)),('Male_Adult_16',0,(.07,.075,.07)),('Male_Adult_08',1,(.12,.075,.045)),('Female_Adult_04',1,(.25,.045,.06))]
bpy.ops.mesh.primitive_plane_add(size=9); bpy.context.object.modifiers.new('c','COLLISION'); bpy.context.object.collision.thickness_outer=.01
for k,(av,veil,colr) in enumerate([SP[i] for i in (0,1,2,4,5)]):
    random.seed(k); before=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f'{R}/dl/people/{av}/{av}.fbx'); new=[o for o in bpy.data.objects if o not in before]
    arm=[o for o in new if o.type=='ARMATURE'][0]; ms=[o for o in new if o.type=='MESH']; pb=arm.pose.bones
    pass
    bpy.context.view_layer.update()
    def aim(bn,child,d,w=1.):
        b=pb.get(bn); 
        if not b: print('no bone',bn); return
        c=pb.get(child); M=arm.matrix_world; cur=(M@c.head-M@b.head).normalized(); q=cur.rotation_difference(Vector(d).normalized()); mw=M@b.matrix; h=mw.translation.copy(); nm=Matrix.Translation(h)@q.to_matrix().to_4x4()@Matrix.Translation(-h)@mw; b.matrix=M.inverted()@nm; bpy.context.view_layer.update()
    # facing: Rocketbox looks along -Y after import
    for s,sg in(('L',1),('R',-1)):
        e=(.16+.05*random.random())*sg; aim(f'Bip01 {s} UpperArm',f'Bip01 {s} Forearm',(e,-.10-.12*random.random(),-.95)); 
        up=random.choice((.05,.45,.75)) if k in(0,2,4) else .02; aim(f'Bip01 {s} Forearm',f'Bip01 {s} Hand',(-.28*sg if up>.1 else .03*sg,-.75 if up>.1 else -.25,up if up>.1 else -.95))
    dg=bpy.context.evaluated_depsgraph_get(); parts=[]
    for o in ms:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); n=bpy.data.objects.new('b',me); sc.collection.objects.link(n); parts.append(n)
        for i,s in enumerate(me.materials):
            nm=(s.name if s else '').lower(); f=[p for p in glob.glob(f'{R}/dl/people/{av}/*.png') if ('head' in nm and 'head_color' in p) or ('body' in nm and 'body_color' in p) or ('opac' in nm and 'opacity' in p)]; me.materials[i]=mat(f'p{k}_{i}',None,f[0]) if f else s
    for o in new: bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.object.select_all(action='DESELECT'); [p.select_set(True) for p in parts]; bpy.context.view_layer.objects.active=parts[0]; 
    if len(parts)>1: bpy.ops.object.join()
    body=bpy.context.object; body.name=f'body{k}'; co=np.empty(len(body.data.vertices)*3,np.float32); body.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); s=1.74/co[:,2].max() if co[:,2].max()>0 else 1; s=s*(.95 if av[0]=='F' else 1); co*=s; body.data.vertices.foreach_set('co',co.ravel()); body.data.update(); H=co[:,2].max(); hd=co[co[:,2]>H-.16]; hc=hd.mean(0); nk=co[(co[:,2]>H-.33)&(co[:,2]<H-.25)&(abs(co[:,0])<.09)].mean(0); print(k,av,'H',H,'neck',nk)
    body.modifiers.new('c','COLLISION'); body.collision.thickness_outer=.012; body.collision.cloth_friction=25
    # cloth disc
    r0=.02 if veil else .115; r1=1.66 if veil else 1.66; NR,NA=50,130; v=[];f=[];rad=[]; c0=(hc[0],hc[1]+.01) if veil else (nk[0],nk[1]); z0=H+.03 if veil else H-.225
    for i in range(NR+1):
        r=r0+(r1-r0)*i/NR
        for j in range(NA): a=2*math.pi*j/NA; w=1+.03*noise.noise(Vector((math.cos(a)*2,math.sin(a)*2,k))); v.append((c0[0]+r*w*math.cos(a),c0[1]+r*w*math.sin(a),z0+.02*noise.noise(Vector((3*r*math.cos(a),3*r*math.sin(a),k*3))))); rad.append(i/NR)
    for i in range(NR):
        for j in range(NA): a,b=i*NA+j,i*NA+(j+1)%NA; f.append((a,b,b+NA,a+NA))
    me=bpy.data.meshes.new(f'cl{k}'); me.from_pydata(v,[],f); me.attributes.new('rad','FLOAT','POINT').data.foreach_set('value',np.array(rad,np.float32)); cl=bpy.data.objects.new(f'cl{k}',me); sc.collection.objects.link(cl); me.polygons.foreach_set('use_smooth',[True]*len(f))
    g=cl.vertex_groups.new(name='pin'); g.add(list(range(NA)) if not veil else [i for i,q in enumerate(rad) if q<.045],1.,'ADD'); cm=cl.modifiers.new('cloth','CLOTH'); cs=cm.settings; cs.quality=6; cs.mass=.35; cs.tension_stiffness=20; cs.compression_stiffness=20; cs.shear_stiffness=8; cs.bending_stiffness=.35; cs.tension_damping=8; cs.air_damping=2.; cs.vertex_group_mass='pin'; cc=cm.collision_settings; cc.distance_min=.012; cc.collision_quality=3; cc.use_self_collision=not veil; cc.self_distance_min=.008; cm.point_cache.frame_end=70
    for fr in range(1,71): sc.frame_set(fr)
    dg=bpy.context.evaluated_depsgraph_get(); res=bpy.data.meshes.new_from_object(cl.evaluated_get(dg)); bpy.data.objects.remove(cl,do_unlink=True); co=np.empty(len(res.vertices)*3,np.float32); res.vertices.foreach_get('co',co); co=co.reshape(-1,3); print('cloth z',co[:,2].min(),co[:,2].max()); co[:,2]=np.maximum(co[:,2],.008); res.vertices.foreach_set('co',co.ravel())
    res.materials.append(mat(f'cloth{k}',colr)); body.modifiers.clear(); no=bpy.data.objects.new(f'per{k}',res); sc.collection.objects.link(no)
    sb=no.modifiers.new('s','SUBSURF'); sb.levels=sb.render_levels=1; so=no.modifiers.new('t','SOLIDIFY'); so.thickness=.007
    dg=bpy.context.evaluated_depsgraph_get(); me2=bpy.data.meshes.new_from_object(no.evaluated_get(dg)); no.modifiers.clear(); no.data=me2; bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); no.select_set(True); bpy.context.view_layer.objects.active=no; bpy.ops.object.join(); no.location=(k*1.15,0,0); no.name=f'person{k}'; print('DONE',k,len(no.data.polygons),flush=True); bpy.ops.wm.save_as_mainfile(filepath=R+'/out/crowd_part.blend',copy=True)
# look: backs, lit from behind the crowd
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.12,.16,1)
l=bpy.data.lights.new('s','SUN'); l.energy=4; o=bpy.data.objects.new('s',l); sc.collection.objects.link(o); o.rotation_euler=(math.radians(-62),0,math.radians(25)); cd=bpy.data.cameras.new('c'); c=bpy.data.objects.new('c',cd); sc.collection.objects.link(c); c.location=(4,9.5,1.6); c.rotation_euler=(math.radians(86),0,math.pi); cd.lens=36; sc.camera=c

for im in list(bpy.data.images):
    if im.source=='FILE' and not os.path.exists(bpy.path.abspath(im.filepath)): bpy.data.images.remove(im)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=R+'/out/crowd.blend',compress=True)
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.render.threads_mode='FIXED'; sc.render.threads=4; sc.render.resolution_x=1500; sc.render.resolution_y=560; sc.render.filepath=R+'/out/crowd.png'; bpy.ops.render.render(write_still=True)
