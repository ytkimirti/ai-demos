"""python src/post.py OUT.mp4 eye:DIR:0:120 nave:DIR:960:132 sunset:DIR:1584:120   bloom, halation, heat shimmer, grain, captions, sound"""
import sys,os,subprocess,numpy as np,imageio.v3 as iio
from scipy.ndimage import gaussian_filter as G,map_coordinates,zoom
from PIL import Image,ImageDraw,ImageFont
W,H=1920,1080; FP='assets/Marcellus-Regular.ttf'; CAP={'eye':('Hagia Sophia, Istanbul','1930s'),'nave':('Sunrise','24 December 562'),'sunset':('Sunset, late December','Centuries later')}; rg=np.random.default_rng(1)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vig=1-.20*np.clip((((xx-W/2)/(W/2))**2*.8+((yy-H/2)/(H/2))**2*.6),0,1.6)**1.3; vig=vig[...,None].astype(np.float32)
RIP=G(rg.normal(size=(400,1400)).astype(np.float32),(.9,9),mode='wrap'); RIP/=RIP.std()*2.2
def cap(k):
    a,b=CAP[k]; I=Image.new('L',(W,H),0); d=ImageDraw.Draw(I); d.text((96,H-168),b,font=ImageFont.truetype(FP,60),fill=255); d.text((99,H-212),a.upper(),font=ImageFont.truetype(FP,29),fill=245); m=np.asarray(I,np.float32)/255; return m,G(m,16)*3.2
def blur(x,s): q=4 if s>12 else 1; y=np.stack([G(x[::q,::q,c],s/q) for c in range(3)],-1); return y if q==1 else np.stack([zoom(y[...,c],q,order=1)[:H,:W] for c in range(3)],-1)
def proc(im,k,i,n):
    x=im[...,:3].astype(np.float32)/(65535 if im.dtype==np.uint16 else 255)
    if k=='sunset':      # 2.7 km of air: slow, small wobble that grows toward the ground
        t=i/24; a=.9*(.35+.65*yy/H); ph=yy/21+t*7; dx=a*(np.sin(ph+2.1*np.sin(xx/170+t))*.6+np.sin(yy/9.+t*11+xx/90)*.3); dy=a*.6*np.sin(xx/33+t*6+yy/60); x=np.stack([map_coordinates(x[...,c],[yy+dy,xx+dx],order=1,mode='nearest') for c in range(3)],-1)
    if k=='sunset': kq=np.clip((x[...,1]/(x[...,0]+1e-3)-.72)/.08,0,1)*(yy<60); x=x*(1-G(kq,1.)[...,None]*.88)      # pale parapet of the tower
    if k=='sunset':      # the strip of sea takes the colour of the low sky, broken into moving ripples
        q=np.clip((x[...,2]/(x[...,0]+1e-3)-.62)/.16,0,1)*np.clip((yy-985)/20,0,1)*(x[...,0]>.12)*0; q=G(q,1.2); y0=np.clip((yy-1000)/80,0,1); u=(xx+i*(.6+1.2*y0)*2)/(1.6+2*y0); R_=RIP[((yy*2.2+i*.35).astype(int))%RIP.shape[0],(u*.55).astype(int)%RIP.shape[1]]; cx=np.exp(-((xx-960)/520)**2); v=(.20+.62*np.clip(R_*1.0+.28,0,1)*(.45+.75*cx))[...,None]*np.array([1.,.50,.22]); x=x*(1-q[...,None]*.9)+v*q[...,None]*.9
    l=x**2.2*(1+.9*(1-min(1,i/56))**1.2 if k=='nave' else 1.); lum=l.max(-1,keepdims=True); hi=l*np.clip((lum-.55)/.45,0,1)
    s,g1,g2=dict(eye=(1.,.10,.03),nave=(1.,.22,.16),sunset=(1.,.16,.15))[k]; l=l+g1*blur(hi,7)*np.array([1,.8,.6])+g2*blur(hi,60)*np.array([1,.62,.34])+.03*blur(l,2.4)*np.array([1,.45,.2]); l*=vig
    x=np.clip(l,0,None)**(1/2.2); x=np.where(x>.8,.8+.2*np.tanh((x-.8)/.2),x); g=G(rg.normal(size=(H,W)).astype(np.float32),.55); g/=g.std(); x=x+g[...,None]*(.007+.006*(1-x)*x*2)
    m,sh=CM[k]; f=min(1,max(0,(i-10)/12))*min(1,max(0,(n-4-i)/10)); x=x*(1-.60*f*np.clip(sh,0,1)[...,None]); x=x*(1-m[...,None]*f*.94)+m[...,None]*f*.94*np.array([.97,.94,.88]); return (np.clip(x,0,1)*255+rg.random((H,W,1))*.5).astype(np.uint8)
CM={k:cap(k) for k in CAP}
def job(a):
    global rg; f,k,i,n,o=a
    if os.path.exists(o): return
    rg=np.random.default_rng(i+1000); Image.fromarray(proc(iio.imread(f),k,i,n)).save(o,compress_level=1)
if __name__=='__main__':
    if sys.argv[1]=='still': k,f,o=sys.argv[2:5]; i=int(sys.argv[5]); iio.imwrite(o,proc(iio.imread(f),k,i,120)); sys.exit()
    from concurrent.futures import ProcessPoolExecutor as PE; import os,glob
    out=sys.argv[1]; J=[]; os.makedirs('out/final',exist_ok=True); m=0
    for a in sys.argv[2:]:
        k,d,s0,n=a.split(':')
        for i in range(int(n)): J.append((f'{d}/{int(s0)+i:04d}.png',k,i,int(n),f'out/final/{m:04d}.png')); m+=1
    with PE(4) as ex: list(ex.map(job,J,chunksize=4))
    subprocess.run(['ffmpeg','-v','error','-y','-r','24','-i','out/final/%04d.png','-i','sound/mix.wav','-frames:v',str(m),'-c:v','libx264','-preset','slow','-threads','4','-crf','15','-maxrate','28M','-bufsize','40M','-vf','scale=out_color_matrix=bt709:out_range=tv','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',out],check=True); print('OK',out,m)
