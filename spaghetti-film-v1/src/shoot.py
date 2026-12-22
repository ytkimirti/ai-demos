"""blender -b FILE.blend|(nothing: build first) --python src/shoot.py -- --shots S1:0-29,S4:0-55:4 --out DIR --res 1920x1080 --spp 64 [--gpu] [--save FILE]"""
import sys,os,time,argparse; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,stage,anim,math
p=argparse.ArgumentParser(); a=p.add_argument; a('--shots',default='');a('--out',default='out/x');a('--res',default='1920x1080');a('--spp',type=int,default=64);a('--thr',type=float,default=.02);a('--gpu',action='store_true');a('--dev',default='OPTIX');a('--threads',type=int,default=10);o=p.parse_args(sys.argv[sys.argv.index('--')+1:])
t0=time.time(); S=stage.build(); sc=bpy.context.scene; r=sc.render; c=sc.cycles; r.resolution_x,r.resolution_y=map(int,o.res.split('x')); r.resolution_percentage=100; c.samples=o.spp; c.use_adaptive_sampling=True; c.adaptive_threshold=o.thr; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; r.use_persistent_data=True; r.image_settings.file_format='PNG'; r.image_settings.color_depth='16' if o.gpu else '8'
if o.gpu:
    pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type=o.dev; pr.get_devices()
    for d in pr.devices: d.use=d.type==o.dev
    c.device='GPU'; c.denoising_use_gpu=True; print('DEVICE',[d.name for d in pr.devices if d.use],flush=True)
else: r.threads_mode='FIXED'; r.threads=o.threads
Z={}
def load(n):
    if n not in Z:
        z=np.load(anim.R+f'lib/n_{n}.npz'); z={k:z[k] for k in z.files}; q=np.r_[0,np.cumsum(z['l'])]; Z[n]=(z,[[(z['P'][q[k]:q[k+1]],z['c'][k]) for k in range(z['fo'][i],z['fo'][i+1])] for i in range(len(z['fo'])-1)])
    return Z[n]
def up2(P):
    if len(P)<4: return P
    P=np.array(P); 
    for _ in range(2): P[1:-1]=P[1:-1]*.5+(P[:-2]+P[2:])*.25
    return cat(cat(P))
def cat(P):
    Q=np.r_[P[:1]*2-P[1:2],P,P[-1:]*2-P[-2:-1]]; m=(-Q[:-3]+9*Q[1:-2]+9*Q[2:-1]-Q[3:])/16; o=np.empty((len(P)*2-1,3),np.float32); o[::2]=P; o[1::2]=m; return o
