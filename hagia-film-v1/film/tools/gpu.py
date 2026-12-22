"""modal run tools/gpu.py --blend out/eye.blend --frames 0-119:3 --out out/g/eye --spp 32 --per 40"""
import modal,subprocess,pathlib,time,os,hashlib
R=pathlib.Path(__file__).resolve().parent.parent if modal.is_local() else pathlib.Path('/film')
B='blender-5.3.1-linux-x64'; V='620.70.10'
img=(modal.Image.debian_slim(python_version='3.13').apt_install('curl','xz-utils','kmod','libxrender1','libxi6','libxkbcommon0','libsm6','libice6','libxxf86vm1','libxfixes3','libgl1','libegl1','libgomp1')
 .run_commands(f'curl -fsSL https://download.blender.org/release/Blender5.3/{B}.tar.xz | tar xJ -C /opt',
 f'cd /tmp && curl -fsSLO https://us.download.nvidia.com/tesla/{V}/NVIDIA-Linux-x86_64-{V}.run && sh NVIDIA-Linux-x86_64-{V}.run -x --target /tmp/nv >/dev/null && mkdir -p /opt/nvopt && cp /tmp/nv/libnvoptix.so.* /tmp/nv/nvoptix.bin /tmp/nv/libnvidia-rtcore.so.* /opt/nvopt/ && ln -sf libnvoptix.so.{V} /opt/nvopt/libnvoptix.so.1 && rm -rf /tmp/nv /tmp/*.run'))
if modal.is_local(): img=img.add_local_file(R/'src/shoot.py','/film/shoot.py').add_local_file(R/'src/shots.py','/film/shots.py')
vol=modal.Volume.from_name('film2-blends',create_if_missing=True); fire=modal.Volume.from_name('hagia-cache'); app=modal.App('film2',image=img)
@app.function(gpu='L40S',cpu=4,memory=16384,timeout=1500,max_containers=6,scaledown_window=2,retries=0,volumes={'/blends':vol,'/film/cache':fire},env={'NVIDIA_DRIVER_CAPABILITIES':'all','LD_LIBRARY_PATH':'/opt/nvopt'})
def render(frames,name,res,spp,thr,cams='',shot='',people=''):
    t=time.time(); subprocess.run('mkdir -p /usr/share/nvidia; ln -sf /opt/nvopt/nvoptix.bin /usr/share/nvidia/nvoptix.bin',shell=True); drv=subprocess.run(['nvidia-smi','--query-gpu=driver_version','--format=csv,noheader'],capture_output=True,text=True).stdout.strip()
    p=subprocess.run([f'/opt/{B}/blender','-b','/blends/'+name,'--python','/film/shoot.py','--','--frames',','.join(map(str,frames)),'--out','/tmp/f','--res',res,'--spp',str(spp),'--thr',str(thr),'--cams',cams,'--shot',shot,'--people',people and '/blends/'+people,'--gpu','--dev','OPTIX' if drv==V else 'CUDA'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    fs={f.name:f.read_bytes() for f in pathlib.Path('/tmp/f').glob('*.png')}; keep=[l for l in p.stdout.splitlines() if l.startswith(('FRAME','DEVICE','Traceback','Error','  File'))or 'Error:' in l]
    return fs,keep+([] if len(fs)==len(frames) or cams else p.stdout.splitlines()[-15:]),time.time()-t
def parse(s):
    o=[]
    for q in s.split(','):
        q,_,st=q.partition(':'); a,_,b=q.partition('-'); o+=range(int(a),int(b or a)+1,int(st or 1))
    return o
@app.local_entrypoint()
def main(blend:str,frames:str='',out:str='out/g/x',res:str='1920x1080',spp:int=32,per:int=40,thr:float=.02,cams:str='',shot:str='',people:str=''):
    def up(p):
        p=R/p; name=p.stem+'_'+hashlib.md5(p.read_bytes()).hexdigest()[:8]+'.blend'
        if name not in [e.path for e in vol.listdir('/')]:
            with vol.batch_upload() as b: b.put_file(p,'/'+name)
        return name
    name=up(blend); people=people and up(people)
    o=R/out; o.mkdir(parents=True,exist_ok=True); fr=[0] if cams else [f for f in parse(frames) if not (o/f'{f:04d}.png').exists()]; tot=0
    if not fr: print('nothing to do'); return
    n=max(1,-(-len(fr)//per)); T=[]
    for fs,log,s in render.map([fr[i::n] for i in range(n)],kwargs=dict(name=name,res=res,spp=spp,thr=thr,cams=cams,shot=shot,people=people),order_outputs=False):
        for k,b in fs.items(): (o/k).write_bytes(b)
        tot+=s; T+=[float(l.split()[2][:-1]) for l in log if l.startswith('FRAME')]; print('\n'.join(l for l in log if not l.startswith('FRAME')),f'container {s:.0f}s')
    line=f'{blend} {shot} {frames or 'stills'} {res} spp{spp}: {sum(1 for x in T if x)} frames, mean {sum(T)/max(1,sum(1 for x in T if x)):.1f}s, total {tot:.0f} GPU s, ${tot*.00064:.3f}'; print(line); open(R/'GPU-LOG.md','a').write('- '+line+'\n')
