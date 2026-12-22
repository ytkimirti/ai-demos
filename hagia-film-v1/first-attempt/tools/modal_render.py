"""modal run tools/modal_render.py --frames 36,1100 [--res 1920x1080 --spp 96 --out out/gpu --per 1]
Each group of --per frames goes to its own GPU container; containers stop when the work ends."""
import modal,subprocess,pathlib,time,os
R=pathlib.Path(__file__).resolve().parent.parent if modal.is_local() else pathlib.Path('/film')
B='blender-5.3.1-linux-x64'; V='620.70.10' # Modal's driver; its containers lack the OptiX library, so take it from the matching driver package
img=(modal.Image.debian_slim(python_version='3.13').apt_install('curl','xz-utils','kmod','libxrender1','libxi6','libxkbcommon0','libsm6','libice6','libxxf86vm1','libxfixes3','libgl1','libegl1','libgomp1')
 .run_commands(f'curl -fsSL https://download.blender.org/release/Blender5.3/{B}.tar.xz | tar xJ -C /opt',
 f'cd /tmp && curl -fsSLO https://us.download.nvidia.com/tesla/{V}/NVIDIA-Linux-x86_64-{V}.run && sh NVIDIA-Linux-x86_64-{V}.run -x --target /tmp/nv >/dev/null && mkdir -p /opt/nvopt && cp /tmp/nv/libnvoptix.so.* /tmp/nv/nvoptix.bin /tmp/nv/libnvidia-rtcore.so.* /opt/nvopt/ && ln -sf libnvoptix.so.{V} /opt/nvopt/libnvoptix.so.1 && rm -rf /tmp/nv /tmp/*.run'))
if modal.is_local():
    img=img.add_local_dir(R/'src','/film/src',ignore=['__pycache__'])
    if (R/'assets').exists(): img=img.add_local_dir(R/'assets','/film/assets')
vol=modal.Volume.from_name('hagia-cache',create_if_missing=True)   # the baked fire (VDB), written by modal_bake.py
app=modal.App('hagia-render',image=img)
@app.function(gpu='L40S',cpu=4,memory=16384,timeout=1800,max_containers=8,scaledown_window=2,retries=0,volumes={'/film/cache':vol},env={'NVIDIA_DRIVER_CAPABILITIES':'all','LD_LIBRARY_PATH':'/opt/nvopt'})
def render(frames,res,spp,dev):
    t=time.time(); os.chdir('/film'); subprocess.run('mkdir -p /usr/share/nvidia; ln -sf /opt/nvopt/nvoptix.bin /usr/share/nvidia/nvoptix.bin',shell=True)
    drv=subprocess.run(['nvidia-smi','--query-gpu=driver_version','--format=csv,noheader'],capture_output=True,text=True).stdout.strip()
    if drv!=V: dev='CUDA'   # library must match the driver exactly
    p=subprocess.run([f'/opt/{B}/blender','-b','--python','src/render.py','--','--frames',','.join(map(str,frames)),'--out','/tmp/f','--res',res,'--spp',str(spp),'--gpu','--dev',dev],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    fs={f.name:f.read_bytes() for f in pathlib.Path('/tmp/f').glob('*.png')}
    keep=[l for l in p.stdout.splitlines() if l.startswith(('FRAME','BUILD','DEVICE','BIRDS','NO FIRE'))]
    return fs,keep+([] if len(fs)==len(frames) else p.stdout.splitlines()[-25:]),time.time()-t
@app.local_entrypoint()
def main(frames:str,res:str='1920x1080',spp:int=96,out:str='out/gpu',per:int=1,dev:str='OPTIX'):
    fr=[int(x) for x in frames.split(',')]; o=R/out; o.mkdir(parents=True,exist_ok=True); tot=0
    for fs,log,s in render.map([fr[i:i+per] for i in range(0,len(fr),per)],kwargs=dict(res=res,spp=spp,dev=dev),order_outputs=False):
        for n,b in fs.items(): (o/n).write_bytes(b)
        tot+=s; print('\n'.join(log),f'\ncontainer {s:.0f}s')
    print(f'TOTAL {tot:.0f} GPU s')