LF=[(.02,.21,.22,-.12,2.2),(.24,.15,-.16,.16,.3),(.31,-.04,.05,.26,-1.2)]
def fill(sh,i):
    s=anim.pose(sh,i); z,F=load(sh); s['nood']=[]
    for P,c in F[i]:
        P=up2(P)
        if c[0]<0: d=np.r_[np.cumsum(np.linalg.norm(np.diff(P[::-1],axis=0),axis=1))[::-1],0]; c=(np.clip((d-6.9)/1.3,0,1)*.60,c[1])
        s['nood'].append((P,c))
    k=[q for q in range(i,-1,-1) if f'sauce_{q}_v' in z][:1]
    if sh in('S7','S8'): z,_=load('S6'); k=[max(int(q.split('_')[1]) for q in z if q.endswith('_v'))]
    s['sauce']=(z[f'sauce_{k[0]}_v'],z[f'sauce_{k[0]}_f']) if k else None; L=[]; D=[]
    s['balls']=[(*b[:3],k+(b[0]*7),k*2.+b[1]*7,k) for k,b in enumerate(z['B'][min(i,len(z['B'])-1)])] if 'B' in z and not s.get('noballs') else None
    if 'onfork' in s: s['balls']=[(*s['onfork'],.4,1.,2.)]
    if sh in('S1','S2','S3'):
        X=np.concatenate([P for P,c in F[i] if np.ndim(c[0])==0 and c[0]>=0]); X=X[X[:,2]<np.percentile(X[:,2],97)+.05]; v=np.r_[X+[0,0,.021],s['sauce'][0]]
        for x,y,rx,ry,rz in LF: d=np.hypot(v[:,0]-x-anim.PL[0],v[:,1]-y-anim.PL[1])<.06; L.append((x+anim.PL[0],y+anim.PL[1],(np.percentile(v[d,2],88) if d.any() else .06)+.018,rx,ry,rz))
    elif sh!='S4': L=[(-.60+anim.PL[0],-.36+anim.PL[1],.125,.16,-.20,.7)]
    s['leaves']=L
    u=i+(anim.LEN['S5'] if sh=='S6' else 0)
    if (sh=='S5' and i>anim.DIVE) or (sh=='S6' and i<14):
        g=np.random.default_rng(77); mm=anim.mouthW(s)[0]
        for k in range(34):
            b=g.uniform(anim.DIVE+1,54); t=(u-b)/12; v0=np.array([g.normal(0,1.3),-g.uniform(.5,1.7),g.uniform(.6,2.2)]); q=mm+[0,-.16,-.16]+v0*t+[0,0,-4.5*t*t]
            if t>=0 and q[2]>.04: D.append((*q,g.uniform(.009,.020)))
    if u>anim.DIVE and sh in('S5','S6','S7','S8'):
        g=np.random.default_rng(9); D+=[(x,y,.012,r) for x,y,r in [(g.normal(0,.6),-g.uniform(.2,1.05),g.uniform(.010,.022)) for _ in range(22)] if .95<math.hypot(x,y+.15) and abs(x)<1.0 and y>-1.05][:max(0,(u-anim.DIVE)//2) if sh=='S5' else 99]
    s['drops']=D
    if s.get('wdust'):   # cotton-wool dust and crumbs of plaster
        g=np.random.default_rng(31); U=[]
        for t0,x0,x1,n in((anim.HIT1,-3.4,1.2,60),(anim.HIT2,1.7,4.4,40)):
            t=i-t0
            for _ in range(n):
                x,y,h,r,b=g.uniform(x0,x1),2.45+g.uniform(-.1,.7),g.uniform(.1,1.),g.uniform(.09,.17),g.uniform(0,2)
                if 0<=t<11: e=1-math.exp(-(t+.8)/2.); U.append((x,y,-.12+(.32+.38*h)*e-.09*max(t-4,0),r*min(1,(t+1.5)/2.5)))
        for t0 in(anim.TW,anim.TUGIN,anim.TUG1,anim.TUG2,anim.CRACK,anim.CRACK+1):
            t=i-t0
            for _ in range(9 if t0<anim.TUG2 else 16):
                x,z0,r=g.uniform(-1.6,2.8) if t0<anim.CRACK else g.uniform(1.30,1.62),g.uniform(2.6,3.6),g.uniform(.010,.026)
                if 0<=t<9 and not 1.0<x<1.95 or (0<=t<2 and z0>2.6): z_=z0-.10*t*t-.05*t; z_>.0 and U.append((x,2.12-g.uniform(0,.15),z_,r))
        s['dust']=[q for q in U if q[3]>.004]
    return s
os.makedirs(o.out,exist_ok=True); print('BUILD','%.1fs'%(time.time()-t0),flush=True)
for q in o.shots.split(','):
    if not q: continue
    sh,fr,*st=q.split(':'); x,_,y=fr.partition('-')
    for i in range(int(x),int(y or x)+1,int(st[0]) if st else 1):
        t=time.time(); stage.apply(S,fill(sh,i)); t1=time.time(); r.filepath=os.path.abspath(f'{o.out}/{sh}_{i:03d}.png'); bpy.ops.render.render(write_still=True); print('FRAME',sh,i,'%.1fs pose %.1fs'%(time.time()-t,t1-t),flush=True)
