"""Sound for the film, 48 kHz stereo. Field recordings CC0 from freesound.org, see CREDITS.md; drone, sub and room are synthesised here."""
import numpy as np,subprocess,soundfile as sf,sys
from scipy.signal import fftconvolve,butter,sosfilt
SR=48000; D=float(sys.argv[1]) if len(sys.argv)>1 else 1430/24; n=int(D*SR); rg=np.random.default_rng(3)
def load(f,a=0,d=None):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(a)]+(['-t',str(d)] if d else [])+['-i',f'dl/snd/{f}.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float); return x
bp=lambda x,lo,hi:sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x,axis=0); lp=lambda x,f:sosfilt(butter(2,f,'low',fs=SR,output='sos'),x,axis=0); hp=lambda x,f:sosfilt(butter(2,f,'high',fs=SR,output='sos'),x,axis=0)
def pitch(x,r): i=np.arange(0,len(x)-1,r); return np.stack([np.interp(i,np.arange(len(x)),x[:,c]) for c in(0,1)],1)
def ir(t60,L,bright=5200,pre=.02):
    m=int(L*SR); t=np.arange(m)/SR; x=rg.normal(size=(m,2))*np.exp(-6.9*t/t60)[:,None]; lo=lp(x,900)*1.; hi=hp(lp(x,bright),900)*np.exp(-3*t/t60)[:,None]; y=lo+hi*.8; y=np.concatenate([np.zeros((int(pre*SR),2)),y]); return y/np.sqrt((y**2).sum(0))
HALL=ir(9.,8.,4200,.045); ROOM=ir(1.6,1.6,6500,.008); rev=lambda x,h:np.stack([fftconvolve(x[:,c],h[:,c]) for c in(0,1)],1)
def env(pts): t=np.arange(n)/SR; return np.interp(t,[p[0] for p in pts],[10**(p[1]/20) if p[1]>-90 else 0 for p in pts])[:,None]
def put(b,x,t,g=1.):
    i=int(t*SR); x=x[max(0,-i):]; i=max(0,i); m=min(len(x),n-i); 
    if m>0: b[i:i+m]+=x[:m]*g
Z=lambda:np.zeros((n,2)); norm=lambda x:x/ (abs(x).max()+1e-9)

import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from post import ORDER
CUT={}; c=0
for k,m in ORDER: CUT[k]=c/24; c+=m
t=np.arange(n)/SR; print({k:round(v,2) for k,v in CUT.items()}); fit=lambda x:x[:n] if len(x)>=n else np.pad(x,((0,n-len(x)),(0,0)))
def at(b,f,src,dur,t0,g,fi=.05,fo=.3,rate=1.,filt=None):
    x=load(f,src,dur*rate+.2); x=pitch(x,rate) if rate!=1 else x; x=norm(x[:int(dur*SR)]); x=filt(x) if filt else x; m=len(x); e=np.minimum(1,np.arange(m)/(fi*SR+1))*np.minimum(1,(m-np.arange(m))/(fo*SR+1)); put(b,x*e[:,None],t0,g)
