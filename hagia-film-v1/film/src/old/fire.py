"""The fire of 532. Flames and smoke come from fire_sim.py (Mantaflow, packed OpenVDB in cache/). Flames glow like soot at 1000 to 1900 K
and are thick enough to hide what is behind them, so they keep their colour; the smoke carries the light that the simulation step worked out."""
from lib import *
import os
CA=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'cache'); R=random.Random(5); pi=math.pi
def vmat(name,fn):
    m=bpy.data.materials.new(name); m.use_nodes=True; m.node_tree.nodes.clear(); t=NT(m.node_tree); em,sig=fn(t); t.l.new(t.add('ShaderNodeAddShader',{0:em,1:t.add('ShaderNodeVolumeAbsorption',{0:(0,0,0),1:sig})}).outputs[0],t.add('ShaderNodeOutputMaterial').inputs['Volume']); MATS[name]=m; return m
def mats():
    def flame(roof):
        def f_(t):
            M=t.M; T=t.scn('T'); f=t.attr('flame').outputs['Fac']; d=t.attr('density').outputs['Fac']; th=M('MULTIPLY',t.ss(T,5.3,9.2),1.1)
            o=t.add('ShaderNodeSeparateXYZ',{0:t.add('ShaderNodeTexCoord').outputs['Object']}).outputs; wall=M('MULTIPLY',t.ss(o[0],-8.8,-6.2),M('SUBTRACT',1,t.ss(o[0],8.6,11.6))); f=M('MULTIPLY',f,wall)      # nothing may reach the wall of its box
            raw=f; low=0.
            if roof:     # height over the burning roof: at the roof only separate tongues, higher up they join
                p=t.add('ShaderNodeNewGeometry').outputs[0]; s=t.add('ShaderNodeSeparateXYZ',{0:p}).outputs; ay=M('ABSOLUTE',s[1]); nv=M('LESS_THAN',ay,11.8); rz=M('ADD',M('MULTIPLY',nv,M('SUBTRACT',24.2,M('MULTIPLY',ay,.558))),M('MULTIPLY',M('SUBTRACT',1,nv),M('SUBTRACT',17.0,M('MULTIPLY',ay,.297))))
                h=M('ADD',M('SUBTRACT',s[2],rz),M('MULTIPLY',t.ss(T,3.4,6.9),7.)); n=t.noise(t.add('ShaderNodeCombineXYZ',{0:M('MULTIPLY',s[0],1.),1:M('MULTIPLY',s[1],.7),2:M('MULTIPLY',T,.55)}).outputs[0],.52,3,.6)
                gap=t.ss(M('ADD',n,M('MULTIPLY',M('MAXIMUM',h,0),.040)),.455,.60); low=M('SUBTRACT',1,t.ss(h,.2,4.2)); f=M('MULTIPLY',f,M('MULTIPLY',gap,t.ss(h,-1.2,.9)))
            f=M('DIVIDE',M('MAXIMUM',0,M('SUBTRACT',f,th)),M('SUBTRACT',1.35,th),clamp=True)     # as the fuel runs out only the cores are left
            k=M('MULTIPLY',M('MULTIPLY',M('POWER',f,1.9),3.0),M('SUBTRACT',1,M('MULTIPLY',t.ss(raw,.70,.98),.86)))     # fresh gas next to the wood does not glow yet: the beams show through it
            k=M('MULTIPLY',k,M('SUBTRACT',1,M('MULTIPLY',low,.45))); q=M('MULTIPLY',f,M('SUBTRACT',1,M('MULTIPLY',low,.34)))
            c=t.ramp(q,[(0,(.08,.006,.0004)),(.16,(.48,.055,.0035)),(.36,(1.05,.20,.012)),(.60,(2.2,.64,.04)),(.85,(3.6,1.38,.12)),(1,(4.4,1.8,.2))]).outputs[0]
            return t.add('ShaderNodeEmission',{0:c,1:M('MULTIPLY',k,FL)}),M('ADD',k,M('MULTIPLY',d,.35))
        return f_
    vmat('flamevol',flame(True)); vmat('flamewin',flame(False))
    def smoke(t):
        M=t.M; T=t.scn('T'); p=t.add('ShaderNodeNewGeometry').outputs[0]; d=t.attr('density').outputs['Fac']; g=t.attr('glow').outputs['Fac']; s=t.attr('sky').outputs['Fac']; die=M('SUBTRACT',1,t.ss(T,7.3,8.7)); out=M('SUBTRACT',1,t.ss(T,6.4,8.6)); g=M('MULTIPLY',g,out)
        dr=t.add('ShaderNodeVectorMath',{0:p,1:t.add('ShaderNodeCombineXYZ',{0:M('MULTIPLY',T,-3.0),2:M('MULTIPLY',T,-6.5)})},operation='ADD').outputs[0]; bl=lambda sc,de:M('MULTIPLY',M('ABSOLUTE',M('SUBTRACT',t.noise(dr,sc,de,.5),.5)),4.,clamp=True)      # detail below the cell size, carried up with the plume: round lobes, sharp creases
        n=M('ADD',M('MULTIPLY',bl(.095,1),.66),M('MULTIPLY',bl(.26,2),.34)); body=t.ss(M('ADD',d,M('MULTIPLY',M('SUBTRACT',n,.36),.46)),.09,.34); d=M('MULTIPLY',M('MULTIPLY',M('MULTIPLY',body,t.ss(d,.02,.14)),SMK),die); cre=M('ADD',.30,M('MULTIPLY',n,1.55))
        c=t.ramp(M('MULTIPLY',M('POWER',M('MULTIPLY',g,GLO),.5),M('POWER',cre,.8)),[(0,(0,0,0)),(.05,(.010,.0016,.0004)),(.14,(.080,.014,.002)),(.30,(.42,.088,.012)),(.55,(1.15,.31,.042)),(1,(2.1,.74,.11))]).outputs[0]; sk=t.add('ShaderNodeVectorMath',{0:t.mix(t.ss(T,5.6,8.2),(.010,.014,.026),(.34,.24,.22))},operation='SCALE'); t.put(sk.inputs['Scale'],M('MULTIPLY',cre,M('ADD',.07,M('MULTIPLY',M('POWER',s,1.6),.85))))
        e=t.add('ShaderNodeVectorMath',{0:c,1:sk.outputs[0]},operation='ADD').outputs[0]; return t.add('ShaderNodeEmission',{0:e,1:d}),d
    vmat('smokevol',smoke)
