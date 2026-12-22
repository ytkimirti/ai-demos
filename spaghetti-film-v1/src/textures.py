"""All surface maps, painted in numpy. python src/textures.py"""
import numpy as np,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter,zoom
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../assets/tex/'); os.makedirs(T,exist_ok=True); g=np.random.default_rng(3)
def save(n,a,q=1): a=np.clip(a,0,1); Image.fromarray((a*255+.5).astype(np.uint8)).save(T+n)
def pn(n,s,seed): r=np.random.default_rng(seed).standard_normal((n,n)); x=gaussian_filter(r,s,mode='wrap'); return x/x.std()
def prints(n=2048):
    H=np.zeros((n,n)); y,x=np.mgrid[0:n,0:n]; wx,wy=pn(n,60,1)*9,pn(n,60,2)*9
    for i in range(34):
        cx,cy=g.uniform(0,n,2); a=g.uniform(0,np.pi); R=g.uniform(75,120); dx=(x-cx+n/2)%n-n/2; dy=(y-cy+n/2)%n-n/2; m=(abs(dx)<R*1.6)&(abs(dy)<R*1.6); u=dx[m]*np.cos(a)+dy[m]*np.sin(a); v=-dx[m]*np.sin(a)+dy[m]*np.cos(a)
        loop=np.hypot(u,(v+R*.75)*np.where(v>-R*.75,.50,1.2))+wx[m]; ridge=.5+.5*np.sin(loop*2*np.pi/g.uniform(10,12.5)+wy[m]*.12); e=np.clip(1.15-np.hypot(u/(R*.78),v/(R*1.12))**2,0,1)*np.clip(.62+.95*wx[m]/9+.6*u/R,0,1); H[m]=H[m]*(1-.85*e)+e*(ridge-.75)*g.uniform(.45,1)
    s=pn(n,1.2,5)*.05; st=gaussian_filter(g.standard_normal((n,n)),(1.2,26),mode='wrap'); H=H+s+st/st.std()*.05*np.clip(pn(n,120,8),0,2); save('prints.png',.62+.42*H)
def stitch(u,v):
    "stockinette height, u and v in stitches"
    fu,fv=u%1,v%1; h=np.zeros(np.broadcast(u,v).shape)
    for s,cx in((1,.26),(-1,.74)):
        for k in(-1,0,1):
            dx=fu-cx; dy=fv-.5-k; c,q=np.cos(s*.50),np.sin(s*.50); a=dx*c+dy*q*.8; b=-dx*q*1.0+dy*c; d=(a/.245)**2+(b/.80)**2; h=np.maximum(h,np.sqrt(np.clip(1-d,0,1))*(1-.10*b))
    return h
def knit(n=1024,k=8):
    y,x=np.mgrid[0:n,0:n]/n*k; h=stitch(x,y); f=np.where((x%1)<.5,1,-1); tw=.5+.5*np.sin((x*1.0*f+y*.55)*2*np.pi*5.0+pn(n,3,4)*.8); fz=pn(n,1,9)*.05; save('knit.png',h*.72+tw*.16*(h>.1)+fz+.08)
