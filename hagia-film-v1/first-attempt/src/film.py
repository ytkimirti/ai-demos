import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import hagia,city,fx
sc=C.scene; pi=math.pi; NF=int(DUR*FPS)
def interp(keys,t,smooth=True):
    ts=[k[0] for k in keys]; v=np.array([np.atleast_1d(k[1]) for k in keys],float); n=len(ts)
    if t<=ts[0]: return v[0]
    if t>=ts[-1]: return v[-1]
    i=max(j for j in range(n) if ts[j]<=t); h=ts[i+1]-ts[i]; u=(t-ts[i])/h
    if not smooth: u=u*u*(3-2*u); return v[i]*(1-u)+v[i+1]*u
    m=lambda j:(v[min(j+1,n-1)]-v[max(j-1,0)])/(ts[min(j+1,n-1)]-ts[max(j-1,0)])
    return (2*u**3-3*u**2+1)*v[i]+(u**3-2*u**2+u)*h*m(i)+(-2*u**3+3*u**2)*v[i+1]+(u**3-u**2)*h*m(i+1)
POS=[(0,(-66,-49,2.5)),(1.2,(-67.5,-50.5,3.6)),(3.7,(-73,-57,11.5)),(7.8,(-80,-82,17)),(9.6,(-72,-62,8)),(11.4,(-66,-60,13)),(12.8,(-44,-70,23)),(14.4,(10,-84,39)),(16.2,(66,-60,52)),(18.4,(84,-28,54)),(20.8,(86,-12,53)),(23.6,(84,-6,53)),(26,(88,0,57)),(28,(94,6,62)),(30.3,(58,6,88)),(32,(14,1,82)),(33.0,(2,0,60)),(34,(0,0,45)),(35.5,(-3,0,24)),(37.5,(-2,0,8.5)),(40,(2,0,4.6)),(41.8,(-5,0,3.4)),(43.2,(-22,0,2.8)),(44.3,(-41,0,2.9)),(45.2,(-57,-.5,3.3)),(46.2,(-73,-2,4.6)),(47.2,(-85,-5,6)),(48.3,(-92,-11,12)),(49.4,(-101,-27,21)),(50.8,(-117,-74,34)),(52.3,(-126,-150,42)),(54,(-126,-238,41)),(55.5,(-124,-325,41)),(56.9,(-136,-440,54)),(58.2,(-116,-556,70)),(59.4,(-82,-590,78)),(60.6,(-62,-520,77)),(61.8,(-54,-410,68)),(63.2,(-58,-305,55)),(65,(-72,-232,48)),(68,(-80,-196,45))]
TGT=[(0,(-24,-9,16.8)),(4,(-12,0,16.5)),(7.8,(-8,-6,13)),(9.6,(-28,-24,10)),(11.4,(-24,-18,15)),(12.8,(-14,-12,20)),(14.4,(0,-5,27)),(16.2,(2,0,35)),(18.4,(6,0,38)),(23.6,(7,0,37)),(26,(6,0,35)),(28,(4,0,34)),(30.3,(0,0,40)),(31,(0,0,40)),(47,(-20,0,24)),(50.6,(-10,0,27)),(54,(-6,0,24)),(55.5,(-10,-20,20)),(56.9,(-24,-110,20)),(58.2,(-24,-250,24)),(59.4,(-20,-260,22)),(60.6,(-12,-160,22)),(61.8,(-6,-40,24)),(63.2,(-3,0,27)),(68,(0,0,31))]
YP=[(30.6,None),(32,(215,-80)),(33.2,(270,-86)),(34.2,(330,-78)),(35.4,(360,-25)),(36.7,(364,40)),(37.8,(385,80)),(38.8,(420,84)),(39.8,(462,82)),(41.2,(528,46)),(42.5,(540,4)),(44.9,(540,3)),(46.0,(598,5)),(47.1,(664,10)),(48.2,(712,13)),(49.4,(736,6)),(50.6,None)]
LENS=[(0,26),(8,26),(10,22),(12,24),(17,30),(22,31),(26,30),(31,24),(34,17.5),(36.5,16.5),(41,16.5),(42.5,20),(46,21),(50,26),(52.3,32),(55.5,40),(57,46),(58.4,52),(59.8,56),(61.2,48),(63.2,37),(68,36)]
FOCUS=[(0,30),(7.5,70),(10,40),(13,70),(24,72),(30,60),(34,30),(42,18),(46,60),(52,180),(58,400),(66,230)]
#      T   sun azimuth(true) elevation
SUN=[(0,(95,-9)),(6.5,(100,-7)),(8.6,(140,7)),(10.5,(154,15)),(14,(160,20)),(18.4,(170,28)),(21,(184,28)),(28.3,(206,20)),(30.2,(112,17)),(31.8,(118,24)),(34,(160,40)),(44,(164,42)),(47,(218,34)),(50,(232,29)),(54,(246,20)),(58,(258,14)),(60.8,(262,11.5)),(62.6,(270,8.5)),(63.8,(282,4)),(65.2,(294,0.0)),(68,(301,-3.2))]
DIM=[(0,1.),(26.9,1.),(28.3,.28),(30.1,.28),(31.1,1.),(99,1.)]     # the dust of 558 hides the sun
SHK=[(0,0.),(20.9,0.),(21.6,.05),(23.5,.09),(24.2,.26),(26.4,.24),(28.,0.),(99,0.)]     # tremor in degrees
#      T  exposure haze(1e-5/m) haze_e fire lights shaft clouds
MOOD=[(0,(-.35,55,.012,1,.25,0,.5)),(6.5,(.3,60,.02,.8,.2,0,.5)),(8.6,(.6,50,.22,.25,0,0,.5)),(11,(.65,30,.45,0,0,0,.6)),(18,(.05,20,.58,0,0,0,.65)),(24,(-.05,20,.55,0,0,0,.5)),(27.5,(.05,24,.5,0,0,0,.6)),(29,(.75,34,.36,0,0,0,.6)),(31.0,(.45,24,.40,0,0,0,.4)),(32.6,(.8,40,.3,0,0,.02,.3)),(33.4,(1.9,50,.10,0,0,.12,.3)),(35,(1.85,55,.06,0,0,.13,.3)),(42.4,(1.95,55,.06,0,0,.14,.3)),(43.2,(2.0,70,.08,0,0,.13,.4)),(43.9,(1.7,70,.12,0,0,.11,.4)),(44.6,(1.0,40,.35,0,0,.05,.5)),(44.8,(.6,16,.6,0,0,0,.6)),(47.5,(.6,16,.6,0,0,0,.6)),(49.6,(.25,16,.6,0,0,0,.6)),(52,(.08,9,.50,0,0,0,.7)),(58,(.42,7,.40,0,0,0,.6)),(61,(.60,6,.34,0,.03,0,.6)),(62.8,(.78,6,.32,0,.15,0,.6)),(64.2,(1.45,7,.24,0,.7,0,.7)),(65.4,(1.85,8,.17,0,.95,0,.7)),(68,(2.0,9,.12,0,1.0,0,.7))]
HC=[(0,(.10,.10,.17)),(8.6,(.55,.42,.40)),(11,(.55,.62,.74)),(20,(.48,.60,.78)),(27.6,(.60,.58,.56)),(29.4,(.56,.50,.43)),(31.4,(.66,.62,.60)),(34,(.55,.63,.74)),(46,(.48,.60,.78)),(53,(.50,.60,.74)),(58,(.62,.63,.68)),(61,(.66,.63,.64)),(63,(.68,.56,.54)),(65,(.52,.38,.36)),(68,(.50,.33,.27))]
def cam_track():
    P=[];Y=[]; tr=lambda t:(lambda d:(math.degrees(math.atan2(d[1],d[0])),math.degrees(math.atan2(d[2],math.hypot(d[0],d[1])))))(interp(TGT,t)-interp(POS,t))
    a=tr(30.6); a=(a[0]%360,a[1]); z=tr(50.6); z=(z[0]%360+720 if z[0]%360<180 else z[0]%360+360,z[1]); yp=[(t,k if k else (a if t<40 else z)) for t,k in YP]
    for f in range(-40,NF+41):
        t=max(0,min(DUR,f/FPS)); P.append(interp(POS,t))
        if t<30.6: q=tr(t); q=(q[0]%360,q[1])
        elif t>50.6: q=tr(t); q=(q[0]%360+(720 if q[0]%360<180 else 360),q[1])
        else: q=interp(yp,t)
        Y.append(q)
    k=np.exp(-.5*(np.arange(-24,25)/8.)**2); k/=k.sum(); P=np.array(P);Y=np.array(Y,float); P=np.stack([np.convolve(P[:,i],k,'same') for i in range(3)],1); Y=np.stack([np.convolve(Y[:,i],k,'same') for i in range(2)],1); return P[40:-40],Y[40:-40]