FL=1.0; SMK=.62; GLO=1.6
def vol(tag,n,off,mt,loc,sc=(1,1,1),rz=0,show=(0,9.6),mode='REPEAT',step=.34):
    fp=os.path.join(CA,tag,f'{tag.rstrip("2")}_0001.vdb')
    if not os.path.exists(fp): return None
    nm=f'{tag}_{off}_{mt}'; v=bpy.data.volumes.get(nm)
    if v is None:
        v=bpy.data.volumes.new(nm); v.filepath=fp; v.is_sequence=True; v.frame_start=-off if mode=='REPEAT' else 0; v.frame_duration=n; v.frame_offset=0;     # an offset would read past the last file: shift the start instead
        v.sequence_mode=mode; v.render.step_size=step; v.render.clipping=0.; v.materials.append(MATS[mt])
    o=bpy.data.objects.new(tag,v); C.scene.collection.objects.link(o); o.location=loc; o.scale=sc; o.rotation_euler=(0,0,rz); o.visible_diffuse=False; o.visible_glossy=False; o.visible_shadow=False; o.visible_transmission=False; o.visible_volume_scatter=False
    for f,h in((0,show[0]>0),(int(show[0]*FPS),False),(int(show[1]*FPS),True)): o.hide_render=h; o.keyframe_insert('hide_render',frame=f)
    return o