hit=lambda t0,f0,f1,d:(lambda u:np.where(u>0,np.sin(2*np.pi*(f1*u+(f0-f1)*.12*(1-np.exp(-u/.12))))*np.exp(-np.maximum(u,0)/d)*(1-np.exp(-np.maximum(u,0)/.006)),0))(t-t0)[:,None]*np.ones((1,2))
F1,F2,BU,Q,FI,FO,AF,NA,OT,DO,E2,SU=[CUT[k] for k in('fireA','fireB','build','quake','fallIn','fallOut','after','nave','ott','dome','eyeB','sunset')]; END=n/SR
dry=Z(); wet=Z(); low=Z()       # close sounds; sounds that also excite the hall; sub
# 1 the chisel
tool=load('487084_2524442'); m=abs(tool).mean(1); w=int(.012*SR); e=np.convolve(m,np.ones(w)/w,'same'); pk=[]; q=e.copy()
for _ in range(9): i=int(q.argmax()); pk.append(i); q[max(0,i-int(.35*SR)):i+int(.35*SR)]=0
def tap(b,k,t0,g,L=.32): i=max(0,pk[k%len(pk)]-int(.02*SR)); x=tool[i:i+int(L*SR)]; put(b,norm(x)*np.linspace(1,0,len(x))[:,None],t0-.02,g)
for k,(f,g) in enumerate(((10,.6),(22,.75),(34,1.))): tap(dry,k,f/24,g*.8); tap(wet,k,f/24,g*.25)
at(wet,'336023_4054883',0,1.9,1.45,.9,.01,.2,.72); at(dry,'569746_3248005',0,1.4,.95,.35,.02,.1); low+=hit(1.6,90,38,.5)*.8
# 2 the fire: a wall of noise straight on the cut
fr=Z(); at(fr,'698209_8307157',30,BU-F1+.1,F1-.02,.95,.01,.12); roar=lp(rg.normal(size=(n,2)),170); roar=norm(roar)*(.55+.25*np.sin(2*np.pi*.7*t)*np.sin(2*np.pi*.23*t+1))[:,None]*env([(0,-99),(F1-.01,-99),(F1+.02,-3),(F2,-3),(F2+.03,0),(BU-.03,0),(BU+.02,-99)]); fr+=roar*.8
at(fr,'491405_9616576',6,F2-F1,F1,.22,.3,.1,1.,lambda x:lp(hp(x,250),2300)); at(fr,'491405_9616576',16,BU-F2,F2,.42,.02,.06,1.,lambda x:lp(hp(x,250),3400))
for t0,g in((F1+1.6,.35),(F1+3.4,.45),(F2+.7,.55),(F2+2.0,.8)): at(fr,'222521_255863',2.,1.1,t0,g,.005,.6,.7); low+=hit(t0,75,36,.35)*g*.7
low+=hit(F1,70,30,1.3)*.9+hit(F2,64,33,.8)*.5
# 3 the works: air, far hammers, a rope
at(dry,'82558_389377',40,Q-BU+.3,BU,.16,.02,.3,1.,lambda x:hp(x,180))
for k,(d,g) in enumerate(((.25,.30),(.62,.22),(.98,.31),(1.36,.24),(1.75,.30),(1.98,.16),(2.32,.27),(2.7,.24),(3.1,.28),(3.45,.2))): tap(wet,k+2,BU+d,g*.6,.25)
at(dry,'557378_8711646',1.,2.2,BU+1.,.20,.05,.4,.8); low+=hit(BU,58,29.1,1.)*.25
# 4 the earthquake
rum=Z(); at(rum,'217657_950925',4,FO-Q+3.4,Q+.25,1.,.7,2.6); rum=rum*env([(0,-99),(Q,-99),(Q+.3,-22),(Q+1.2,-8),(FI,-5),(FI+2,-1),(FO,0),(FO+1.4,-3),(AF-.4,-10),(AF+.02,-40),(END,-99)])
for k in range(44):      # glass lamps and chains
    f=rg.uniform(1900,5200); t0=Q+.5+3.0*rg.random()**.8; u=t-t0; i0=int(t0*SR); L=int(.9*SR); tt=np.arange(L)/SR; x=(np.sin(2*np.pi*f*tt)+.5*np.sin(2*np.pi*f*2.76*tt))*np.exp(-tt/rg.uniform(.06,.28)); pan=rg.random(); put(wet,np.stack([x*(1-pan),x*pan],1),t0,.030)
