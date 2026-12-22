"""Moving people: Rocketbox bodies and motion capture (MIT), with cloth simulated over the motion, baked to shape keys. blender -b --python people.py -- k0,k1,.. -> out/people/pK.blend"""
import os,sys,glob
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'crowd.py')).read().split('SP=[')[0]; exec(src)
sc.render.fps=30
SP=[('Male_Adult_08','m_idle_look_around_02',0,(.33,.24,.15)),('Female_Adult_04','f_idle_neutral_03',1,(.10,.13,.20)),('Male_Adult_05','m_gestic_talk_neutral_01',0,(.27,.055,.04)),('Male_Adult_16','m_idle_neutral_04',0,(.07,.075,.07)),('Female_Adult_10','f_idle_breathe_02',1,(.34,.29,.21)),
 ('Male_Adult_12','m_gestic_listen_accept_01',0,(.40,.35,.27)),('Male_Adult_16','m_idle_waiting_01',0,(.12,.16,.10)),
 ('Male_Adult_08','m_run_fast_01',0,(.20,.15,.10)),('Female_Adult_04','f_run_fast_01',0,(.25,.06,.06)),('Male_Adult_05','m_run_neutral',0,(.12,.13,.16)),('Male_Adult_12','m_walk_neutral',0,(.36,.32,.25)),('Female_Adult_10','f_walk_fast_01',1,(.16,.11,.08)),('Male_Adult_05','m_idle_nervous_02',0,(.10,.08,.06))]
PRE=56; N=int(os.environ.get('N',150)); os.makedirs(R+'/out/people',exist_ok=True)
def verts(me): a=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',a); return a.reshape(-1,3)
def keys(o,F,step):
    o.shape_key_add(name='b'); K=o.data.shape_keys
    for i,co in enumerate(F[::step]):
        k=K.key_blocks[0] if i==0 else o.shape_key_add(name=f'k{i}',from_mix=False); k.data.foreach_set('co',co.ravel())
    K.use_relative=False; bl=K.key_blocks; f0,f1=bl[0].frame,bl[-1].frame
    for i in range(len(bl)): bl[i].interpolation='KEY_LINEAR'
    return K,f0,f1
def follow(C0,BF,run):
    """the settled cloth rides on the body: every point takes the smoothed motion of the body around it, the hem lags"""
    from mathutils import kdtree
    B0=BF[0]; t=kdtree.KDTree(len(B0)); [t.insert(p,i) for i,p in enumerate(B0)]; t.balance(); idx=np.empty((len(C0),160),int); w=np.empty((len(C0),160))
    for i,p in enumerate(C0):
        for j,(c,k,d) in enumerate(t.find_n(p,160)): idx[i,j]=k; w[i,j]=d
    s=.10+w[:,:1]*.7; w=np.exp(-((w-w[:,:1])/s)**2); w/=w.sum(1,keepdims=True); D=np.array([np.einsum('ij,ijk->ik',w,(b-B0)[idx]) for b in BF],np.float32)
    top=C0[:,2].max(); hem=np.clip((top-.25-C0[:,2])/(top-.25-C0[:,2].min()),0,1)[:,None]; out=[]; L=D[0].copy()
    a=np.arctan2(C0[:,1]-C0[:,1].mean(),C0[:,0]-C0[:,0].mean()); rad=np.stack([np.cos(a),np.sin(a),np.zeros(len(a))],1)
    for i in range(len(BF)):
        k=1-(.62 if run else .75)*hem; L=L+(D[i]-L)*k; c=C0+L
        if run: c=c+rad*hem**1.5*.045*np.sin(a*5+i*.95-hem[:,0]*3)[:,None]+np.array([0,0,1])*hem**2*.03*np.sin(a*2+i*.7)[:,None]
        else: c=c+rad*hem**1.5*.006*np.sin(a*3+i*.09)[:,None]
        out.append(c.astype(np.float32))
    return out
def drive(K,f0,f1,a,b):
    K.eval_time=f0; K.keyframe_insert('eval_time',frame=a); K.eval_time=f1; K.keyframe_insert('eval_time',frame=b)
    act=K.animation_data.action; fc=[c for l in act.layers for s in l.strips for bg in s.channelbags for c in bg.fcurves]
    for c in fc:
        for p in c.keyframe_points: p.interpolation='LINEAR'