def fc(ob,path,vals,idx=-1,frames=None):
    for f,v in zip(frames if frames is not None else range(len(vals)),vals):
        o=ob; 
        setp=path
        if path.startswith('["'): o[path[2:-2]]=v
        elif idx>=0: getattr(o,path)[idx]=v
        else: setattr(o,path,v)
        o.keyframe_insert(setp,index=idx,frame=f)
def linear():
    for a in bpy.data.actions:
        for l in a.layers:
            for s in l.strips:
                for b in s.channelbags:
                    for c in b.fcurves:
                        for k in c.keyframe_points: k.interpolation='LINEAR'
def cull():
    """drop faces that are not born yet or already gone, in 1 s steps: they are invisible, but every ray had to pass through them"""
    from hagia import GN,GT
    g=GN('cull'); t=GT(g); T=t.add('GeometryNodeInputSceneTime').outputs['Seconds']; f=t.M('FLOOR',T); d=t.add('GeometryNodeDeleteGeometry',domain='FACE'); t.put(d.inputs[0],t.add('NodeGroupInput').outputs[0])
    t.put(d.inputs['Selection'],t.M('MAXIMUM',t.M('GREATER_THAN',t.na('fa'),t.M('ADD',f,1.1)),t.M('LESS_THAN',t.na('fb'),t.M('SUBTRACT',f,.6)))); t.put(t.add('NodeGroupOutput').inputs[0],d.outputs[0]); n=0
    for o in bpy.context.scene.objects:
        if o.type!='MESH' or o.modifiers or 'ta' not in o.data.attributes or not len(o.data.polygons): continue
        me=o.data; A,B=np.empty(len(me.vertices),np.float32),np.empty(len(me.vertices),np.float32); me.attributes['ta'].data.foreach_get('value',A); me.attributes['tb'].data.foreach_get('value',B)
        if A.max()<=0 and B.min()>=68: continue
        li=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',li); ls=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('loop_start',ls)
        for nm,v in(('fa',np.minimum.reduceat(A[li],ls)),('fb',np.maximum.reduceat(B[li],ls))): me.attributes.new(nm,'FLOAT','FACE').data.foreach_set('value',v)
        o.modifiers.new('cull','NODES').node_group=g; n+=1
    print('CULL',n)