at(wet,'222521_255863',0,3.,Q+1.5,.55,.02,.5); at(wet,'381645_5486695',19.5,2.6,Q+1.7,.30,.02,.5)
at(wet,'222521_255863',3.2,4.4,FI-.05,.95,.01,.4,.85); at(wet,'222521_255863',7,2.6,FI+2.1,.9,.01,.4,.7); at(wet,'389303_5486695',0,3.6,FI+.9,.6,.02,.4,.6)
for t0,g in((FI,.7),(FI+1.55,.55),(FI+2.6,.8),(FI+3.5,.9)): low+=hit(t0,80,30,.6)*g
at(wet,'336023_4054883',0,2.4,FO+.25,1.,.01,.6,.62); at(wet,'389303_5486695',0,4.2,FO+.9,1.,.02,1.,.5); at(wet,'336023_4054883',0,2.6,FO+1.9,1.,.01,.8,.5); at(dry,'569746_3248005',0,3.,FO+2.,.5,.1,1.2,.7)
low+=hit(FO+.02,64,27,1.6)*1.1+hit(FO+2.05,72,26,1.8)*1.2
whoosh=bp(rg.normal(size=(n,2)),90,1300)*env([(0,-99),(FO+1.6,-60),(FO+2.6,-6),(FO+3.6,0),(AF-.05,-6),(AF+.02,-50),(END,-99)]); whoosh=norm(whoosh)*.42
wings=bp(rg.normal(size=(n,2)),700,3800)*(.5+.5*np.sin(2*np.pi*8.7*t)*np.sin(2*np.pi*6.1*t+1))[:,None]; wa=norm(wings)*.20*env([(0,-99),(FO-.01,-99),(FO+.03,-4),(FO+1.6,-12),(FO+3,-99),(DO-.01,-99),(DO+.05,-8),(DO+1.,-3),(DO+2.4,-10),(E2,-30),(E2+.02,-99),(END,-99)])
# 5 after: wind and three small stones
at(dry,'82558_389377',90,NA-AF+.6,AF-.02,.20,.02,.8,1.,lambda x:hp(x,140))
for k,d in enumerate((.7,1.05,2.3)): tap(wet,k,AF+d,.10+.03*k,.18)
# 6 voices
ch=load('273804_4875045',30.5,18.5); ch=norm(hp(ch,70)); c2=load('434700_4438873',.2,9.); c2=norm(hp(c2,160)); vo=Z(); put(vo,ch,NA-1.7); vo*=env([(0,-99),(NA-1.7,-46),(NA-.3,-16),(NA+.4,-8),(NA+2.4,0),(OT-.2,-2),(OT+1.5,-7),(DO,-10),(E2,-9),(E2+3,-12),(NA+16.4,-60),(END,-99)])
v2=Z(); put(v2,ch[int(1.5*SR):int(11.5*SR)],SU+.2); v2*=env([(0,-99),(SU+.2,-60),(SU+1.6,-13),(SU+4.5,-6),(SU+6.,-3),(END-2.,-6),(END-.1,-60)])
b1=Z(); put(b1,ch[int(3*SR):int(8*SR)],BU+.1); b1*=env([(0,-99),(BU+.1,-60),(BU+1.4,-15),(Q-.4,-12),(Q+.8,-26),(Q+1.4,-70),(END,-99)])
voice=vo+v2+b1
ison=sum(np.sin(2*np.pi*f*t+p+.35*np.sin(2*np.pi*(.17+.05*k)*t))*a*(1+.12*np.sin(2*np.pi*(.6+.13*k)*t)) for k,(f,p,a) in enumerate(((58.27,0,1),(58.6,1,.6),(116.54,2,.55),(116.1,3,.4),(174.8,1,.18),(233.1,2,.10))))[:,None]*np.ones((1,2))*.16
ison*=env([(0,-26),(F1,-20),(F1+.05,-12),(BU-.05,-9),(BU+.05,-16),(Q,-13),(FI,-6),(FO,-4),(AF-.05,-6),(AF+.05,-60),(NA-1.4,-34),(NA+.3,-10),(NA+2.4,-1),(OT,-3),(DO,-7),(E2,-9),(SU,-12),(SU+3,-12),(SU+6,-4),(END-1.8,-6),(END-.05,-60)])
clus=sum(np.sin(2*np.pi*f*t+k) for k,f in enumerate((123.5,61.7,185.,246.)))[:,None]*np.ones((1,2))*.05*env([(0,-99),(F1,-99),(F1+.5,-10),(BU-.1,-4),(BU,-99),(Q+.6,-60),(FI,-9),(FO-.05,0),(FO+.1,-8),(AF-.6,-30),(AF,-99),(END,-99)])
ris=t*0; k_=(t>FI+1.2)&(t<FO); ris[k_]=((t[k_]-FI-1.2)/(FO-FI-1.2))**2.4; rise=hp(rg.normal(size=(n,2)),2200)*.045*ris[:,None]
# 7 crowd, city, eye, harbour
mur=bp(lp(rg.normal(size=(n,2)),900),180,900); mod=np.clip(lp(rg.normal(size=(n,2)),3.)*60,-1,1); mur=norm(mur*(1+.8*mod))*.05*env([(0,-99),(NA-.05,-99),(NA+.1,0),(OT-.05,-3),(OT+.05,-99),(END,-99)])
hb=Z(); at(hb,'208074_422852',60,E2-OT,OT,.30,.05,.05,1.,lambda x:hp(x,500)); at(hb,'208074_422852',96,END-SU+.3,SU-.02,.62,.05,1.2); at(dry,'82558_389377',140,E2-OT,OT,.10,.05,.05,1.,lambda x:hp(x,200))
at(wet,'336023_4054883',.25,2.,E2-.03,.75,.005,.8,.8); at(dry,'569746_3248005',0,2.2,E2+.3,.30,.02,1.); low+=hit(E2,70,36,.5)*.45
ht=t-(SU+1.3); he=np.where((ht>0)&(ht<2.1),np.minimum(1,ht/.12)*np.minimum(1,(2.1-ht)/.35),0); horn=sum(np.sin(2*np.pi*f*t*(1+.0006*np.sin(5*t)))/(h**1.15) for b in(116.5,138.6) for h,f in((h,b*h) for h in range(1,9))); horn=lp((horn*he)[:,None]*np.ones((1,2)),900)*.05
sea=bp(rg.normal(size=(n,2)),200,2400)*(1+.7*np.sin(2*np.pi*.31*t+1))[:,None]*.012*env([(0,-99),(SU-.05,-99),(SU+.2,0),(END-1,-2),(END-.05,-60)])
low+=hit(NA+2.2,60,29.1,1.6)*.4+hit(OT,58,29.1,1.2)*.4+hit(SU+6.,56,29.1,2.2)*.6
duck=env([(0,0),(Q-.35,0),(Q-.02,-8),(Q+.3,0),(AF-.02,0),(AF+.01,-9),(NA-.5,-7),(NA+1,0),(END,0)])
mix=dry*.8+fit(rev(dry,ROOM))*.35+wet*.85+fit(rev(wet,HALL))*.34+low+fr*.95+rum*.9+whoosh+wa+fit(rev(wa,HALL))*.2+voice*.42+fit(rev(voice,HALL))*.78+ison*.55+fit(rev(ison,HALL))*.25+clus+rise+mur+fit(rev(mur,HALL))*.8+hb*.8+horn*.8+fit(rev(horn,HALL))*.45+sea
mix=hp(mix*duck,24); mix*=env([(0,0),(END-.7,0),(END-.02,-60)]); mix=np.tanh(mix/abs(mix).max()*2.2)/np.tanh(2.2); sf.write('sound/mix_raw.wav',mix*.9,SR)
subprocess.run(['ffmpeg','-v','error','-y','-i','sound/mix_raw.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=14','-ar','48000','sound/mix.wav']); seg=[(round(a,1),round(20*np.log10(np.sqrt((mix[int(a*SR):int((a+1)*SR)]**2).mean())+1e-9),1)) for a in np.arange(0,END-1,1.)]; print(seg)
