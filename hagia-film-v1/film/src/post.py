"""python src/post.py OUT.mp4 : grade, bloom, halation, heat shimmer, grain, captions, end title; joins the shots of ORDER from out/f/SHOT with sound/mix.wav
python src/post.py still SHOT INDEX OUT.jpg"""
import sys,os,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1); W,H=1920,1080; FP='assets/Marcellus-Regular.ttf'
ORDER=[('eyeA',56),('fireA',112),('fireB',84),('build',96),('quake',88),('fallIn',108),('fallOut',120),('after',108),('nave',140),('ott',110),('dome',74),('eyeB',108),('sunset',226)]
CAP=dict(fireA=('The old church burns','January 532'),build=('Built in under six years','532 to 537'),quake=('Twenty years later','7 May 558'),nave=('The dome is rebuilt','24 December 562'),ott=('A mosque, with minarets','After 1453'),eyeB=('Under the plaster','1930s'))
# exposure, contrast, saturation, shadow tint, light tint, bloom small, bloom wide
D=(1.,1.05,1.02,(1,1,1),(1,1,1),.12,.05); OUT=(1.04,1.22,1.16,(.93,.99,1.10),(1.05,1.0,.93),.12,.06)
P=dict(eyeA=D,eyeB=(1.02,1.06,1.03,(1,1,1),(1.01,1,.98),.12,.04),fireA=(1.18,1.04,1.02,(.92,.97,1.12),(1,1,1),.20,.14),fireB=(1.0,1.06,1.02,(.95,.98,1.08),(1,1,1),.18,.12),build=OUT,fallOut=(1.0,1.20,1.15,(.93,.99,1.10),(1.05,1.0,.93),.12,.07),ott=OUT,dome=OUT,
 quake=(1.02,1.14,1.05,(.93,.98,1.08),(1.02,1,.96),.20,.10),fallIn=(.98,1.16,1.05,(.92,.98,1.10),(1.02,1,.97),.22,.16),after=(.96,1.20,1.05,(.90,.98,1.12),(1.03,1,.95),.20,.14),nave=(1.05,1.03,1.02,(.96,1,1.05),(1,1,1),.22,.16),sunset=(1.0,1.06,1.05,(.96,.98,1.06),(1,1,1),.16,.15))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vig=(1-.20*np.clip((((xx-W/2)/(W/2))**2*.8+((yy-H/2)/(H/2))**2*.6),0,1.6)**1.3)[...,None].astype(np.float32); LUT=((np.arange(256)/255)**2.2).astype(np.float32); rg0=np.random.default_rng(7)
