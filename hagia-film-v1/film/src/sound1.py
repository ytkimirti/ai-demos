"""Sound for the three shots, 48 kHz stereo. Field recordings CC0 from freesound.org, see CREDITS.md; drone, sub and room are synthesised here."""
import numpy as np,subprocess,soundfile as sf,sys
from scipy.signal import fftconvolve,butter,sosfilt
SR=48000; D=float(sys.argv[1]) if len(sys.argv)>1 else 15.5; n=int(D*SR); rg=np.random.default_rng(3); C1,C2=5.0,10.5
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
# --- shot 1: three taps, the crack, the fall
tool=load('487084_2524442'); m=abs(tool).mean(1); w=int(.012*SR); e=np.convolve(m,np.ones(w)/w,'same'); pk=[]; q=e.copy()
for _ in range(9): i=int(q.argmax()); pk.append(i); q[max(0,i-int(.35*SR)):i+int(.35*SR)]=0
dry=Z(); 
for k,(f,g) in enumerate(((9,.55),(21,.7),(33,1.))): i=pk[k%len(pk)]; put(dry,norm(tool[max(0,i-int(.02*SR)):i+int(.32*SR)])*np.linspace(1,0,int(.34*SR))[:min(int(.34*SR),len(tool)-max(0,i-int(.02*SR))),None],f/24-.02,g*.75)
rock=load('389303_5486695'); r2=load('336023_4054883'); sm=load('569746_3248005'); r3=load('381645_5486695')
fall=Z(); put(fall,norm(pitch(r2,.72)),1.45,.95); put(fall,norm(pitch(rock[:int(4*SR)],.6)),1.75,.55); put(fall,norm(sm),1.0,.35); put(fall,norm(sm)[::1],2.9,.35); put(fall,norm(r3[int(19.5*SR):int(23*SR)]),2.5,.35)
for k,f in enumerate((9,21,33)): put(fall,norm(sm[int(.2*SR):int((1.+.3*k)*SR)]),f/24+.03,.16+.1*k)
fall*=env([(0,0),(3.0,0),(4.6,-9),(5.0,-14),(5.05,-99)]); t=np.arange(n)/SR
sub=lambda t0,f0,f1,d:(lambda u:np.where(u>0,np.sin(2*np.pi*(f1*u+(f0-f1)*.12*(1-np.exp(-u/.12))))*np.exp(-u/d)*(1-np.exp(-u/.006)),0))(t-t0)[:,None]*np.ones((1,2))
low=sub(1.60,90,38,.55)*.75+sub(1.375,70,45,.18)*.35+sub(C1+.0,60,29.1,1.6)*.45+sub(C2,52,29.1,1.3)*.30
air1=lp(rg.normal(size=(n,2)),700)*.012*env([(0,0),(4.9,0),(5.05,-99)])
# --- voices: a low men's choir on B flat, under it a held drone (ison)
ch=load('273804_4875045',30.5,16.5); ch=np.pad(ch,((0,max(0,n-len(ch))),(0,0)))[:n]; ch=hp(ch,70); ch=norm(ch); ch=np.roll(ch,0); up=load('434700_4438873',.2,9.); up=norm(hp(up,160))
voice=ch*env([(0,-99),(1.7,-40),(3.2,-15),(4.9,-9),(5.3,-5),(7.2,0),(9.6,-2),(10.5,-5),(12.2,-12),(14.2,-20),(15.3,-60)])
ison=sum(np.sin(2*np.pi*f*t+p+.35*np.sin(2*np.pi*(.17+.05*k)*t))*a*(1+.12*np.sin(2*np.pi*(.6+.13*k)*t)) for k,(f,p,a) in enumerate(((58.27,0,1),(58.6,1,.6),(116.54,2,.55),(116.1,3,.4),(174.8,1,.18),(233.1,2,.10))))[:,None]*np.ones((1,2))*.16
ison*=env([(0,-99),(1.55,-60),(2.4,-14),(5,-8),(7.2,-1),(9.8,-2),(11,-7),(14,-14),(15.4,-60)])
# --- shot 2: the crowd breathes
mur=bp(lp(rg.normal(size=(n,2)),900),180,900); mod=np.clip(lp(rg.normal(size=(n,2)),3.)*60,-1,1); mur=norm(mur*(1+.8*mod))*.05*env([(0,-99),(4.95,-99),(5.1,0),(7,-4),(10.4,-3),(10.6,-99)])
sw=t*0; k=(t>5)&(t<7.6); sw[k]=((t[k]-5)/2.4)**2.2; sw=np.where(t>7.4,sw*np.clip(1-(t-7.4)/1.4,0,1),sw); shim=hp(rg.normal(size=(n,2)),3500)*.010*sw[:,None]
# --- shot 3: harbour, gulls, ferry horn on B flat
har=load('208074_422852',96,6.5); har=norm(har); hb=Z(); put(hb,har,C2-.35,.62); hb*=env([(0,-99),(C2-.3,-99),(C2+.12,-4),(C2+1.2,-3),(14.6,-6),(15.45,-60)])
ht=t-(C2+1.35); he=np.where((ht>0)&(ht<1.9),np.minimum(1,ht/.12)*np.minimum(1,(1.9-ht)/.35),0); horn=sum(np.sin(2*np.pi*f*t*(1+.0006*np.sin(5*t)))/(h**1.15) for b in(116.5,138.6) for h,f in((h,b*h) for h in range(1,9))); horn=lp((horn*he)[:,None]*np.ones((1,2)),900)*.05
sea=bp(rg.normal(size=(n,2)),200,2400)*(1+.7*np.sin(2*np.pi*.31*t+1))[:,None]*.010*env([(0,-99),(C2-.2,-99),(C2+.2,0),(14.8,-2),(15.45,-60)])
def fit(x): return x[:n] if len(x)>=n else np.pad(x,((0,n-len(x)),(0,0)))
mix=dry*.8+fit(rev(dry,ROOM))*.45+fit(rev(dry,HALL))*.22+fall*.95+fit(rev(fall,HALL))*.30+low+air1+voice*.42+fit(rev(voice,HALL))*.75+ison*.55+fit(rev(ison,HALL))*.25+mur+fit(rev(mur,HALL))*.8+shim+hb*.75+horn*.8+fit(rev(horn,HALL))*.45+sea
mix=hp(mix,24); mix*=env([(0,0),(D-.55,0),(D-.02,-60)]); mix=np.tanh(mix/abs(mix).max()*1.6)/np.tanh(1.6); sf.write('sound/mix_raw.wav',mix*.9,SR)
subprocess.run(['ffmpeg','-v','error','-y','-i','sound/mix_raw.wav','-af','loudnorm=I=-15:TP=-1.2:LRA=11','-ar','48000','sound/mix.wav']); seg=[(a,round(20*np.log10(np.sqrt((mix[int(a*SR):int((a+.5)*SR)]**2).mean())+1e-9),1)) for a in np.arange(0,D-.5,.5)]; print(seg)