def cloth():
    n=768; t=48; y,x=np.mgrid[0:n,0:n]; u,v=x*t/n,y*t/n; chk=((x//(n//2))%2,(y//(n//2))%2); over=((u.astype(int)+v.astype(int))%2)==0; pu=np.sqrt(np.clip(1-((u%1-.5)/.56)**2,0,1)); pv=np.sqrt(np.clip(1-((v%1-.5)/.56)**2,0,1)); hw=np.where(over,pu*(.72+.28*np.cos((v%1-.5)*np.pi)),pv*(.72+.28*np.cos((u%1-.5)*np.pi)))
    red=np.array([.60,.035,.03]); w=np.array([.87,.83,.74]); thr=np.where(over,chk[0],chk[1])[...,None]; jit=1+.10*g.standard_normal((1,t))[:,(u.astype(int))][0][...,None]*over[...,None]+.10*g.standard_normal(t)[v.astype(int)][...,None]*(1-over[...,None]); c=(red*thr+w*(1-thr))*jit*(.72+.28*hw[...,None]); save('gingham.png',np.clip(c,0,1)**(1/2.2)); save('weave.png',hw*.9+pn(n,.8,3)*.04)
def napkin():
    n=1024; y,x=np.mgrid[0:n,0:n]/n
    for k in range(4):
        m=np.zeros((n,n)); gg=np.random.default_rng(11)
        for i in range([0,7,22,46][k]):
            cx,cy=gg.normal(.5,.15),gg.uniform(.10,.75); r=gg.uniform(.007,.034)*(1.4 if i>20 else 1); w=pn(n,14,20)*.006; d=np.hypot(x-cx+w,(y-cy+w)*gg.uniform(.45,1)); m=np.maximum(m,np.clip((r-d)/.004,0,1)*gg.uniform(.6,1))
        save(f'stain{k}.png',m)
def text():
    F=[p for p in os.popen('fc-list : file').read().replace(': ','\n').split() if any(q in p for q in('Marker','Hand','Kalam','Caveat','Chalk','Patrick'))]; fp=T+'../font.ttf'; fp=fp if os.path.exists(fp) else (F or ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'])[0]
    def f(s): return ImageFont.truetype(fp,s)
    for nm,tk in(('a','2026'),('b','2027')):
        W,H=1400,960; im=Image.new('RGB',(W,H),(24,26,27)); d=ImageDraw.Draw(im); c=(228,226,214); l=(150,150,142)
        d.text((60,40),'SPAGHETTI TEST',font=f(142),fill=c); 
        for yy in(235,560,800): d.line((40,yy,W-40,yy),fill=l,width=7)
        d.line((470,235,470,560),fill=l,width=7); d.line((800,235,800,560),fill=l,width=7); d.text((70,250),'SCENE',font=f(62),fill=l); d.text((210,325),'1',font=f(200),fill=c); d.text((500,250),'ROLL',font=f(62),fill=l); d.text((575,325),'3',font=f(200),fill=c); d.text((835,250),'TAKE',font=f(62),fill=l); d.text((850,325),tk,font=f(212),fill=(246,214,120)); d.text((60,590),'STARRING',font=f(56),fill=l); d.text((60,655),'ONE CLAY MAN, MUCH PASTA',font=f(88),fill=c); d.text((60,825),'12 POSES A SECOND',font=f(66),fill=c)
        a=np.asarray(im).astype(float)/255; q=np.random.default_rng(4); dust=gaussian_filter(q.standard_normal((H,W)),(3,40)); dust=np.clip(dust/dust.std(),0,3)*.028; gr=gaussian_filter(q.standard_normal((H,W)),1.0); br=a.mean(2,keepdims=True)>.3; a=a*np.where(br,np.clip(.92+gr[...,None]*.9,.45,1.05),1)+dust[...,None]; save(f'slate_{nm}.png',a)
    for i in range(12): im=Image.new('RGB',(320,140),(226,216,190)); d=ImageDraw.Draw(im); d.text((22,14),['REST','GRIN','OH','CHEW 1','CHEW 2','SLURP','WORRY','FULL','GULP','BIG','SIP','CHEW 3'][i],font=f(84),fill=(40,36,60)); im.rotate(0).save(T+f'label{i}.png')
def wood():
    n=1024; y=np.linspace(0,1,n)[:,None]; x=np.linspace(0,1,n)[None]; r=gaussian_filter(g.standard_normal((n,n)),(60,3),mode='wrap'); r/=r.std(); q=gaussian_filter(g.standard_normal((n,n)),(120,14),mode='wrap'); q/=q.std(); s=.5+.5*np.sin(x*2*np.pi*14+q*2.2+r*.4); fine=gaussian_filter(g.standard_normal((n,n)),(30,.7),mode='wrap'); fine/=fine.std(); save('wood.png',.45+.22*(s-.5)+.07*r+.07*fine)
def plaster(): n=1024; a=pn(n,2,1)*.10+pn(n,9,2)*.13; b=gaussian_filter(g.standard_normal((n,n)),(3,30),mode='wrap'); c=gaussian_filter(g.standard_normal((n,n)),(30,3),mode='wrap'); m=np.clip(pn(n,70,6)*.6+.5,0,1); save('plaster.png',.5+a+(b/b.std()*m+c/c.std()*(1-m))*.13)
if __name__=='__main__': [f() for f in(prints,knit,cloth,napkin,text,wood,plaster)]
