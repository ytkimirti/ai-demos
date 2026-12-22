"""Shot 3, 2024: the sun of late December sets behind the dome, seen from a ferry off Salacak (true bearing 236, 2.7 km). Sun disc drawn at its real 0.53 degrees."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *; import random
T=66.; F0=int(T*24); N=120; sc=build(T,dict(haze=12e-5,haze_e=.36,lights=.05,shaft=0.,clouds=0.,fire=0.)); sc['haze_col']=(.62,.25,.18); D2=math.pi/180
purge(lambda o:o.name.split('.')[0] in('gulls','pigeons','crows','storks','swallows','runners','carriers','shafts','oil_lamps','furniture','seraphim','embers','workdust') or o.name.startswith(('laity','court','candle')))
azs=lambda a:(math.cos((123-a)*D2),math.sin((123-a)*D2)); c,cd=camera(sc); cd.lens=36/(2*math.tan(2.55*D2)); cd.dof.use_dof=False
SAZ=236.2; ux,uy=azs(SAZ); dist=2700.; rx,ry=uy,-ux      # u: toward the building, r: to the right of the picture
TGT=np.array([0,0,18.]); base=-np.array([ux,uy])*dist
for f in range(F0-2,F0+N+3):
    u=(f-F0)/N; e=u; s=-23+23.0*e-.0; bob=.10*math.sin(f*.06)+.05*math.sin(f*.13+1); c.location=(base[0]+rx*(-s),base[1]+ry*(-s),-25.5+bob); look(c,(rx*(9-9*u),ry*(9-9*u),40.)); c.rotation_euler.z+=.00006*math.sin(f*.11); c.keyframe_insert('location',frame=f); c.keyframe_insert('rotation_euler',frame=f)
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
for d,n,sp,sg in((210,3,8,1),(330,6,9,1),(520,9,8.5,-1),(800,12,9,1)):
    w=d*math.tan(2.55*D2); rd=birds.R
    for k in range(n): x0=rd.uniform(-1.1,1.1)*w-sg*sp*2.; z=-25.5+d*(rd.uniform(.35,1.95)*D2); G.append(birds.row(q(d*rd.uniform(.9,1.1),x0,z),(rx*sg*sp*rd.uniform(.8,1.2),ry*sg*sp*rd.uniform(.8,1.2),rd.uniform(-.2,.5)),tc=tm,r2=rd.uniform(.3,1.4),w2=rd.uniform(.5,1.2),hz=rd.uniform(.3,1.2),w3=rd.uniform(.5,1.2),p3=rd.uniform(0,6),gl=rd.uniform(.25,.6),ta=tm-9,tb=tm+20))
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
    w=d*.06; me=bpy.data.meshes.new('mist'); me.from_pydata([q0(d,-w)[:2]+(z0,),q0(d,w)[:2]+(z0,),q0(d,w)[:2]+(z1,),q0(d,-w)[:2]+(z1,)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); [setattr(uv.data[i],'uv',v) for i,v in enumerate(((0,0),(1,0),(1,1),(0,1)))]; o=bpy.data.objects.new('mist',me); sc.collection.objects.link(o); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False
    m=bpy.data.materials.new('mist'); m.use_nodes=True; m.node_tree.nodes.clear(); tt=film.NT(m.node_tree); uvn=tt.add('ShaderNodeTexCoord').outputs['UV']; sp=tt.add('ShaderNodeSeparateXYZ',{0:uvn}); n=tt.noise(tt.add('ShaderNodeCombineXYZ',{0:tt.M('ADD',tt.M('MULTIPLY',sp.outputs[0],5),seed),1:tt.M('MULTIPLY',sp.outputs[1],1.6),2:tt.M('MULTIPLY',tt.add('ShaderNodeValue').outputs[0],0)}).outputs[0],1.,6,.55)
    a=tt.M('MULTIPLY',tt.M('MULTIPLY',tt.ss(tt.M('ADD',n,tt.M('MULTIPLY',tt.M('SUBTRACT',.5,sp.outputs[1]),.7)),.30,.80),tt.M('MULTIPLY',tt.M('SUBTRACT',1,tt.ss(sp.outputs[1],.35,1.)),tt.ss(sp.outputs[1],0,.06))),al); tt.put(tt.add('ShaderNodeOutputMaterial').inputs[0],tt.add('ShaderNodeMixShader',{0:a,1:tt.add('ShaderNodeBsdfTransparent'),2:tt.add('ShaderNodeEmission',{0:(.50,.215,.175,1),1:.30})})); me.materials.append(m)
q0=lambda d,s:(base[0]+ux*d+rx*s,base[1]+uy*d+ry*s,-37.2)
for a_ in((1560,-38,2,.30,1),(1985,-38,26,.42,7),(2230,-20,34,.42,13),(2470,-8,34,.45,21),(2600,-2,30,.45,33),(2850,0,40,.40,51)): mist(*a_)
lm=bpy.data.materials.new('lamp'); lm.use_nodes=True; pb=lm.node_tree.nodes['Principled BSDF']; pb.inputs['Emission Color'].default_value=(1,.40,.10,1); pb.inputs['Emission Strength'].default_value=9; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.17,location=(0,0,-900)); lo=bpy.context.object; lo.data.materials.append(lm); from city import height
rr_=random.Random(4)
def lampat(x,y,h):
    o=bpy.data.objects.new('lp',lo.data); sc.collection.objects.link(o); o.location=(x,y,float(height(np.array([x]),np.array([y]))[0][0])+h); s_=rr_.uniform(.6,1.25); o.scale=(s_,)*3
for i in range(-34,35):
    for d in np.arange(1500,2400,8.):      # first dry ground along this line of sight
        x,y,_=q0(d,i*6.4*d/2000); hz_=float(height(np.array([x]),np.array([y]))[0][0])
        if hz_>-36.3: lampat(*q0(d+7,i*6.4*d/2000)[:2],7.5); break
for _ in range(34): d=rr_.uniform(1900,2600); lampat(*q0(d,rr_.uniform(-1,1)*d*.045)[:2],rr_.uniform(5,16))
# one city ferry crosses in the middle distance
fo=[o for o in bpy.data.objects if o.name.split('.')[0]=='ferry']; print('FERRY',[(o.name,tuple(o.dimensions)) for o in fo])
for o in list(sc.collection.objects):
    if o.name.startswith(('ferries','wakes')): bpy.data.objects.remove(o,do_unlink=True)
for d,x0,vel,sg in():
    o=bpy.data.objects.new('hero_ferry',fo[0].data); sc.collection.objects.link(o); hd=math.atan2(ry*sg,rx*sg); o.rotation_euler=(0,0,hd+.12); o.scale=(.92,)*3
    for f in(F0-2,F0+N+2): k_=x0+vel*(f-F0)/24; w_=q0(d,k_); o.location=w_; o.keyframe_insert('location',frame=f)
    for fc_ in [c_ for a_ in [o.animation_data.action] for l_ in a_.layers for s_ in l_.strips for b_ in s_.channelbags for c_ in b_.fcurves]:
        for kp in fc_.keyframe_points: kp.interpolation='LINEAR'
    wk=[q_ for q_ in bpy.data.objects if q_.name.split('.')[0]=='wake']
for m in bpy.data.materials: m.cycles.emission_sampling='NONE'
r=sc.render; r.engine='CYCLES'; k=sc.cycles; k.max_bounces=4; k.diffuse_bounces=2; k.glossy_bounces=2; k.transparent_max_bounces=60; k.sample_clamp_indirect=4; r.use_motion_blur=True; r.motion_blur_shutter=.5
sc.view_settings.view_transform='Khronos PBR Neutral'; sc.view_settings.look='None'; sc.view_settings.exposure=.12; sc.frame_set(F0); save(sc,'sunset',F0,F0+N-1)
