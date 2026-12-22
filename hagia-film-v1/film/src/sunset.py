"""Shot 3, 2024: the sun of late December sets behind the dome, seen from a ferry off Salacak (true bearing 236, 2.7 km). Sun disc drawn at its real 0.53 degrees."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *; import random
T=66.; HF=3.75; F0=int(T*24); N=176; sc=build(T,dict(haze=12e-5,haze_e=.36,lights=.05,shaft=0.,clouds=0.,fire=0.)); sc['haze_col']=(.62,.25,.18); D2=math.pi/180
purge(lambda o:o.name.split('.')[0] in('gulls','pigeons','crows','storks','swallows','runners','carriers','shafts','oil_lamps','furniture','seraphim','embers','workdust') or o.name.startswith(('laity','court','candle')))
azs=lambda a:(math.cos((123-a)*D2),math.sin((123-a)*D2)); c,cd=camera(sc); cd.lens=36/(2*math.tan(HF*D2)); cd.dof.use_dof=False
SAZ=236.2; ux,uy=azs(SAZ); dist=2700.; rx,ry=uy,-ux      # u: toward the building, r: to the right of the picture
TGT=np.array([0,0,18.]); base=-np.array([ux,uy])*dist
for f in range(F0-2,F0+N+3):
    u=(f-F0)/N; e=u; s=-23+23.0*e-.0; bob=.10*math.sin(f*.06)+.05*math.sin(f*.13+1); c.location=(base[0]+rx*(-s),base[1]+ry*(-s),-25.5+bob); look(c,(-rx*(38+8*u),-ry*(38+8*u),-25.5+dist*.0070+2.*u)); c.rotation_euler.z+=.00006*math.sin(f*.11); c.keyframe_insert('location',frame=f); c.keyframe_insert('rotation_euler',frame=f)
SEL=(56.5-3.+25.5)/dist      # radians: centre of the disc a little under the crown of the dome
sd=np.array([ux*math.cos(SEL),uy*math.cos(SEL),math.sin(SEL)])
L=bpy.data.lights.new('sun','SUN'); so=bpy.data.objects.new('sun',L); sc.collection.objects.link(so); so.rotation_euler=Vector(sd).to_track_quat('Z','Y').to_euler(); L.angle=.53*D2; L.energy=2.4; L.color=(1,.42,.13)
# world
t=film.NT(sc.world.node_tree); g=t.add('ShaderNodeTexCoord').outputs['Generated']; s=t.add('ShaderNodeSeparateXYZ',{0:g}); el=t.M('ARCSINE',s.outputs[2]); right=t.V if 0 else None
dt=lambda v:t.add('ShaderNodeVectorMath',{0:g,1:tuple(v)},operation='DOT_PRODUCT').outputs['Value']; hx=t.M('DIVIDE',dt((rx,ry,0)),D2); hy=t.M('DIVIDE',t.M('SUBTRACT',el,SEL),D2); fr=t.M('GREATER_THAN',dt((ux,uy,0)),0)
rr=t.M('SQRT',t.M('ADD',t.M('MULTIPLY',hx,hx),t.M('MULTIPLY',t.M('MULTIPLY',hy,hy),1.10))); disc=t.M('MULTIPLY',t.M('SUBTRACT',1,t.ss(rr,.258,.270)),fr); e_=t.M('DIVIDE',el,D2)
sky=t.ramp(t.M('DIVIDE',t.M('MAXIMUM',e_,0),30),[(0,(.62,.135,.045)),(.03,(.84,.22,.055)),(.065,(.80,.27,.09)),(.10,(.50,.22,.14)),(.135,(.29,.17,.18)),(.5,(.12,.14,.24)),(1,(.05,.08,.17))]).outputs[0]
side=t.M('EXPONENT',t.M('MULTIPLY',t.M('MULTIPLY',hx,hx),-.012)); glow=t.M('ADD',t.M('MULTIPLY',.60,t.M('EXPONENT',t.M('MULTIPLY',rr,-1.7))),t.M('MULTIPLY',.26,t.M('EXPONENT',t.M('MULTIPLY',rr,-.45))))
cl=t.noise(t.add('ShaderNodeCombineXYZ',{0:t.M('MULTIPLY',hx,.33),1:t.M('MULTIPLY',e_,5.5),2:3.7}).outputs[0],.75,7,.58); cm=t.M('MULTIPLY',t.ss(cl,.50,.66),t.ss(e_,1.0,2.1))
bg=t.add('ShaderNodeBackground',{0:sky,1:t.M('ADD',.24,t.M('MULTIPLY',side,.40))}); gl=t.add('ShaderNodeBackground',{0:(1,.36,.06),1:t.M('MULTIPLY',glow,fr)}); sm_=t.add('ShaderNodeAddShader',{0:bg,1:gl})
cloud=t.add('ShaderNodeBackground',{0:(.52,.13,.085),1:t.M('ADD',.28,t.M('MULTIPLY',glow,.55))}); sm_=t.add('ShaderNodeMixShader',{0:t.M('MULTIPLY',cm,.72),1:sm_,2:cloud})
sunc=t.ramp(t.M('ADD',.5,t.M('DIVIDE',hy,.54)),[(0,(1,.20,.02)),(.5,(1,.42,.06)),(1,(1,.62,.16))]).outputs[0]; sb=t.add('ShaderNodeBackground',{0:sunc,1:t.M('MULTIPLY',disc,t.M('MULTIPLY',5.,t.M('SUBTRACT',1,t.M('MULTIPLY',cm,.75))))})
lp=t.add('ShaderNodeLightPath').outputs['Is Camera Ray']; sb2=t.add('ShaderNodeMixShader',{0:lp,1:t.add('ShaderNodeBackground',{1:0.}),2:sb}); t.put(t.add('ShaderNodeOutputWorld').inputs[0],t.add('ShaderNodeAddShader',{0:sm_,1:sb2}))
# birds between the lens and the skyline: a loose stream near, a far wheel round the dome
q0=lambda d,s:(base[0]+ux*d+rx*s,base[1]+uy*d+ry*s,-37.2); birds.R.seed(12); q=lambda d,s,z:(base[0]+ux*d+rx*s,base[1]+uy*d+ry*s,z); G=[]; tm=F0/24
for d,n,sp,sg in((150,5,8,1),(230,9,9,1),(330,12,8.5,-1),(520,16,9,1),(800,18,9,-1)):
    w=d*math.tan(HF*D2); rd=birds.R
    for k in range(n): x0=rd.uniform(-1.1,1.1)*w-sg*sp*2.; z=-25.5+d*(rd.uniform(-.5,2.4)*D2); G.append(birds.row(q(d*rd.uniform(.9,1.1),x0,z),(rx*sg*sp*rd.uniform(.8,1.2),ry*sg*sp*rd.uniform(.8,1.2),rd.uniform(-.2,.5)),tc=tm,r2=rd.uniform(.3,1.4),w2=rd.uniform(.5,1.2),hz=rd.uniform(.3,1.2),w3=rd.uniform(.5,1.2),p3=rd.uniform(0,6),gl=rd.uniform(.25,.6),ta=tm-9,tb=tm+20))
G+=birds.wheel(90,(0,0),(20,75),(48,92),tm-9,tm+20,9.5,.5); birds.flock('gulls3','gull',G)
# water: long low swell with ripples, so that the sun breaks up into a glitter path
wm=bpy.data.materials['water']; wm.use_nodes=True; wt=film.NT(wm.node_tree); wm.node_tree.nodes.clear(); wp=wt.add('ShaderNodeNewGeometry').outputs[0]; wm_=wt.add('ShaderNodeMapping',{0:wp,3:(1,1,1)}).outputs[0]; h1=wt.noise(wm_,.16,4,.6); h2=wt.noise(wm_,.9,4,.62)
hh=wt.M('ADD',h1,wt.M('MULTIPLY',h2,.30)); wb=wt.add('ShaderNodeBsdfPrincipled',{'Base Color':(.012,.020,.030),'Roughness':.10,'IOR':1.33,'Normal':wt.add('ShaderNodeBump',{'Strength':.20,'Distance':1.0,'Height':hh})}); sp_=wt.add('ShaderNodeVectorMath',{0:wp,1:(rx,ry,0)},operation='DOT_PRODUCT').outputs['Value']; dp_=wt.add('ShaderNodeVectorMath',{0:wp,1:(ux,uy,0)},operation='DOT_PRODUCT').outputs['Value']
cv_=wt.add('ShaderNodeCombineXYZ',{0:wt.M('MULTIPLY',sp_,.13),1:wt.M('MULTIPLY',dp_,.045),2:wt.M('MULTIPLY',wt.add('ShaderNodeCameraData').outputs['View Distance'],.0)}).outputs[0]; rk=wt.ss(wt.noise(cv_,1.,5,.68),.40,.68); pth=wt.M('ADD',.30,wt.M('MULTIPLY',.9,wt.M('EXPONENT',wt.M('MULTIPLY',wt.M('MULTIPLY',sp_,sp_),-.0009))))
wb=wt.add('ShaderNodeMixShader',{0:wt.M('MULTIPLY',rk,.8),1:wb,2:wt.add('ShaderNodeEmission',{0:(1,.34,.10,1),1:wt.M('MULTIPLY',pth,.50)})}); wt.put(wt.add('ShaderNodeOutputMaterial').inputs[0],wb)
def plain(n,col,em=0,ec=(1,.55,.2)):
    m=bpy.data.materials[n]; m.use_nodes=True; m.node_tree.nodes.clear(); tt=film.NT(m.node_tree); tt.put(tt.add('ShaderNodeOutputMaterial').inputs[0],tt.add('ShaderNodeBsdfPrincipled',{'Base Color':col,'Roughness':.6,'Emission Color':(*ec,1),'Emission Strength':em}))
plain('hull',(.20,.19,.19)); plain('slit',(.012,.012,.014),0); plain('frame',(.3,.28,.25)); plain('tramr',(.22,.03,.025))
# banks of evening mist between the depth layers, and the lamps of the shore road
def mist(d,z0,z1,al,seed):
    w=d*.09; me=bpy.data.meshes.new('mist'); me.from_pydata([q0(d,-w)[:2]+(z0,),q0(d,w)[:2]+(z0,),q0(d,w)[:2]+(z1,),q0(d,-w)[:2]+(z1,)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); [setattr(uv.data[i],'uv',v) for i,v in enumerate(((0,0),(1,0),(1,1),(0,1)))]; o=bpy.data.objects.new('mist',me); sc.collection.objects.link(o); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False
    m=bpy.data.materials.new('mist'); m.use_nodes=True; m.node_tree.nodes.clear(); tt=film.NT(m.node_tree); uvn=tt.add('ShaderNodeTexCoord').outputs['UV']; sp=tt.add('ShaderNodeSeparateXYZ',{0:uvn}); n=tt.noise(tt.add('ShaderNodeCombineXYZ',{0:tt.M('ADD',tt.M('MULTIPLY',sp.outputs[0],5),seed),1:tt.M('MULTIPLY',sp.outputs[1],1.6),2:tt.M('MULTIPLY',tt.add('ShaderNodeValue').outputs[0],0)}).outputs[0],1.,6,.55)
    a=tt.M('MULTIPLY',tt.M('MULTIPLY',tt.ss(tt.M('ADD',n,tt.M('MULTIPLY',tt.M('SUBTRACT',.5,sp.outputs[1]),.7)),.30,.80),tt.M('MULTIPLY',tt.M('SUBTRACT',1,tt.ss(sp.outputs[1],.35,1.)),tt.ss(sp.outputs[1],0,.06))),al); tt.put(tt.add('ShaderNodeOutputMaterial').inputs[0],tt.add('ShaderNodeMixShader',{0:a,1:tt.add('ShaderNodeBsdfTransparent'),2:tt.add('ShaderNodeEmission',{0:(.50,.215,.175,1),1:.30})})); me.materials.append(m)
q0=lambda d,s:(base[0]+ux*d+rx*s,base[1]+uy*d+ry*s,-37.2)
for a_ in((1985,-30,20,.20,7),(2230,-20,34,.28,13),(2470,-8,34,.34,21),(2600,-2,30,.34,33),(2850,0,40,.40,51)): mist(*a_)
from city import height
sc.frame_set(F0); dg=bpy.context.evaluated_depsgraph_get(); O=Vector(c.matrix_world.translation); rr_=random.Random(4); H_=[]
from collections import Counter; U3=Vector((ux,uy,0)); R3=Vector((rx,ry,0)); CN=Counter()
def seen(p): q=p-O; d=q.dot(U3); return 1450<d<3300 and abs(math.degrees(math.atan2(q.dot(R3),d)))<HF+.1 and -.5<math.degrees(math.atan2(q.z,d))<1.1
for i_ in dg.object_instances:
    if not i_.is_instance: continue
    nm=i_.object.name; p=i_.matrix_world.translation
    if not seen(p): continue
    CN[nm.split('.')[0]]+=1
    if nm.startswith(('cyp','tree','plane','pine','bush','person','p.','gull','pig','crow','stork','mist','bough','sc_')): H_.append((p.copy()+Vector((0,0,1.5))-U3*4,False,p.z,nm)); continue
    H_.append((p.copy()-U3*(6.5)+R3*rr_.uniform(-4,4)+Vector((0,0,rr_.uniform(2.,8.))),True,p.z,nm))
for o in sc.collection.objects:
    if o.type=='MESH' and o.name.startswith(('modlanes','modern','topkapi','hotelcourt','ottlanes','galata')):
        for q_ in o.data.polygons:
            if abs(q_.normal.z)<.2 and q_.normal.dot(U3)<-.3 and q_.area>4:
                p=o.matrix_world@q_.center
                if seen(p) and rr_.random()<(.10 if o.name.startswith('topkapi') else 1): H_.append((p-U3*.6,True,p.z,o.name)); CN[o.name]+=1
print('HITS',len(H_),CN.most_common(30))
W=[h for h in H_ if h[1]]; rr_.shuffle(W); vv=[];ff=[];ci=[]
def quad(p,w,h,k): i=len(vv); vv.extend([tuple(p+Vector((rx*a,ry*a,b))) for a,b in((-w,-h),(w,-h),(w,h),(-w,h))]); ff.append((i,i+1,i+2,i+3)); ci.append(k)
for p,_,z,_n in W[:1500]: quad(p,rr_.uniform(.35,.75),rr_.uniform(.5,1.),rr_.choice((0,0,0,1,1,2)))
S_=[h for h in H_ if h[2]<-28]; rr_.shuffle(S_)
for p,_,z,_n in S_[:200]: quad(p+Vector((0,0,rr_.uniform(2,6))),.42,.42,1)      # lamps of the shore road
T_=[h for h in H_ if not h[1] and -28<=h[2]<12]; rr_.shuffle(T_)
for p,_,z,_n in T_[:160]: quad(p+Vector((0,0,.5)),.34,.34,rr_.choice((0,1)))
me=bpy.data.meshes.new('lights'); me.from_pydata(vv,[],ff); me.polygons.foreach_set('material_index',ci); lo=bpy.data.objects.new('citylights',me); sc.collection.objects.link(lo); lo.visible_shadow=False
for k_,(co_,e_s) in enumerate((((1,.44,.12),3.0),((1,.56,.22),5.),((.95,.80,.55),2.2))):
    m=bpy.data.materials.new('lampq'); m.use_nodes=True; m.node_tree.nodes.clear(); tt=film.NT(m.node_tree); tt.put(tt.add('ShaderNodeOutputMaterial').inputs[0],tt.add('ShaderNodeEmission',{0:(*co_,1),1:e_s})); me.materials.append(m)
print('LIGHTS',len(ff))
# the sea near the camera: a sheet of its own with real swell in the shading, glitter under the sun
me=bpy.data.meshes.new('sea'); X0,X1=30.,2050.; me.from_pydata([q0(X0,-60)[:2]+(-36.70,),q0(X0,60)[:2]+(-36.70,),q0(X1,300)[:2]+(-36.70,),q0(X1,-300)[:2]+(-36.70,)],[],[(0,1,2,3)]); so_=bpy.data.objects.new('sea',me); sc.collection.objects.link(so_)
m=bpy.data.materials.new('sea'); m.use_nodes=True; m.node_tree.nodes.clear(); wt=film.NT(m.node_tree); wp=wt.add('ShaderNodeNewGeometry').outputs[0]; dot=lambda v:wt.add('ShaderNodeVectorMath',{0:wt.add('ShaderNodeVectorMath',{0:wp,1:tuple(-base)+(0,)},operation='ADD').outputs[0],1:v},operation='DOT_PRODUCT').outputs['Value']
S1=dot((rx,ry,0)); D1=dot((ux,uy,0)); M_=wt.M; tm_=wt.add('ShaderNodeValue'); 
for f in(F0,F0+N): tm_.outputs[0].default_value=(f-F0)/24; tm_.outputs[0].keyframe_insert('default_value',frame=f)
lin2=[kp for l_ in m.node_tree.animation_data.action.layers for s_ in l_.strips for bg in s_.channelbags for c_ in bg.fcurves for kp in c_.keyframe_points]; [setattr(kp,'interpolation','LINEAR') for kp in lin2]
def wav(fs,fd,sp,de,ro=.6): return wt.noise(wt.add('ShaderNodeCombineXYZ',{0:M_('MULTIPLY',S1,fs),1:M_('MULTIPLY',M_('ADD',D1,M_('MULTIPLY',tm_.outputs[0],1.1)),fd),2:M_('MULTIPLY',tm_.outputs[0],sp)}).outputs[0],1.,de,ro)
w1=wav(.055,.030,.10,3); w2=wav(.32,.13,.35,5,.66); w3=wav(1.5,.55,.8,3)
crest=M_('ADD',M_('MULTIPLY',w1,.35),M_('ADD',M_('MULTIPLY',w2,.45),M_('MULTIPLY',w3,.20))); ang=M_('DIVIDE',M_('DIVIDE',S1,D1),D2)      # degrees off the sun's bearing
off=M_('SUBTRACT',ang,0.); near=M_('DIVIDE',500.,M_('ADD',D1,250.)); path=M_('EXPONENT',M_('MULTIPLY',M_('MULTIPLY',off,off),-.42)); 
facet=wt.ss(crest,.44,.60); dark=wt.ss(crest,.36,.52); hl=wt.ss(crest,M_('SUBTRACT',.625,M_('MULTIPLY',path,.095)),M_('SUBTRACT',.665,M_('MULTIPLY',path,.095)))
col=wt.mix(dark,(.040,.040,.062),(.17,.115,.125)); col=wt.mix(M_('MULTIPLY',facet,M_('ADD',.25,M_('MULTIPLY',path,.6))),col,(.62,.25,.11)); far_=wt.ss(D1,700.,1700.); col=wt.mix(M_('MULTIPLY',far_,.55),col,(.36,.17,.12))
em=wt.add('ShaderNodeEmission',{0:col,1:.62}); gl_=wt.add('ShaderNodeEmission',{0:(1,.46,.13,1),1:M_('MULTIPLY',hl,M_('ADD',.10,M_('MULTIPLY',path,3.4)))}); ad=wt.add('ShaderNodeAddShader',{0:em,1:gl_}); wt.put(wt.add('ShaderNodeOutputMaterial').inputs[0],ad); me.materials.append(m)
for o in list(sc.collection.objects):
    if o.name.startswith(('ferries','wakes')): bpy.data.objects.remove(o,do_unlink=True)
for o in list(sc.collection.objects):
    if o.type=='MESH' and o.name not in('sea','citylights') and len(o.data.vertices):
        bb=[(o.matrix_world@Vector(q))-O for q in o.bound_box]; ds=[q.dot(U3) for q in bb]
        if max(ds)<1300 and min(ds)>-600 and max(q.z for q in bb)>-9: print('GONE',o.name,[round(d) for d in(min(ds),max(ds))]); bpy.data.objects.remove(o,do_unlink=True) if not o.name.startswith(('gull','mist')) else None
fo=bpy.data.objects.get('ferry') or [o for o in bpy.data.objects if o.name.split('.')[0]=='ferry'][0]; print('FERRY',tuple(fo.dimensions),[m.name for m in fo.data.materials])
fm=bpy.data.materials['slit']; plain('slit',(.035,.035,.04)); plain('panel_',(.05,.03,.02),.9,(1,.50,.17)); plain('hull',(.13,.125,.13)); plain('frame',(.10,.09,.09))
def linear(o):
    for l_ in o.animation_data.action.layers:
        for s_ in l_.strips:
            for bg in s_.channelbags:
                for c_ in bg.fcurves:
                    for kp in c_.keyframe_points: kp.interpolation='LINEAR'
for d,x0,vel,sg,sc_ in((905,-52,3.6,1,.72),(1330,80,-3.4,-1,.80)):
    o=bpy.data.objects.new('hero_ferry',fo.data); sc.collection.objects.link(o); hd=math.atan2(ry*sg,rx*sg); o.rotation_euler=(0,0,hd+.10); o.scale=(sc_,)*3
    wk=bpy.data.meshes.new('wk'); L_=70; wk.from_pydata([(-20,-2.5,.55),(-20,2.5,.55),(-20-L_,5,.55),(-20-L_,-5,.55)],[],[(0,1,2,3)]); wo=bpy.data.objects.new('wk',wk); sc.collection.objects.link(wo); wo.parent=o; mm=bpy.data.materials.new('wk'); mm.use_nodes=True; mm.node_tree.nodes.clear(); tt=film.NT(mm.node_tree); ox=tt.add('ShaderNodeSeparateXYZ',{0:tt.add('ShaderNodeTexCoord').outputs['Object']}).outputs[0]; al=tt.M('MULTIPLY',tt.ss(ox,-20-L_,-20),.5); tt.put(tt.add('ShaderNodeOutputMaterial').inputs[0],tt.add('ShaderNodeMixShader',{0:al,1:tt.add('ShaderNodeBsdfTransparent'),2:tt.add('ShaderNodeEmission',{0:(.55,.36,.30,1),1:.7})})); wk.materials.append(mm)
    for f in(F0-2,F0+N+2): o.location=q0(d,x0+vel*(f-F0)/24); o.keyframe_insert('location',frame=f)
    linear(o)
# small fishing boats near the shore, dark with one lamp
for d,x0,vel in((620,30,.25),(655,38,.2),(900,-62,.5),(1050,8,-.3)):
    bv=[(-3.4,0,.4),(-2.6,-1.1,.9),(2.2,-1.1,.8),(3.8,0,1.5),(2.2,1.1,.8),(-2.6,1.1,.9),(-2.4,0,0),(2.6,0,0),(-1.6,-.8,.9),(-.1,-.8,.9),(-.1,-.8,2.5),(-1.6,-.8,2.5),(-1.6,.8,.9),(-.1,.8,.9),(-.1,.8,2.5),(-1.6,.8,2.5)]; bf=[(0,1,6),(1,2,7,6),(2,3,7),(3,4,7),(4,5,6,7),(5,0,6),(0,1,2,3,4,5),(8,9,10,11),(13,12,15,14),(9,13,14,10),(12,8,11,15),(11,10,14,15)]
    bm_=bpy.data.meshes.new('boat'); bm_.from_pydata(bv,[],bf); bm_.materials.append(bpy.data.materials['frame']); bo=bpy.data.objects.new('boat',bm_); sc.collection.objects.link(bo); bo.rotation_euler=(0,0,math.atan2(ry,rx)+rr_.uniform(-.5,.5)); bo.scale=(1.25,)*3
    for f in range(F0-6,F0+N+7,6): q_=q0(d,x0+vel*(f-F0)/24); bo.location=(q_[0],q_[1],-36.9+.12*math.sin(f*.09+d)); bo.keyframe_insert('location',frame=f)
fill=bpy.data.lights.new('fill','SUN'); fio=bpy.data.objects.new('fill',fill); sc.collection.objects.link(fio); fio.rotation_euler=Vector((-ux,-uy,.55)).to_track_quat('Z','Y').to_euler(); fill.energy=.16; fill.color=(.55,.62,1.); fill.angle=1.2
for m in bpy.data.materials: m.cycles.emission_sampling='NONE'
r=sc.render; r.engine='CYCLES'; k=sc.cycles; k.max_bounces=4; k.diffuse_bounces=2; k.glossy_bounces=2; k.transparent_max_bounces=60; k.sample_clamp_indirect=4; r.use_motion_blur=True; r.motion_blur_shutter=.5
sc.view_settings.view_transform='Khronos PBR Neutral'; sc.view_settings.look='None'; sc.view_settings.exposure=.12; sc.frame_set(F0); save(sc,'sunset',F0,F0+N-1)
