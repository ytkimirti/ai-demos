from lib import *
from hagia import *
from hagia import S,R,pi
def rough(t):
    """old ashlar: uneven courses, chipped joints, soot that climbs from every opening"""
    v=t.attr('uvm').outputs['Vector']; p=t.add('ShaderNodeNewGeometry').outputs[0]; wob=t.add('ShaderNodeVectorMath',{0:v,1:t.vmul(t.add('ShaderNodeTexNoise',{'Vector':v,'Scale':1.3,'Detail':3}).outputs[1],(.09,.09,0))},operation='ADD').outputs[0]
    b=t.add('ShaderNodeTexBrick',{'Vector':wob,'Color1':(.44,.37,.28),'Color2':(.27,.225,.17),'Mortar':(.075,.06,.045),'Scale':1.,'Mortar Size':.022,'Mortar Smooth':.6,'Brick Width':1.05,'Row Height':.46},offset=.43); fi=t.noise(p,5.5,7,.68); lo=t.noise(p,.32,5,.62); z=t.add('ShaderNodeSeparateXYZ',{0:p}).outputs[2]
    so=t.M('MULTIPLY',t.M('ADD',t.ss(z,5.0,8.6),t.ss(z,14.2,17.)),t.ss(t.noise(t.vmul(p,(.8,.8,.16)),.55,5,.6),.36,.62)); c=t.mix(t.M('MULTIPLY',t.ss(lo,.45,.7),.5),b.outputs[0],(.36,.25,.17)); c=t.mix(t.M('MULTIPLY',so,.88,clamp=True),c,(.012,.010,.009)); c=t.mix(.6,c,t.ramp(fi,[(0,(.25,.25,.25)),(1,(.78,.78,.78))]),'SOFT_LIGHT')
    return bsdf(t,c,.92,h=t.M('ADD',t.M('MULTIPLY',t.M('SUBTRACT',1,b.outputs[1]),1.),t.M('MULTIPLY',fi,.9)),bs=.95,bd=.09,spec=.15)
def dress(b,x0,x1):
    """what a mason sees: pilasters, plinth, sills, relieving arches, eaves on brackets"""
    st='bstone'
    for s in(-1,1):
        for i in range(16):
            x=x0+(x1-x0)*i/15; b.box((x,s*27.15,-1),(.85,.6,9.0),st); b.box((x,s*27.2,7.7),(1.05,.8,.35),st); b.box((x,s*12.1,8.6),(.6,.45,8.5),st)
        b.box(((x0+x1)/2,s*27.15,-1),(x1-x0+1,.8,1.7),st); b.box(((x0+x1)/2,s*27.05,2.75),(x1-x0,.35,.22),st)
        for i in range(61): x=x0+(x1-x0)*i/60; b.box((x,s*27.25,8.25),(.26,.75,.38),'char' if i%7==3 else st); b.box((x,s*12.2,16.8),(.24,.6,.34),st)
        for i in range(15):
            xc=x0+(x1-x0)*(i+.5)/15
            for y,z,r in((26.93,5.6,1.12),(11.93,14.2,1.12)):
                for k in range(9): a=pi*(k+.5)/9; ca,sa=math.cos(a),math.sin(a); q=[(xc+rr*math.cos(aa),s*(y+.10),z+rr*math.sin(aa)) for rr,aa in((r,a-.16),(r+.42,a-.16),(r+.42,a+.16),(r,a+.16))]; b.q(q,[(p[0]*3,p[2]*3) for p in q],'minbrick')