def one(k):
    av,an,veil,colr=SP[k]; run='run' in an or 'walk' in an
    for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.import_scene.fbx(filepath=f'{R}/dl/people/{av}/{av}.fbx'); A=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; ms=[o for o in bpy.data.objects if o.type=='MESH']; S=set(bpy.data.objects)
    bpy.context.view_layer.update(); H0=max((m.matrix_world@v.co).z for m in ms for v in m.data.vertices); z0=min((m.matrix_world@v.co).z for m in ms for v in m.data.vertices)
    bpy.ops.import_scene.fbx(filepath=f'{R}/dl/anim/{an}.fbx'); B=[o for o in bpy.data.objects if o not in S and o.type=='ARMATURE'][0]; L=int(B.animation_data.action.frame_range[1])
    for b in A.pose.bones:
        if b.name in B.pose.bones: c=b.constraints.new('COPY_ROTATION'); c.target=B; c.subtarget=b.name
    A.animation_data_clear(); BF=[]
    cyc=L-1 if run else 0; s=1.74/(H0-z0)*(.95 if av[0]=='F' else 1)
    for i in range(N):
        q=(i*1.25*(1. if run else 1.)); q=1+(q%cyc if cyc else min(q,L-1)); sc.frame_set(int(q),subframe=q%1); A.matrix_world=B.matrix_world; dg=bpy.context.evaluated_depsgraph_get(); dg.update(); P=[]
        for m in ms: e=m.evaluated_get(dg); me=e.to_mesh(); co=verts(me); M=np.array(m.evaluated_get(dg).matrix_world); P.append(co@M[:3,:3].T+M[:3,3]); e.to_mesh_clear()
        BF.append(np.concatenate(P)*s)
    base=[]
    for m in ms:
        me=m.data.copy(); n=bpy.data.objects.new('b',me); sc.collection.objects.link(n); base.append(n)
        for i,q in enumerate(me.materials):
            nm=(q.name if q else '').lower(); f=[p for p in glob.glob(f'{R}/dl/people/{av}/*.png') if ('head' in nm and 'head_color' in p) or ('body' in nm and 'body_color' in p) or ('opac' in nm and 'opacity' in p)]; me.materials[i]=mat(f'q{k}_{i}',None,f[0]) if f else q
            if f and 'body' in nm:
                tt=me.materials[i].node_tree; im_=[x for x in tt.nodes if x.type=='TEX_IMAGE'][0]; mu=tt.nodes.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; mu.inputs[7].default_value=(.42,.33,.25,1); tt.links.new(im_.outputs[0],mu.inputs[6]); tt.links.new(mu.outputs[2],tt.nodes['Principled BSDF'].inputs['Base Color'])
    for o in list(bpy.data.objects):
        if o not in base: bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.object.select_all(action='DESELECT'); [p.select_set(True) for p in base]; bpy.context.view_layer.objects.active=base[0]
    if len(base)>1: bpy.ops.object.join()
    body=bpy.context.object; body.name=f'body{k}'; body.matrix_world=Matrix(); body.vertex_groups.clear(); body.modifiers.clear()
    g=min(f[:,2].min() for f in BF); c0=BF[0][:,:2].mean(0)
    for f in BF: f[:,2]-=g; f[:,:2]-=c0
    co=BF[0]; H=co[:,2].max(); hd=co[co[:,2]>H-.16]; hc=hd.mean(0); nk=co[(co[:,2]>H-.33)&(co[:,2]<H-.25)&(np.hypot(co[:,0]-hc[0],co[:,1]-hc[1])<.10)].mean(0); print(k,av,an,'L',L,'H',H,'neck',nk,flush=True)
    # simulate: PRE frames still, then the motion. The neck ring of the cloak rides on the neck.
    K,f0,f1=keys(body,BF,1); drive(K,f0,f1,PRE,PRE+N-1); body.modifiers.new('c','COLLISION'); body.collision.thickness_outer=.012; body.collision.cloth_friction=25; body.collision.damping=.5
    bpy.ops.mesh.primitive_plane_add(size=9); fl=bpy.context.object; fl.modifiers.new('c','COLLISION')
    r0=.02 if veil else .115; r1=1.60 if not run else 1.30; NR,NA=44,116; v=[];f=[];rad=[]; cc0=(hc[0],hc[1]) if veil else (nk[0],nk[1]); z=H+.03 if veil else H-.225
    for i in range(NR+1):
        r=r0+(r1-r0)*i/NR
        for j in range(NA): a=2*math.pi*j/NA; w=1+.03*noise.noise(Vector((math.cos(a)*2,math.sin(a)*2,k))); v.append((cc0[0]+r*w*math.cos(a),cc0[1]+r*w*math.sin(a),z+.02*noise.noise(Vector((3*r*math.cos(a),3*r*math.sin(a),k*3))))); rad.append(i/NR)
    for i in range(NR):
        for j in range(NA): a,b=i*NA+j,i*NA+(j+1)%NA; f.append((a,b,b+NA,a+NA))
    me=bpy.data.meshes.new(f'cl{k}'); me.from_pydata(v,[],f); me.attributes.new('rad','FLOAT','POINT').data.foreach_set('value',np.array(rad,np.float32)); cl=bpy.data.objects.new(f'cloth{k}',me); sc.collection.objects.link(cl); me.polygons.foreach_set('use_smooth',[True]*len(f)); me.materials.append(mat(f'cloth{k}',colr))
    # pinned verts follow the mean motion of the vertices near the neck or crown
    ref=hc if veil else nk; near=np.argsort(((BF[0]-ref)**2).sum(1))[:60] if not veil else np.where(co[:,2]>H-.05)[0]; tr=np.array([q[near].mean(0) for q in BF]); tr-=tr[0]
    hk=bpy.data.objects.new('hk',None); sc.collection.objects.link(hk)
    for i in range(N): hk.location=tr[i]; hk.keyframe_insert('location',frame=PRE+i)
    g=cl.vertex_groups.new(name='pin'); g.add(list(range(NA)) if not veil else [i for i,q in enumerate(rad) if q<.045],1.,'ADD'); h=cl.modifiers.new('hk','HOOK'); h.object=hk; h.vertex_group='pin'; h.falloff_type='NONE'; h.matrix_inverse=Matrix()
    cm=cl.modifiers.new('cloth','CLOTH'); cs=cm.settings; cs.quality=6; cs.mass=.35; cs.tension_stiffness=20; cs.compression_stiffness=20; cs.shear_stiffness=8; cs.bending_stiffness=.35; cs.tension_damping=8; cs.air_damping=2.; cs.vertex_group_mass='pin'; cc=cm.collision_settings; cc.distance_min=.012; cc.collision_quality=3; cc.use_self_collision=False; E_=PRE; cm.point_cache.frame_start=1; cm.point_cache.frame_end=E_; sc.frame_start=1; sc.frame_end=E_
    CF=[]
    for fr in range(1,E_+1):
        sc.frame_set(fr)
        if fr%20==0: print('F',fr,flush=True)
        if fr>=PRE: e=cl.evaluated_get(bpy.context.evaluated_depsgraph_get()); q=verts(e.data).copy(); q[:,2]=np.maximum(q[:,2],.01); CF.append(q)
    CF=follow(CF[0],BF,run); print('cloth ext',CF[-1].min(0),CF[-1].max(0),flush=True); cl.modifiers.clear(); cl.data.shape_keys and cl.shape_key_clear(); body.modifiers.clear(); body.shape_key_clear(); body.animation_data_clear()
    for o in(fl,hk): bpy.data.objects.remove(o,do_unlink=True)
    st=2 if run else 3
    for o,F in((body,BF),(cl,CF)): K,f0,f1=keys(o,F,st); K.animation_data_clear(); K.name=f'K_{o.name}'; o['period']=(L-1)/1.25 if run else 0; o['n']=len(F[::st]); o['step']=st
    sb=cl.modifiers.new('s','SUBSURF'); sb.levels=sb.render_levels=1; so=cl.modifiers.new('t','SOLIDIFY'); so.thickness=.007
    for im in list(bpy.data.images):
        if im.users==0 or im.source=='FILE' and not os.path.exists(bpy.path.abspath(im.filepath)): bpy.data.images.remove(im)
        elif im.size[0]>1024: im.scale(1024,1024)
    bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f'{R}/out/people/p{k}.blend',compress=True); print('DONE',k,flush=True)
for k in map(int,sys.argv[sys.argv.index('--')+1].split(',')): one(k)
