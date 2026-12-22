"""Score (own tune, GeneralUser GS samples) and foley, placed on the pose grid. python src/sound.py -> sound/mix.wav"""
import numpy as np,soundfile as sf,subprocess,os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import anim,tinysoundfont as T
SR=48000; ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/'; ST=dict(zip(anim.LEN,np.cumsum([0]+list(anim.LEN.values())))); NP=sum(anim.LEN.values()); TOT=NP/12+1.5; N=int(TOT*SR); g=np.random.default_rng(4)
def at(sh,i): return (ST[sh]+i)/12
def ir(d,sec,seed,lp): n=int(sec*SR); r=np.random.default_rng(seed).standard_normal((n,2))*np.exp(-np.arange(n)/SR*6.9/d)[:,None]; k=np.exp(-lp/SR*6.28); from scipy.signal import lfilter; r=lfilter([1-k],[1,-k],r,axis=0); r[:int(.012*SR)]*=.2; return r/np.sqrt((r**2).sum(0))
def rev(x,I,w): from scipy.signal import fftconvolve; return x*(1-w*.3)+w*np.stack([fftconvolve(x[:,c],I[:,c])[:len(x)] for c in(0,1)],1)
# ------------------------------------------------------------ score
ev=[]
def note(ch,m,t,d,v): ev.append((t,1,ch,m,v)); ev.append((t+d,0,ch,m,0))
MND,ACC,BASS,CLR,PIZ,TUB,TRP,STR,CEL,GTR=range(10); PROG={MND:(16,25),ACC:(0,21),BASS:(0,32),CLR:(0,71),PIZ:(0,45),TUB:(0,58),TRP:(0,59),STR:(0,44),CEL:(0,8),GTR:(0,24)}
MEL=[[(69,2),(72,1),(76,2),(72,1)],[(77,1),(76,1),(74,1),(76,3)],[(74,2),(71,1),(74,1),(76,1),(74,1)],[(72,1),(71,1),(69,1),(64,3)],[(69,2),(72,1),(76,2),(81,1)],[(79,1),(77,1),(76,1),(74,3)],[(76,1),(74,1),(72,1),(71,1),(72,1),(68,1)],[(69,3),(69,2),(71,1)]]
CH=[(45,(57,60,64)),(50,(57,62,65)),(40,(56,59,62)),(45,(57,60,64)),(45,(57,60,64)),(50,(57,62,65)),(40,(56,59,62)),(45,(57,60,64))]
def bar(k,t,e,tr=0,lead=(MND,),v=88,band=1.,trem=False,drums=0):
    u=t
    for m,d in MEL[k%8]:
        for c in lead:
            if c==MND and (trem or d==3): n=max(2,int(round(d*e/.062))); [note(c,m+tr+12*(c==MND),u+q*d*e/n,d*e/n*.95,int(v*(.72+.28*(q%2==0)))) for q in range(n)]
            else: note(c,m+tr+(12 if c==MND else 0),u+g.normal(0,.004),d*e*.86,int(v+g.integers(-7,7)))
        u+=d*e
    b,c=CH[k%8]; r=int(74*band); note(BASS,b+tr-(0 if b>42 else 0),t,e*1.6,int(92*band)); note(BASS,b+tr+(7 if k%2 else -5),t+3*e,e*1.4,int(80*band))
    for q in(1,2,4,5): [note(GTR,m+tr,t+q*e+.006*j,e*.7,r-12*(q in(2,5))) for j,m in enumerate(c)]
    if drums: [note(15,54,t+q*e,.1,int(drums*(1 if q in(0,3) else .55))) for q in range(6)]
