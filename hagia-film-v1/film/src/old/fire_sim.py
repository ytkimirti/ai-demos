"""Bakes the gas simulations of the opening fire with Blender's own solver (Mantaflow), then packs them for the film.
blender -b -t N --python src/fire_sim.py -- --dom nave|aisle|smoke --cell 0.12 --out DIR [--warm 40 --n 120 --loop 24]
nave and aisle: short pieces of burning roof in real size that loop; the film sets them along the church with different start frames.
smoke: the whole church, coarse, with the light of the flames inside the smoke worked out per cell (one pass, no light bounces needed at render time)."""
import bpy,sys,os,math,random,argparse,glob,shutil,time
import numpy as np, openvdb as vdb
p=argparse.ArgumentParser(); a=p.add_argument
a('--dom',default='nave');a('--cell',type=float,default=.12);a('--out',default='cache/nave');a('--warm',type=int,default=40);a('--n',type=int,default=120);a('--loop',type=int,default=24);a('--raw');a('--seed',type=int,default=1);a('--packonly',action='store_true');a('--prev',type=int,default=0);a('--keep',action='store_true')
a('--beta',type=float,default=None);a('--vort',type=float,default=None);a('--fvort',type=float,default=None);a('--burn',type=float,default=None);a('--tmax',type=float,default=None);a('--fuel',type=float,default=1.);a('--vel',type=float,default=None);a('--ts',type=float,default=4.)
o=p.parse_args(sys.argv[sys.argv.index('--')+1:]); R=random.Random(o.seed); raw=o.raw or f'/tmp/fluid_{o.dom}'; pi=math.pi
#        min corner            max corner        lean  beta vort fvort burn smoke tmax
DOM=dict(nave=((-11,-13.5,-9),(14,13.5,21),2.6),aisle=((-9,-10.5,-4),(12,8,16),2.6),smoke=((-56,-36,8),(104,40,92),4.2))
PAR=dict(nave=dict(beta=5.,vort=.05,fvort=.10,burn=.17,smoke=.8,tmax=2.4),aisle=dict(beta=5.,vort=.05,fvort=.10,burn=.18,smoke=.7,tmax=2.4),smoke=dict(beta=5,vort=.08,fvort=.04,burn=.35,smoke=2.4,tmax=2.0))
A,B,lean=DOM[o.dom]; P=PAR[o.dom]
for k in('beta','vort','fvort','burn','tmax'):
    if getattr(o,k) is not None: P[k]=getattr(o,k)