def drop(o,t0,t1,dz):
    """the fire sinks with the roof that falls in"""
    if o is None: return
    z=o.location.z
    for t,q in((0,0),(t0,0),(lerp(t0,t1,.5),.35),(t1,1)): o.location.z=z-dz*q; o.keyframe_insert('location',index=2,frame=int(t*FPS))
def build_all(height=None):
    old=bpy.data.objects.get('firevol')
    if old: bpy.data.objects.remove(old)
    if not os.path.isdir(CA) or not os.path.exists(os.path.join(CA,'nave')): print('NO FIRE CACHE'); return
    mats(); NN=len([f for f in os.listdir(os.path.join(CA,'nave')) if f.endswith('vdb')]); NA=len([f for f in os.listdir(os.path.join(CA,'aisle2')) if f.endswith('vdb')]) if os.path.isdir(os.path.join(CA,'aisle2')) else 0; at_=0; h=(lambda x,y:float(np.ravel(height(np.array([x]),np.array([y]))[0])[0])) if height else lambda x,y:0.
    for i,(x,off,s,my) in enumerate(((-35.5,0,.98,1),(-22.5,37,.92,1),(-9,68,1.12,1),(6,19,.95,1),(20.5,52,1.04,-1))): drop(vol('nave',NN,off,'flamevol',(x,0,24.0),(s,s*my,s)),3.4+.35*abs(i-1.5),6.4,7.5)
    if NA:
        for x,off,s,y,rz in((-38.5,11,.95,-1,.10),(-28,63,.78,-1,-.16),(-17.5,34,1.18,-1,.07),(-4,82,.85,-1,-.12),(6,47,1.10,-1,.14),(17.5,22,.90,-1,-.08),(-31,5,1.,1,.1),(-8,71,1.05,1,-.1),(14,28,1.,1,.1)): drop(vol('aisle2',NA,off,'flamevol',(x,19.3*y,11.3),(s*(1.12 if off%2 else .95),-s*y,s),rz),4.6,6.8,3.5)
        for k,(i,z,yy) in enumerate(((0,5.6,-27.0),(2,5.6,-27.0),(3,5.6,-27.0),(5,5.6,-27.0),(7,5.6,-27.0),(9,5.6,-27.0),(12,5.6,-27.0),(1,14.3,-12.1),(4,14.3,-12.1),(8,14.3,-12.1))): q=.17+.05*(k%3); vol('aisle2',NA,(k*23+9)%NA,'flamewin',(-46+76*(i+.5)/15,yy,z),(q,q*.6,q*1.25),show=(0,6.9))
        for k,y in enumerate((-14,0,7)): vol('aisle2',NA,(k*31+3)%NA,'flamewin',(-46.6,y,5.2),(.24,.24,.32),pi/2,show=(0,6.8))
    ns=len([f for f in os.listdir(os.path.join(CA,'smoke')) if f.endswith('vdb')]) if os.path.isdir(os.path.join(CA,'smoke')) else 0
    if ns: vol('smoke',ns,0,'smokevol',(0,0,0),mode='EXTEND',step=1.1,show=(0,8.7))
    # the riot burns elsewhere too
    for k,(x,y,s) in enumerate(((150,95,1.5),(260,40,1.3),(95,210,1.2),(330,190,2.0),(210,-60,1.0),(30,330,1.6))):
        z=h(x,y)+9; vol('nave',NN,(0,37,68,19,52)[k%5],'flamewin',(x,y,z),(s,s,s*.9),k*1.3)
        l=bpy.data.lights.new(f'riot{k}','POINT'); o=bpy.data.objects.new(f'riot{k}',l); C.scene.collection.objects.link(o); o.location=(x,y,z+9*s); l.color=(1,.30,.06); l.shadow_soft_size=4
        for f in range(0,300,4): l.energy=0 if f>270 else 60000*s*s*(.8+.25*math.sin(f*.8+k))*(1-sm(5,8.5,f/30)); l.keyframe_insert('energy',frame=f)
    if ns:
        for x,y,s in((150,95,.62),(330,190,.9),(95,210,.5),(30,330,.7)): vol('smoke',ns,0,'smokevol',(x,y,h(x,y)-6*s),(s,s,s),mode='EXTEND',step=1.1,show=(0,8.7))