T5=at('S5',0)
for k in range(12): bar(k,T5-12+k,1/6.,lead=(MND,) if k<4 else (MND,ACC) if k<8 else (CLR,) if k<11 else (CLR,MND),v=84 if k<4 else 78,band=.8+.02*k,drums=0 if k<4 else 46)
note(CLR,64,at('S1',anim.TWITCH+3),.16,84); note(CLR,71,at('S1',anim.TWITCH+5),.30,80)       # "hm?"
note(TRP,69,at('S2',12.6),.13,96); note(TRP,76,at('S2',14),.55,104)                             # his "voice" is a muted trumpet
for q,(m,d) in enumerate(((64,.5),(67,.35),(69,.7))): note(TRP,m,at('S4',18)+[0,.5,.9][q],d,66)
S=anim.SLAM; D9=anim.LEN['S5']+9
for q,(p,m) in enumerate(((0,57),(2,60),(4,64),(6,69))): note(PIZ,m,at('S5',p),.12,74); note(BASS,m-12,at('S5',p),.12,66)
for p,m in((10,64),(12,63),(14,62)): note(CLR,m,at('S5',p),.14,70); note(PIZ,m-19,at('S5',p),.12,64)   # does a man need a fork?
note(TRP,72,at('S5',anim.TOSS-1),.12,92); [note(CLR,m,at('S5',anim.TOSS+1)+q*.028,.04,84) for q,m in enumerate(range(72,86))]
E5=(D9-S)/12/5/6
for k in range(5): bar([0,1,2,5,6][k],at('S5',S)+k*6*E5,E5,tr=[0,1,2,3,5][k],lead=(MND,ACC,CLR),v=88+4*k,band=1.+.05*k,trem=k>1,drums=64+8*k)
[note(STR,m,at('S6',4),6/12,70) for m in(73,76,79,82)]
T6=lambda p:at('S6',p); TW,TI,T1,T2,CR,F1,H1,F2,H2=anim.TW,anim.TUGIN,anim.TUG1,anim.TUG2,anim.CRACK,anim.FALL1,anim.HIT1,anim.FALL2,anim.HIT2
for q,p in enumerate(range(10,TW-1,2)): m=[57,60,59,62,61,64,63,66,68][q]; note(PIZ,m,T6(p),.12,66+2*q); note(BASS,m-12,T6(p),.12,56+2*q)
note(ACC,64,T6(14),1.0,46)
for p,m,v in((TI,40,104),(T1,42,108),(T2,43,112)): note(TUB,m,T6(p),.32,v); note(TUB,m-12,T6(p),.32,v-14); [note(STR,m+24+z,T6(p),.45,86) for z in(0,3,6)]
note(PIZ,64,T6(42),.12,74); note(PIZ,57,T6(45),.12,74); note(CLR,57,T6(48),.10,70)
[note(STR,m,T6(T2+1+q*2),(CR-T2-1-q*2)/12,70+8*q) for q,m in enumerate((60,63,66))]
for q,m in enumerate(range(90,62,-1)): note(CLR,m,T6(F1)+q*(H1-F1)/12/28,.03,88)              # the first flat goes
for q,m in enumerate(range(80,64,-1)): note(PIZ,m,T6(F2)+q*(H2-F2)/12/16,.03,76)              # and the second
t7=at('S7',0)
for q,m in enumerate((76,None,77,76,74,76,None,72,71,None,68,69)): m and note(CEL,m,t7+.06+q*.172,.30,76); q%3==0 and note(PIZ,[45,44,45,40][q//3],t7+.06+q*.172,.2,66)
T8=lambda p:at('S8',p); SN=anim.SNAP; note(PIZ,64,T8(4),.12,72); note(PIZ,57,T8(7),.12,72)
[note(STR,m,T8(10),(SN-10)/12,56) for m in(57,60,63)]; [note(STR,m,T8(17),(SN-17)/12,78) for m in(66,69)]; [note(15,41,T8(13+q),.05,int(34+4*q)) for q in range(SN-13)]
note(TRP,69,T8(37),.10,84)
G0=anim.GRIN0
for q in range(12): note(CEL,[69,71,73,74,76,78,80,81,83,85,86,88][q],T8(G0+1+q),.22,80+q*2)      # the grin runs along the rack
for m in(57,64,69,73): note(ACC,m,T8(50),.60,84); note(MND,m+12,T8(50),.4,96)
note(TRP,76,T8(49.6),.5,104); note(BASS,45,T8(50),.4,104)
for p,ms in((anim.CLAP+1.6,(33,45,57,64,69,73)),): [note(ACC if m>50 else BASS,m,T8(p),.20,108) for m in ms]; [note(MND,m+12,T8(p),.2,108) for m in ms if m>50]; note(TUB,33,T8(p),.22,110)
def score():
    s=T.Synth(samplerate=SR,gain=-6); f=s.sfload(ROOT+'assets/gu.sf2')
    for c,(b,p) in PROG.items(): s.program_select(c,f,b,p) if s.program_select(c,f,b,p)!=-1 else print('no preset',b,p)
    s.program_select(15,f,128,0,True) if 1 else 0; out=np.zeros((N,2),np.float32); pos=0; E=sorted((max(int(t*SR),0),o,c,m,v) for t,o,c,m,v in ev)
    for t,o,c,m,v in E:
        t=min(t,N)
        if t>pos: out[pos:t]=np.frombuffer(bytes(s.generate(t-pos)),np.float32).reshape(-1,2); pos=t
        s.noteon(c,m,min(v,127)) if o else s.noteoff(c,m)
    if pos<N: out[pos:]=np.frombuffer(bytes(s.generate(N-pos)),np.float32).reshape(-1,2)
    return out
# ------------------------------------------------------------ foley
CL={}
def clip(n):
    if n not in CL: r=subprocess.run(['ffmpeg','-v','error','-i',ROOT+f'dl/{n}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout; x=np.frombuffer(r,np.float32).copy(); CL[n]=x/(np.abs(x).max()+1e-9)
    return CL[n]
def win(n,d,k=0):
    "k-th loudest window of length d, windows never overlap"
    x=clip(n); w=int(d*SR); w=min(w,len(x)); c=np.r_[0,np.cumsum(x**2)]; h=SR//50; s=np.arange(0,max(len(x)-w,1),h); e=c[s+w]-c[s]; 
    for _ in range(k): j=s[np.argmax(e)]; e[np.abs(s-j)<w]=-1
    j=s[np.argmax(e)]; j0=max(0,j-int(.01*SR)); return x[j0:j0+w].copy()
def hit(n,d,k=0):
    "k-th strongest attack"
    x=clip(n); h=SR//100; e=np.sqrt(np.add.reduceat(x**2,np.arange(0,len(x),h))/h); o=np.maximum(np.diff(e,prepend=0),0)
    for _ in range(k): j=np.argmax(o); o[max(0,j-14):j+14]=0
    j=max(np.argmax(o)*h-int(.008*SR),0); return x[j:j+int(d*SR)].copy()
fx=np.zeros((N,2))
def put(x,t,db=0,pan=0,rate=1.,fi=.004,fo=.04,norm=True):
    if rate!=1: x=np.interp(np.arange(0,len(x)-1,rate),np.arange(len(x)),x)
    n=len(x); a,b=max(int(fi*SR),1),max(int(fo*SR),1); b=min(b,n//2); a=min(a,n//2); x=x.copy(); x[:a]*=np.linspace(0,1,a); x[-b:]*=np.linspace(1,0,b)**1.5; x=x/(np.abs(x).max()+1e-9) if norm else x; i=int(t*SR); m=min(n,N-i)
    if m<=0 or i<0: return
    p=(pan+1)*np.pi/4; fx[i:i+m]+=np.stack([x[:m]*np.cos(p),x[:m]*np.sin(p)],1)*1.41*10**(db/20)
def tone(f0,f1,d,h=(1,.4,.2)): t=np.arange(int(d*SR))/SR; f=f0*(f1/f0)**(t/d); ph=np.cumsum(f)/SR*2*np.pi; return sum(a*np.sin(ph*(k+1)) for k,a in enumerate(h))*np.exp(-t/d*3)
def pluck(f,d,br=.5,seed=0): n=int(SR/f); q=np.random.default_rng(seed).uniform(-1,1,n); o=np.empty(int(d*SR)); 
def pluck(f,d,seed=0):
    n=int(SR/f); from scipy.signal import lfilter; x=np.zeros(int(d*SR)); x[:n]=np.random.default_rng(seed).uniform(-1,1,n); a=np.zeros(n+2); a[0]=1; a[n]=-.496; a[n+1]=-.496; return lfilter([1],a,x)
def noiseband(d,lo,hi,seed=0): from scipy.signal import butter,sosfilt; return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),np.random.default_rng(seed).standard_normal(int(d*SR)))
def swish(d,lo,hi,seed): return noiseband(d,lo,hi,seed)*np.hanning(int(d*SR))
def foley():
    a5=lambda p:at('S5',p); j3=lambda p:at('S3',p*37/41)
    for p in(0,2): put(hit('thud',.2),at('S1',p),-25,.4,1.6)
    put(swish(.5,500,2600,2),at('S1',8),-27); put(pluck(196,.4,3),at('S1',anim.TWITCH),-13,.5); put(swish(.30,250,1800,4),at('S1',anim.TWITCH),-13,.5); put(win('rope',.25,2),at('S1',anim.TWITCH),-13,.5,1.4,.02,.08)
    for sh,p in(('S1',6),('S1',27),('S2',10),('S2',15),('S4',15),('S4',25),('S4',43),('S5',43),('S6',17),('S6',TW+5),('S6',40),('S6',47),('S7',7),('S7',11),('S8',3),('S8',8),('S8',32),('S8',43)): put(swish(.035,900,3200,p),at(sh,p),-27)
    put(hit('plate',.7),at('S2',18.2),-15,-.4,1.35); put(hit('cutlery',.5,1),at('S2',19),-21,-.4,1.2)
    put(hit('squish',.7),j3(7.2),-7); put(hit('plate',.5),j3(8),-17,0,1.1)
    for q in range(8): put(win('juicy',.42,q),j3(9.5+q*2.7),-14+g.uniform(-2,1),g.uniform(-.2,.2),g.uniform(.9,1.15),.03,.1)
    for q in range(4): put(hit('cutlery',.25,q),j3(12+q*5),-24,0,1.3)
    put(win('juicy',.7,9),j3(32),-8,0,.85,.03,.2); put(swish(.5,200,1200,3),j3(35),-26)
    put(hit('splat',.35),at('S4',12.5),-12,0,1.2); put(hit('cutlery',.4,2),at('S4',15),-18,-.2,1.4)
    for q,p in enumerate(range(16,30,2)): put(win('oat',.30,q+1),at('S4',p),-9+g.uniform(-2,1),.05,g.uniform(.92,1.08),.02,.09)
    put(win('slurp',.80,0),at('S4',anim.SUCK),-5,0,1.,.04,.05); put(hit('pop',.08),at('S4',40.3),-6,0,.8); put(hit('splat',.36),at('S4',40.2),-11,0,1.5); put(win('gulp',.4,1),at('S4',42),-9,0,1.,.02,.1)
    put(hit('splat',.35),a5(anim.BALL+.5),-9,0,.9); put(hit('cutlery',.4,1),a5(8),-19,-.3,1.3)
    for q,p in enumerate((8,10,12,14)): put(win('oat',.24,q+3),a5(p),-10,0,.95,.02,.08)
    put(win('gulp',.4,0),a5(anim.TOSS-1),-7,0,1.05,.02,.1); put(swish(.30,400,3200,6),a5(anim.TOSS),-9,-.5); put(hit('cutlery',.7,0),a5(anim.TOSS+5),-8,-.85,1.); put(hit('smash',.45),a5(anim.TOSS+6),-15,-.85,1.6)
    for d in(0,.02): put(hit('slam',.4,int(d*50)),a5(anim.SLAM)+d,-3,(-.5,.5)[d>0],.95)
    put(hit('plate',.5),a5(anim.SLAM+.4),-12,0,1.1); put(hit('cutlery',.4,3),a5(anim.SLAM+.6),-20,.4,1.1)
    for q in range(5): put(win(('ramen','slurp')[q%2],.72,q//2+1),a5(anim.DIVE+q*6.2),-8+q*.5,(-.15,.15)[q%2],.98+.04*q,.05,.14)
    for q in range(10): put(win('juicy',.3,q),a5(anim.DIVE+1+q*2.7),-17,g.uniform(-.4,.4),g.uniform(.9,1.3),.02,.1)
    for q in range(9): put(hit('slam',.22,q%6),a5(anim.DIVE+3+q*2.6),-21,g.choice([-.6,.6]),1.35); q%3==1 and put(hit('splat',.3),a5(anim.DIVE+4+q*2.6),-20,g.uniform(-.7,.7),g.uniform(1.2,1.9))
    put(hit('pop',.08),T6(8.5),-10,0,.7)
    for q,p in enumerate((9.5,15.5,21.5)): put(win('slurp',.52,(0,2,4)[q]),T6(p),-9+q*1.5,0,1.05+.06*q,.05,.05)
    put(swish(1.0,200,1100,9),T6(14),-24,.3)
    for q,(p,v) in enumerate(((TW,-4),(TI,-6),(T1,-7),(T2,-5))): put(pluck(88+9*q,.6,q),T6(p),v,.2); put(win('rope',.4,q),T6(p-.6),v-3,.3,1.25,.03,.08); put(swish(.35,250,1800,q+30),T6(p),v-7,.5); put(hit('light',.35,q%2),T6(p+.5),v-9,-.3,1.1)
    put(hit('boing',.8),T6(TW),-13,.2,1.25); put(hit('slam',.35,1),T6(T1),-9,.1,.85); put(hit('slam',.3,2),T6(56.5),-9,0,1.2)
    for q in range(3): put(win('rope',.45,q+2),T6(T2+q*2.2),-7+q*1.5,.1,.8,.03,.08)                  # the set creaks
    put(hit('smash',.5),T6(CR),-5,.35,1.15,.002,.2); put(hit('slam',.5,0),T6(CR),-3,.3,.8); put(hit('clap',.15),T6(CR),-6,.3,.7)
    put(noiseband(.6,150,900,5)*np.linspace(.2,1,int(.6*SR))**2,T6(H1-6.5),-11,-.2); put(hit('smash',1.0),T6(H1),-1,-.2,.72,.002,.5); put(hit('slam',.6,1),T6(H1),-1,-.2,.6,.002,.3); put(tone(75,38,.7),T6(H1),-6)
    put(win('rope',.4,3),T6(F2-1),-8,.4,.7,.03,.1); put(noiseband(.4,150,900,8)*np.linspace(.2,1,int(.4*SR))**2,T6(H2-4.5),-12,.5); put(hit('smash',.8,1),T6(H2),-3,.5,.85,.002,.4); put(hit('slam',.5,2),T6(H2),-3,.5,.7,.002,.3); put(tone(85,42,.5),T6(H2),-9,.4)
    for q in range(4): put(hit('plate',.3),T6(H1+2+q*1.6),-20-3*q,(-.6,.5)[q%2],1.1+.2*q)
    for q in range(11): k=[k for k in range(12) if k!=10][q]; put(tone(520+45*q,640+45*q,.05,(1,.2)),at('S7',3+(k*5)%4+(q%3)*.25),-25,-.6+.12*q)
    put(tone(300,520,.10,(1,.3)),at('S7',7.6),-19,.2); put(tone(420,250,.10,(1,.3)),at('S7',11.6),-19,.2)
    for q,p in enumerate((3,17.6,21.6)): put(win('slurp',.24,q+3),at('S7',p),(-14,-8,-8)[q],.3,1.35,.02,.06); q and put(pluck(150,.3,q),at('S7',p+.4),-14,-.2)
    for q in range(4): put(win('rope',.35,q+1),T8(11+q*3.6),-13+q*1.6,.2,1.2+.08*q,.03,.08)
    put(hit('clap',.12),T8(SN),-5,.3,1.7); put(pluck(140,.7,9),T8(SN),-2,.3); put(pluck(210,.5,10),T8(SN)+.02,-7,-.3); put(win('slurp',.40,0),T8(SN+1),-4,-.1,1.35,.02,.04); put(win('slurp',.34,3),T8(SN+1),-9,.4,1.5,.02,.04); put(hit('splat',.3),T8(SN+5),-9,0,1.3)
    put(win('gulp',.4,0),T8(33),-8,.4,1.15,.02,.1); put(win('gulp',.55,0),T8(34.5),-3,0,.88,.02,.1)
    put(swish(.30,500,2600,12),T8(47),-20); put(hit('clap',.45),T8(anim.CLAP)-.01,7,-.15); put(hit('slam',.2,0),T8(anim.CLAP),1,-.1,1.6)
if __name__=='__main__':
    m=score(); foley(); rm=noiseband(TOT,60,420,20); room=np.stack([rm,np.roll(rm,900)],1); room=room/np.abs(room).max()*10**(-46/20); m=m/np.abs(m).max()
    env=np.ones(N)*.60; 
    def seg(a,b,v): env[int(a*SR):int(b*SR)]=v
    seg(at('S4',anim.SUCK),at('S4',41),.42); seg(at('S5',0),at('S5',anim.SLAM),.55); seg(at('S5',anim.SLAM),T6(9),.60); seg(T6(9),at('S7',0),.72); seg(at('S7',0),T8(G0),.85); seg(T8(G0),TOT,.74); from scipy.ndimage import uniform_filter1d; env=uniform_filter1d(env,int(.12*SR)); M=rev(m,ir(1.1,1.6,1,5200),.22)*env[:,None]; X=rev(fx,ir(.35,.6,2,4200),.20)*.62
    y=M+X+room*.8; y=np.tanh(y*1.15)/1.15; q=int(.35*SR); y[-q:]*=np.linspace(1,0,q)[:,None]; sf.write(ROOT+'sound/raw.wav',y/np.abs(y).max()*.9,SR); subprocess.run(['ffmpeg','-y','-v','error','-i',ROOT+'sound/raw.wav','-af','highpass=f=35,loudnorm=I=-15:TP=-1.5:LRA=11','-ar','48000',ROOT+'sound/mix.wav']); d=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9)
    print('len',TOT,'| rms music/fx per shot',[(k,round(d(M[int(at(k,0)*SR):int(at(k,v)*SR)])),round(d(X[int(at(k,0)*SR):int(at(k,v)*SR)]))) for k,v in anim.LEN.items()])
