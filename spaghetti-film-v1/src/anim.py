"""The performance. pose(shot,i) -> state for stage.apply. 12 poses a second, every exposure held for two film frames."""
import numpy as np,os,math
SH=[('S1',32),('S2',28),('S3',38),('S4',48),('S5',46),('S6',92),('S7',26),('S8',58)]; LEN=dict(SH)
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/'
if not os.path.isdir(R+'lib'): R='/film/'
A=np.array; PL=A([0.,-.15,0.]); BY=1.25   # plate centre, how far back he sits
def ease(t): return t*t*(3-2*t)
def kf(i,*k):
    "keys (pose,value[,'h' hold or 'l' linear])"
    if i<=k[0][0]: return A(k[0][1],float)
    for a,b in zip(k,k[1:]):
        if i<=b[0]: m=b[2] if len(b)>2 else 'e'; t=(i-a[0])/(b[0]-a[0]); t={'e':ease(t),'l':t,'h':float(t>=1),'i':t*t,'o':1-(1-t)**2}[m]; return A(a[1],float)*(1-t)+A(b[1],float)*t
    return A(k[-1][1],float)
def pick(i,*k):
    v=k[0][1]
    for a,b in k: v=b if i>=a else v
    return v
def cyc(i,l,n=3): return l[(i//n)%len(l)]
def rot(ax,d): c,s=math.cos(math.radians(d)),math.sin(math.radians(d)); return A({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
def bodyM(s): ln,ro,tw=s.get('body',(0,0,0)); return rot('z',tw)@rot('y',ro)@rot('x',ln),A([0,BY,s.get('bz',0)])
def headM(s): Rb,o=bodyM(s); y,p,r=s.get('head',(0,0,0)); Rh=rot('z',y)@rot('y',r)@rot('x',p); o=o+Rb@A([0,-.03-s.get('hf',0),1.26+s.get('hz',0)]); return Rb@Rh,o+Rb@Rh@A([0,-.05,.76])
MF={}
def mfile(n):
    if n not in MF: MF[n]=np.load(R+f'lib/head_{n}_0.npz')['mouth'].astype(float)
    return MF[n]
def mouthW(s): Rm,o=headM(s); return o+Rm@mfile(s['mouth']),Rm@A([0,-1.,0]),Rm
def unit(v): v=A(v,float); return v/np.linalg.norm(v)
def grip(T,f,d0,reach=.86):
    "hand pose that puts the fork tines at T, pointing along f"
    f=unit(f); d=A(d0,float); d=unit(d-f*(d@f)); b=np.cross(d,f); Rm=np.stack([d,f,b],1); return ('grip',T-f*reach-Rm@A([.315,0,-.085]),d,b)
def mixhand(a,b,t): return (a[0] if t<.5 else b[0],A(a[1])*(1-t)+A(b[1])*t,A(a[2])*(1-t)+A(b[2])*t,A(a[3])*(1-t)+A(b[3])*t)
TL=('flat',A([-1.24,.30,.115]),A([.16,-1,-.06]),A([0,-.05,1.])); TR=('flat',A([1.24,.30,.115]),A([-.16,-1,-.06]),A([0,-.05,1.]))
FL=('fist',A([-1.20,.22,.20]),A([.25,-1,0]),A([0,0,1.])); FR=('fist',A([1.20,.22,.20]),A([-.25,-1,0]),A([0,0,1.]))
OL=('open',A([-1.02,.12,1.22]),A([-.3,-.25,1]),A([0,1.,.25])); OR=('open',A([1.02,.12,1.22]),A([.3,-.25,1]),A([0,1.,.25]))
FREST=np.eye(4); FREST[:3,:3]=rot('z',52); FREST[:3,3]=[-1.32,-.74,.035]
PILE=PL+A([-.06,-.20,.33])  # where the fork goes in
def basis(d,b): x=unit(d); z=A(b,float); z=unit(z-x*(z@x)); return np.stack([x,np.cross(z,x),z],1)
def forkM(h,tw=0):
    "world matrix of the fork held in hand h (left hand)"
    M=np.eye(4); M[:3,:3]=basis(h[2],h[3]); M[:3,3]=h[1]; L=np.eye(4); L[:3,3]=(.315,0,-.085); L[:3,:3]=rot('y',tw); return M@L
LU,LF=.80,.74
def armpath(S,W,side,pole=None):
    d=W-S; L=np.linalg.norm(d); L2=min(L,(LU+LF)*.995); u=d/L; p=A(pole if pole is not None else (side*.75,.25,-.75),float); p=p-u*(p@u); p/=np.linalg.norm(p); a=(LU**2-LF**2+L2**2)/(2*L2); h=math.sqrt(max(LU**2-a*a,0)); E=S+u*a*(L/L2)+p*h; t=np.linspace(0,1,60)[:,None]; P=np.r_[S+(E-S)*t,E+(W-E)*t[1:]]; k=np.ones(17)/17; Q=np.pad(P,((8,8),(0,0)),'edge'); return np.stack([np.convolve(Q[:,i],k,'valid') for i in range(3)],-1)
def arms(s):
    "sleeve centre lines, shoulder to wrist"
    Rb,o=bodyM(s); out=[]
    for i,sd in enumerate((-1,1)): h=s['hands'][i]; out.append(armpath(o+Rb@A([sd*.44,-.02,.90]),A(h[1],float)-unit(h[2])*.02,sd,h[4] if len(h)>4 else None))
    return out
# ------------------------------------------------------------ the rack of spare faces behind the wall
RACK_Y=4.9; RX=[-3.5+1.6*c for c in range(6)]; RZ=(2.35,.35); RYAW=[4,-3,2,5,-4,1,-2,3,0,-5,-26,-6]
RACKM=['rest','grin','oh','chewA','chewB','slB1','worry','stuffed','gulp','open','sl0','chewgrin']
def rackpos(k): return A([RX[k%6],RACK_Y,RZ[k//6]+.95])
def look(k,tgt): d=A(tgt)-rackpos(k); return (float(np.clip(math.degrees(math.atan2(d[0],-d[1]))-RYAW[k],-30,30)),float(np.clip(-math.degrees(math.atan2(d[2]-.13,math.hypot(d[0],d[1]))),-14,14)))
def spare(s):
    "mouth, direction and rotation of spare head 10, which holds the other end"
    k=dict(s['rackset'])[10]; Rm=rot('z',RYAW[10])@rot('x',-s.get('yank',0)); return rackpos(10)+Rm@mfile(k['mouth']),Rm@A([0,-1.,0]),Rm
def crew(over={},tgt=(0,.9,2.),lid=34,m=None): return [(k,dict(dict(mouth=(m or RACKM)[k],eyes=look(k,tgt),lid=(lid,lid),brow=(.1+.1*(k%3),.1+.1*(k%2),2,2)),**over.get(k,{}))) for k in range(12)]
# ------------------------------------------------------------ landmarks, also used by the pasta and the sound
TWITCH=19              # S1: something moves the noodle at the window
BITE=13; SUCK=31       # S4: mouth closes on the nest / slurp starts
BALL=5; TOSS=17; SLAM=23; DIVE=26   # S5
TW=28; TUGIN=35; TUG1=50; TUG2=60; CRACK=66; FALL1=70; HIT1=77; FALL2=80; HIT2=86   # S6
SNAP=25; GRIN0=39; CLAP=53  # S8
def jit(i,a,s=0): return np.random.default_rng(int(round(i*31))+s).normal(0,a,3)
def fall(i,a,b): t=max(0,(i-a)/(b-a)); return 7.4*t*t
# ------------------------------------------------------------ the set wall: two flats that meet in the middle of the window
WALL_Y=2.35; HATCH=(1.50,1.72,.46,.50); SEAM=1.46   # window x, z, half width, half height; where the flats join
def flats(s):
    "rotation and origin of the left and right flat"
    out=[]
    for k,sg in(('wl',-1),('wr',1)): t,r,d=s.get(k,(0,0,0)); out.append((rot('y',sg*r)@rot('x',t),A([SEAM,WALL_Y,-1.62-d])))
    return out
def setboxes():
    "solid parts of the wall near the noodle in flat coordinates (origin at the foot of the seam): side, centre, half size"
    hx,hz,hw,hh=HATCH; B=[]
    def b(x0,x1,z0,z1,y,d):
        for sd,a,c in((0,x0,min(x1,SEAM)),(1,max(x0,SEAM),x1)):
            if c-a>.005: B.append((sd,A([(a+c)/2-SEAM,y,(z0+z1)/2+1.62]),A([(c-a)/2,d/2,(z1-z0)/2])))
    b(-4.6,hx-hw,-1.6,5.2,0,.10); b(hx+hw,4.6,-1.6,5.2,0,.10); b(hx-hw,hx+hw,hz+hh,5.2,0,.10); b(hx-hw,hx+hw,-1.6,hz-hh,0,.10); b(-4.6,4.6,-1.6,.86,-.085,.07); b(-4.6,4.6,.76,.93,-.115,.11)
    b(hx-hw-.09,hx-hw+.01,hz-hh-.09,hz+hh+.09,-.08,.10); b(hx+hw-.01,hx+hw+.09,hz-hh-.09,hz+hh+.09,-.08,.10); b(hx-hw-.13,hx+hw+.13,hz-hh-.11,hz-hh,-.09,.14); b(hx-hw-.13,hx+hw+.13,hz+hh,hz+hh+.11,-.09,.14)
    return B
def curtain(sd,u,v):
    "point on a tied-back curtain, window coordinates; u from the frame inwards, v from top to bottom"
    w=np.interp(v,[0,.35,.58,.70,1.02],[.33,.27,.15,.17,.24]); return A([HATCH[0]+sd*(HATCH[2]-u*w)-SEAM,.03+.030*np.sin(u*30)*(.4+.6*v)+.01*np.sin(u*13+v*5)+0*v,HATCH[1]+HATCH[3]-v*2*HATCH[3]*.97+1.62])
def pose(sh,i):
    s=dict(i=i+dict(zip(LEN,np.cumsum([0]+list(LEN.values()))))[sh],boil=(i//2)%3,hands=[TL,TR],fork=FREST,lid=(33,33),mouth='rest',stain=0,flut=0.,rackset=crew()); g=s['i']
    if sh=='S1':   # one hungry man, one full plate, one noodle that leaves by the window
        s['head']=kf(i,(0,(0,15,0)),(4,(0,16,-2)),(9,(0,-9,3)),(14,(0,-8,2)),(17,(0,3,0)),(TWITCH+2,(0,4,0)),(TWITCH+4,(20,1,3)),(TWITCH+7,(20,1,3)),(31,(-2,15,-2))); s['body']=(kf(i,(0,5),(4,7),(9,-2),(14,-2),(18,2),(31,5)),0,kf(i,(TWITCH+2,0),(TWITCH+4,5),(TWITCH+7,5),(31,0)))
        s['eyes']=tuple(kf(i,(0,(0,24)),(4,(2,26)),(16,(0,14)),(TWITCH+1,(0,16)),(TWITCH+3,(26,4)),(TWITCH+7,(26,4)),(TWITCH+10,(0,26)))); s['lid']=(pick(i,(0,36),(5,20),(6,-18),(14,16),(15,34),(TWITCH+2,50),(TWITCH+5,40),(TWITCH+8,-18),(TWITCH+9,34)),)*2
        s['brow']=(*kf(i,(0,(.5,.5)),(4,(.7,.7)),(9,(1.,1.)),(16,(.4,.4)),(TWITCH+2,(.4,.4)),(TWITCH+4,(.2,1.2)),(TWITCH+7,(.2,1.2)),(31,(.8,.6))),4,4); s['mouth']='smile' if i<TWITCH+3 or i>TWITCH+8 else 'rest'; s['bz']=kf(i,(4,0),(9,.05),(15,.05),(19,0))
        pat=[0,.07,0,.05][i%4] if i<5 else 0; s['hands']=[TL,(TR[0],TR[1]+A([0,0,pat]),TR[2]+A([0,0,pat*4]),TR[3])]
        s['slip']=pick(i,(0,0),(TWITCH,2.5),(TWITCH+1,4.5),(TWITCH+2,3.),(TWITCH+3,4.),(TWITCH+4,3.6),(TWITCH+7,3.),(TWITCH+9,2.),(TWITCH+11,1.)); s['flut']=pick(i,(0,0),(TWITCH,9),(TWITCH+1,-7),(TWITCH+2,5),(TWITCH+3,-3),(TWITCH+4,1.5),(TWITCH+5,0))
        t=ease(i/31); s['cam']=(A([.42-.06*t,-6.75+.35*t,2.45]),A([.44,.6,1.17]),37,A([.1,.4,1.75]),7.)
    if sh=='S2':   # the look, the grin, the fork
        s['head']=kf(i,(0,(-3,17,-3)),(3,(4,20,4)),(7,(-4,20,-4)),(10,(0,14,0)),(13,(0,-7,0)),(18,(0,-4,2)),(27,(0,3,-2))); s['eyes']=tuple(kf(i,(0,(4,26)),(3,(-8,28)),(7,(8,28)),(10,(0,24)),(13,(0,0)),(21,(0,2)),(24,(-22,20)),(27,(-10,16)))); s['mouth']=pick(i,(0,'smile'),(9,'oh'),(12,'grinM'),(13,'grin'),(22,'grinM'),(23,'smile')); s['lid']=(pick(i,(0,40),(10,-18),(11,-18),(12,48),(18,38)),pick(i,(0,40),(10,-18),(11,-18),(12,48),(15,-18),(17,40)))
        s['brow']=(*kf(i,(0,(.5,.5)),(4,(1,.3)),(8,(.3,1)),(11,(0,0)),(13,(1.1,1.1)),(22,(.7,.7))),5,5); s['body']=(kf(i,(0,6),(10,9),(13,-3),(18,2),(27,4)),kf(i,(0,0),(3,2),(7,-2),(10,0)),0)
        up=grip(A([-.62,-.40,1.92]),(.12,.02,1),(.25,-.25,0)); dn=('relax',A([-1.30,.10,.22]),A([-.1,-1,-.25]),A([0,-.2,1.])); k=float(kf(i,(18,0),(24,1)))
        if i>=14: s['hands'][0]=mixhand(TL,dn,float(kf(i,(14,0),(17,1)))) if i<18 else mixhand(dn,up,k)
        if i>=18: s['fork']=('hand',0) if i>=22 else None
        t=ease(i/27); s['cam']=(A([.55-.10*t,-4.35,2.15]),A([.06,.45,1.62]),48,A([0,.55,1.95]),5.)
    if sh=='S3':   # macro: plunge, twirl, lift
        i=i*41/37.; T=kf(i,(0,PILE+[-.22,-.05,1.15]),(5,PILE+[-.02,0,.50]),(6,PILE+[-.02,0,.56]),(8,PILE,'i'),(31,PILE+[0,0,.02]),(33,PILE+[0,0,-.03]),(36,PILE+[.02,-.03,.34]),(41,PILE+[.10,-.05,.98],'l')); s['T']=T; s['f']=unit([.20,-.10,-1.]); s['tw']=float(kf(i,(9,0),(12,70,'i'),(29,980,'l'),(31,1010,'o'))); s['hands'][0]=(*grip(T,s['f'],(.55,-.9,.1)),(-1,.4,.2)); s['fork']=('hand',s['tw']); s['body']=(9,0,0); s['bz']=.04; s['head']=(0,14,0); s['mouth']='smile'; s['eyes']=(-6,26)
        t=ease(i/41); s['cam']=(A([.66-.20*t,-3.05+.12*t,1.16+.06*t]),A([.02,-.25,.52])+A([0,0,.20])*kf(i,(31,0),(41,1)),52,A([-.03,-.47,.45]),11.)
    if sh=='S4':   # the bite, the chew, the slurp
        s['head']=kf(i,(0,(-8,2,0)),(5,(-12,-8,3)),(10,(-12,-10,4)),(13,(-8,4,2)),(16,(-3,3,0)),(20,(5,-7,5)),(25,(-6,-6,-5)),(29,(0,6,0)),(33,(0,9,0)),(37,(0,-3,0)),(41,(0,-9,0)),(43,(0,3,0)),(47,(0,14,-2)))+A([0,(0,2.2,-1.3)[i%3]*(16<=i<30),0]); s['body']=(kf(i,(0,2),(9,-1),(12,9),(17,1),(33,3),(41,-3),(47,6)),0,0)
        s['mouth']=pick(i,(0,'rest'),(3,'oh'),(5,'open'),(7,'huge'),(BITE,'open'),(16,cyc(i,['holdA','holdB','holdC','holdB'],2)),(SUCK-1,'holdB'),(SUCK,'slB0'),(35,'slB1'),(40,'stuffB'),(42,'gulp'),(44,'smile'))
        s['eyes']=tuple(kf(i,(0,(-22,10)),(7,(-14,14)),(12,(0,22)),(19,(14,-10)),(24,(16,-8)),(27,(0,26)),(40,(0,28)),(42,(0,12)),(44,(0,2)),(47,(0,28)))); s['cross']=float(kf(i,(26,0),(29,13),(39,16),(41,0))); s['lid']=(pick(i,(0,36),(5,48),(12,22),(14,2),(15,-18),(18,24),(20,38),(25,-18),(26,40),(33,54),(40,-18),(43,-18),(44,42),(46,52)),)*2
        s['brow']=(*kf(i,(0,(.3,.3)),(7,(1.1,1.1)),(12,(-.1,-.1)),(18,(.9,.7)),(24,(.6,1.)),(28,(.1,.1)),(31,(.9,.3)),(39,(1.1,1.1)),(44,(.4,.6)),(47,(1.1,.7))),*kf(i,(0,(4,4)),(18,(11,11)),(28,(5,5))))
        m,o,_=mouthW(dict(s,mouth='huge')); T=kf(i,(0,A([-.62,-.70,.98])),(7,m+o*.44+[-.03,0,-.03]),(10,m-o*.13),(12,m-o*.15),(13,m-o*.06),(15,m+o*.34),(16,m+o*.52),(21,A([-.95,-.55,.85]))); f=unit(m-A([-.45,-1.35,1.45])); s['T']=T; s['f']=f; s['tw']=1010; G=grip(T,f,(.35,-.1,1)); s['hands'][0]=(*G,(-1,-.1,-.6)); s['fork']=('hand',1190)
        if i>21: s['hands'][0]=mixhand(G,('grip',A([-1.22,.15,.26]),A([.3,-1,-.05]),A([-.5,.1,1])),float(kf(i,(21,0),(27,1))))
        s['stain']=0 if i<41 else 1;
        t=ease(i/47); s['cam']=(A([.42-.25*t,-2.90+.15*t,1.97]),A([.0,.6,1.80]),54,A([0,.45,1.80]),8.)
    if sh=='S5' or (sh=='S6' and i<12): 
        u=i+(LEN['S5'] if sh=='S6' else 0); e=float(kf(u,(SLAM,0),(DIVE+3,.6),(40,1.),(50,.8),(57,0))); r=jit(u,1.)
        s['body']=(kf(u,(0,4),(5,9),(9,1),(TOSS-2,-1),(TOSS,6),(SLAM-2,-7),(SLAM+1,16,'i'),(DIVE,35),(DIVE+2,34),(33,20),(46,15),(57,5))+r[0]*.9*e,kf(u,(TOSS-3,0),(TOSS-1,3),(TOSS+1,-5),(SLAM-2,0))+r[1]*1.1*e,r[2]*.9*e); s['bz']=max(0,s['body'][0])*.0055
        s['head']=kf(u,(0,(-8,0,0)),(4,(-10,-9,3)),(8,(-4,4,0)),(10,(-20,6,0)),(14,(-20,8,-4)),(TOSS-1,(2,3,0)),(TOSS+1,(6,2,3)),(SLAM-2,(0,-8,0)),(DIVE,(0,10,0)),(DIVE+2,(0,8,0)),(33,(0,2,0)),(43,(0,-7,0)),(50,(0,-4,0)),(57,(4,10,0)))+jit(u,1,2)*A([2.6,1.8,2.])*e
        s['mouth']=pick(u,(0,'open'),(1,'huge'),(7,'open'),(8,'stuffB'),(10,'chewA'),(12,'chewB'),(14,'chewA'),(TOSS-1,'gulp'),(TOSS+2,'smile'),(DIVE-3,'oh'),(DIVE-1,'slB0'),(33,'slB1'),(41,'slB2'),(LEN['S5']+5,'slM'),(LEN['S5']+9,'sl3'))
        s['eyes']=tuple(kf(u,(0,(-16,12)),(5,(0,16)),(9,(-18,4)),(14,(-22,6)),(TOSS-1,(-2,0)),(TOSS+1,(-4,-2)),(SLAM-2,(0,4)),(SLAM,(0,26)),(33,(0,22)),(36,(6,-4)),(42,(6,-4)),(45,(0,24)),(57,(4,28)))); s['cross']=float(kf(u,(DIVE,0),(29,12),(33,12),(36,0)))
        s['lid']=(pick(u,(0,46),(6,-18),(8,30),(11,24),(TOSS-1,44),(TOSS+2,-18),(TOSS+3,42),(SLAM,56),(33,40),(36,60),(43,-18),(45,34),(52,-18),(53,40)),)*2; s['brow']=(*(kf(u,(0,(1,1)),(8,(.2,.2)),(10,(-.1,.9)),(14,(-.1,1.)),(TOSS,(1.1,1.1)),(SLAM-2,(1.,1.)),(SLAM+1,(-.3,-.3)),(33,(.2,.2)),(36,(1.3,1.3)),(43,(.6,.6)),(57,(1.1,.6)))+jit(u,.10,4)[:2]*e),*kf(u,(SLAM-1,(6,6)),(SLAM+1,(-8,-8)),(34,(-6,-6)),(36,(9,9))))
        q=jit(u,.028*e,6); s['hands']=[('flat',TL[1]+A([q[0],q[1],abs(q[2])*1.6]),TL[2],TL[3]),('flat',TR[1]+A([q[1],q[2],abs(q[0])*1.6]),TR[2],TR[3])]
        if SLAM-3<=u<SLAM: h=(.7,1,.45)[u-SLAM+3]; s['hands']=[mixhand((a[0],a[1],a[2],a[3]),(a[0],a[1]+A([0,.05,.62]),a[2]+A([0,0,.5]),a[3]),h) for a in(TL,TR)]
        s['stain']=pick(u,(0,1),(32,2),(48,3)); s['fork']=None; s['noballs']=1
        if u<TOSS+1:
            m,o,_=mouthW(dict(s,mouth='huge')); up=A([-.98,-.10,1.86]); T=kf(u,(0,m+o*.50+[-.06,0,-.10]),(4,m-o*.10),(6,m-o*.12),(8,m+o*.38),(11,up),(14,up+[0,0,.03]),(TOSS-1,A([-.70,-.25,1.95])),(TOSS,A([-1.25,.05,2.2]),'l'),(TOSS+1,A([-1.4,.10,2.15]))); f=unit(m-A([-.45,-1.35,1.45])); w=float(kf(u,(8,0),(11,1))); f=unit(f*(1-w)+unit([-.12,.10,1.])*w); G=grip(T,f,(.35,-.1,1)) if w<.5 else grip(T,f,(.3,-.4,.1)); s['hands'][0]=(*G,(-1,-.1,-.6)); s['fork']=('hand',180.)
            if u<=6: s['onfork']=T-f*.07
            if u==TOSS+1: s['fork']=None; s['hands'][0]=('open',*s['hands'][0][1:])
        elif u<SLAM-1: w=float(kf(u,(TOSS+1,0),(SLAM-2,1))); s['hands'][0]=mixhand(('open',A([-1.12,-.02,1.30]),A([-.35,.1,1]),A([.9,.1,.3])),s['hands'][0],w)
        if TOSS+1<=u<=TOSS+4: k=u-TOSS; M0=forkM(pose('S5',TOSS)['hands'][0],180.); M=np.eye(4); M[:3,:3]=rot('y',-62.*k)@rot('z',20*k)@M0[:3,:3]; M[:3,3]=M0[:3,3]+M0[:3,1]*.3+A([-.44,.16,.34])*k+A([0,0,-.045])*k*k; s['fork']=M
        t=ease(min(u/52,1)); s['cam']=(A([.55+.45*t,-5.15-.70*t,2.40]),A([.02+.50*t,.35+.25*t,1.27-.08*t]),36,A([0,.25,1.5]),8.); s['key']=1.1
        if u>DIVE: s['cam']=(s['cam'][0]+jit(u,.008*e,9),*s['cam'][1:])
    if sh in('S6','S7','S8'): s['stain']=3; s['noballs']=1; s['fork']=None
    if sh=='S6' and i>=12:   # the last noodle goes somewhere
        a=float(kf(i,(12,0),(TW-1,1))); V=kf(i,(TW-1,(0,0,0)),(TW,(3,6,2)),(TW+2,(1,2,0)),(TW+4,(0,3,0)),(TUGIN-1,(0,3,0)),(TUGIN,(9,10,5)),(TUGIN+2,(5,6,2)),(TUGIN+6,(0,1,0)),(TUG1-2,(2,2,0)),(TUG1,(-5,-5,-1)),(TUG1+3,(-5,-5,-1)),(TUG1+5,(4,4,1)),(TUG2-3,(3,3,0)),(TUG2,(-6,-5,-1)),(CRACK-1,(-9,-5,0)),(CRACK,(-6,-3,0)),(FALL1,(-5,-3,0)),(91,(-2,-3,0)))
        s['body']=(5*(1-a)+V[0],V[1],12*a+V[2]); s['bz']=max(0,s['body'][0])*.0055
        s['head']=kf(i,(12,(6,13,0)),(16,(10,12,0)),(TW-1,(32,3,0)),(TW,(38,0,-6)),(TW+2,(36,-1,3)),(TUGIN-1,(36,0,5)),(TUGIN,(38,4,-7)),(TUGIN+2,(37,0,2)),(41,(33,0,0)),(47,(33,1,0)),(TUG1-1,(37,4,-2)),(TUG1,(36,-7,5)),(TUG1+3,(36,-7,5)),(TUG1+5,(37,2,-2)),(TUG2-1,(37,7,-4)),(TUG2,(35,-7,6)),(CRACK-1,(35,-13,9)),(CRACK,(36,-5,2)),(91,(36,-3,0)))
        s['mouth']=pick(i,(12,'sl3'),(18,'sl2'),(24,'sl1'),(TUGIN,'sl0'),(TUGIN+3,'sl1'),(41,'sl0'),(TUG1,'sl1'),(TUG1+4,'sl0'),(TUG2,'sl1'),(CRACK,'sl0'))
        s['eyes']=tuple(kf(i,(12,(4,28)),(15,(12,26)),(20,(24,22)),(TW,(22,4)),(TUGIN,(24,0)),(TUGIN+4,(22,2)),(42,(-28,-2)),(46,(-28,-2)),(48,(20,0)),(TUG2,(18,0)),(CRACK,(6,0)),(HIT1,(6,0)),(HIT1+2,(20,-2)),(91,(22,0)))); sq=s['mouth']
        s['lid']=(pick(i,(12,40),(17,-18),(18,40),(TW,62),(TW+5,-18),(TW+6,38),(TUGIN,66),(TUGIN+4,50),(40,-18),(41,30),(47,-18),(48,22),(TUG1,10),(TUG1+4,44),(56,26),(TUG2,4),(TUG2+3,-14),(CRACK,68),(HIT1,-18),(HIT1+1,62),(HIT2,-18),(HIT2+1,56)),)*2
        s['brow']=(*kf(i,(12,(.7,.7)),(20,(.2,1.1)),(TW-1,(.2,1.1)),(TW,(1.3,1.3)),(TW+4,(.0,1.2)),(TUGIN-1,(.0,1.2)),(TUGIN,(1.5,1.5)),(41,(1.,.2)),(46,(1.,.2)),(48,(-.3,-.3)),(TUG1+3,(-.35,-.35)),(TUG2,(-.45,-.45)),(CRACK-1,(-.5,-.5)),(CRACK,(1.45,1.45)),(91,(1.2,1.2))),*kf(i,(TUGIN,(6,6)),(46,(6,2)),(48,(-9,-9)),(CRACK-1,(-12,-12)),(CRACK,(9,9))))
        s['vib']=pick(i,(0,0),(TW,.075),(TW+1,-.06),(TW+2,.045),(TW+3,-.03),(TW+4,.018),(TW+5,-.008),(TW+6,0),(TUGIN,.05),(TUGIN+1,-.04),(TUGIN+2,.025),(TUGIN+3,-.012),(TUGIN+4,0),(TUG1,.04),(TUG1+1,-.03),(TUG1+2,.02),(TUG1+3,-.01),(TUG1+4,0),(TUG2,.03)) if not TUG2<i<CRACK else .016*(-1)**i; s['sag']=float(kf(i,(TW,.0),(TW+5,.05),(TUGIN-1,.06),(TUGIN,0),(TUGIN+5,.07),(TUG1-1,.07),(TUG1,0),(TUG1+4,0),(TUG1+6,.06),(TUG2-1,.05),(TUG2,0),(CRACK,0),(CRACK+2,.03)))
        if i>=41: k=float(kf(i,(54,0),(57,1),(CRACK+1,1),(HIT1,1),(91,1))); s['hands']=[mixhand(TL,FL,k),mixhand(TR,FR,k)]
        s['flut']=pick(i,(0,0),(TW,10),(TW+1,-8),(TW+2,5),(TW+3,-3),(TW+4,0),(TUGIN,16),(TUGIN+1,-12),(TUGIN+2,7),(TUGIN+3,-4),(TUGIN+4,0),(TUG1,12),(TUG1+1,-9),(TUG1+2,5),(TUG1+3,0),(TUG2,8),(TUG2+1,-6),(TUG2+2,4),(TUG2+4,0))
        ti=pick(i,(0,0),(TW,.5),(TW+1,-.3),(TW+2,0),(TUG1,1.3),(TUG1+1,.5),(TUG1+2,.9),(TUG1+3,.6),(TUG1+4,-.4),(TUG1+5,0),(TUG2,1.2)) if not TUG2<i<CRACK else 1.5+.14*(i-TUG2)+.35*(-1)**i
        cr=pick(i,(0,0),(CRACK,3.2),(CRACK+1,5.),(CRACK+2,4.6)); w2=pick(i,(0,0),(CRACK,.8),(CRACK+1,1.5),(CRACK+2,1.2),(HIT1,3.),(HIT1+1,1.6),(HIT1+2,2.6),(HIT1+3,2.),(FALL2,3.4),(FALL2+2,4.5))
        if i>=CRACK: ti=.6
        s['wl']=(ti,cr+(.35*max(0,i-FALL1) if i<HIT1 else 0),fall(i,FALL1-1,HIT1)); s['wr']=(ti,w2+.3*max(0,i-FALL2),fall(i,FALL2-1,HIT2)); s['wdust']=1
        s['rack']=float(pick(i,(0,0),(CRACK,.35),(CRACK+2,.6),(FALL1+2,1.))); s['pend']=float(pick(i,(0,0),(TW,1.5),(TW+1,-1),(TW+2,0),(TUG1,4),(TUG1+1,-3),(TUG1+2,2),(TUG1+3,-1),(TUG1+4,0),(TUG2,2),(TUG2+3,-2),(CRACK,5),(CRACK+1,-4),(CRACK+2,2),(CRACK+3,0),(HIT1,7),(HIT1+1,-5),(HIT1+2,4),(HIT1+3,-2),(FALL2,1),(HIT2,6),(HIT2+1,-4),(HIT2+2,2)))
        s['rackset']=crew(lid=36)
        sk=jit(i,1.,9)*(.035 if i in(HIT1,HIT2,CRACK) else .018 if i in(HIT1+1,HIT2+1,CRACK+1,TUG1,TW) else 0); t=float(kf(i,(12,0),(TW+4,1),(CRACK,1),(HIT1,2))); c0,c1,c2=(A([1.,-5.85,2.40]),A([.52,.60,1.19]),36.),(A([1.55,-5.25,2.12]),A([.66,.95,1.55]),39.),(A([.62,-6.40,1.98]),A([.56,2.,1.93]),43.); a_,b_,t=(c0,c1,t) if t<=1 else (c1,c2,t-1); q=[x*(1-t)+y*t for x,y in zip(a_,b_)]; s['cam']=(q[0]+sk,q[1]+sk*.4,float(q[2]),A([.1,.55,1.8]),8.)
        s['stern']=1
    if sh in('S7','S8'): s['wl']=s['wr']=(0,0,20.); s['rack']=1.; s['sag']=.03; s['vib']=0; s['key']=.95; s['hands']=[FL,FR]
    if sh=='S7':   # the other end
        s['body']=(-2,-3,12); s['head']=(36,-3,0); s['eyes']=(22,0); s['mouth']='sl0'; s['brow']=(1.2,1.2,8,8)
        d=dict(mouth=pick(i,(0,'sl0'),(3,'sl1'),(5,'sl0'),(17,'sl1'),(19,'sl0'),(21,'sl1'),(23,'sl0')),eyes=tuple(kf(i,(0,look(10,(.3,.7,1.8))),(6,look(10,(.3,.7,1.8))),(9,look(10,(1.35,-.2,2.0))))),lid=(pick(i,(0,26),(7,-18),(8,46),(11,-18),(12,46),(14,34),(17,46)),)*2,brow=(*kf(i,(0,(0,0)),(7,(0,0)),(9,(1.2,1.2)),(12,(.1,1.2)),(17,(.1,1.2)),(18,(-.2,-.2)),(25,(-.2,-.2))),*kf(i,(16,(4,4)),(18,(-7,-7)))))
        s['rackset']=crew({10:d,**{k:dict(lid=(-18,)*2 if i==3+(k*5)%4 else (38,)*2) for k in range(12) if k!=10}},tgt=(0,.9,2.)); 
        for k,q in s['rackset']:
            if k!=10 and i>3+(k*5)%4: q['eyes']=(22,2) if RX[k%6]<2.9 else (-26,2)
        s['yank']=pick(i,(0,0),(17,-3),(18,9),(19,7),(20,2),(21,-3),(22,13),(23,9),(24,5)); s['vib']=pick(i,(0,0),(18,.035),(19,-.025),(20,.012),(21,0),(22,.045),(23,-.03),(24,.015),(25,-.006)); s['sag']=float(pick(i,(0,.03),(17,.06),(18,0),(20,.02),(21,.06),(22,0)))
        t=ease(i/25); s['cam']=(A([1.32,-.35+.30*t,1.92]),A([2.72,4.9,1.29]),43,A([2.7,4.35,1.2]),8.)
    if sh=='S8':   # stand-off, snap, everybody smiles
        z=float(kf(i,(9,0),(20,1),(SNAP-1,1.25))); r=jit(i,.35,3)*(16<i<SNAP); s['body']=kf(i,(SNAP-1,(0,0,0)),(SNAP,(-9,-9,-10)),(SNAP+2,(-5,-6,-13)),(31,(0,0,-14)),(33,(0,0,-14)))+A([-2-8*z*(i<SNAP),-2-3.5*z*(i<SNAP),12])+r
        s['head']=kf(i,(0,(36,-3,0)),(3,(36,-3,0)),(5,(32,-1,0)),(9,(34,0,0)),(20,(35,-9,6)),(SNAP-1,(35,-13,9)),(SNAP,(22,-16,8)),(SNAP+2,(8,-12,-5)),(29,(3,2,0)),(34,(2,-6,0)),(37,(2,3,0)),(42,(2,1,0)),(45,(16,0,3)),(48,(16,0,3)),(51,(2,-2,0)),(57,(0,1,4)))+A([0,r[1],r[2]])
        s['mouth']=pick(i,(0,'sl0'),(12,'sl1'),(SNAP,'sl2'),(30,'stuffed'),(32,'stuffB'),(34,'gulp'),(37,'rest'),(40,'smile'),(48,'grinM'),(49,'grin'))
        s['eyes']=tuple(kf(i,(0,(22,0)),(2,(22,0)),(4,(-27,-2)),(7,(-27,-2)),(9,(20,0)),(SNAP-1,(18,0)),(SNAP,(0,-6)),(28,(0,14)),(34,(0,4)),(40,(4,0)),(42,(6,0)),(44,(27,-2)),(48,(27,-2)),(50,(5,0)),(57,(5,0)))); s['cross']=float(kf(i,(SNAP,0),(27,16),(30,10),(32,0)))
        s['lid']=(pick(i,(0,54),(3,-18),(4,30),(8,-18),(9,20),(16,12),(20,6),(SNAP,66),(29,40),(32,-18),(33,54),(36,-18),(38,38),(43,-18),(44,46),(49,-18),(50,38)),)*2; s['brow']=(*kf(i,(0,(1.2,1.2)),(3,(1.2,1.2)),(5,(1.,.1)),(8,(1.,.1)),(10,(-.4,-.4)),(SNAP-1,(-.55,-.55)),(SNAP,(1.5,1.5)),(32,(.9,.9)),(37,(.2,.2)),(43,(.3,.3)),(45,(.4,1.3)),(48,(.4,1.3)),(51,(1.2,1.2))),*kf(i,(5,(6,2)),(10,(-10,-10)),(SNAP-1,(-13,-13)),(SNAP,(9,9)),(37,(4,4))))
        s['vib']=.02*(-1)**i*(z if i>13 else 0); s['sag']=float(kf(i,(0,.03),(10,.02),(13,0))); s['snap']=i-SNAP if i>=SNAP else None; s['yank']=float(kf(i,(9,0),(20,9),(SNAP-1,13),(SNAP,-8),(SNAP+2,4),(29,0)))+r[0]
        k=float(kf(i,(SNAP,0),(28,1))); s['hands']=[mixhand(FL,TL,k),mixhand(FR,TR,k)]
        if i>=47: k=float(kf(i,(47,0),(50,1),(CLAP-1,1),(57,.55))); s['hands']=[mixhand(TL,OL,k),mixhand(TR,OR,k)]; s['hands']=[(('open',)+q[1:]) if k>.2 else q for q in s['hands']]
        order=sorted(range(12),key=lambda k:np.linalg.norm(rackpos(k)-rackpos(10))); ov={}
        for n,k in enumerate(order):
            t0=GRIN0+n
            if k==10: ov[k]=dict(mouth=pick(i,(0,'sl0'),(12,'sl1'),(SNAP,'sl1'),(30,'chewA'),(33,'gulp'),(36,'rest'),(t0,'grinM'),(t0+1,'grin')),lid=(pick(i,(0,34),(10,20),(18,10),(SNAP,60),(31,-18),(32,38),(t0,-18),(t0+1,42)),)*2,brow=(*kf(i,(0,(.2,.2)),(10,(-.4,-.4)),(SNAP-1,(-.5,-.5)),(SNAP,(1.4,1.4)),(35,(.3,.3)),(t0+1,(1.1,1.1))),*kf(i,(9,(3,3)),(11,(-9,-9)),(SNAP-1,(-9,-9)),(SNAP,(8,8)))),eyes=look(k,(.3,.7,1.8)))
            else:
                ov[k]=dict(eyes=look(k,(.3,.7,1.8)) if i<SNAP or i>=t0 else (22,2) if RX[k%6]<2.9 else (-26,2))
                if i>=t0: ov[k].update(mouth='grin' if i>t0 or RACKM[k]=='grin' else 'grinM',lid=(-18 if i==t0 else 42,)*2,brow=(1.1,1.1,5,5))
        s['rackset']=crew(ov); y=float(kf(i,(47,-1.6),(51,0,'o'))); a=float(kf(i,(47,28),(CLAP-2,31),(CLAP,0,'i')))
        if i>=47: s['slate']=((1.60+jit(i,.002)[0],-2.2,.98+y),(-3,2+jit(i,.2,1)[0],-5),a,'b',.56)
        t=ease(i/57); s['cam']=(A([.62,-6.40-.12*t,1.98]),A([.56,2.,1.93]),43,A([.1,.55,1.8])*(1-.35*t)+A([1.4,4.4,1.8])*.35*t,10.)
    s['i']=g; return s