GR=[(lambda g:(g/g.std())[...,None])(cv2.GaussianBlur(rg0.normal(size=(H,W)).astype(np.float32),(0,0),.55)) for _ in range(5)]
B=lambda x,s:cv2.GaussianBlur(x,(0,0),s) if s<4 else (lambda q:cv2.resize(cv2.GaussianBlur(cv2.resize(x,(W//q,H//q),interpolation=cv2.INTER_AREA),(0,0),s/q),(W,H),interpolation=cv2.INTER_LINEAR))(8 if s>20 else 2)
def layer(items):
    I=Image.new('L',(W,H),0); d=ImageDraw.Draw(I)
    for x,y,t,s,an,sp in items:
        f=ImageFont.truetype(FP,s)
        if sp:      # letter-spaced line, centred on x
            w=sum(d.textlength(c,font=f)+sp for c in t)-sp; q=x-w/2
            for c in t: d.text((q,y),c,font=f,fill=255); q+=d.textlength(c,font=f)+sp
        else: d.text((x,y),t,font=f,fill=255,anchor=an)
    m=np.asarray(I,np.float32)/255; return m[...,None],np.clip(B(m,16)*3.2,0,1)[...,None]
CM={k:layer([(96,H-168,b,60,None,0),(99,H-216,a.upper(),33,None,0)]) for k,(a,b) in CAP.items()}; CG=(.62*np.clip(1-np.hypot((xx-260)/900,(yy-H+130)/330),0,1)**.8)[...,None].astype(np.float32); END=layer([(W/2,H/2-26,'Hagia Sophia',168,'mm',0),(W/2,H/2+96,'STANDING SINCE 537',34,None,9)]); INK=np.array([.97,.94,.88],np.float32)
def proc(im,k,i,n):
    ex,co,sa,st,lt,g1,g2=P[k]; l=LUT[im[...,:3]]
    if k=='sunset': t=i/24; a=.8*(.35+.65*yy/H)*(yy<620); ph=yy/21+t*7; dx=a*(np.sin(ph+2.1*np.sin(xx/170+t))*.6+np.sin(yy/9.+t*11+xx/90)*.3); dy=a*.6*np.sin(xx/33+t*6+yy/60); l=cv2.remap(l,xx+dx,yy+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if k=='nave': ex*=1+.75*max(0,1-i/60)**1.2
    l=l*ex; lum=l.max(-1,keepdims=True); hi=l*np.clip((lum-.55)/.45,0,1); l=l+g1*B(hi,7)*np.float32([1,.8,.6])+g2*B(hi,60)*np.float32([1,.62,.34])+.03*B(l,2.4)*np.float32([1,.45,.2]); l*=vig
    y=(l@np.float32([.2126,.7152,.0722]))[...,None]; l=y+(l-y)*sa; w=np.clip(y/.35,0,1); l=l*(np.float32(st)*(1-w)+np.float32(lt)*w); x=np.clip(l,0,None)**(1/2.2)
    if co!=1: p=.42; x=np.where(x<p,p*(x/p+1e-6)**co,x*1.); hi_=(x-p)/(1-p); x=np.where(x>=p,p+(1-p)*(1-np.clip(1-hi_,0,1)**(1+(co-1)*.7)),x)
    x=np.where(x>.8,.8+.2*np.tanh((x-.8)/.2),x); rg=np.random.default_rng(i*131+hash(k)%1000 if 0 else i*131+len(k)); g=np.roll(GR[i%5],(int(rg.integers(H)),int(rg.integers(W))),(0,1)); x=x+g*(.007+.006*(1-x)*x*2)
    if k in CM: m,sh=CM[k]; f=min(1,max(0,(i-9)/11))*min(1,max(0,(n-4-i)/9)); x=x*(1-f*np.maximum(.55*sh,CG)); x=x*(1-m*f*.95)+m*f*.95*INK
    if k=='sunset':
        d=np.clip((i-118)/44,0,1); d=d*d*(3-2*d); x=x*(1-d*np.float32([.60,.68,.76])); f=np.clip((i-138)/34,0,1); f=f*f*(3-2*f); m,_=END; x=x*(1-m*f*.97)+m*f*.97*INK; x=x*np.clip((n-1-i)/14,0,1)
    return (np.clip(x,0,1)*255+rg.random((H,W,1),dtype=np.float32)*.7).astype(np.uint8)
import json; ST=json.load(open('src/steady.json'))      # quake and fallIn: the shake is tamed afterwards, exactly, from the known camera angles
def rd(f):
    x=cv2.cvtColor(cv2.imread(f,cv2.IMREAD_COLOR),cv2.COLOR_BGR2RGB); k,i=f.split('/')[-2],int(f.split('/')[-1][:4])
    return cv2.warpPerspective(x,np.array(ST[k][i]),(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT) if k in ST else x
def job(a):
    f,k,i,n,o=a
    if not os.path.exists(o) or os.path.getmtime(o)<os.path.getmtime(f): cv2.imwrite(o,cv2.cvtColor(proc(rd(f),k,i,n),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_PNG_COMPRESSION,1])
if __name__=='__main__':
    N=dict(ORDER)
    if sys.argv[1]=='still': k,i,o=sys.argv[2:5]; Image.fromarray(proc(rd(f'out/f/{k}/{int(i):04d}.png'),k,int(i),N[k])).save(o,quality=92); sys.exit()
    from concurrent.futures import ProcessPoolExecutor as PE
    out=sys.argv[1]; J=[]; os.makedirs('out/final2',exist_ok=True); m=0
    for k,n in ORDER:
        for i in range(n): J.append((f'out/f/{k}/{i:04d}.png',k,i,n,f'out/final2/{m:04d}.png')); m+=1
    with PE(4) as ex: list(ex.map(job,J,chunksize=4))
    subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-i','out/final2/%04d.png','-i','sound/mix.wav','-frames:v',str(m),'-c:v','libx264','-preset','slow','-threads','4','-crf','16','-maxrate','28M','-bufsize','40M','-vf','scale=out_color_matrix=bt709:out_range=tv','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',out],check=True); print('OK',out,m)
