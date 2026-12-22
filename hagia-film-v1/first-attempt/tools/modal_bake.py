"""modal run tools/modal_bake.py --args "--dom nave --cell 0.14 --warm 30 --n 100 --loop 20" [--get]
Runs src/fire_sim.py on CPU cores and leaves the packed VDB files in the Modal Volume hagia-cache, where modal_render.py reads them. --get copies them back to cache/."""
import modal,subprocess,pathlib,time
R=pathlib.Path(__file__).resolve().parent.parent if modal.is_local() else pathlib.Path('/film')
B='blender-5.3.1-linux-x64'
img=(modal.Image.debian_slim(python_version='3.13').apt_install('curl','xz-utils','kmod','libxrender1','libxi6','libxkbcommon0','libsm6','libice6','libxxf86vm1','libxfixes3','libgl1','libegl1','libgomp1').run_commands(f'curl -fsSL https://download.blender.org/release/Blender5.3/{B}.tar.xz | tar xJ -C /opt'))
if modal.is_local(): img=img.add_local_file(R/'src/fire_sim.py','/film/src/fire_sim.py')
vol=modal.Volume.from_name('hagia-cache',create_if_missing=True); app=modal.App('hagia-bake',image=img)
@app.function(cpu=8,memory=14336,timeout=3000,retries=0,scaledown_window=2,volumes={'/film/cache':vol})
def bake(args):
    t=time.time(); d=args.split('--dom ')[1].split()[0]; tag=args.split('--tag ')[1].split()[0] if '--tag ' in args else d; args=args.replace(f'--tag {tag}','')
    subprocess.run(f'rm -rf /film/cache/{tag}',shell=True); p=subprocess.Popen(f'/opt/{B}/blender -b -t 16 --python /film/src/fire_sim.py -- {args} --out /tmp/o --raw /tmp/raw --prev 12',shell=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    for l in p.stdout:
        if l.startswith(('BAKED','PACK','TOTAL','Traceback','  File','Error')) or 'Error' in l: print(l.strip(),flush=True)
    p.wait(); subprocess.run(f'mkdir -p /film/cache/{tag} && cp /tmp/o/* /film/cache/{tag}/',shell=True); vol.commit(); s=time.time()-t; print(f'{tag}: {s:.0f}s, about ${s*(8*.0000131+14*.00000222):.3f}'); return open('/tmp/o/prev.png','rb').read(),tag
@app.local_entrypoint()
def main(args:str):
    for b,t in bake.map(args.split('|'),order_outputs=False): (R/'cache'/f'prev_{t}.png').write_bytes(b)