def dust():
    """the dust of 558: bursts out of the church, hides it for about a second and a half, then tears open over the ring"""
    o=bpy.data.objects.get('dustvol')
    if o is None: return
    m=bpy.data.materials.new('dustvol2'); m.use_nodes=True; m.node_tree.nodes.clear(); t=NT(m.node_tree); M=t.M; T=t.scn('T'); p=t.add('ShaderNodeNewGeometry').outputs[0]; s=t.add('ShaderNodeSeparateXYZ',{0:p}); X,Y,Z=s.outputs; a=M('MAXIMUM',0,M('SUBTRACT',T,24.0)); b=M('MAXIMUM',0,M('SUBTRACT',T,26.15))
    gr=lambda s,r0,r1,k:M('ADD',r0,M('MULTIPLY',r1,M('SUBTRACT',1,M('EXPONENT',M('MULTIPLY',s,-k)))))
    rx=M('ADD',gr(a,5,9,.8),gr(b,0,60,.50)); ry=M('ADD',gr(a,7,7,.8),gr(b,0,44,.50)); rz=M('ADD',gr(a,7,7,.8),gr(b,0,42,.48)); cz=M('ADD',M('SUBTRACT',34,M('MULTIPLY',t.ss(T,24.1,26.4),20)),M('MULTIPLY',b,3.)); cx=M('ADD',11,M('MULTIPLY',t.ss(T,25.7,28.4),9))
    q=t.add('ShaderNodeCombineXYZ',{0:M('DIVIDE',M('SUBTRACT',X,cx),rx),1:M('DIVIDE',Y,ry),2:M('DIVIDE',M('SUBTRACT',Z,cz),rz)}).outputs[0]; r=t.add('ShaderNodeVectorMath',{0:q},operation='LENGTH').outputs['Value']
    dr=t.add('ShaderNodeVectorMath',{0:q,1:t.add('ShaderNodeCombineXYZ',{0:M('MULTIPLY',T,.05),2:M('MULTIPLY',T,-.22)})},operation='ADD').outputs[0]
    n=t.noise(dr,1.7,2,.5); bil=lambda sc,de:M('ABSOLUTE',M('SUBTRACT',t.noise(dr,sc,de,.58),.5)); w=M('ADD',M('MULTIPLY',M('SUBTRACT',n,.5),1.9),M('ADD',M('MULTIPLY',bil(3.6,2),-1.5),M('MULTIPLY',bil(9.5,4),-.85)))
    hole=M('MULTIPLY',t.ss(T,28.85,29.65),M('ADD',.12,M('MULTIPLY',2.3,M('MULTIPLY',t.ss(Z,14,44),M('SUBTRACT',1,t.ss(M('ADD',M('ABSOLUTE',Y),M('MULTIPLY',M('ABSOLUTE',X),.6)),16,62))))))     # opens from the top of the church outward; banks stay low over the streets
    f=t.ss(M('SUBTRACT',M('ADD',M('SUBTRACT',1.12,r),w),hole),.0,.13); D=M('MULTIPLY',M('ADD',M('MULTIPLY',t.ss(T,24.1,25.4),.04),M('MULTIPLY',t.ss(T,26.0,26.9),.24)),M('MULTIPLY',M('SUBTRACT',1,t.ss(T,29.3,30.9)),M('SUBTRACT',1,M('MULTIPLY',t.ss(T,28.9,29.6),t.ss(Z,20,46))))); f=M('MULTIPLY',f,M('GREATER_THAN',Z,-1))
    v=t.add('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value=(.90,.76,.58,1); t.put(v.inputs['Density'],M('MULTIPLY',f,D)); v.inputs['Anisotropy'].default_value=.3; t.l.new(v.outputs[0],t.add('ShaderNodeOutputMaterial').inputs['Volume']); MATS['dustvol2']=m; o.data.materials[0]=m
