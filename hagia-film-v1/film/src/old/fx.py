from lib import *
from hagia import GN,GT
from city import scatter
R=random.Random(3); pi=math.pi
def cards(name,mt,rows,cam,upright=False,ember=False):
    """camera-facing soft cards. rows: x y z  vx vy vz  drag rise  size0 size1  birth life seed"""
    r=np.asarray(rows,float); me=bpy.data.meshes.new(name); me.from_pydata(r[:,:3],[],[]); at(me,'vel','FLOAT_VECTOR',r[:,3:6])
    for i,k in enumerate(('drag','rise','s0','s1','birth','life','seed')): at(me,k,'FLOAT',r[:,6+i])
    b=MB(); b.q([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(-1,-1),(1,-1),(1,1),(-1,1)],mt); q=b.obj(name+'_card',bpy.data.collections.get('cards') or bpy.data.collections.new('cards'))
    o=bpy.data.objects.new(name,me); C.scene.collection.objects.link(o); g=GN(name); t=GT(g); T=t.add('GeometryNodeInputSceneTime').outputs['Seconds']; raw=t.M('SUBTRACT',T,t.na('birth')); age=t.M('MINIMUM',t.M('MAXIMUM',raw,0),t.na('life')); u=t.M('DIVIDE',age,t.na('life'))     # clamped: exp() of a negative age made unborn cards kilometres wide
    dead=t.M('MAXIMUM',t.M('LESS_THAN',raw,0),t.M('GREATER_THAN',raw,t.na('life'))); alive=t.M('MAXIMUM',.0001,t.M('SUBTRACT',1,dead)); a_,b_=float(r[:,10].min()),float((r[:,10]+r[:,11]).max()); dl=t.add('GeometryNodeDeleteGeometry',domain='POINT'); t.put(dl.inputs[0],t.add('NodeGroupInput').outputs[0]); t.put(dl.inputs['Selection'],t.M('MAXIMUM',t.M('LESS_THAN',T,a_),t.M('GREATER_THAN',T,b_)))
    dr=t.na('drag'); k=t.M('DIVIDE',t.M('SUBTRACT',1,t.M('EXPONENT',t.M('MULTIPLY',t.M('MULTIPLY',dr,age),-1))),dr); off=t.V('ADD',t.V('SCALE',t.na('vel',1),k),t.add('ShaderNodeCombineXYZ',{2:t.M('MULTIPLY',t.na('rise'),age)}).outputs[0])
    if ember: w=t.add('ShaderNodeTexNoise',noise_dimensions='4D'); t.put(w.inputs['W'],t.M('ADD',t.na('seed'),t.M('MULTIPLY',age,.8))); off=t.V('ADD',off,t.V('SCALE',t.V('SUBTRACT',w.outputs[1],(.5,.5,.5)),t.M('MULTIPLY',age,3.5)))
    sp=t.add('GeometryNodeSetPosition'); t.put(sp.inputs['Geometry'],dl.outputs[0]); t.put(sp.inputs['Offset'],off); st=t.add('GeometryNodeStoreNamedAttribute',data_type='FLOAT',domain='POINT'); t.put(st.inputs[0],sp.outputs[0]); st.inputs['Name'].default_value='u'; t.put(st.inputs['Value'],u)
    ci=t.add('GeometryNodeObjectInfo',transform_space='RELATIVE'); ci.inputs['Object'].default_value=cam; d=t.V('SUBTRACT',ci.outputs['Location'],t.add('GeometryNodeInputPosition').outputs[0]); d=t.V('MULTIPLY',d,(1,1,0)) if upright else d
    ax=t.add('FunctionNodeAxesToRotation',primary_axis='Z',secondary_axis='Y'); t.put(ax.inputs[0],d); sw=t.na('seed'); t.put(ax.inputs[1],t.add('ShaderNodeCombineXYZ',{0:t.M('ADD',.20,t.M('MULTIPLY',t.M('SINE',t.M('MULTIPLY',sw,61)),.42)),1:t.M('MULTIPLY',t.M('SINE',t.M('MULTIPLY',sw,97)),.3),2:1.0}).outputs[0] if upright else (0.001,0,1))
    oi=t.add('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value=q; oi.inputs['As Instance'].default_value=True
    ip=t.add('GeometryNodeInstanceOnPoints'); t.put(ip.inputs['Points'],st.outputs[0]); t.put(ip.inputs['Instance'],oi.outputs['Geometry']); t.put(ip.inputs['Rotation'],ax.outputs[0]); s0=t.na('s0'); t.put(ip.inputs['Scale'],t.M('MULTIPLY',alive,t.M('ADD',s0,t.M('MULTIPLY',t.M('SUBTRACT',t.na('s1'),s0),t.M('SUBTRACT',1,t.M('EXPONENT',t.M('MULTIPLY',u,-3)))))))
    t.put(t.add('NodeGroupOutput').inputs[0],ip.outputs[0]); o.modifiers.new('cards','NODES').node_group=g; return o
def fxmats():
    inst=lambda t,n:t.attr(n,'INSTANCER').outputs['Fac']
    def puff(col,dens,glow):
        def f(t):
            uv=t.attr('uvm').outputs['Vector']; r=t.add('ShaderNodeVectorMath',{0:uv},operation='LENGTH').outputs['Value']; sd=t.M('MULTIPLY',inst(t,'seed'),37.0); u=inst(t,'u'); of=t.add('ShaderNodeCombineXYZ',{0:sd,1:sd,2:t.M('ADD',sd,t.M('MULTIPLY',u,.9))}).outputs[0]
            n=t.noise(t.add('ShaderNodeVectorMath',{0:uv,1:of},operation='ADD').outputs[0],1.25,7,.62,noise_dimensions='3D'); a=t.ss(t.M('ADD',t.M('SUBTRACT',1,r),t.M('MULTIPLY',t.M('SUBTRACT',n,.5),1.5)),.10,.85)
            a=t.M('MULTIPLY',a,t.M('MULTIPLY',t.M('MULTIPLY',t.ss(u,0,.06),t.M('SUBTRACT',1,t.ss(u,.35,1))),dens)); a=t.M('MULTIPLY',a,t.ss(t.M('SUBTRACT',1,r),0,.25))
            ge=t.add('ShaderNodeNewGeometry'); lc=t.add('ShaderNodeObjectInfo').outputs['Location']; di=t.add('ShaderNodeVectorMath',{0:t.add('ShaderNodeVectorMath',{0:ge.outputs[0],1:lc},operation='SUBTRACT').outputs[0]},operation='NORMALIZE').outputs[0]
            sc=t.add('ShaderNodeVectorMath',{0:di},operation='SCALE'); t.put(sc.inputs['Scale'],r); nz=t.add('ShaderNodeVectorMath',{0:ge.outputs['Normal']},operation='SCALE'); t.put(nz.inputs['Scale'],t.M('SQRT',t.M('MAXIMUM',.05,t.M('SUBTRACT',1,t.M('MULTIPLY',r,r)))))
            N=t.add('ShaderNodeBump',{'Strength':.6,'Distance':2.0,'Height':n,'Normal':t.add('ShaderNodeVectorMath',{0:sc.outputs[0],1:nz.outputs[0]},operation='ADD').outputs[0]})
            sh=t.add('ShaderNodeAddShader',{0:t.add('ShaderNodeBsdfDiffuse',{0:col,'Normal':N}),1:t.add('ShaderNodeBsdfTranslucent',{0:tuple(c*.55 for c in col),'Normal':N})})
            if glow: z=t.add('ShaderNodeSeparateXYZ',{0:ge.outputs[0]}).outputs[2]; sh=t.add('ShaderNodeAddShader',{0:sh,1:t.add('ShaderNodeEmission',{0:(1,.20,.035),1:t.M('MULTIPLY',t.M('MULTIPLY',t.M('SUBTRACT',1,t.ss(z,16,58)),t.ss(n,.35,.75)),t.M('MULTIPLY',t.scn('fire'),1.1))})})
            t.last=t.add('ShaderNodeMixShader',{0:a,1:t.add('ShaderNodeBsdfTransparent'),2:sh}); return t.last
        return f
    mat('chimsmoke',puff((.36,.37,.40),.045,False),False,False); mat('dust',puff((.60,.52,.42),.26,False),False,False)
    def ember(t):
        r=t.add('ShaderNodeVectorMath',{0:t.attr('uvm').outputs['Vector']},operation='LENGTH').outputs['Value']; t.last=t.add('ShaderNodeMixShader',{0:t.M('LESS_THAN',r,.8),1:t.add('ShaderNodeBsdfTransparent'),2:t.add('ShaderNodeEmission',{0:(1,.24,.03),1:t.M('MULTIPLY',t.scn('fire'),t.M('MULTIPLY',26,t.M('SUBTRACT',1,inst(t,'u'))))})}); return t.last
    mat('ember',ember,False,False); import birds; birds.mats()
    def shaft(t):
        s=t.add('ShaderNodeSeparateXYZ',{0:t.attr('uvm').outputs['Vector']}); x=t.M('SUBTRACT',1,t.ss(t.M('ABSOLUTE',s.outputs[0]),.15,1)); f=t.M('MULTIPLY',t.M('EXPONENT',t.M('MULTIPLY',s.outputs[1],-1.7)),t.ss(s.outputs[1],0,.05)); n=t.noise(t.add('ShaderNodeNewGeometry').outputs[0],.22,4,.6)
        t.last=t.add('ShaderNodeAddShader',{0:t.add('ShaderNodeBsdfTransparent'),1:t.add('ShaderNodeEmission',{0:(1,.80,.52),1:t.M('MULTIPLY',t.M('MULTIPLY',x,f),t.M('MULTIPLY',t.scn('shaft'),t.ss(n,.2,.8)))})}); return t.last
    mat('shaft',shaft,False,False)
def build_all(cam,A,sun_in):
    nolight=[]
    # sparks: a steady stream, and a burst each time a piece of the roof goes in
    E=[]
    def spark(x,y,z,tb,up=1.): E.append((x,y,z,R.uniform(1,7),R.uniform(-2.5,2.5),R.uniform(3,12)*up,.35,R.uniform(.6,2.8),R.choice((.018,.025,.03,.045)),.012,tb,R.uniform(1.4,4.4),R.random()))
    for k in range(3400): spark(R.uniform(-47,30),R.uniform(-22,22),R.uniform(12,30),R.uniform(-3.5,7.2))
    for k in range(1500): x=R.uniform(-34,14); spark(x,R.gauss(0,6),R.uniform(15,24),3.15+abs(x+10)*.035+R.random()**2*.9,1.5)
    o=cards('embers','ember',E,cam,False,True); nolight.append(o)
    import fire,birds; from city import height; fire.build_all(height); fire.dust()
    W=[]
    for k in range(45): tb=R.uniform(9.2,16.5); W.append((R.uniform(-44,44),R.uniform(-42,-34),R.uniform(-1,20),1.5,R.uniform(-1,0),.3,.4,.5,.6,R.uniform(3,6.5),tb,R.uniform(1.6,3),R.random()))
    for k in range(330):       # dust that trickles out of the cracks before the fall
        tb=21.3+2.9*math.sqrt(R.random()); a=R.uniform(-1.35,1.35)
        if R.random()<.6: e=R.uniform(.35,1.5); p=(15.6+16.7*math.cos(e)*math.cos(a),16.7*math.cos(e)*math.sin(a),25.4+16.7*math.sin(e)); v=(math.cos(a)*1.6,math.sin(a)*1.6,R.uniform(-1.4,.4))
        else: r=R.uniform(4,15); p=(r*math.cos(a),r*math.sin(a),50.6-r*r/30); v=(R.uniform(0,1.5),R.uniform(-.6,.6),R.uniform(0,1.4))
        W.append((*p,*v,.9,-.35,R.uniform(.12,.4),R.uniform(1.1,3.0),tb,R.uniform(.9,2.1),R.random()))
    cards('workdust','dust',W,cam)
    for o in nolight: o.visible_shadow=False; o.visible_diffuse=False
    from film import cam_track; Pc,Yc=cam_track(); birds.build_all(Pc,Yc,height)