def build(detail=True):
    bpy.ops.wm.read_factory_settings(use_empty=True); global sc; sc=C.scene; lib_sc=sc
    if sc.world is None: sc.world=bpy.data.worlds.new('w')
    for k,v in(('T',0.),('haze',0.),('haze_e',0.),('fire',0.),('lights',0.),('shaft',0.),('clouds',0.)): sc[k]=v
    sc['haze_col']=(1.,1.,1.)
    MATS.clear(); build_materials(); sc.render.fps=FPS; sc.frame_start=0; sc.frame_end=NF-1
    cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.sensor_width=36; cd.clip_end=6e4; cd.clip_start=.05; cd.dof.use_dof=True; cd.dof.aperture_fstop=1.8
    hagia.build_all(); fx.fxmats(); A=city.build_all(cam); __import__('interior').court(dict(A,tree=A['ctree'])); az,el=[math.radians(v) for v in SUN[-6][1]]; th=math.radians(123-524); el=math.radians(41); fx.build_all(cam,A,(math.cos(th)*math.cos(el),math.sin(th)*math.cos(el),math.sin(el)))
    cull()
    P,Y=cam_track(); tq=np.arange(len(Y))/FPS; am=np.array([interp(SHK,t,False)[0] for t in tq]); Y=Y+(am[:,None]*np.stack([np.sin(tq*47)+.7*np.sin(tq*71+1)+.5*np.sin(tq*29+2),np.sin(tq*53+3)+.7*np.sin(tq*37)+.5*np.sin(tq*83+1)],1)) if 1 else Y; cam.rotation_mode='XYZ'
    for i in range(3): fc(cam,'location',P[:NF,i].tolist(),i)
    fc(cam,'rotation_euler',np.radians(Y[:NF,1]+90).tolist(),0); fc(cam,'rotation_euler',[0.]*1,1); fc(cam,'rotation_euler',np.radians(Y[:NF,0]-90).tolist(),2)
    st=list(range(0,NF+5,5)); tt=[f/FPS for f in st]
    fc(cd,'lens',[float(interp(LENS,t,False)[0]) for t in tt],frames=st); fc(cd.dof,'focus_distance',[float(interp(FOCUS,t,False)[0]) for t in tt],frames=st)
    fc(sc,'["T"]',[0.,NF/FPS],frames=[0,NF]); M=np.array([interp(MOOD,t,False) for t in tt])
    fc(sc.view_settings,'exposure',M[:,0].tolist(),frames=st) if False else None
    sc['ev']=0.; fc(sc,'["ev"]',M[:,0].tolist(),frames=st); d=sc.view_settings.driver_add('exposure').driver; d.type='SUM'; vv=d.variables.new(); vv.targets[0].id_type='SCENE'; vv.targets[0].id=sc; vv.targets[0].data_path='["ev"]'
    for i,n,k in((1,'haze',1e-5),(2,'haze_e',1),(3,'fire',1),(4,'lights',1),(5,'shaft',1),(6,'clouds',1)): fc(sc,f'["{n}"]',(M[:,i]*k).tolist(),frames=st)
    for f,t in zip(st,tt): sc['haze_col']=tuple(float(x) for x in interp(HC,t,False)); sc.keyframe_insert('["haze_col"]',frame=f)
    # sun, moon and sky
    S=np.array([interp(SUN,t,False) for t in tt]); L=bpy.data.lights.new('sun','SUN'); so=bpy.data.objects.new('sun',L); sc.collection.objects.link(so); L.angle=math.radians(.9); so.rotation_mode='XYZ'
    fc(so,'rotation_euler',[math.radians(90-max(e,.6)) for a,e in S],0,st); fc(so,'rotation_euler',[math.radians(123-a+90) for a,e in S],2,st)
    fc(L,'energy',[float(9.5*sm(-1.5,14,e)**.8*interp(DIM,t,False)[0]) for t,(a,e) in zip(tt,S)],frames=st)
    for i in range(3): fc(L,'color',[float(lerp((1,.40,.14)[i],(1,.93,.83)[i],sm(-1,27 if tt[k]>56 else 22,e))) for k,(a,e) in enumerate(S)],i,st)
    w=sc.world; w.use_nodes=True; w.node_tree.nodes.clear(); t=NT(w.node_tree); sky=t.add('ShaderNodeTexSky',sky_type='MULTIPLE_SCATTERING'); sky.sun_disc=False
    fc(sky,'sun_elevation',[math.radians(max(e,-6)) for a,e in S],frames=st); fc(sky,'sun_rotation',[math.radians(a-33) for a,e in S],frames=st)
    g=t.add('ShaderNodeTexCoord').outputs['Generated']; s=t.add('ShaderNodeSeparateXYZ',{0:g}); z=t.M('MAXIMUM',s.outputs[2],.03); T=t.scn('T')
    cv=t.add('ShaderNodeCombineXYZ',{0:t.M('ADD',t.M('DIVIDE',s.outputs[0],z),t.M('MULTIPLY',T,.05)),1:t.M('DIVIDE',s.outputs[1],z),2:t.M('MULTIPLY',T,.03)}).outputs[0]
    n=t.noise(cv,.55,9,.58,noise_dimensions='3D'); n2=t.noise(t.add('ShaderNodeVectorMath',{0:cv,1:(.18,.1,0)},operation='ADD').outputs[0],.55,5,.58)
    cl=t.M('MULTIPLY',t.ss(n,t.M('SUBTRACT',.68,t.M('MULTIPLY',t.scn('clouds'),.32)),.78),t.ss(s.outputs[2],.02,.16)); base=sky.outputs[0]
    lit=t.mix(t.ss(t.M('SUBTRACT',n,n2),-.08,.10),t.mix(.55,base,(.25,.27,.32),'MULTIPLY'),t.mix(.55,t.vmul(base,(2.2,2.0,1.8)),(1.0,.9,.8),'MULTIPLY')); col=t.mix(t.M('MULTIPLY',cl,.85),base,lit)
    hz=t.M('SUBTRACT',1,t.ss(t.M('ABSOLUTE',s.outputs[2]),.0,.10)); hcol=t.vmul(t.attr('haze_col','VIEW_LAYER').outputs['Color'],(1,1,1)); hs=t.add('ShaderNodeVectorMath',{0:hcol},operation='SCALE'); t.put(hs.inputs['Scale'],t.scn('haze_e'))
    b1=t.add('ShaderNodeBackground',{0:col,1:.10}); b2=t.add('ShaderNodeBackground',{0:hs.outputs[0],1:1.}); nb=t.add('ShaderNodeBackground',{0:(.012,.018,.04),1:.35}); mx=t.add('ShaderNodeMixShader',{0:t.M('MULTIPLY',hz,.8),1:b1,2:b2})
    # a bank of cumulus low over the Bosphorus in the golden hour, lit from the southwest
    cq=t.add('ShaderNodeCombineXYZ',{0:t.M('ADD',t.M('MULTIPLY',s.outputs[0],5.2),t.M('MULTIPLY',T,.012)),1:t.M('MULTIPLY',s.outputs[1],5.2),2:t.M('MULTIPLY',s.outputs[2],12.)}).outputs[0]; c1=t.noise(cq,1.25,9,.56); c2=t.noise(t.add('ShaderNodeVectorMath',{0:cq,1:(-.22,-.14,.30)},operation='ADD').outputs[0],1.25,5,.5); up0=s.outputs[2]
    cm=t.M('MULTIPLY',t.ss(t.M('SUBTRACT',c1,t.M('MULTIPLY',t.ss(up0,.05,.24),.22)),.475,.545),t.M('MULTIPLY',t.ss(up0,.028,.050),t.M('MULTIPLY',t.ss(T,55,58),t.M('SUBTRACT',1,t.ss(T,63.6,65.6))))); mx=t.add('ShaderNodeMixShader',{0:t.M('MULTIPLY',cm,.92),1:mx,2:t.add('ShaderNodeBackground',{0:t.mix(t.ss(t.M('SUBTRACT',c1,c2),-.05,.10),(.30,.31,.37),(.95,.70,.48)),1:.62})})
    # afterglow of the last seconds: a warm band where the sun went down, rose above it, thin lit clouds
    dk=t.ss(T,63.4,65.8); gx,gy=s.outputs[0],s.outputs[1]; side=t.ss(t.M('MULTIPLY',gx,-1),-.75,.95); up_=t.M('MAXIMUM',s.outputs[2],0)
    b_=lambda c,k,m:t.add('ShaderNodeBackground',{0:c,1:t.M('MULTIPLY',t.M('MULTIPLY',t.M('EXPONENT',t.M('MULTIPLY',up_,-k)),dk),t.M('MULTIPLY',m,t.M('ADD',.22,t.M('MULTIPLY',side,.78))))})
    sv=t.add('ShaderNodeCombineXYZ',{0:t.M('MULTIPLY',gx,2.0),1:t.M('MULTIPLY',gy,2.0),2:t.M('ADD',t.M('MULTIPLY',s.outputs[2],21),t.M('MULTIPLY',T,.012))}).outputs[0]; st_=t.M('MULTIPLY',t.ss(t.noise(sv,1.15,7,.60),.50,.70),t.M('MULTIPLY',t.ss(s.outputs[2],.015,.07),t.M('SUBTRACT',1,t.ss(s.outputs[2],.26,.44))))
    cl_=t.add('ShaderNodeBackground',{0:(1,.36,.27),1:t.M('MULTIPLY',t.M('MULTIPLY',st_,dk),t.M('MULTIPLY',.30,t.M('ADD',.25,side)))}); g1=t.add('ShaderNodeAddShader',{0:b_((1,.40,.07),17.,1.0),1:b_((1,.30,.17),7.5,.10)}); g2=t.add('ShaderNodeAddShader',{0:g1,1:cl_})
    t.put(t.add('ShaderNodeOutputWorld').inputs[0],t.add('ShaderNodeAddShader',{0:t.add('ShaderNodeAddShader',{0:t.add('ShaderNodeMixShader',{0:t.M('MULTIPLY',dk,.9),1:mx,2:t.add('ShaderNodeBackground',{0:(.05,.135,.38),1:.15})}),1:nb}),1:g2}))
    # fire light, then the floodlights of today
    for i,(x,y,z,e) in enumerate(((-40,-10,27,1.),(-20,6,27,1.2),(2,-6,27,1.2),(22,4,26,1.),(-30,-32,10,.3),(-54,-12,6,.3),(5,-31,11,.5))):
        l=bpy.data.lights.new(f'fire{i}','POINT'); o=bpy.data.objects.new(f'fire{i}',l); sc.collection.objects.link(o); o.location=(x,y,z); l.color=(1,.34,.08); l.shadow_soft_size=2.5; fr=list(range(0,300,3)); fc(l,'energy',[float(e*30000*interp(MOOD,f/FPS,False)[3]*(f<285)*(.8+.2*math.sin(f*.7+i*2)+.12*math.sin(f*1.9+i))) for f in fr],frames=fr)
    for i,(x,y,z,tx,ty,tz_,e,sz) in enumerate(((-30,-60,13,-18,-15,31,.24,1.25),(-2,-76,14,0,-15,31,.32,1.2),(50,-56,13,20,-10,31,.26,1.2),(0,-26.5,26.5,0,-16,36,.004,1.7),(-60,40,3,-20,10,30,.8,1.1),(-12,-40,45,0,0,51,.10,1.3),(14,-40,45,0,0,51,.10,1.3),(-80,-480,2,-27,-435,28,.9,1.3),(30,-490,2,-27,-435,28,.9,1.3),(-20,-520,2,-27,-435,28,.9,1.3),(-64,-56,8,-45,-40.5,46,.36,.8),(-60,56,8,-45,40.5,42,.8,.9),(-24,128,1,8,150,16,.14,1.5),(30,130,1,16,150,20,.14,1.4),(52,-52,4,41,-39.5,42,.7,.9),(50,50,4,41,39.5,42,.7,.9),(-46,-46,47,-45,-40.5,56,.02,1.4),(41,-45,46,41,-39.5,54,.02,1.4))+tuple((x,-43.5,11,x*.98,-36,21,.040,1.25) for x in(-25,-13,1,14,25))+tuple((sx*19.6+e*1.6,-41.5,24.5,sx*19.4,-33,37,.022,1.1) for sx in(-1,1) for e in(-1,1))+tuple((x,-22.5,24.6,x*.75,-16.5,33,.012,1.35) for x in(-10,-3.5,3.5,10))+tuple((21.2*math.cos(a),21.2*math.sin(a),43.0,12*math.cos(a),12*math.sin(a),53.5,.020,1.5) for a in np.radians((-160,-125,-90,-55,-20)))):
        l=bpy.data.lights.new(f'flood{i}','SPOT'); o=bpy.data.objects.new(f'flood{i}',l); sc.collection.objects.link(o); o.location=(x,y,z); d=Vector((tx-x,ty-y,tz_-z)); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); l.spot_size=sz; l.spot_blend=.8; l.color=(1,.60,.27); l.shadow_soft_size=.6; l.use_shadow=False; fr=list(range(1770,NF+5,5)); fc(l,'energy',[float(e*47000*interp(MOOD,f/FPS,False)[4]) for f in fr],frames=fr)
    for i,(x,y) in enumerate(((-40,-84),(-14,-92),(12,-88),(36,-86),(-62,-70),(-30,-118),(4,-124),(-54,-108),(28,-112),(-8,-146),(-95,-100),(-112,-62),(-116,-20),(-112,30),(-90,64),(-20,70),(30,68),(-12,-188),(40,-150))):   # lamps of the park
        l=bpy.data.lights.new(f'park{i}','POINT'); o=bpy.data.objects.new(f'park{i}',l); sc.collection.objects.link(o); o.location=(x,y,7.5); l.color=(1,.70,.40); l.shadow_soft_size=.5; fr=list(range(1770,NF+5,5)); fc(l,'energy',[float(8000*interp(MOOD,f/FPS,False)[4]) for f in fr],frames=fr)
    l=bpy.data.lights.new('afterglow','SUN'); o=bpy.data.objects.new('afterglow',l); sc.collection.objects.link(o); l.color=(.80,.62,.95); l.angle=math.radians(70); o.rotation_euler=(math.radians(52),0,math.radians(123-262+90)); fr=[1890,1970,2039]; fc(l,'energy',[0.,.20,.24],frames=fr)
    l=bpy.data.lights.new('moon','SUN'); o=bpy.data.objects.new('moon',l); sc.collection.objects.link(o); l.color=(.42,.58,1); l.angle=.01; o.rotation_euler=(math.radians(48),0,math.radians(-20)); fr=[0,int(28.4*FPS),int(29.3*FPS),int(30.1*FPS),int(31.0*FPS)]; fc(l,'energy',[.02,0.,0.,0.,0.],frames=fr)
    l=bpy.data.lights.new('bounce','AREA'); o=bpy.data.objects.new('bounce',l); sc.collection.objects.link(o); l.shape='DISK'; l.size=24; o.location=(0,0,3); o.rotation_euler=(pi,0,0); l.color=(1,.95,.88); fr=[0,990,1040,1290,1320]; fc(l,'energy',[0.,0.,200.,200.,0.],frames=fr); o.visible_camera=False; o.visible_glossy=False
    for n,m in MATS.items():      # the haze is an emission: without this every triangle counts as a lamp
        if n not in('oil','glass','shaft'): m.cycles.emission_sampling='NONE'
    linear()
    r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transparent_max_bounces=160; c.transmission_bounces=2; c.sample_clamp_indirect=6; c.caustics_reflective=False; c.caustics_refractive=False; c.use_light_tree=True
    r.use_motion_blur=True; r.motion_blur_shutter=.45; fc(r,'motion_blur_shutter',[.45,.24,.24,.45],frames=[985,1010,1300,1330]); r.use_persistent_data=True
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - High Contrast'
    for q in filter(None,os.environ.get('CAM','').split(';')):      # test views only: frame:x,y,z,tx,ty,tz,lens
        f,v=q.split(':'); f=int(f); v=[float(k) for k in v.split(',')]; d=Vector((v[3]-v[0],v[4]-v[1],v[5]-v[2])); cam.location=v[:3]; cam.rotation_euler=(math.atan2(d.z,math.hypot(d.x,d.y))+pi/2,0,math.atan2(d.y,d.x)-pi/2); cd.lens=v[6]; [o.keyframe_insert(p,frame=f+e) for e in(-1,0,1) for o,p in((cam,'location'),(cam,'rotation_euler'),(cd,'lens'))]
