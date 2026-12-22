"""modal run tools/cloth.py --ks 0,1,2 : cloth simulation of src/people.py, one CPU container per person"""
import modal,subprocess,pathlib,time
R=pathlib.Path(__file__).resolve().parent.parent if modal.is_local() else pathlib.Path('/film'); B='blender-5.3.1-linux-x64'
img=(modal.Image.debian_slim(python_version='3.13').apt_install('curl','xz-utils','kmod','libxrender1','libxi6','libxkbcommon0','libsm6','libice6','libxxf86vm1','libxfixes3','libgl1','libegl1','libgomp1').run_commands(f'curl -fsSL https://download.blender.org/release/Blender5.3/{B}.tar.xz | tar xJ -C /opt'))
if modal.is_local(): img=img.add_local_dir(R/'dl/people','/film/dl/people').add_local_dir(R/'dl/anim','/film/dl/anim').add_local_file(R/'src/people.py','/film/src/people.py').add_local_file(R/'src/crowd.py','/film/src/crowd.py')
app=modal.App('film2-cloth',image=img)
@app.function(cpu=4,memory=8192,timeout=2400,retries=0,scaledown_window=2)
def one(k):
    t=time.time(); p=subprocess.run([f'/opt/{B}/blender','-t','4','-b','--python','/film/src/people.py','--',str(k)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True); f=pathlib.Path(f'/film/out/people/p{k}.blend')
    return k,f.read_bytes() if f.exists() else b'','\n'.join(l for l in p.stdout.splitlines() if l.startswith(('Err','Trace','  File','cloth ext','DONE',str(k)+' ')) or 'Error' in l)[-900:],time.time()-t
@app.local_entrypoint()
def main(ks:str):
    o=R/'out/people'; o.mkdir(exist_ok=True); tot=0
    for k,b,l,s in one.map(map(int,ks.split(',')),order_outputs=False,return_exceptions=False):
        if b: (o/f'p{k}.blend').write_bytes(b)
        tot+=s; print(k,len(b)//1000,'kB',f'{s:.0f}s',l,flush=True)
    c=tot*(4*.0000131+8*.00000222); open(R/'GPU-LOG.md','a').write(f'- cloth {ks}: {tot:.0f} s of 4 CPU containers, ${c:.3f}\n'); print('cost',c)
