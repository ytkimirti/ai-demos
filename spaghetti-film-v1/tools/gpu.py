"""modal run tools/gpu.py --shots S1:0-29,S2:0-27 --out out/x --res 1920x1080 --spp 64 --n 5   (tools/film.sh fills in the shots)"""
import modal,subprocess,pathlib,time,hashlib
R=pathlib.Path(__file__).resolve().parent.parent if modal.is_local() else pathlib.Path('/film')
B='blender-5.3.1-linux-x64'; V='620.70.10'
img=(modal.Image.debian_slim(python_version='3.13').apt_install('curl','xz-utils','kmod','libxrender1','libxi6','libxkbcommon0','libsm6','libice6','libxxf86vm1','libxfixes3','libgl1','libegl1','libgomp1')
 .run_commands(f'curl -fsSL https://download.blender.org/release/Blender5.3/{B}.tar.xz | tar xJ -C /opt',
 f'cd /tmp && curl -fsSLO https://us.download.nvidia.com/tesla/{V}/NVIDIA-Linux-x86_64-{V}.run && sh NVIDIA-Linux-x86_64-{V}.run -x --target /tmp/nv >/dev/null && mkdir -p /opt/nvopt && cp /tmp/nv/libnvoptix.so.* /tmp/nv/nvoptix.bin /tmp/nv/libnvidia-rtcore.so.* /opt/nvopt/ && ln -sf libnvoptix.so.{V} /opt/nvopt/libnvoptix.so.1 && rm -rf /tmp/nv /tmp/*.run'))
if modal.is_local():
    for f in('shoot.py','stage.py','anim.py','scipy_free.py'): img=img.add_local_file(R/'src'/f,'/opt/s/'+f)
vol=modal.Volume.from_name('spaghetti-lib',create_if_missing=True); app=modal.App('spaghetti-clay',image=img)
@app.function(gpu='L40S',cpu=4,memory=12288,timeout=1500,max_containers=6,scaledown_window=2,retries=0,volumes={'/vol':vol},env={'NVIDIA_DRIVER_CAPABILITIES':'all','LD_LIBRARY_PATH':'/opt/nvopt'})
def render(shots,pack,res,spp,thr):
    t=time.time(); subprocess.run(f'mkdir -p /usr/share/nvidia /film/src; ln -sf /opt/nvopt/nvoptix.bin /usr/share/nvidia/nvoptix.bin; tar xf /vol/{pack} -C /film; cp /opt/s/*.py /film/src/',shell=True,check=True); drv=subprocess.run(['nvidia-smi','--query-gpu=driver_version','--format=csv,noheader'],capture_output=True,text=True).stdout.strip()
    p=subprocess.run([f'/opt/{B}/blender','-b','--python-exit-code','1','--python','/film/src/shoot.py','--','--shots',shots,'--out','/tmp/f','--res',res,'--spp',str(spp),'--thr',str(thr),'--gpu','--dev','OPTIX' if drv==V else 'CUDA'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    fs={f.name:f.read_bytes() for f in pathlib.Path('/tmp/f').glob('*.png')}; return fs,[l for l in p.stdout.splitlines() if l.startswith(('FRAME','DEVICE','BUILD','Traceback','  File'))or 'Error' in l],time.time()-t
@app.local_entrypoint()
def main(shots:str,out:str='out/g',res:str='1920x1080',spp:int=64,n:int=5,thr:float=.02):
    o=R/out; o.mkdir(parents=True,exist_ok=True); fr=[]
    for q in shots.split(','): sh,r,*st=q.split(':'); a,_,b=r.partition('-'); fr+=[(sh,i) for i in range(int(a),int(b or a)+1,int(st[0]) if st else 1) if not (o/f'{sh}_{i:03d}.png').exists()]
    if not fr: print('nothing to do'); return
    subprocess.run(['tar','cf','/tmp/spag.tar','-C',str(R),'lib','assets/tex'],check=True); pack=hashlib.md5(b''.join(sorted(f'{p.name}{p.stat().st_size}{p.stat().st_mtime}'.encode() for d in('lib','assets/tex') for p in (R/d).glob('*')))).hexdigest()[:10]+'.tar'
    if pack not in [e.path for e in vol.listdir('/')]:
        with vol.batch_upload() as b: b.put_file('/tmp/spag.tar','/'+pack)
    k=-(-len(fr)//n); jobs=[','.join(f'{s}:{i}' for s,i in fr[j::n]) for j in range(min(n,len(fr)))]; tot=0; T=[]
    for fs,log,s in render.map(jobs,kwargs=dict(pack=pack,res=res,spp=spp,thr=thr),order_outputs=False,return_exceptions=False):
        for a,b in fs.items(): (o/a).write_bytes(b)
        tot+=s; T+=[(float(l.split()[3][:-1]),float(l.split()[5][:-1])) for l in log if l.startswith('FRAME')]; print('\n'.join(l for l in log if not l.startswith('FRAME'))[:600],f'container {s:.0f}s, {len(fs)} frames')
    line=f'{shots} {res} spp{spp}: {len(T)} frames, mean {sum(t[0] for t in T)/max(1,len(T)):.1f}s (pose {sum(t[1] for t in T)/max(1,len(T)):.1f}s), max {max([t[0] for t in T] or [0]):.1f}s, {tot:.0f} container s'; print(line); open(R/'GPU-LOG.md','a').write('- '+line+'\n')
