"""Ottoman town: timber houses on real streets with walled gardens, the Blue Mosque's cascade, chimney smoke"""
from lib import *
pi=math.pi; R=random.Random(77); rg=np.random.default_rng(78)
def meydan(A,scatter,hx,hy,hd):
    """the old hippodrome as an open square with its monuments"""
    b=MB(); c,s=math.cos(hd),math.sin(hd); P=lambda u,v:(hx+u*c-v*s,hy+u*s+v*c)
    x,y=P(-35,0); b.box((x,y,-1),(4.2,4.2,2.2),'white',hd); b.box((x,y,1.2),(3.0,3.0,3.0),'white',hd); b.box((x,y,4.4),(2.3,2.3,19),'hstone',hd,taper=.62); b.rev((x,y,23.4),[(1.0,0),(.02,1.6)],'hstone',4,a0=hd+pi/4,a1=hd+pi/4+2*pi,smooth=False)
    x,y=P(45,0); b.box((x,y,-1),(4,4,2.4),'white',hd); b.box((x,y,1.4),(3.2,3.2,28),'hstone',hd,taper=.5); x,y=P(5,0); b.rev((x,y,-1),[(.45,0),(.32,6),(.36,6.2)],'leadd',10)
    b.taf=lambda p:46.; a=[P(-150,-30),P(150,-30),P(150,30),P(-150,30)]; b.q([(q[0],q[1],-.34) for q in a],[(0,0),(300,0),(300,60),(0,60)],'street'); b.obj('meydan')
    n=150; u=rg.uniform(-190,190,n); v=np.where(rg.random(n)<.5,-1,1)*rg.uniform(27,42,n); X,Y=P(u,v); sc=rg.uniform(.7,1.2,n); q=rg.integers(0,4,n); L=np.c_[X,Y,np.full(n,-.6),u,sc,sc,sc,np.full(n,46.)+rg.random(n),np.full(n,999.)]
    for k in range(3): scatter(f'mtree{k}_',A['tree'][k],L[q==k])
    scatter('mtree_c',A['cyp'][0],L[q==3]); n=46; u=rg.uniform(-140,140,n); X,Y=P(u,np.where(rg.random(n)<.5,-1,1)*rg.uniform(17,24,n)); scatter('mstall',A['stall'],np.c_[X,Y,np.full(n,-.35),rg.integers(0,4,n)*pi/2+hd,np.ones((n,3)),np.full(n,46.),np.full(n,60.)])
    n=260; X,Y=P(rg.uniform(-150,150,n),rg.normal(0,12,n)); q=rg.integers(0,7,n)
    for k in range(7): scatter(f'mman{k}_',A['man'][k],np.c_[X,Y,np.full(n,-.33),rg.uniform(0,6,n),np.ones((n,3)),np.full(n,46.),np.full(n,60.)][q==k])
def cascade(b,cx,cy,dome,T0,mt='minstone'):
    """Blue Mosque: windowed drums, half domes with their exedrae, stepped shoulders, balconies"""
    def drum(x,y,z,r,h,n,a0=0,a1=2*pi):
        b.rev((x,y,z),[(r,0),(r,h),(r*1.04,h+.05),(r*1.04,h+.4)],mt,max(16,int(n*1.4)),a0,a1,smooth=False)
        for i in range(n):
            a=a0+(a1-a0)*(i+.5)/n; c,s=math.cos(a),math.sin(a); b.box((x+(r+.03)*c,y+(r+.03)*s,z+h*.18),(.16,min(1.0,r*(a1-a0)/n*.5),h*.62),'slit',a); e=a+(a1-a0)/n/2; b.box((x+(r+.15)*math.cos(e),y+(r+.15)*math.sin(e),z),(.5,.45,h),mt,e)
    drum(cx,cy,28.0,12.95,3.9,28)
    for q in range(4):
        a=q*pi/2; X,Y=cx+12*math.cos(a),cy+12*math.sin(a); drum(X,Y,19.4,11.25,2.7,15,a-pi/2,a+pi/2)
        for e in(-46,0,46): g=a+math.radians(e); r=4.5; x,y=X+10.2*math.cos(g),Y+10.2*math.sin(g); drum(x,y,14.8,r+.15,1.9,8,g-pi/2,g+pi/2); dome(x,y,16.7,r,.8)
        for e in(-1,1): g=a+pi/4*0; x,y=cx+15*math.cos(a)-e*14.2*math.sin(a),cy+15*math.sin(a)+e*14.2*math.cos(a); b.box((x,y,14.5),(4.2,4.2,7.6),mt); dome(x,y,22.2,2.0,.9)
    for sx in(-1,1):
        for sy in(-1,1): drum(cx+sx*19.5,cy+sy*19.5,14.8,5.35,1.8,12)
    # outer court: wall with windows, paving
    for x0,y0,x1,y1 in((-122,-486,-122,-384),(-122,-384,16,-384),(16,-384,16,-486),(16,-486,-122,-486)):
        L=math.hypot(x1-x0,y1-y0); a=math.atan2(y1-y0,x1-x0); n=int(L/4)
        b.box(((x0+x1)/2,(y0+y1)/2,-2),(L,.7,6.2),mt,a); b.box(((x0+x1)/2,(y0+y1)/2,4.2),(L,1.0,.3),'stone',a)
        for i in range(n): x,y=lerp(x0,x1,(i+.5)/n),lerp(y0,y1,(i+.5)/n); b.box((x,y,1.3),(1.3,.78,1.9),'slit',a)
    b.q([(-122,-486,-.4),(16,-486,-.4),(16,-384,-.4),(-122,-384,-.4)],[(0,0),(138,0),(138,102),(0,102)],'street')