def build():
    mat('bstone',rough); mat('bglow',lambda t:t.add('ShaderNodeEmission',{0:t.ramp(t.noise(t.add('ShaderNodeVectorMath',{0:t.vmul(t.add('ShaderNodeNewGeometry').outputs[0],(1,1,.55)),1:t.add('ShaderNodeCombineXYZ',{2:t.M('MULTIPLY',t.scn('T'),-3.5)})},operation='ADD').outputs[0],.55,5,.66),[(.34,(.10,.010,.0008)),(.5,(.85,.17,.012)),(.68,(2.4,.95,.10))]).outputs[0],1:t.M('MULTIPLY',t.scn('fire'),1.5)}),haze=False)
    """the second church: five aisles, clerestory, timber roof. Burns in the opening."""
    b=MB(); top=lambda p:8.6+(24-p[2])/24*1.2; b.tbf=top; x0,x1=-46,30
    for y,z in((26,9),(11,17.5)):
        for s in(-1,1):
            m,L=straight((x0,s*y),(x1,s*y)) if s<0 else straight((x1,y),(x0,y)); ops=[(L*(i+.5)/15,3.2 if y>20 else 11.8,2.2,2.4,1) for i in range(15)]; b.panel(m,0,L,-1,z,0,.9,ops,('bstone','bstone','bstone'),glass=None); cornice(b,(x0,s*(y+.9)),(x1,s*(y+.9)),z-.3,.5 if s<0 else -.5)
    m,L=straight((x0,26),(x0,-26)); b.panel(m,0,L,-1,9,0,1,[(L/2+k*7,0,3,4.5,1) for k in range(-3,4)],('bstone','bstone','bstone'),glass=None); m,L=straight((x0,11),(x0,-11)); b.panel(m,0,L,9,17.5,0,1,[(11+k*5,11,2.6,3,1) for k in(-1,0,1)],('bstone','bstone','bstone'),glass=None)
    for x in(x0+.4,x1): b.q([(x,-12,17.5),(x,12,17.5),(x,0,24)],[(0,0),(24,0),(12,6.5)],'bstone')
    W=pi/2*8; b.panel(cyl((x1,0),cr(8),0),-W,W,-1,14,0,1,[(k*5,6,2.2,4,1) for k in(-1,0,1)],('bstone','bstone','bstone'),glass=None,du=1.5)
    for i in range(9): column(b,x0-6,-22+i*5.5,-.5,8.5,.55,'white')
    b.box((x0-4.2,0,8),(5.6,50,1.2),'stone'); b.gable((x0-4,0,9.2),(12,5.2,3),'stone',0)
    for s in(-1,1): b.q([(x0+3,s*22.5,0),(x1-1,s*22.5,0),(x1-1,s*22.5,7),(x0+3,s*22.5,7)],[(0,0),(1,0),(1,1),(0,1)],'bglow'); b.q([(x0+3,s*8,9.5),(x1-1,s*8,9.5),(x1-1,s*8,16),(x0+3,s*8,16)],[(0,0),(1,0),(1,1),(0,1)],'bglow')
    b.q([(x0+3.5,-22,0),(x0+3.5,22,0),(x0+3.5,22,6),(x0+3.5,-22,6)],[(0,0),(1,0),(1,1),(0,1)],'bglow')
    dress(b,x0,x1); b.obj('basilica')
    r=Chunks(); r.tbf=lambda c:8.3+R.uniform(0,.9)
    for x in np.arange(x0+1,x1,1.55):     # rafters
        for s in(-1,1):
            tf=3.0+abs(x+10)*.035+R.uniform(0,.5) if abs(x+10)<24 and R.random()<.7 else R.uniform(4.4,6.8)
            for y0,z0,y1,z1 in((12.2,17.4,0,24.2),(27,9,11.5,13.6)):
                for q in(0,.5):
                    f=lambda k:(lerp(y0,y1,k),lerp(z0,z1,k)); (ya,za),(yb,zb)=f(q),f(q+.5); w=.14
                    r.chunk([(x-w,s*ya,za),(x+w,s*ya,za),(x+w,s*yb,zb),(x-w,s*yb,zb),(x-w,s*ya,za+.36),(x+w,s*ya,za+.36),(x+w,s*yb,zb+.36),(x-w,s*yb,zb+.36)],('char','char','char'),tf+R.uniform(0,.4) if R.random()<.8 else 99,(0,0,0),(R.uniform(-1,1),0,R.uniform(-.4,.4)))
        r.chunk([(x-.14,-11,17.3),(x+.14,-11,17.3),(x+.14,11,17.3),(x-.14,11,17.3),(x-.14,-11,17.7),(x+.14,-11,17.7),(x+.14,11,17.7),(x-.14,11,17.7)],('char',)*3,3.25+abs(x+10)*.035+R.uniform(0,.4) if abs(x+10)<20 else R.uniform(4.5,7),(0,0,0),(R.uniform(-.8,.8),R.uniform(-.2,.2),0))
    for x in np.arange(x0,x1,1.55):       # what is left of the tiles
        for s in(-1,1):
            for y0,z0,y1,z1,n in((12.6,17.6,0,24.65,7),(27.4,9.2,11.5,14,8)):
                for k in range(n):
                    hole=math.sin(x*.23+s)+math.sin(k*1.1+x*.4)+R.uniform(-.8,.8)
                    if hole>.1: continue
                    f=lambda q:(s*lerp(y0,y1,q),lerp(z0,z1,q)); (ya,za),(yb,zb)=f(k/n),f((k+1.03)/n)
                    r.chunk([(x,ya,za),(x+1.53,ya,za),(x+1.53,yb,zb),(x,yb,zb),(x,ya,za+.12),(x+1.53,ya,za+.12),(x+1.53,yb,zb+.12),(x,yb,zb+.12)],('tile',)*3,R.uniform(.25,3.0) if R.random()<.45 else 3.0+abs(x+10)*.035+R.uniform(0,.5),(0,-s*R.uniform(0,.8),0) if y0<13 else (0,s*R.uniform(0,1.6),0),(R.uniform(-2.5,2.5),R.uniform(-1,1),R.uniform(-1,1)),uvo=(x,k))
    r.obj('basilica_roof')
