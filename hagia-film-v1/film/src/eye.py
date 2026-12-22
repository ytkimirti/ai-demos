"""Shot 1, 1930s: plaster falls from the Deesis mosaic. Units: 1 blender unit = 1 dm (10 cm). Wall plane = XZ, camera on -Y side."""
import bpy,sys,os,math,numpy as np,random
from mathutils import Vector,Matrix,geometry,noise
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FPS=24; NF=120
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; rg=np.random.default_rng(7); random.seed(7)
PX=.0095   # 1 photo pixel = 0.95 mm = 0.0095 dm
D=np.load(R+'/assets/tess.npz'); P,off,col,cen=D['P'],D['off'],D['col'],D['cen']; EYE=np.array([1103-380,733-120.]) # his left eye, crop pixels
W=lambda p:np.stack([(p[...,0]-EYE[0])*PX,-(p[...,1]-EYE[1])*PX],-1)
def lin(c): return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def newmat(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; return m,t,t.nodes['Principled BSDF']
def N(t,k,i=None,**kw):
    n=t.nodes.new(k)
    for a,b in kw.items(): setattr(n,a,b)
    for a,b in (i or {}).items():
        if isinstance(b,bpy.types.NodeSocket): t.links.new(b,n.inputs[a])
        else: n.inputs[a].default_value=b
    return n
# ------------------------------------------------------------ tesserae, one prism per real stone in the photo
c=lin(np.clip(col,0,1))**1.28*1.02; mx,mn=col.max(1),col.min(1); sat=(mx-mn)/(mx+1e-3); gold=(col[:,0]>col[:,2]*1.75)&(col[:,1]>col[:,2]*1.35)&(col[:,0]>.33)&(col[:,1]>col[:,0]*.52)
n=len(col); print('tiles',n,'gold',gold.sum()); V=[];F=[];FC=[];FG=[];FR=[]; b=0
cw=W(cen); big=np.array([noise.noise(Vector((x*.55,z*.55,3.))) for x,z in cw])
for i in range(n):
    q=W(P[off[i]:off[i+1]]); k=len(q); ct=cw[i]; q=ct+(q-ct)*1.07; g=gold[i]; s=.052 if g else .055; tx,tz=rg.normal(0,s,2); tx+=.05*big[i]; h=.007*rg.normal()+.008*big[i]; rx=q-ct
    y=-(h+rx[:,0]*math.tan(tx)+rx[:,1]*math.tan(tz)); in_=ct+rx*.93
    A=np.stack([q[:,0],y+.007,q[:,1]],1); T=np.stack([in_[:,0],y*1.-.0,in_[:,1]],1); B=np.stack([q[:,0],np.full(k,.07),q[:,1]],1); V+=[T,A,B]
    F.append(list(range(b,b+k))); r=rg.random()
    for a,bb in((b,b+k),(b+k,b+2*k)):
        for j in range(k): F.append([a+j,a+(j+1)%k,bb+(j+1)%k,bb+j])
    m_=2*k+1; FC+=[c[i]]*m_; FG+=[float(g)]*m_; FR+=[r]*m_; b+=3*k
me=bpy.data.meshes.new('tess'); me.from_pydata(np.concatenate(V).tolist(),[],F); 
for nm,d in(('gold',FG),('rnd',FR)): me.attributes.new(nm,'FLOAT','FACE').data.foreach_set('value',np.array(d,np.float32))
me.attributes.new('col','FLOAT_COLOR','FACE').data.foreach_set('color',np.concatenate([np.array(FC,np.float32),np.ones((len(FC),1),np.float32)],1).ravel())
me.polygons.foreach_set('use_smooth',[False]*len(me.polygons)); ob=bpy.data.objects.new('tess',me); sc.collection.objects.link(ob); me.validate(); bpy.context.view_layer.objects.active=ob
import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
m,t,p=newmat('tess'); a=lambda n_:N(t,'ShaderNodeAttribute',attribute_name=n_); L=t.links.new
obj=N(t,'ShaderNodeTexCoord').outputs['Object']; nz=N(t,'ShaderNodeTexNoise',{'Vector':obj,'Scale':1.3,'Detail':9,'Roughness':.72}).outputs[0]; fine=N(t,'ShaderNodeTexNoise',{'Vector':obj,'Scale':26,'Detail':6,'Roughness':.7}).outputs[0]
hs=N(t,'ShaderNodeHueSaturation',{'Saturation':1.22,'Value':N(t,'ShaderNodeMapRange',{0:a('rnd').outputs['Fac'],3:.72,4:1.12}).outputs[0],'Color':a('col').outputs['Color']}).outputs[0]
gc=N(t,'ShaderNodeMix',{0:a('rnd').outputs['Fac'],6:(1.0,.53,.10,1),7:(.80,.36,.05,1)},data_type='RGBA').outputs[2]; bc=N(t,'ShaderNodeMix',{0:a('gold').outputs['Fac'],6:hs,7:gc},data_type='RGBA').outputs[2]
s1=N(t,'ShaderNodeMath',{0:nz,1:N(t,'ShaderNodeMath',{0:fine,1:.55},operation='MULTIPLY').outputs[0]},operation='ADD').outputs[0]; dust=N(t,'ShaderNodeMapRange',{0:s1,1:.93,2:1.06,3:.0,4:.85}).outputs[0]
fc=N(t,'ShaderNodeMix',{0:dust,6:bc,7:(.50,.44,.36,1)},data_type='RGBA').outputs[2]; L(fc,p.inputs['Base Color']); nd=N(t,'ShaderNodeMath',{0:1.,1:dust},operation='SUBTRACT').outputs[0]
L(N(t,'ShaderNodeMath',{0:a('gold').outputs['Fac'],1:nd},operation='MULTIPLY').outputs[0],p.inputs['Metallic']); L(N(t,'ShaderNodeMapRange',{0:dust,3:.13,4:.85}).outputs[0],p.inputs['Roughness']); L(N(t,'ShaderNodeMath',{0:nd,1:.8},operation='MULTIPLY').outputs[0],p.inputs['Coat Weight']); p.inputs['Coat Roughness'].default_value=.08
L(N(t,'ShaderNodeBump',{'Height':fine,'Strength':.35,'Distance':.012}).outputs[0],p.inputs['Normal']); me.materials.append(m)
# ------------------------------------------------------------ mortar bed
def grid(nm,x0,x1,z0,z1,st,fy):
    xs=np.arange(x0,x1,st); zs=np.arange(z0,z1,st); X,Z=np.meshgrid(xs,zs); Y=fy(X,Z); v=np.stack([X,Y,Z],-1).reshape(-1,3); w=len(xs); i=np.arange(len(v)).reshape(X.shape); f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    me=bpy.data.meshes.new(nm); me.from_pydata(v.tolist(),[],f.tolist()); o=bpy.data.objects.new(nm,me); sc.collection.objects.link(o); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return o
bed=grid('bed',-9,11,-10,7,.04,lambda X,Z:.010+.006*rg.normal(size=X.shape)); m,t,p=newmat('bed'); o_=N(t,'ShaderNodeTexCoord').outputs['Object']; nn=N(t,'ShaderNodeTexNoise',{'Vector':o_,'Scale':14,'Detail':8,'Roughness':.75}).outputs[0]
t.links.new(N(t,'ShaderNodeMix',{0:nn,6:(.05,.038,.028,1),7:(.27,.22,.17,1)},data_type='RGBA').outputs[2],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.95; t.links.new(N(t,'ShaderNodeBump',{'Height':nn,'Strength':.8,'Distance':.04}).outputs[0],p.inputs['Normal']); bed.data.materials.append(m)
# ------------------------------------------------------------ plaster shell: warped voronoi pieces, each one a slab with its own fall
from bpy_extras import image_utils
X0,X1,Z0,Z1=-8.6,9.2,-8.4,6.2; st=.05; xs=np.arange(X0,X1,st); zs=np.arange(Z0,Z1,st); X,Z=np.meshgrid(xs,zs)
def nf(X,Z,s,seed,o=4):
    out=np.zeros(X.shape)
    for k in range(o): out+=np.array([noise.noise(Vector((x*s*2**k,z*s*2**k,seed+k*7))) for x,z in zip(X.ravel(),Z.ravel())]).reshape(X.shape)*.55**k
    return out
wx,wz=X+.34*nf(X,Z,.9,11,5),Z+.34*nf(X,Z,.9,57,5)
seeds=[]; 
while len(seeds)<150:
    q=np.array([rg.uniform(X0,X1),rg.uniform(Z0,Z1)]); r=np.hypot(*(q-[.4,-.3])); md=.42+.17*r
    if all(np.hypot(*(q-s))>md for s in seeds[-400:]): seeds.append(q)
    elif rg.random()<.004: break
S=np.array(seeds); lab=np.argmin(np.stack([(wx-s[0])**2+(wz-s[1])**2 for s in S]),0); print('pieces',len(S))
# hole that is open at frame 0: ragged, round the eye
hole=((wx/1.25)**2+((wz+.02)/.70)**2)<1+.35*nf(X,Z,1.6,91,3); keep_out=(((wx-.95)/4.9)**2+((wz-.35)/5.6)**2)>1+.25*nf(X,Z,.5,33,3)   # outside this the plaster stays
thk=.11; surf=-.10-.03*nf(X,Z,.35,5,3); lab2=lab.copy(); lab2[hole]=-1; stay=np.array([keep_out[lab==i].mean()>.5 if (lab==i).any() else True for i in range(len(S))])
ND=len(xs); idx=np.arange(X.size).reshape(X.shape); jag=nf(X,Z,3.1,71,3)
m,t,p=newmat('plaster'); uv=N(t,'ShaderNodeTexCoord').outputs['UV']; im=N(t,'ShaderNodeTexImage',{0:uv}); im.image=bpy.data.images.load(R+'/assets/tex/plaster_diff.jpg'); dp=N(t,'ShaderNodeTexImage',{0:uv}); dp.image=bpy.data.images.load(R+'/assets/tex/plaster_disp.jpg'); dp.image.colorspace_settings.name='Non-Color'
ge=N(t,'ShaderNodeAttribute',attribute_name='front').outputs['Fac']; ps=N(t,'ShaderNodeMapping',{0:uv,3:(1.,1.,1.)}).outputs[0]; st1=N(t,'ShaderNodeTexNoise',{'Vector':uv,'Scale':5.,'Detail':10,'Roughness':.7}).outputs[0]; st2=N(t,'ShaderNodeTexNoise',{'Vector':uv,'Scale':60.,'Detail':8,'Roughness':.8}).outputs[0]
tint=N(t,'ShaderNodeMix',{0:1.,6:im.outputs[0],7:N(t,'ShaderNodeMix',{0:N(t,'ShaderNodeMapRange',{0:st1,1:.36,2:.66}).outputs[0],6:(.70,.56,.34,1),7:(1.,.93,.78,1)},data_type='RGBA').outputs[2]},data_type='RGBA',blend_type='MULTIPLY').outputs[2]   # Fossati's yellow wash
raw=N(t,'ShaderNodeMix',{0:st2,6:(.33,.27,.21,1),7:(.74,.67,.57,1)},data_type='RGBA').outputs[2]; t.links.new(N(t,'ShaderNodeMix',{0:ge,6:raw,7:tint},data_type='RGBA').outputs[2],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.93; p.inputs['Specular IOR Level'].default_value=.2
b1=N(t,'ShaderNodeBump',{'Height':dp.outputs[0],'Strength':.9,'Distance':.05}).outputs[0]; t.links.new(N(t,'ShaderNodeBump',{'Height':st2,'Strength':.7,'Distance':.05,'Normal':b1}).outputs[0],p.inputs['Normal']); PL=m
HIT=[(9,(.95,-.62)),(21,(1.25,-.35)),(33,(1.1,-.55))]; G=98./1.0; SLOW=.40; g=G*SLOW**2/FPS**2    # dm per frame^2, high speed camera
vis_=0; TF=[]
for i in range(len(S)):
    M=lab2==i; cells=M[:-1,:-1]&M[1:,1:]&M[:-1,1:]&M[1:,:-1]
    lbl=lab2[:-1,:-1]==i; cells=lbl&(lab2[:-1,:-1]>=0)
    if cells.sum()<3: continue
    ii,jj=np.nonzero(cells); quads=np.stack([idx[ii,jj],idx[ii,jj+1],idx[ii+1,jj+1],idx[ii+1,jj]],1); u,inv=np.unique(quads,return_inverse=True); inv=inv.reshape(quads.shape); nv=len(u); vx,vz=X.ravel()[u],Z.ravel()[u]
    # smooth the stair steps: pull boundary vertices with noise
    cnt=np.bincount(inv.ravel(),minlength=nv); edge=cnt<4; ed={}
    for q in inv:
        for k in range(4): e=(q[k],q[(k+1)%4]); ed[tuple(sorted(e))]=ed.get(tuple(sorted(e)),[])+[e]
    be=[v[0] for v in ed.values() if len(v)==1]; nb={}
    for a_,b_ in be: nb.setdefault(a_,[]).append(b_); nb.setdefault(b_,[]).append(a_)
    qx,qz=vx.copy(),vz.copy()
    for _ in range(2):
        ox,oz=qx.copy(),qz.copy()
        for k,l in nb.items(): qx[k]=.62*ox[k]+.38*np.mean(ox[l]); qz[k]=.62*oz[k]+.38*np.mean(oz[l])
    vx,vz=qx,qz; j_=jag.ravel()[u]; cx,cz=vx.mean(),vz.mean(); yf=surf.ravel()[u]; yf=yf+.0*edge; yb=yf+thk*(1+.0*j_)+.0; yb=np.minimum(yb,-.004)
    k_=1-.004*edge; fr=np.stack([(vx-cx),yf+.012*edge*(1+j_),(vz-cz)],1); sh=1-.05*(1+np.clip(j_*1.5,-1,1.4))*edge*min(1,.5/ max(.15,np.sqrt(cells.sum()*st*st))); md=np.stack([(vx-cx)*(1-.35*(1-sh)),.5*(yf+yb),(vz-cz)*(1-.35*(1-sh))],1); bk=np.stack([(vx-cx)*sh,yb,(vz-cz)*sh],1)
    v=np.concatenate([fr,md,bk]); f=inv[:,::-1].tolist()+(inv+2*nv).tolist(); fr_=[1.]*len(inv)+[0.]*len(inv)
    for a_,b_ in be:
        for o1,o2 in((0,nv),(nv,2*nv)): f.append([a_+o1,b_+o1,b_+o2,a_+o2]); fr_.append(0.)
    me=bpy.data.meshes.new(f'pl{i}'); me.from_pydata(v.tolist(),[],f); me.attributes.new('front','FLOAT','FACE').data.foreach_set('value',np.array(fr_,np.float32)); ul=me.uv_layers.new(name='UVMap'); li=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',li); ul.data.foreach_set('uv',np.stack([(v[li,0]+cx)/14+.5+v[li,1]*.07,(v[li,2]+cz)/14+.5+v[li,1]*.07],1).astype(np.float32).ravel())
    me.materials.append(PL); o=bpy.data.objects.new(f'pl{i}',me); sc.collection.objects.link(o); o.location=(cx,0,cz)
    r=min(math.hypot(cx-h[1][0],cz-h[1][1]) for h in HIT); far=math.hypot((cx-.95)*.9,cz-.2)
    if stay[i]:
        o.location.y=0; continue
    # crack first, loosen, then fall: near pieces early, one big sheet at frame 40, stragglers later
    size=math.sqrt(cells.sum())*st; tc=9 if r<.9 else 21 if r<2. else 33; tf=(33+rg.uniform(0,2.5)) if r<.75 else 39+1.9*far+rg.uniform(-1.8,2.6)+(rg.uniform(4,16) if rg.random()<.12 else 0); TF.append((tf,cx,cz,size))
    ax=Vector((rg.uniform(.5,1),rg.uniform(-.25,.25),rg.uniform(-.45,.45))); w=rg.uniform(.010,.030)*(1 if size>.8 else 2.0); vy=-rg.uniform(.006,.03); vx_=rg.normal(0,.007); lo=(rg.uniform(.004,.014),rg.normal(0,.006),rg.normal(0,.006))
    o.rotation_mode='AXIS_ANGLE'
    for fr0 in range(0,NF+1):
        a_=0;x_=y_=z_=0.
        if fr0>=tc: k=min(1,(fr0-tc)/2.); y_-=lo[0]*k; x_+=lo[1]*k*.6; z_-=abs(lo[2])*k*.6; a_=.010*k
        if fr0>tf-6: k=max(0,min(1,(fr0-tf+6)/6)); y_-=.035*k*k; a_+=.03*k*k
        if fr0>tf: d_=fr0-tf; y_+=vy*d_; x_+=vx_*d_; z_-=.5*g*d_*d_; a_+=w*d_+.0005*d_*d_
        o.location=(cx+x_,y_,cz+z_); o.rotation_axis_angle=(a_,*ax.normalized())
        if fr0 in(0,NF) or fr0>=tc-1 and z_>-14: o.keyframe_insert('location',frame=fr0); o.keyframe_insert('rotation_axis_angle',frame=fr0)
# ------------------------------------------------------------ crumbs and motes
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)
for v_ in bm.verts: v_.co*=1+.55*noise.noise(v_.co*1.7+Vector((4,2,1)))
cm=bpy.data.meshes.new('crumb'); bm.to_mesh(cm); bm.free(); m,t,p=newmat('crumb'); p.inputs['Base Color'].default_value=(.62,.54,.43,1); p.inputs['Roughness'].default_value=1; cm.materials.append(m); 
TF=np.array(TF); K=1500; pick=TF[rg.integers(0,len(TF),K)]; T0=pick[:,0]+np.abs(rg.normal(0,5,K))-1; ex=rg.random(K)<.18; T0[ex]=np.array([h[0] for h in HIT])[rg.integers(0,3,ex.sum())]+rg.uniform(0,2,ex.sum())
px,pz=pick[:,1]+rg.normal(0,.45,K)*pick[:,3],pick[:,2]+rg.normal(0,.45,K)*pick[:,3]; e_=np.nonzero(ex)[0]; px[e_]=1.1+rg.normal(0,.14,len(e_)); pz[e_]=-.55+rg.normal(0,.1,len(e_)); sz=np.clip(rg.lognormal(-4.35,.62,K),.004,.075); vv=np.stack([rg.normal(0,.016,K),-np.abs(rg.normal(.018,.02,K)),rg.normal(.012,.02,K)],1); vv[e_]*=2.
drag=np.clip(sz/.03,.12,1)
Mt=2600; mp=np.stack([rg.uniform(-5,6,Mt),-rg.uniform(.2,7,Mt),rg.uniform(-5,4.5,Mt)],1); mv=rg.normal(0,.006,(Mt,3)); ms=rg.lognormal(-5.75,.35,Mt); mt0=np.where(rg.random(Mt)<.25,-99,36+rg.exponential(20,Mt))
pts=bpy.data.meshes.new('pts'); pts.from_pydata([(0,-50,0)]*(K+Mt),[],[]); po=bpy.data.objects.new('pts',pts); sc.collection.objects.link(po); pts.attributes.new('sz','FLOAT','POINT').data.foreach_set('value',np.concatenate([sz,ms]).astype(np.float32)); pts.attributes.new('ro','FLOAT_VECTOR','POINT').data.foreach_set('vector',rg.uniform(0,6,(K+Mt,3)).astype(np.float32).ravel())
ng=bpy.data.node_groups.new('inst','GeometryNodeTree'); ng.interface.new_socket('g',in_out='INPUT',socket_type='NodeSocketGeometry'); ng.interface.new_socket('g',in_out='OUTPUT',socket_type='NodeSocketGeometry'); gi,go=ng.nodes.new('NodeGroupInput'),ng.nodes.new('NodeGroupOutput'); crumb=bpy.data.objects.new('crumb',cm); sc.collection.objects.link(crumb); crumb.location=(0,60,0)
oi=ng.nodes.new('GeometryNodeObjectInfo'); oi.inputs[0].default_value=crumb; ip=ng.nodes.new('GeometryNodeInstanceOnPoints'); as_=ng.nodes.new('GeometryNodeInputNamedAttribute'); as_.inputs[0].default_value='sz'; ar=ng.nodes.new('GeometryNodeInputNamedAttribute'); ar.data_type='FLOAT_VECTOR'; ar.inputs[0].default_value='ro'; l=ng.links.new
geo=[s for s in oi.outputs if s.name=='Geometry'][0]; att=lambda n_:[s for s in n_.outputs if s.enabled and s.name=='Attribute'][0]; l(gi.outputs[0],ip.inputs['Points']); l(geo,ip.inputs['Instance']); l(att(as_),ip.inputs['Scale']); l(att(ar),ip.inputs['Rotation']); l(ip.outputs[0],go.inputs[0]); po.modifiers.new('i','NODES').node_group=ng
pts.shape_keys; po.shape_key_add(name='Basis')
def ppos(f):
    d=np.maximum(0,f-T0); term=.5*g*np.minimum(d,14*drag/.3)**2+g*14*drag/.3*np.maximum(0,d-14*drag/.3); A=np.stack([px+vv[:,0]*d,-.12+vv[:,1]*d,pz+vv[:,2]*d-term],1); A[f<T0]=(0,-90,0); B=mp+mv*f+np.stack([.05*np.sin(f*.03+mp[:,2]*2),0*mp[:,0],-.004*f+.04*np.sin(f*.025+mp[:,0]*3)],1); B[f<mt0]=(0,-90,0); return np.concatenate([A,B])
for f in range(0,NF+1,2):
    k=po.shape_key_add(name=f'f{f}'); k.data.foreach_set('co',ppos(f).astype(np.float32).ravel())
    for ff,v_ in((f-2,0.),(f,1.),(f+2,0.)): k.value=v_; k.keyframe_insert('value',frame=ff)
# a hidden point must not streak through the picture: size 0 when parked is not needed, it is behind the camera
# ------------------------------------------------------------ chisel, held from below out of frame
def lathe(nm,prof,n_=28,flat=0):
    v=[];f=[]
    for z,r_ in prof:
        for k in range(n_): a_=2*math.pi*k/n_; q=max(0,min(1,1-z/1.1)) if flat else 0; v.append((r_*math.cos(a_)*(1+q*.5),r_*math.sin(a_)*(1-.86*q),z))
    for i in range(len(prof)-1):
        for k in range(n_): f.append([i*n_+k,i*n_+(k+1)%n_,(i+1)*n_+(k+1)%n_,(i+1)*n_+k])
    f.append(list(range(n_))); me=bpy.data.meshes.new(nm); me.from_pydata(v,[],f); me.polygons.foreach_set('use_smooth',[True]*(len(f)-1)+[False]); o=bpy.data.objects.new(nm,me); sc.collection.objects.link(o); return o
ch=lathe('chisel',[(0,.075),(.03,.078),(.5,.075),(1.1,.066),(1.8,.06),(3.2,.06),(3.3,.085),(3.45,.09)],flat=1); m,t,p=newmat('steel'); o_=N(t,'ShaderNodeTexCoord').outputs['Object']; q_=N(t,'ShaderNodeTexNoise',{'Vector':N(t,'ShaderNodeMapping',{0:o_,3:(9,9,1.2)}).outputs[0],'Scale':3,'Detail':8,'Roughness':.7}).outputs[0]
p.inputs['Metallic'].default_value=1; t.links.new(N(t,'ShaderNodeMix',{0:N(t,'ShaderNodeMapRange',{0:q_,1:.42,2:.62}).outputs[0],6:(.42,.40,.38,1),7:(.13,.075,.045,1)},data_type='RGBA').outputs[2],p.inputs['Base Color']); t.links.new(N(t,'ShaderNodeMapRange',{0:q_,3:.22,4:.62}).outputs[0],p.inputs['Roughness']); ch.data.materials.append(m)
d_=Vector((.62,-.55,-.62)).normalized(); ch.rotation_mode='QUATERNION'; ch.rotation_quaternion=d_.to_track_quat('Z','Y')
def key(f,h,back): ch.location=Vector((h[0],-.13,h[1]))+d_*back; ch.keyframe_insert('location',frame=f)
key(-5,HIT[0][1],.10)
for i,(f,h) in enumerate(HIT): key(f-4,h,.16); key(f-1,h,.13); key(f,h,-.03); key(f+2,h,.05); key(f+5,h,.07)
key(40,HIT[2][1],.35); key(54,(1.9,-1.6),3.6); key(60,(2.2,-2.2),7)
# ------------------------------------------------------------ light: one work lamp from the upper left, raking, that is carried past; cold fill from a far window
def light(nm,kind,loc,e,col_,sz_,tgt=None):
    l_=bpy.data.lights.new(nm,kind); o=bpy.data.objects.new(nm,l_); sc.collection.objects.link(o); o.location=loc; l_.energy=e; l_.color=col_
    if kind=='AREA': l_.size=sz_
    else: l_.shadow_soft_size=sz_
    if tgt: o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
lamp=light('lamp','SPOT',(-7,-4.2,5),14000,(1,.74,.47),.22,(.6,0,.2)); lamp.data.spot_size=1.15; lamp.data.spot_blend=.9
for f,(x,y,z),e in((0,(-6.6,-2.3,3.4),5200),(36,(-6.4,-2.5,3.8),5200),(80,(-6.0,-5.2,5.6),8200),(120,(-2.5,-8.0,7.4),8000)):
    lamp.location=(x,y,z); lamp.rotation_euler=(Vector((.5,0,.2))-lamp.location).to_track_quat('-Z','Y').to_euler(); lamp.data.energy=e; [lamp.keyframe_insert(k,frame=f) for k in('location','rotation_euler')]; lamp.data.keyframe_insert('energy',frame=f)
light('win','AREA',(16,-16,5),900,(.45,.62,1),9,(0,0,0)); light('glint','AREA',(3.5,-11,9),420,(1,.72,.42),2.5,(1,0,.4))
gl=light('gold','AREA',(-7,-20,9),0,(1,.70,.36),5,(-2.5,0,2.2))
gl.visible_diffuse=False
for f,e in((62,0),(84,900),(119,2600)): gl.data.energy=e; gl.data.keyframe_insert('energy',frame=f)
for f,x in((62,-13),(119,-3.5)): gl.location.x=x; gl.keyframe_insert('location',frame=f)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.010,.012,.018,1)
# thin dust in the air that thickens when the sheet falls
bpy.ops.mesh.primitive_cube_add(size=1,location=(1,-3.6,0)); dc=bpy.context.object; dc.scale=(18,6.7,16); m=bpy.data.materials.new('air'); m.use_nodes=True; t=m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); o_=N(t,'ShaderNodeTexCoord').outputs['Object']; mp_=N(t,'ShaderNodeMapping',{0:o_,3:(18,6.7,16)}); mp_.inputs[1].default_value=(0,0,0); mp_.inputs[1].keyframe_insert('default_value',frame=0); mp_.inputs[1].default_value=(.8,.5,1.8); mp_.inputs[1].keyframe_insert('default_value',frame=120)
nn=N(t,'ShaderNodeTexNoise',{'Vector':mp_.outputs[0],'Scale':.42,'Detail':5,'Roughness':.62,'Distortion':.6}).outputs[0]; ds=N(t,'ShaderNodeMath',{0:N(t,'ShaderNodeMapRange',{0:nn,1:.40,2:.78}).outputs[0],1:0.},operation='MULTIPLY'); 
for f,v_ in((0,.004),(34,.006),(46,.050),(58,.075),(84,.040),(120,.018)): ds.inputs[1].default_value=v_; ds.inputs[1].keyframe_insert('default_value',frame=f)
vs=N(t,'ShaderNodeVolumeScatter',{'Color':(.95,.88,.78,1),'Density':ds.outputs[0],'Anisotropy':.35}); t.links.new(vs.outputs[0],t.nodes['Material Output'].inputs['Volume']); dc.data.materials.append(m); dc.visible_shadow=False
# ------------------------------------------------------------ camera: macro on the one eye, then a weighted pull back to the face
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.sensor_width=36; cd.lens=70; cd.dof.use_dof=True; cd.clip_start=.02; cd.clip_end=500
sm=lambda a,b,x:(lambda u:u*u*u*(u*(6*u-15)+10))(max(0,min(1,(x-a)/(b-a))))
for f in range(0,NF+1,2):
    u=sm(30,112,f); s0=f/NF; tx=.10+u*(.95-.10); tz=.02+u*(-.35); dist=6.3-.5*min(1,f/36)+u*14.6; cam.location=(tx-1.35*(1-u)-1.5*u+.6*s0,-dist,tz-.5*(1-u)-1.6*u); shk=sum(math.exp(-(f-h[0])/2.)*.006 if f>=h[0] else 0 for h in HIT); d=Vector((tx,0,tz))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.rotation_euler.x+=shk; cd.dof.focus_distance=d.length-.03; cd.dof.aperture_fstop=.42+.35*u   # unit is dm, so this equals f/4 to f/8
    for k in('location','rotation_euler'): cam.keyframe_insert(k,frame=f)
    cd.dof.keyframe_insert('focus_distance',frame=f); cd.dof.keyframe_insert('aperture_fstop',frame=f)
for a_ in bpy.data.actions:
    for ly in a_.layers:
        for s_ in ly.strips:
            for cb in s_.channelbags:
                for fc_ in cb.fcurves:
                    if fc_.data_path.startswith('key_blocks') or 'axis_angle' in fc_.data_path or a_.name.startswith('pl'):
                        for kp in fc_.keyframe_points: kp.interpolation='LINEAR'
sc.frame_start=0; sc.frame_end=NF-1; r=sc.render; r.fps=FPS; r.engine='CYCLES'; r.use_motion_blur=True; r.motion_blur_shutter=.5; c=sc.cycles; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.volume_bounces=0; c.volume_step_rate=2; c.sample_clamp_indirect=4; c.sample_clamp_direct=30; c.use_light_tree=True
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=-.2
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=R+'/out/eye.blend',compress=True); print('SAVED')