F0=1; F1=F0+o.warm+o.n+(o.loop if o.dom!='smoke' else 0)-1
def blob(name,c,rx,ry,slope,seed):
    """an irregular burning patch that lies on a roof slope (dz/dy)"""
    q=random.Random(seed); n=26; ph=[q.uniform(0,6.3) for _ in range(4)]; v=[(0,0,0)]
    for i in range(n): t=2*pi*i/n; r=1+.28*math.sin(2*t+ph[0])+.22*math.sin(3*t+ph[1])+.16*math.sin(5*t+ph[2])+.12*math.sin(8*t+ph[3]); x,y=rx*r*math.cos(t),ry*r*math.sin(t); v.append((x,y,slope*y+q.uniform(-.15,.15)))
    v+=[(x,y,z+.35) for x,y,z in v]; f=[(0,1+(i+1)%n,1+i) for i in range(n)]+[(n+1,n+2+i,n+2+(i+1)%n) for i in range(n)]+[(1+i,1+(i+1)%n,n+2+(i+1)%n,n+2+i) for i in range(n)]
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); ob=bpy.data.objects.new(name,me); ob.location=c; bpy.context.scene.collection.objects.link(ob); return ob
def flow(ob,fuel,dens,seed,vz,off=None):
    m=ob.modifiers.new('f','FLUID'); m.fluid_type='FLOW'; s=m.flow_settings; s.flow_type='BOTH'; s.flow_behavior='INFLOW'; s.surface_distance=.6; s.subframes=0; s.density=dens; s.temperature=2.; s.use_initial_velocity=True; s.velocity_coord=(R.uniform(-.4,.6),R.uniform(-.4,.4),vz); s.velocity_normal=0
    q=random.Random(seed); fr=F0
    while fr<=F1:      # every patch breathes: gusts feed it, then it starves for a moment
        s.fuel_amount=fuel*q.choice((.35,.8,1.,1.15,1.4))*(1 if off is None else max(.0,1-max(0,(fr-o.warm)/30-off)/2.6)); s.keyframe_insert('fuel_amount',frame=fr); 
        if off is not None and (fr-o.warm)/30>off+2.6: s.use_inflow=False; s.keyframe_insert('use_inflow',frame=fr)
        elif fr==F0: s.keyframe_insert('use_inflow',frame=fr)
        fr+=q.randint(5,13)
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=30; sc.frame_start=F0; sc.frame_end=F1; sc.gravity=(-lean,.5 if o.dom!='smoke' else .3,-9.6)
    bpy.ops.mesh.primitive_cube_add(size=1,location=[(x+y)/2 for x,y in zip(A,B)]); D=bpy.context.object; D.scale=[y-x for x,y in zip(A,B)]; D.name='dom'
    m=D.modifiers.new('f','FLUID'); m.fluid_type='DOMAIN'; d=m.domain_settings; d.domain_type='GAS'; d.resolution_max=int(max(y-x for x,y in zip(A,B))/o.cell); d.use_adaptive_domain=o.dom!='smoke'
    if d.use_adaptive_domain: d.adapt_margin=6; d.adapt_threshold=.004
    for k in('front','back','right','left','top','bottom'): setattr(d,'use_collision_border_'+k,False)
    d.alpha=-.02; d.beta=P['beta']; d.vorticity=P['vort']; d.burning_rate=P['burn']; d.flame_smoke=P['smoke']; d.flame_vorticity=P['fvort']; d.flame_ignition=1.25; d.flame_max_temp=P['tmax']; d.use_dissolve_smoke=True; d.dissolve_speed=46 if o.dom!='smoke' else 260; d.use_dissolve_smoke_log=True
    d.time_scale=o.ts; d.use_adaptive_timesteps=True; d.cfl_condition=3.; d.timesteps_min=1; d.timesteps_max=2 if o.dom!='smoke' else 3; d.cache_type='ALL'; d.cache_directory=raw; d.cache_frame_start=F0; d.cache_frame_end=F1; d.cache_data_format='OPENVDB'; d.openvdb_cache_compress_type='BLOSC'; d.openvdb_data_depth='16'
    v=o.vel or 2.5
    if o.dom=='nave':     # ridge at z=0, eaves at y=+-12, z=-6.5
        s=6.5/12
        for k in range(15): sg=(-1,-1,1)[k%3]; y=R.uniform(1.5,10.6)*sg; w=R.uniform(.6,2.5); ob=blob(f'b{k}',(-7+14*((k*.618)%1),y,-abs(y)*s+.2),w,R.uniform(.35,1.1),-sg*s,k+o.seed*50); flow(ob,o.fuel*R.uniform(.7,1.5),.25,k,v)
        for k in range(3): ob=blob(f'r{k}',(-5.5+k*5.4+R.uniform(-1,1),R.uniform(-1,1),-.2),R.uniform(1.6,3.0),.8,0,90+k); flow(ob,o.fuel*1.7,.3,70+k,v*1.4)
    elif o.dom=='aisle':  # one slope: from y=-8 z=-2.6 up to y=7.5 z=2
        s=4.6/15.5
        for k in range(26):     # many small seats under the roof, between the rafters
            y=-6.8+12.6*((k*.381+.07)%1); big=k%5==0; ob=blob(f'b{k}',(-6.2+12.4*((k*.618)%1),y,s*y-.75),R.uniform(.55,1.0) if big else R.uniform(.22,.6),R.uniform(.45,.8) if big else R.uniform(.2,.5),s,k+o.seed*70); flow(ob,o.fuel*(R.uniform(1.5,2.3) if big else R.uniform(.5,1.5)),.3,k,v*R.uniform(.7,1.5))
    else:
        for k in range(17):      # a few strong columns, not one curtain
            nave=k%4!=3; cx=(-31,-9,15)[k%3]; x=cx+R.gauss(0,4.2 if nave else 7); y=R.gauss(0,4.5) if nave else R.choice((-1,-1,1))*R.uniform(14,24); z=24.6-abs(y)*.54 if nave else 13.8-(abs(y)-12)*.3; st=(1.,1.35,.8)[k%3]
            ob=blob(f'b{k}',(x,y,z+.6),R.uniform(1.4,3.6)*st,R.uniform(1.2,2.4),0,k+o.seed*30); flow(ob,o.fuel*R.uniform(.8,1.3)*(1.4 if nave else .8),R.uniform(.4,1.)*st,k,v*(1.6 if nave else 1.),off=R.uniform(3.6,5.6))
    bpy.context.view_layer.objects.active=D; D.select_set(True); return D
