"""python src/post.py FRAMES_DIR OUT.mp4 [WxH] : every exposure held two frames, light grade, grain, sound, contact sheet"""
import sys,os,subprocess,numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import anim
D,OUT=sys.argv[1:3]; W,H=map(int,(sys.argv[3] if len(sys.argv)>3 else '1920x1080').split('x')); R=anim.R; L=[(s,i) for s,n in anim.SH for i in range(n)]; TOT=int(round((len(L)/12+1.5)*24)); y,x=np.mgrid[0:H,0:W]; vg=1-.20*np.clip(np.hypot((x-W/2)/(W/2),(y-H/2)/(H/2)*.8)-.45,0,1)**1.6
P=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',R+'sound/mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','slow','-crf','15','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE); n=0; last=None; sheet=[]
for k,(s,i) in enumerate(L):
    f=f'{D}/{s}_{i:03d}.png'
    if os.path.exists(f):
        im=Image.open(f).convert('RGB'); im=im if im.size==(W,H) else im.resize((W,H),Image.LANCZOS); a=np.asarray(im).astype(np.float32)/255; g=np.random.default_rng(k); b=np.clip(a-.72,0,1); s_=W/1920; q=np.asarray(Image.fromarray((b*255).astype(np.uint8)).resize((W//4,H//4))).astype(np.float32)/255; q=np.stack([gaussian_filter(q[...,c],(7,4.,3.)[c]*s_) for c in range(3)],-1); q=np.asarray(Image.fromarray((np.clip(q,0,1)*255).astype(np.uint8)).resize((W,H),Image.BICUBIC)).astype(np.float32)/255
        a=1-(1-a)*(1-q*np.array([.55,.32,.20],np.float32)); a=a*vg[...,None]*(1+.010*g.standard_normal()); gr=gaussian_filter(g.standard_normal((H,W)).astype(np.float32),.65*s_); gr/=gr.std(); lum=a.mean(2); a=a+(gr*.013*(1-.6*lum))[...,None]; last=(np.clip(a,0,1)*255+.5).astype(np.uint8)
    for _ in(0,1): P.stdin.write(last.tobytes()); n+=1
    if k%int(len(L)/40+.99)==0: sheet.append(Image.fromarray(last).resize((480,270),Image.LANCZOS))
while n<TOT: P.stdin.write(bytes(W*H*3)); n+=1
P.stdin.close(); P.wait(); c=5; rows=-(-len(sheet)//c); S=Image.new('RGB',(480*c,270*rows)); [S.paste(m,(480*(j%c),270*(j//c))) for j,m in enumerate(sheet)]; S.save(OUT[:-4]+'-sheet.jpg',quality=88); print(OUT,n/24,'s',len(sheet))