def load(f,want=None):
    """raw Mantaflow frame as dense arrays over the full domain"""
    N=[int(round((y-x)/o.cell)) for x,y in zip(A,B)]; fp=f'{raw}/data/fluid_data_{f:04d}.vdb'; gs={g.name:g for g in vdb.readAllGridMetadata(fp)}; out={}
    for n in('flame','density','heat'):
        if n not in gs: continue
        g=vdb.read(fp,n); a_=np.zeros(NN,np.float32); g.copyToArray(a_,ijk=(0,0,0)); out[n]=a_
    return out
def small(a_,k): s=[n//k*k for n in a_.shape]; return a_[:s[0],:s[1],:s[2]].reshape(s[0]//k,k,s[1]//k,k,s[2]//k,k).mean((1,3,5))
def grow(a_,shape):
    """back to full size, linear"""
    for ax in range(3):
        n=shape[ax]; m=a_.shape[ax]; x=np.clip((np.arange(n)+.5)*m/n-.5,0,m-1); i=np.minimum(x.astype(int),m-2); f=(x-i).reshape([-1 if j==ax else 1 for j in range(3)]).astype(np.float32); a_=np.take(a_,i,ax)*(1-f)+np.take(a_,i+1,ax)*f
    return a_
def glow(fl,de):
    """light of the flames inside the smoke: 1/r2 spread of the fire, then a march through the smoke toward the fire below"""
    k=2; f=small(fl,k); d=small(de,k); c=o.cell*k; sh=[2*n for n in f.shape]; ax=[np.minimum(np.arange(n),n-np.arange(n))*c for n in sh]; r2=ax[0][:,None,None]**2+ax[1][None,:,None]**2+ax[2][None,None,:]**2+c*c*.6
    K=np.exp(-np.sqrt(r2)/26.)/(4*pi*r2)*c**3; E=np.fft.irfftn(np.fft.rfftn(f,sh)*np.fft.rfftn(K),sh)[:f.shape[0],:f.shape[1],:f.shape[2]]
    tau=np.zeros_like(d); t=np.zeros(d.shape[:2]); 
    for z in range(d.shape[2]):     # smoke between a cell and the fire, leaning with the wind
        tau[:,:,z]=t; t=(np.roll(t,1,0)*.35+t*.65)*.94+d[:,:,z]*c
    sky=np.zeros_like(d); t=np.zeros(d.shape[:2])
    for z in range(d.shape[2]-1,-1,-1): t=t*.97+d[:,:,z]*c; sky[:,:,z]=np.exp(-.12*t)
    # relief: the side of each billow that faces the fire is bright, the far side is in its own shadow
    sh_=np.zeros(de.shape,np.float32); t=np.zeros(de.shape[:2],np.float32)
    for z in range(de.shape[2]): sh_[:,:,z]=t; t=(np.roll(t,1,0)*.3+t*.7)*.82+de[:,:,z]
    E=np.maximum(E,0); E=E/(1+.8*E); rel=.16+1.05*np.exp(-1.1*sh_)
    return grow((E*np.exp(-.10*tau)).astype(np.float32),fl.shape)*rel,grow(sky.astype(np.float32),fl.shape)
def write(fp,gr):
    gl=[]
    for n,a_ in gr.items():
        g=vdb.FloatGrid(0.); a_=a_.copy(); a_[a_<TH[n]]=0; a_=(np.round(a_*400)/400).astype(np.float32); g.copyFromArray(a_); g.prune(); g.name=n; g.gridClass=vdb.GridClass.FOG_VOLUME; g.saveFloatAsHalf=True
        g.transform=vdb.createLinearTransform([[CE,0,0,0],[0,CE,0,0],[0,0,CE,0],[OR[0]+CE/2,OR[1]+CE/2,OR[2]+CE/2,1]]); gl.append(g)
    vdb.write(fp,gl)
TH=dict(flame=.012,density=.012,glow=.004,sky=.02)
t0=time.time()
D=setup()
if not o.packonly:
    shutil.rmtree(raw,ignore_errors=True); os.makedirs(raw,exist_ok=True)
    with bpy.context.temp_override(object=D,active_object=D,selected_objects=[D]): print(bpy.ops.fluid.bake_all())
    print('BAKED %.0fs'%(time.time()-t0),flush=True)
fs=sorted(glob.glob(raw+'/data/fluid_data_*.vdb')); print(len(fs),'raw frames',[g.name for g in vdb.readAllGridMetadata(fs[-1])]); mx=max(y-x for x,y in zip(A,B)); CE=mx/int(mx/o.cell); OR=A; NN=tuple(int(math.ceil((y-x)/CE)) for x,y in zip(A,B))
os.makedirs(o.out,exist_ok=True); st=F0+o.warm; tot=0; prev=[]
for i in range(o.n):
    g=load(st+i)
    if o.dom!='smoke' and i<o.loop:       # the head is mixed with the tail, so the loop has no seam
        w=(i+.5)/o.loop; h=load(st+o.n+i); g={k:g[k]*math.sqrt(w)+h[k]*math.sqrt(1-w) if k=='flame' else g[k]*w+h[k]*(1-w) for k in g}
    q=dict(flame=np.clip(g['flame'],0,2),density=g['density'])
    if o.dom=='smoke': gl,sk=glow(q['flame'],q['density']); m=q['density']>TH['density']; q=dict(density=q['density'],glow=gl*m,sky=sk*m)
    fp=f'{o.out}/{o.dom}_{i+1:04d}.vdb'; write(fp,q); tot+=os.path.getsize(fp)
    if o.prev and i%o.prev==0: prev.append((g['flame'],g['density'],q.get('glow')))
    if i%20==0: print('PACK',i,{k:(round(float(v.max()),2),round(float((v>.01).mean()),3)) for k,v in g.items()},'%.1f MB'%(os.path.getsize(fp)/1e6),flush=True)
print('TOTAL MB %.0f, %.0fs'%(tot/1e6,time.time()-t0))
if prev:      # quick look without a renderer: optically thick march along y
    ims=[]
    for f,d,h in prev:
        acc=np.zeros((f.shape[0],f.shape[2])); T=np.ones_like(acc)
        if h is not None:
            for y in range(f.shape[1]): a_=1-np.exp(-d[:,y]*.13*CE); acc+=T*a_*np.clip(h[:,y]*.9,0,1.5); T*=1-a_
            ims.append(np.concatenate([acc.T[::-1],T.T[::-1]*.5],0)); continue
        for y in range(f.shape[1]): e=f[:,y]; k=(e*2.2+d[:,y]*.25)*CE; a_=1-np.exp(-k); acc+=T*a_*np.clip(e*1.5,0,1)**1.4*(e*2.2)/(e*2.2+d[:,y]*.25+1e-6); T*=1-a_
        ims.append(acc.T[::-1])
    im=np.concatenate(ims,1); im=np.clip(im,0,1); rgb=np.stack([np.clip(im*2.2,0,1),np.clip(im*1.3-.12,0,1)**1.3,np.clip(im-.55,0,1)*1.2,np.ones_like(im)],2)[::-1].astype(np.float32); I=bpy.data.images.new('p',im.shape[1],im.shape[0]); I.pixels.foreach_set(rgb.ravel()); I.filepath_raw=o.out+'/prev.png'; I.file_format='PNG'; I.save()
if not o.keep: shutil.rmtree(raw,ignore_errors=True)
