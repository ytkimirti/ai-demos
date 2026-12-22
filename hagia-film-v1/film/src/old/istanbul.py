"""the city round Hagia Sophia in three ages: materials, house types with real parts, landmarks, streets, parks"""
from lib import *
from hagia import cornice
pi=math.pi; R=random.Random(404); rg=np.random.default_rng(405)
from city import ll,height,POL,sd
def LL(a,o): x,y=ll(a,o); return float(x),float(y)
def gz(x,y): return float(height(x,y)[0])
# ---------------------------------------------------------------- materials
def mats():
    uv=lambda t:t.attr('uvm').outputs['Vector']; pos=lambda t:t.add('ShaderNodeNewGeometry').outputs[0]; M=lambda t:t.M
    def sep(t,v): s=t.add('ShaderNodeSeparateXYZ',{0:v}); return s.outputs[0],s.outputs[1],s.outputs[2]
    rnd=lambda t:t.add('ShaderNodeObjectInfo').outputs['Random']; dist=lambda t:t.add('ShaderNodeCameraData').outputs['View Distance']
    def wn(t,a,b=0,c=0): return t.add('ShaderNodeTexWhiteNoise',{0:t.add('ShaderNodeCombineXYZ',{0:a,1:b,2:c})},noise_dimensions='3D').outputs[0]
    def ident(t):
        u,v,_=sep(t,uv(t)); i=t.M('FLOOR',t.M('DIVIDE',t.M('ADD',u,100),1000)); return t.M('SUBTRACT',u,t.M('MULTIPLY',i,1000)),v,i
    def pal(t,r,cs): n=t.ramp(r,[(i/len(cs),c) for i,c in enumerate(cs)]); n.color_ramp.interpolation='CONSTANT'; return n.outputs[0]
    def facade(cs,board=0,win=None,brick=0,dirt=.5,lit=.3):
        """win=(bay,storey,half width,low,high): painted windows, only for houses that are far away"""
        def f(t):
            u,v,i=ident(t); o=rnd(t); r=wn(t,i,t.M('MULTIPLY',o,997)); p=pos(t); big=t.noise(p,.45,6,.7); st=t.noise(t.add('ShaderNodeCombineXYZ',{0:t.M('MULTIPLY',u,1.3),1:t.M('MULTIPLY',v,.12),2:i}),1.,5,.65)
            c=pal(t,r,cs); c=t.mix(t.M('MULTIPLY',t.ss(big,.42,.72),dirt),c,(.13,.105,.08)); c=t.mix(t.M('MULTIPLY',t.ss(st,.52,.78),dirt),c,(.09,.075,.06)); h=big
            if board: pl=t.ss(t.M('FRACT',t.M('DIVIDE',v,.22)),0,.22); c=t.mix(t.M('MULTIPLY',t.M('SUBTRACT',1,pl),.6),c,(.03,.022,.016)); c=t.mix(t.M('MULTIPLY',wn(t,t.M('FLOOR',t.M('DIVIDE',v,.22)),i,o),.3),c,(.10,.08,.065)); h=pl
            if brick: bk=t.M('LESS_THAN',t.M('FRACT',t.M('DIVIDE',v,1.15)),.36); c=t.mix(t.M('MULTIPLY',bk,t.ss(big,.35,.5)),c,(.30,.135,.085))
            d={}
            if win:
                bay,sto,hw,lo,hi=win; fx=t.M('ABSOLUTE',t.M('SUBTRACT',t.M('FRACT',t.M('DIVIDE',u,bay)),.5)); fy=t.M('FRACT',t.M('DIVIDE',v,sto)); w=t.M('MULTIPLY',t.M('LESS_THAN',fx,hw),t.M('MULTIPLY',t.M('GREATER_THAN',fy,lo),t.M('LESS_THAN',fy,hi)))
                k=wn(t,t.M('FLOOR',t.M('DIVIDE',u,bay)),t.M('ADD',t.M('FLOOR',t.M('DIVIDE',v,sto)),t.M('MULTIPLY',i,31)),t.M('MULTIPLY',o,99)); on=t.M('MULTIPLY',t.M('MULTIPLY',w,t.M('GREATER_THAN',k,1-lit)),t.scn('lights')); c=t.mix(w,c,(.03,.034,.042)); k2=t.M('FRACT',t.M('MULTIPLY',k,37))
                d=dict(em=t.ramp(k2,[(0,(1,.36,.08)),(.55,(1,.56,.22)),(.85,(1,.80,.55)),(1,(.7,.85,1))]).outputs[0],ems=t.M('MULTIPLY',on,t.M('MULTIPLY',t.M('ADD',.25,k2),t.M('ADD',.34,t.M('MULTIPLY',1.5,t.ss(dist(t),900,5000))))))
            return bsdf(t,c,.88,h=h,bs=.5,bd=.05,spec=.2,**d)
        return f
    BYZ=[(.50,.42,.31),(.42,.33,.23),(.36,.20,.13),(.55,.48,.38),(.45,.30,.19),(.33,.24,.165),(.52,.38,.25),(.40,.36,.30)]
    OTT=[(.115,.070,.045),(.27,.205,.15),(.40,.27,.115),(.30,.075,.045),(.46,.41,.32),(.17,.12,.09),(.165,.205,.20),(.47,.34,.20),(.20,.15,.12),(.36,.15,.09),(.24,.27,.21),(.14,.10,.075)]
    MOD=[(.48,.42,.34),(.46,.30,.19),(.36,.34,.31),(.50,.38,.22),(.38,.19,.135),(.54,.51,.46),(.30,.26,.22),(.44,.26,.22),(.35,.38,.37),(.50,.43,.29)]; MDF=[tuple(k*.42 for k in c) for c in MOD]
    mat('bzw',facade(BYZ,brick=1),chrono=False); mat('bzf',facade(BYZ,win=(2.7,3.2,.14,.35,.75),brick=1),chrono=False)
    mat('otw',facade(OTT,board=1,dirt=.55),chrono=False); mat('otf',facade(OTT,win=(1.5,2.9,.24,.25,.80),dirt=.5),chrono=False)
    mat('mdw',facade(MOD,dirt=.35),chrono=False); mat('mdf',facade(MDF,win=(2.6,3.05,.24,.30,.78),dirt=.35,lit=.12),chrono=False)
    mat('twr',facade([(.30,.36,.42),(.42,.45,.48),(.22,.28,.35),(.50,.50,.48)],win=(3.,3.7,.42,.2,.85),dirt=.1,lit=.45),chrono=True)
    def pane(lit):
        def f(t):
            u,v,i=ident(t); o=rnd(t); k=wn(t,i,t.M('MULTIPLY',o,991),5); k2=t.M('FRACT',t.M('MULTIPLY',k,53)); on=t.M('MULTIPLY',t.M('GREATER_THAN',k,1-lit),t.scn('lights')); cur=t.M('ADD',.55,t.M('MULTIPLY',.45,t.M('SINE',t.M('MULTIPLY',u,t.M('ADD',9,t.M('MULTIPLY',k2,20))))))
            return bsdf(t,t.mix(t.M('GREATER_THAN',k2,.72),(.022,.027,.034),(.24,.20,.15)),.18,em=t.ramp(k2,[(0,(1,.34,.07)),(.5,(1,.52,.19)),(.93,(1,.62,.28)),(1,(.75,.88,1))]).outputs[0],ems=t.M('MULTIPLY',on,t.M('MULTIPLY',t.M('ADD',.05,t.M('MULTIPLY',k2,.24)),t.M('ADD',.45,t.M('MULTIPLY',cur,.6)))),spec=.6)
        return f
    mat('pane',pane(.42),chrono=False); mat('panel_',pane(.75),chrono=True)      # houses, and public buildings that keep the light on
    mat('frame',lambda t:bsdf(t,t.mix(t.M('FRACT',t.M('MULTIPLY',rnd(t),6.1)),(.52,.47,.38),(.66,.64,.60)),.8),chrono=False)
    mat('shutter',lambda t:bsdf(t,t.ramp(t.M('FRACT',t.M('MULTIPLY',rnd(t),9.7)),[(0,(.10,.065,.04)),(.35,(.07,.12,.08)),(.6,(.20,.13,.08)),(.85,(.09,.12,.15))]),.85),chrono=False)
    def laundry(t):
        u,v,i=ident(t); return bsdf(t,t.ramp(wn(t,i,rnd(t)),[(0,(.70,.67,.60)),(.45,(.62,.60,.56)),(.6,(.42,.09,.06)),(.75,(.10,.16,.30)),(.9,(.55,.40,.14))]),.95)
    mat('laundry',laundry,chrono=False)
    def rtile(t):
        u,v,i=ident(t); o=rnd(t); r1=wn(t,i,t.M('MULTIPLY',o,611),2); r2=wn(t,i,t.M('MULTIPLY',o,317),7); p=pos(t); n=t.noise(p,.55,6,.7); cell=wn(t,t.M('FLOOR',t.M('DIVIDE',u,.30)),t.M('FLOOR',t.M('DIVIDE',v,.42)),o); w=t.M('SINE',t.M('MULTIPLY',u,20.9)); lap=t.ss(t.M('FRACT',t.M('DIVIDE',v,.42)),0,.3)
        c=t.ramp(r1,[(0,(.20,.085,.05)),(.16,(.30,.13,.07)),(.34,(.155,.10,.075)),(.50,(.36,.17,.09)),(.64,(.245,.165,.11)),(.78,(.40,.20,.115)),(.90,(.18,.145,.12)),(1.,(.29,.105,.06))]).outputs[0]; c=t.mix(t.M('MULTIPLY',cell,.42),c,t.mix(r2,(.42,.26,.16),(.11,.075,.055))); c=t.mix(t.M('MULTIPLY',t.ss(n,.47,.68),t.M('MULTIPLY',r2,.8)),c,(.115,.105,.065)); c=t.mix(t.M('MULTIPLY',t.M('SUBTRACT',1,t.ss(w,-1,.1)),.55),c,(.05,.03,.022))
        return bsdf(t,c,.9,h=t.M('ADD',w,t.M('MULTIPLY',lap,.6)),bs=.55,bd=.07,spec=.15)
    mat('tile2',rtile,chrono=False)
    mat('slab',lambda t:bsdf(t,t.mix(wn(t,ident(t)[2],rnd(t)),(.17,.155,.14),(.34,.315,.285)),.9),chrono=False)
    mat('framo',lambda t:bsdf(t,t.ramp(t.M('FRACT',t.M('MULTIPLY',rnd(t),6.1)),[(0,(.50,.45,.36)),(.45,(.27,.19,.12)),(.75,(.40,.33,.24)),(1,(.13,.09,.06))]),.8),chrono=False)
    mat('palw',lambda t:bsdf(t,t.mix(t.ss(t.noise(pos(t),.14,6,.7),.38,.66),(.47,.41,.32),(.27,.23,.18)),.9,em=(1,.58,.26),ems=t.M('MULTIPLY',t.scn('lights'),t.M('MULTIPLY',.26,t.ss(t.noise(pos(t),.045,3),.40,.60)))))
    mat('bronze',lambda t:bsdf(t,(.20,.16,.09),.45,.8)); mat('porph',lambda t:bsdf(t,t.mix(t.ss(t.M('FRACT',t.M('DIVIDE',sep(t,uv(t))[1],3.4)),.86,.9),(.20,.055,.05),(.10,.08,.06)),.5))
    mat('foam',lambda t:(lambda u,v:t.add('ShaderNodeMixShader',{0:t.M('MULTIPLY',t.M('MULTIPLY',t.ss(t.noise(pos(t),.35,6,.72),.36,.62),t.M('SUBTRACT',1,t.ss(u,0,1))),t.M('MULTIPLY',t.ss(v,0,.35),t.M('SUBTRACT',1,t.ss(v,.65,1)))),1:t.add('ShaderNodeBsdfTransparent'),2:bsdf(t,(.62,.68,.70),.9)}))(*sep(t,uv(t))[:2]),chrono=False,haze=False)
    def water(t):
        p=pos(t); T=t.scn('T'); d=dist(t); far=t.ss(d,150,3500); q=t.add('ShaderNodeVectorMath',{0:p,1:t.add('ShaderNodeCombineXYZ',{0:t.M('MULTIPLY',T,-1.6),1:t.M('MULTIPLY',T,-1.1),2:t.M('MULTIPLY',T,.5)})},operation='ADD').outputs[0]
        q2=t.vmul(q,(1.0,.42,1)); sw=t.noise(q2,.030,5,.60); ch=t.noise(q2,.16,5,.62); rp=t.noise(q,.9,3,.6); h=t.M('ADD',t.M('ADD',t.M('MULTIPLY',sw,1.7),t.M('MULTIPLY',ch,.62)),t.M('MULTIPLY',rp,.10))
        cur=t.noise(t.vmul(p,(1.,.35,1)),.0024,6,.62); slick=t.ss(cur,.44,.60)      # currents and wind lanes
        cap=t.M('MULTIPLY',t.ss(t.M('ADD',ch,t.M('MULTIPLY',rp,.25)),.79,.87),t.M('MULTIPLY',slick,.55)); c=t.mix(slick,(.008,.060,.100),(.014,.100,.135)); c=t.mix(cap,c,(.55,.62,.64))
        cr=t.M('ADD',t.M('MULTIPLY',ch,.7),t.M('MULTIPLY',sw,.3)); c=t.mix(t.ss(cr,.36,.66),t.vmul(c,(.55,.60,.68)),t.vmul(c,(1.6,1.45,1.3))); rg_=t.M('ADD',t.M('ADD',.07,t.M('MULTIPLY',slick,.09)),t.M('MULTIPLY',far,.17)); nb=t.add('ShaderNodeBump',{'Strength':.62,'Distance':2.1,'Height':h}).outputs[0]; fr=t.M('MINIMUM',t.add('ShaderNodeFresnel',{0:1.33,1:nb}).outputs[0],t.M('ADD',.20,t.M('MULTIPLY',.38,t.ss(T,63.2,65.6)))); t.last=t.add('ShaderNodeMixShader',{0:fr,1:bsdf(t,c,.9,spec=0.),2:t.add('ShaderNodeBsdfGlossy',{0:(.95,.97,1.),1:rg_,'Normal':nb})}); return t.last
    mat('water',water,chrono=False)
    mat('leaf2',lambda t:bsdf(t,t.mix(t.M('MULTIPLY',t.noise(pos(t),.11,3,.6),1.0),(.030,.052,.014),(.115,.125,.035)),.8),chrono=False); mat('leafd',lambda t:bsdf(t,t.mix(rnd(t),(.020,.036,.016),(.040,.058,.022)),.8),chrono=False); mat('leafg',lambda t:bsdf(t,t.mix(rnd(t),(.17,.155,.035),(.10,.125,.035)),.75),chrono=False)
    mat('lawn',lambda t:bsdf(t,t.mix(t.noise(pos(t),.7,7,.7),(.050,.115,.022),(.125,.195,.050)),.95,h=t.noise(pos(t),5,4,.7),bs=.6,bd=.08,spec=.15))
    mat('flower',lambda t:(lambda v:bsdf(t,t.ramp(v,[(0,(.035,.085,.02)),(.36,(.50,.035,.03)),(.55,(.62,.36,.03)),(.72,(.55,.10,.22)),(.88,(.60,.56,.50))]),.9))(t.add('ShaderNodeTexVoronoi',{'Vector':pos(t),'Scale':2.6}).outputs[1]))
    def pave(t):
        p=pos(t); u,v,_=sep(t,p); g=t.M('MINIMUM',t.ss(t.M('PINGPONG',u,1.2),0,.05),t.ss(t.M('PINGPONG',v,.6),0,.04)); k=wn(t,t.M('FLOOR',t.M('DIVIDE',u,2.4)),t.M('FLOOR',t.M('DIVIDE',v,1.2))); n=t.noise(p,.25,7,.7); c=t.mix(k,(.36,.335,.30),(.47,.44,.395)); c=t.mix(t.M('MULTIPLY',t.ss(n,.45,.7),.45),c,(.22,.20,.175)); return bsdf(t,t.mix(g,(.15,.14,.12),c),.8,spec=.3,em=(1,.56,.24),ems=t.M('MULTIPLY',t.scn('lights'),t.M('ADD',.012,t.M('MULTIPLY',.17,t.ss(t.noise(p,.075,2,.4),.46,.70)))))
    mat('plaza',pave); mat('asph',lambda t:bsdf(t,t.mix(t.noise(pos(t),.4,7,.7),(.040,.040,.042),(.085,.083,.080)),.7,em=(1,.50,.18),ems=t.M('MULTIPLY',t.scn('lights'),t.M('MULTIPLY',.035,t.ss(t.noise(pos(t),.045,2,.5),.35,.65)))))
    mat('bulb',lambda t:t.add('ShaderNodeEmission',{0:(1,.60,.27),1:t.M('MULTIPLY',t.scn('lights'),t.M('ADD',5,t.M('MULTIPLY',14,t.ss(dist(t),300,4000))))}),chrono=True,haze=False); mat('redl',lambda t:t.add('ShaderNodeEmission',{0:(1,.05,.03),1:t.M('MULTIPLY',t.scn('lights'),12)}),chrono=True,haze=False)
    mat('violet',lambda t:bsdf(t,(.55,.55,.56),.5,em=(.42,.16,1.),ems=t.M('MULTIPLY',t.scn('lights'),.9)),chrono=True); mat('washed',lambda t:bsdf(t,(.60,.55,.46),.8,em=(1,.62,.30),ems=t.M('MULTIPLY',t.scn('lights'),t.M('ADD',.05,t.M('MULTIPLY',.16,t.ss(t.noise(pos(t),.10,3),.35,.6))))),chrono=False)
    mat('whull',lambda t:bsdf(t,(.72,.72,.70),.4,em=(1,.80,.55),ems=t.M('MULTIPLY',t.scn('lights'),.12)))
    mat('jean',lambda t:bsdf(t,t.ramp(t.M('FRACT',t.M('MULTIPLY',rnd(t),8.3)),[(0,(.035,.055,.11)),(.4,(.03,.03,.033)),(.65,(.23,.19,.14)),(1,(.10,.13,.19))]),.9),chrono=False)
    mat('tramr',lambda t:bsdf(t,(.50,.045,.04),.35),chrono=False); mat('car',lambda t:bsdf(t,t.ramp(rnd(t),[(0,(.6,.6,.6)),(.3,(.05,.05,.06)),(.55,(.62,.42,.03)),(.75,(.30,.31,.33)),(.9,(.35,.03,.03))]),.3),chrono=False)
# ---------------------------------------------------------------- parts
def tag(b,i0,k):
    for i in range(i0,len(b.v)): b.uv[i]=(b.uv[i][0]+1000*k,b.uv[i][1])
class Wn:      # window numbering per asset
    n=0
def win(b,mp,u,z,w,h,style):
    """style: o ottoman sash with shutters, b byzantine shutter, m modern, a arched"""
    Q=lambda x0,x1,z0,z1,d,m,uvs=None:b.q([mp(x0,z0,d),mp(x1,z0,d),mp(x1,z1,d),mp(x0,z1,d)],uvs or [(0,0),(x1-x0,0),(x1-x0,z1-z0),(0,z1-z0)],m)
    fr='frame' if style=='m' else 'framo'; Wn.n+=1; e=.10 if style!='m' else .07; Q(u-w/2-e,u+w/2+e,z-e,z+h+e,.035,fr); i0=len(b.v); Q(u-w/2,u+w/2,z,z+h,.05,'pane'); tag(b,i0,Wn.n)
    Q(u-.03,u+.03,z,z+h,.07,fr)
    if style=='o':
        Q(u-w/2,u+w/2,z+h*.55,z+h*.55+.05,.07,fr)
        if R.random()<.6:
            for s in(-1,1): x=u+s*(w/2+.06+w*.22); Q(x-w*.22,x+w*.22,z-.04,z+h+.04,.10,'shutter')
        elif R.random()<.5: Q(u-w/2,u+w/2,z,z+h*.55,.10,'shutter')     # lattice in front of the lower sash
    if style=='b' and R.random()<.7: s=R.choice((-1,1)); x=u+s*w*.75; Q(x-w*.25,x+w*.25,z,z+h,.09,'shutter')
    p=mp(u,z-.14,.10); q=mp(u,z,.10); r=mp(u+1,z,.10); a=math.atan2(r[1]-q[1],r[0]-q[0]); b.box((p[0],p[1],p[2]),(w+.34,.24,.10),fr,a)
def block(b,x0,x1,y0,y1,z0,nf,fh,m,style,wn_=(1.0,1.55),gap=1.75,sides='fbrl',base=5,p=.94):
    """a storeyed body with windows on every side; the front looks to -y"""
    i0=len(b.v); b.box(((x0+x1)/2,(y0+y1)/2,z0-base),(x1-x0,y1-y0,nf*fh+base),m); 
    for s,p0,p1 in(('f',(x0,y0),(x1,y0)),('r',(x1,y0),(x1,y1)),('b',(x1,y1),(x0,y1)),('l',(x0,y1),(x0,y0))):
        if s not in sides: continue
        mp,L=straight(p0,p1); n=int((L-.5)/gap)
        for k in range(nf):
            for i in range(n):
                if R.random()<p: win(b,mp,L*(i+.5)/n,z0+k*fh+(.85 if style!='b' else 1.2),wn_[0],wn_[1],style)
def hiproof(b,x0,x1,y0,y1,z,rh,ov=.7,m='tile2',ridge=.4):
    w,d=x1-x0,y1-y0; c=((x0+x1)/2,(y0+y1)/2,z); b.box((c[0],c[1],z-.16),(w+2*ov,d+2*ov,.16),'htrim')
    if w>=d: b.hip(c,(w+.1,d+.1,rh),m,0,ov,ridge)
    else: b.hip(c,(d+.1,w+.1,rh),m,pi/2,ov,ridge)
def chim(b,x,y,z,h,m='hmas'): b.box((x,y,z),(.7,.6,h),m); b.box((x,y,z+h),(.95,.85,.16),m); b.box((x,y,z+h+.16),(.5,.4,.28),m)
def line(b,x0,y0,x1,y1,z):
    """washing on a line"""
    L=math.hypot(x1-x0,y1-y0); a=math.atan2(y1-y0,x1-x0); b.box(((x0+x1)/2,(y0+y1)/2,z),(L,.03,.03),'frame',a); s=.4
    while s<L-1: w=R.uniform(.5,1.1); h=R.uniform(.6,1.3); f=lambda q:(x0+(x1-x0)*q/L,y0+(y1-y0)*q/L); Wn.n+=1; i0=len(b.v); b.q([(*f(s),z),(*f(s+w),z),(*f(s+w),z-h),(*f(s),z-h)],[(0,0)]*4,'laundry'); tag(b,i0,Wn.n); s+=w+R.uniform(.05,.5)
def dome(b,x,y,z,r,sq=.8,m='lead',n=24,fin=True):
    b.rev((x,y,z),[(r*1.04,-.3),(r*1.04,.05)]+[(r*math.cos(q),.05+r*sq*math.sin(q)) for q in np.linspace(0,pi/2-.01,9)],m,n)
    if fin: s=max(.35,r/9); b.rev((x,y,z+r*sq),[(.16*s,0),(.42*s,.45*s),(.12*s,.9*s),(.30*s,1.3*s),(.08*s,1.7*s),(.02,2.8*s)],'gold',6)
def drum(b,x,y,z,r,h,n,m,a0=0,a1=2*pi,w=.42,glass='panel_',mt2=None):
    b.rev((x,y,z),[(r,0),(r,h),(r*1.03,h+.05),(r*1.03,h+.35)],m,max(12,n),a0,a1,smooth=False)
    for i in range(n):
        a=a0+(a1-a0)*(i+.5)/n; W=r*(a1-a0)/n; Wn.n+=1; i0=len(b.v); b.box((x+(r-.02)*math.cos(a),y+(r-.02)*math.sin(a),z+h*.2),(.14,W*w,h*.6),glass,a); tag(b,i0,Wn.n)
        e=a+(a1-a0)/n/2; b.box((x+(r+.12)*math.cos(e),y+(r+.12)*math.sin(e),z),(.5,W*.28,h),mt2 or m,e)
def shell(b,x,y,z,dx,dy,h,rows,m,rz=0,gap=4.2,ww=1.4,wh=2.2,top='lead',glass='panel_',cor=True):
    """masonry block with real arched openings"""
    cr,sr=math.cos(rz),math.sin(rz); c=[(x+a*cr-e*sr,y+a*sr+e*cr) for a,e in((-dx/2,-dy/2),(dx/2,-dy/2),(dx/2,dy/2),(-dx/2,dy/2))]
    for p0,p1 in zip(c,c[1:]+c[:1]):
        mp,L=straight(p0,p1); n=max(1,int(L/gap)); b.panel(mp,0,L,z,z+h,-.5,0,[(L*(i+.5)/n,z+q,ww,wh,1) for i in range(n) for q in rows],(m,m,m),caps=False,du=12,dz=12,glass=None)
        for i in range(n):
            for q in rows: Wn.n+=1; i0=len(b.v); u=L*(i+.5)/n; b.q([mp(u-ww/2,z+q,-.4),mp(u+ww/2,z+q,-.4),mp(u+ww/2,z+q+wh+ww/2,-.4),mp(u-ww/2,z+q+wh+ww/2,-.4)],[(0,0),(ww,0),(ww,wh),(0,wh)],glass); tag(b,i0,Wn.n)
        if cor: cornice(b,p0,p1,z+h-.2,.4)
    if top: b.q([(p[0],p[1],z+h+.05) for p in c],[(0,0),(dx,0),(dx,dy),(0,dy)],top)
def stoa(b,p0,p1,d=5,h=5.2,m='white',back='wall',roof='tile',step=2.8,wall=True):
    """colonnade from p0 to p1, open to the right, with a lean-to roof"""
    mp,L=straight(p0,p1); n=max(1,int(L/step)); a=math.atan2(p1[1]-p0[1],p1[0]-p0[0])
    z=[gz(*mp(L*q,0,0)[:2]) for q in(0,.5,1)]; z0=min(z)
    for i in range(n+1): x,y,_=mp(L*i/n,0,-.4); b.rev((x,y,z0),[(.42,0),(.34,.35),(.29,h-.7),(.46,h-.2),(.46,h)],m,7)
    for u0,u1,k0,k1,za,zb,mm in((0,L,-.05,-.75,h,h+.7,m),):
        b.q([mp(u0,z0+za,k0),mp(u1,z0+za,k0),mp(u1,z0+zb,k0),mp(u0,z0+zb,k0)],[(0,0),(L,0),(L,.7),(0,.7)],mm); b.q([mp(u0,z0+za,k1),mp(u1,z0+za,k1),mp(u1,z0+za,k0),mp(u0,z0+za,k0)],[(0,0),(L,0),(L,.7),(0,.7)],mm)
    b.q([mp(-.4,z0+h+.65,.35),mp(L+.4,z0+h+.65,.35),mp(L+.4,z0+h+2.5,-d-.3),mp(-.4,z0+h+2.5,-d-.3)],[(0,0),(L,0),(L,d),(0,d)],roof)
    if wall: x,y,_=mp(L/2,0,-d-.3); b.box((x,y,z0-3),(L,.6,h+5.3),back,a)
# ---------------------------------------------------------------- house types
def tree(kind):
    b=MB(); leaf={'court':'leaf','plane':'leaf2','oak':'leaf','cyp':'leafd','pine':'leafd','gold':'leafg'}[kind]; H=R.uniform(5,6.2) if kind=='court' else R.uniform(14,18) if kind in('plane','gold') else R.uniform(12,16) if kind in('cyp','pine') else R.uniform(9.5,12)
    b.box((0,0,-1),(.035*H+.1,.035*H+.1,H*.55),'wood',rz=R.random(),taper=.55); P=[]
    if kind=='cyp': P=[(0,0,H*.55,None)]
    elif kind=='pine': P=[(R.gauss(0,1.5),R.gauss(0,1.5),H*R.uniform(.80,.92),2.1) for _ in range(7)]
    else:
        for _ in range(5): a=R.uniform(0,2*pi); b.box((math.cos(a)*.9,math.sin(a)*.9,H*.42),(.22,.22,H*.3),'wood',a)
        P=[(0,0,H*.62,H*.27)]
        for _ in range(17): a,e=R.uniform(0,2*pi),R.uniform(-.55,1.); q=H*.255*math.sqrt(1-.75*e*e); P.append((q*math.cos(a),q*math.sin(a),H*(.60+.29*e),R.uniform(.12,.185)*H))
    for x,y,z,r in P:
        for _ in range(1500 if kind=='cyp' else 640):
            v=Vector([R.gauss(0,1) for _ in range(3)]).normalized()*(R.random()**.22)
            if kind=='cyp': k=1.35*(1-.80*max(0,v.z))*(1-.25*max(0,-v.z)); p=Vector((v.x*k,v.y*k,z+v.z*H*.47))
            else: p=Vector((x+v.x*r,y+v.y*r,z+v.z*r*(.42 if kind=='pine' else .75)))
            a=Vector([R.gauss(0,1) for _ in range(3)]).normalized()*(R.uniform(.12,.27) if kind=='cyp' else R.uniform(.07,.14) if kind=='court' else R.uniform(.17,.36)); c=a.orthogonal().normalized()*a.length*.8; b.q([p-a,p-c,p+a,p+c],[(0,0)]*4,leaf)
    return b
def grove(k):
    b=MB()
    for _ in range(26):
        x,y=R.uniform(-32,32),R.uniform(-32,32); H=R.uniform(7,14); cy=R.random()<.16; m='leafd' if cy or R.random()<.25 else 'leaf2'
        for _ in range(46):
            v=Vector([R.gauss(0,1) for _ in range(3)]).normalized()*(R.random()**.2); p=Vector((x+v.x*(1.4 if cy else H*.36),y+v.y*(1.4 if cy else H*.36),H*(.55+.42*v.z))); a=Vector([R.gauss(0,1) for _ in range(3)]).normalized()*R.uniform(.8,1.5); c=a.orthogonal().normalized()*a.length; b.q([p-a,p-c,p+a,p+c],[(0,0)]*4,m)
    return b
def ott_house(k):
    b=MB(); Wn.n=0; w,d=R.uniform(7,11.5),R.uniform(8,10.5); nf=(2,1,2,3,2,2,3,2,1,2,3,2,2,2)[k%14]; h0=2.9; x0,x1,y0,y1=-w/2,w/2,-d/2,d/2; o=.75
    block(b,x0,x1,y0,y1,0,1,h0,'hmas','b',(.7,.9),2.6,p=.5); mp,_=straight((x0,y0),(x1,y0)); u=w*R.choice((.3,.7)); b.q([mp(u-.75,-.4,.06),mp(u+.75,-.4,.06),mp(u+.75,2.2,.06),mp(u-.75,2.2,.06)],[(0,0)]*4,'shutter'); b.box((x0+u,y0-.35,2.25),(2.1,.9,.12),'tile2'); b.box((x0+u,y0-.5,-.6),(1.9,.9,.45),'hmas')
    if nf>1:
        fh=2.85; Y0=y0-o; block(b,x0-.1,x1+.1,Y0,y1,h0,nf-1,fh,'otw','o',(.88,1.6),1.45,base=0); b.box((0,(Y0+y1)/2,h0-.13),(w+.5,y1-Y0+.3,.2),'htrim')
        for q in range(5): x=x0+.4+q*(w-.8)/4; [b.box((x,y0-j*.24,h0-.95+j*.27),(.14,.26,.72-j*.18),'htrim') for j in range(3)]
        if nf==3: b.box((0,(Y0+y1)/2,h0+fh-.08),(w+.42,y1-Y0+.22,.16),'htrim')
        for bx in {0:[0],2:[-w*.26,w*.26],3:[0],4:[w*.24],5:[0],7:[-w*.22],9:[0],10:[-w*.25,w*.25],12:[w*.2]}.get(k,[]):        # bay windows
            bw=w*(.40 if bx==0 else .28); n2=nf-1; block(b,bx-bw/2,bx+bw/2,Y0-1.15,Y0,h0+.12,n2,fh-.05,'otw','o',(.80,1.6),1.12,sides='frl',base=0); b.box((bx,Y0-.55,h0-.02),(bw+.22,1.3,.16),'htrim'); [b.box((bx+s*bw*.42,Y0-.12-j*.3,h0-1.0+j*.3),(.15,.34,.98-j*.3),'htrim') for s in(-1,1) for j in range(3)]
            zt=h0+n2*fh
            if bx==0: b.gable((bx,Y0-.1,zt),(2.9,bw+.2,1.35),'tile2',pi/2,.35,'otw')
            else: hiproof(b,bx-bw/2,bx+bw/2,Y0-1.15,Y0+.4,zt,.6,.35)
        zt=h0+(nf-1)*fh
    else: Y0=y0; zt=h0; fh=0
    rh=R.uniform(1.5,2.3)
    if k%4==2: b.gable((0,(Y0+y1)/2,zt),(w,y1-Y0,rh+.6),'tile2',0,.8,'otw'); b.box((0,(Y0+y1)/2,zt-.16),(w+1.5,y1-Y0+1.5,.16),'htrim')
    else: hiproof(b,x0,x1,Y0,y1,zt,rh,.95)
    for _ in range(9): s=R.uniform(-.45,.45); b.box((w*s,Y0-.55,zt-.30),(.10,.75,.13),'htrim')
    if k in(4,11): block(b,-1.8,1.8,-1.5,1.7,zt+.7,1,2.4,'otw','o',(.8,1.3),1.15,base=.6); hiproof(b,-1.8,1.8,-1.5,1.7,zt+3.1,.9,.55)        # lookout room
    for _ in range(1+k%3): x,y=R.uniform(-.34,.34)*w,R.uniform(.02,.3)*d; chim(b,x,y,zt+.2,rh+1.2)
    e=x1+R.uniform(3,4.5) if k%2 else x0-R.uniform(3,4.5); s=1 if k%2 else -1          # yard at the back: walls, shed, laundry, woodpile
    b.box((0,y1+6,-3),(w,.35,5),'hmas'); [b.box((q*w/2,y1+3,-3),(.35,6,5),'hmas') for q in(-1,1)]; [b.box((q,y1+6,2),(w*.52,.6,.16),'tile2') for q in(-w*.25,w*.25)]
    b.box((s*w*.28,y1+1.5,-2),(w*.36,2.6,4.4),'otw'); b.gable((s*w*.28,y1+1.5,2.4),(w*.36,2.6,.8),'tile2',0,.3,'otw')
    if k%3!=1: line(b,-s*w*.45,y1+.4,-s*w*.1,y1+5.6,2.6)
    if k%4==0: b.box((-s*w*.3,y1+1.0,-.4),(2.2,.8,1.1),'wood')
    return b,(w,d,zt+rh)
def byz_house(k):
    b=MB(); Wn.n=0; w,d=R.uniform(8,13),R.uniform(9,13); nf=(2,3,1,2,2,4,2,3,2,1,3,2)[k%12]; fh=3.2; m='bzw'; x0,x1,y0,y1=-w/2,w/2,-d/2,d/2; z=nf*fh
    if k in(2,8,9):          # house round a court
        w,d=R.uniform(15,18),R.uniform(15,18); x0,x1,y0,y1=-w/2,w/2,-d/2,d/2; t=4.6
        for a,e,c,f,g in((x0,x1,y0,y0+t,nf),(x0,x1,y1-t,y1,nf),(x0,x0+t,y0+t,y1-t,1),(x1-t,x1,y0+t,y1-t,1)):
            i0=len(b.v); block(b,a,e,c,f,0,g,fh,m,'b',(.8,1.3),2.4); L=(e-a,f-c); b.gable(((a+e)/2,(c+f)/2,g*fh),(max(L),min(L),1.5),'tile2',0 if L[0]>=L[1] else pi/2,.5,m)
        b.box((0,0,-.4),(.9,.9,1.1),'stone'); return b,(w,d,z+1.5)
    if k==6:          # church, three aisles, apse, tile roof
        w,d=11,19; b.box((0,0,-5),(w,d,10),m); b.gable((0,0,9.5),(d,6,2.2),'tile2',pi/2,.3,m); shell(b,0,0,5,6,d,4.5,(1.4,),m,0,3,1,1.6,None,'pane'); [b.q([(s*3,-d/2-.3,7.2),(s*3,d/2+.3,7.2),(s*6,d/2+.3,4.9),(s*6,-d/2-.3,4.9)],[(0,0),(d,0),(d,3),(0,3)],'tile2') for s in(-1,1)]; b.rev((0,d/2,-3),[(2.8,0),(2.8,10.5)],m,10,0,pi,smooth=False); b.rev((0,d/2,7.5),[(3.0,0),(.05,1.6)],'tile2',10,0,pi); return b,(w,d,12)
    if k==11:        # small domed cross church
        w,d=13,13; [b.box((0,0,-5),(q,13.1-q*.0-p,12),m) for q,p in((5.4,0),)]; b.box((0,0,-5),(13,5.4,12),m); b.box((0,0,-5),(12.6,12.6,9.5),m); b.gable((0,0,7),(13,5.4,1.6),'tile2',0,.3,m); b.gable((0,0,7),(13,5.4,1.6),'tile2',pi/2,.3,m); drum(b,0,0,7.4,2.7,2.7,8,m,glass='pane'); b.rev((0,0,10.4),[(3.1,0),(2.6,.8),(1.4,1.7),(.05,2.2)],'tile2',16); return b,(w,d,13)
    block(b,x0,x1,y0,y1,0,nf,fh,m,'b',(.85,1.4),2.3); rh=R.uniform(1.8,2.6)
    if k%3==0: b.gable((0,0,z),(d,w,rh),'tile2',pi/2,.6,m)
    elif k%3==1: b.gable((0,0,z),(w,d,rh),'tile2',0,.6,m)
    else: hiproof(b,x0,x1,y0,y1,z,rh,.6)
    if k in(0,1,3,5,7,10):        # portico on the street
        for i in range(5): b.rev((x0+.4+i*(w-.8)/4,y0-2.6,-.6),[(.32,0),(.25,.3),(.22,3.2),(.36,3.5)],'white',7)
        b.box((0,y0-2.6,2.9),(w,.5,.4),'stone'); b.q([(x0-.2,y0-3.1,3.3),(x1+.2,y0-3.1,3.3),(x1+.2,y0,4.3),(x0-.2,y0,4.3)],[(0,0),(w,0),(w,3),(0,3)],'tile2')
    if k in(3,4,7): block(b,x1-4,x1+3.2,y0+3,y1+4,0,max(1,nf-1),fh,m,'b',(.8,1.2),2.6); hiproof(b,x1-4,x1+3.2,y0+3,y1+4,max(1,nf-1)*fh,1.5,.5)
    if k in(1,5): line(b,x0,y0-.7,x1,y0-.7,z-1.2)
    if nf>2: b.box((w*.1,y0-.55,fh*2-.1),(w*.5,1.1,.14),'htrim'); b.box((w*.1,y0-1.05,fh*2),(w*.5,.06,.95),'shutter')
    return b,(w,d,z+rh)
def mod_house(k):
    b=MB(); Wn.n=0; w,d=R.uniform(9,15),R.uniform(10,14); nf=(4,5,3,4,5,4,6,3,4,5,4,3,5,4)[k%14]; fh=3.05; x0,x1,y0,y1=-w/2,w/2,-d/2,d/2; z=.5+nf*fh; m='mdw'; old=k in(2,7,11,3)
    block(b,x0,x1,y0,y1,.5,nf,fh,m,'o' if old else 'm',(1.0,1.75) if old else (1.35,1.5),1.9 if old else 2.3)
    for q in range(1,nf): b.box((0,0,.5+q*fh-.08),(w+.16,d+.16,.14),'frame')
    b.box((0,0,z-.1),(w+.7,d+.7,.28),'slab')
    if old or k%4==1: # upper floors step out over the street
        block(b,x0+w*.2,x1-w*.2,y0-1.1,y0,.5+fh,nf-1,fh,m,'m',(1.2,1.7),1.6,sides='frl',base=0); hiproof(b,x0+w*.2,x1-w*.2,y0-1.1,y0+.3,z,.5,.3)
    else:            # balconies
        for q in range(1,nf):
            for s in(-1,1):
                if R.random()<.7: x=s*w*.25; b.box((x,y0-.6,.5+q*fh-.12),(2.6,1.2,.12),'frame'); b.box((x,y0-1.17,.5+q*fh),(2.6,.05,.95),'shutter' if k%2 else 'frame')
    for x in np.arange(x0+1.2,x1-1,3.4): Wn.n+=1; i0=len(b.v); b.box((x+.6,y0-.04,.2),(2.5,.1,2.4),'panel_'); tag(b,i0,Wn.n); (b.q([(x-.7,y0-.05,2.9),(x+1.9,y0-.05,2.9),(x+1.9,y0-1.5,2.35),(x-.7,y0-1.5,2.35)],[(0,0),(2.6,0),(2.6,1.5),(0,1.5)],'awning') if R.random()<.6 else None)       # shops
    for _ in range(7): x=R.uniform(x0+.5,x1-.5); b.box((x,R.choice((y0-.22,y1+.22)),.5+R.randrange(1,nf)*fh+.3),(.85,.36,.6),'frame')        # air conditioners
    if k in(0,2,5,7,9,11,13): hiproof(b,x0,x1,y0,y1,z+.18,R.uniform(1.8,2.6),.4); [chim(b,R.uniform(-.3,.3)*w,R.uniform(-.3,.3)*d,z+.8,2.0) for _ in range(2)]; zt=z+2.2
    else:
        for (x,y,l,q) in((0,y0+.1,w,0),(0,y1-.1,w,0),(x0+.1,0,d,1),(x1-.1,0,d,1)): b.box((x,y,z+.1),(l,.18,1.0),m,q*pi/2)
        zt=z+3.2
        if k in(1,4,8,12): # hotel roof terrace with lights, umbrellas and a glass room
            block(b,x0+.4,x0+w*.5,y0+d*.35,y1-.4,z+.1,1,2.9,m,'m',(1.7,2.1),2.0,base=0); b.box((x0+.4+(w*.5-.4)/2,(y0+d*.35+y1-.4)/2,z+3.0),(w*.5+.6,d*.65,.2),'frame')
            for i in range(4): x,y=R.uniform(.05,.42)*w,R.uniform(-.4,.4)*d; b.box((x,y,z+.1),(.9,.9,.75),'wood'); b.box((x,y,z+.1),(.06,.06,2.4),'frame'); b.hip((x,y,z+2.4),(2.3,2.3,.55),'awning',0,0,.02)
            for i in range(9): x=x0+.5+i*(w-1)/8; b.box((x,y0+.3,z+2.3),(.12,.12,.12),'bulb'); b.box((x1-.3,y0+.5+i*(d-1)/8,z+2.3),(.12,.12,.12),'bulb')
            b.box((0,y0+.3,z+2.44),(w-.6,.03,.03),'frame'); b.box((x1-.3,0,z+2.44),(.03,d-.6,.03),'frame')
        else: block(b,-1.6,1.8,0,3.4,z+.1,1,2.6,m,'m',(.8,1.),2.2,base=0); [b.box((R.uniform(-.4,.4)*w,R.uniform(-.4,0)*d,z+.2),(1.0,1.9,1.2),'frame') for _ in range(2)]; line(b,x0+.6,y1-1,x1-.6,y1-1,z+2.)
    for _ in range(3): x,y=R.uniform(-.42,.42)*w,R.uniform(-.42,.42)*d; b.rev((x,y,zt-.3),[(.02,0),(.35,.08),(.5,.22)],'frame',8); b.box((x,y,zt-1.6),(.05,.05,1.4),'frame')
    return b,(w,d,zt)
def cluster(era,k):
    """a block of houses for the middle and far distance: each with its own height, colour, roof and angle"""
    b=MB(); m={'byz':'bzf','ott':'otf','mod':'mdf'}[era]; n=0; A=R.uniform(-.15,.15)
    for i in range(4):
        for j in range(4):
            if R.random()<{'byz':.30,'ott':.18,'mod':.08}[era]: continue
            x,y=-24+16*i+R.uniform(-2.5,2.5),-24+16*j+R.uniform(-2.5,2.5); w,d=R.uniform(7.5,13),R.uniform(8,13); h={'byz':R.choice((3.3,6.4,6.4,9.4)),'ott':R.choice((3,5.8,5.8,8.6)),'mod':R.choice((9.4,12.4,12.4,15.5,18.5))}[era]; a=A+R.choice((0,pi/2))+R.gauss(0,.10 if era!='mod' else .04); i0=len(b.v); n+=1
            b.box((x,y,-9),(w,d,h+9),m,a)
            if era=='mod' and R.random()<.33: b.box((x,y,h),(w+.5,d+.5,.7),'slab',a); b.box((x+R.uniform(-2,2),y+R.uniform(-2,2),h+.7),(3.2,3.6,2.4),m,a)
            elif R.random()<.6: b.hip((x,y,h),(w,d,R.uniform(1.6,2.5)),'tile2',a,.6,R.uniform(.1,.5))
            else: b.gable((x,y,h),(w,d,R.uniform(1.8,2.8)),'tile2',a,.5,m)
            if R.random()<.35: w2=w*.6; b.box((x+w*.5*math.cos(a),y+w*.5*math.sin(a),-9),(w2,d*.6,h*.6+9),m,a); b.hip((x+w*.5*math.cos(a),y+w*.5*math.sin(a),h*.6),(w2,d*.6,1.4),'tile2',a,.4)
            tag(b,i0,n)
    if era=='mod':
        for _ in range(3): b.box((R.uniform(-32,32),R.uniform(-32,32),5),(.5,.5,.5),'bulb')
    for _ in range({'byz':6,'ott':10,'mod':7}[era]):
        x,y=R.uniform(-32,32),R.uniform(-32,32); H=R.uniform(6,11)
        for _ in range(26): v=Vector([R.gauss(0,1) for _ in range(3)]).normalized(); p=Vector((x+v.x*H*.3,y+v.y*H*.3,H*(.55+.4*v.z))); a=Vector([R.gauss(0,1) for _ in range(3)]).normalized()*1.3; c=a.orthogonal().normalized()*1.3; b.q([p-a,p-c,p+a,p+c],[(0,0)]*4,'leaf2')
    return b
def mosque(k,big=False,lit=False):
    """domed cube with porch and minarets; big: cascade of half domes round a central dome"""
    b=MB(); Wn.n=0; m='washed' if lit else 'hstone'; g='panel_'
    if not big:
        s=9+k*2; shell(b,0,0,-3,s,s,s*.62+3,(4.2,),m,0,3.4,1.0,1.9); drum(b,0,0,s*.62,s*.43,1.5,8,m); dome(b,0,0,s*.62+1.8,s*.43,.75); 
        for i in(-1,0,1): dome(b,i*s*.32,-s*.5-2.2,s*.36,s*.16,.7,fin=False); b.box((i*s*.32,-s*.5-2.2,s*.30),(s*.33,4.2,s*.06),m)
        for i in range(4): b.rev((-s*.48+i*s*.32,-s*.5-4.0,-.5),[(.28,0),(.22,s*.30)],'frame',7)
        M=[(s*.55,-s*.4,s*2.3,.9)]
    else:
        shell(b,0,0,-5,44,44,17,(7,11),m,0,4.4,1.5,2.4); shell(b,0,0,12,30,30,7,(2,),m,0,4,1.4,2.2)
        for q in range(4): a=q*pi/2; X,Y=9*math.cos(a),9*math.sin(a); drum(b,X,Y,16.5,10.2,2.2,9,m,a-pi/2,a+pi/2); dome(b,X,Y,18.8,10.2,.72,fin=False)
        b.box((0,0,18),(21,21,6.5),m); drum(b,0,0,24.5,11.6,3.2,24,m); dome(b,0,0,27.9,11.6,.82)
        for x in(-1,1):
            for y in(-1,1): dome(b,x*17,y*17,12.2,4.6,.8); drum(b,x*12,y*12,18,2.2,7,8,m); dome(b,x*12,y*12,25.2,2.4,.9)
        shell(b,0,-42,-5,46,38,11,(6,),m,0,4.4,1.6,2.2,None)
        for i in range(8):
            for x,y in((-20.5+i*5.86,-25),(-20.5+i*5.86,-58.5)): dome(b,x,y,6.2,2.8,.7,fin=False)
        for i in range(1,5): [dome(b,x,-25-i*6.7,6.2,2.8,.7,fin=False) for x in(-20.5,20.5)]
        M=[(24,-23,66,1.9),(-24,-23,66,1.9),(24,-61,52,1.7),(-24,-61,52,1.7)]
    for x,y,h,r in M:
        zs=[(r*1.5,-3),(r*1.4,h*.16),(r,h*.22),(r*.97,h*.56),(r*1.55,h*.60),(r*1.55,h*.62),(r*.9,h*.62),(r*.86,h*.78)]; b.rev((x,y,0),zs,m,12,smooth=False); b.rev((x,y,h*.78),[(r*1.02,0),(.05,h*.22)],'leadd',12)
        if big: b.rev((x,y,h*.38),[(r,0),(r*1.6,1.6),(r*1.6,2.8),(r,2.8)],m,12,smooth=False)
        b.rev((x,y,h),[(.22,0),(.05,.6),(.18,1.),(.02,2.2)],'gold',5)
    return b
def han():
    b=MB(); m='hstone'
    for x,y,dx,dy in((0,-16,40,7),(0,16,40,7),(-16.5,0,7,25),(16.5,0,7,25)):
        shell(b,x,y,-4,dx,dy,12,(5.6,9.),m,0,3.6,.9,1.3,cor=False); L=max(dx,dy); n=int(L/4.4)
        for i in range(n): q=-L/2+L*(i+.5)/n; dome(b,x+(q if dx>dy else 0),y+(0 if dx>dy else q),8.1,1.8,.7,fin=False,n=12); b.box((x+(q if dx>dy else 2),y+(2 if dx>dy else q),8),(.6,.6,2.3),'hmas')
    return b
def ell(b,p,q,r0,r1,m,n=9,k=6):
    """rounded limb from p to q"""
    p,q=Vector(p),Vector(q); d=q-p; L=d.length; d.normalize(); u=d.orthogonal().normalized(); v=d.cross(u); R_=[]
    for i in range(k+1):
        f=i/k; e=math.cos(f*pi); c=p+d*(L*f-(r0*(1-f)+r1*f)*e*.8); r=(r0*(1-f)+r1*f)*max(.05,math.sin(f*pi)**.45); R_.append([c+u*(r*math.cos(2*pi*a/n))+v*(r*math.sin(2*pi*a/n)) for a in range(n)])
    for x,y in zip(R_,R_[1:]):
        for a in range(n): b.q([x[a],x[(a+1)%n],y[(a+1)%n],y[a]],[(0,0)]*4,m,True)
def visitor(k):
    """people of today: trousers, jackets, bags"""
    b=MB(); h=R.uniform(.94,1.06); st=(.16,.05,.22,.0,.12,.2,.08)[k%7]; J=('cloth2','cloth','linen','awning','car','cloth','linen')[k%7]
    for e in(-1,1): ell(b,(e*st*.5,e*.10,.88*h),(e*st*.35,e*.10,.46*h),.095,.075,'jean',7,3); ell(b,(e*st*.35,e*.10,.5*h),(e*st*(1. if e>0 else 1.3),e*.10,.06),.075,.05,'jean',7,3); b.box((e*st*1.05+.05,e*.10,0),(.27,.10,.08),'slit')
    b.rev((0,0,.82*h),[(.15,0),(.165,.05),(.155,.25),(.20,.52),(.15,.61),(.06,.66)],J,10,sy=.62)
    for e in(-1,1): ell(b,(0,e*.20,1.38*h),(-e*st*.4,e*.25,1.10*h),.06,.05,J,6,3); ell(b,(-e*st*.4,e*.25,1.12*h),(-e*st*.4+.12,e*.23,.88*h),.048,.04,J if k%2 else 'skin',6,3)
    b.rev((.01,0,1.47*h),[(.05,0),(.055,.05),(.085,.10),(.098,.17),(.095,.23),(.06,.285),(.01,.30)],'skin',9); b.rev((-.015,0,1.60*h),[(.10,-.10 if k%3==0 else 0),(.112,.05),(.112,.11),(.08,.165),(.01,.19)],'hair',9)
    if k%3==1: b.box((-.21,0,1.02*h),(.17,.29,.42),'tramr',taper=.85)
    return b
def horseman(b,x,y,z,s,a):
    """bronze rider with orb and raised hand, plumed crown, horse with one hoof lifted"""
    c,q=math.cos(a),math.sin(a); P=lambda u,v,w:(x+(u*c-v*q)*s,y+(u*q+v*c)*s,z+w*s); E=lambda p0,p1,r0,r1:ell(b,P(*p0),P(*p1),r0*s,r1*s,'bronze')
    E((-1.15,0,1.95),(1.05,0,2.0),.62,.60); E((.95,0,2.2),(1.65,0,3.15),.42,.24); E((1.55,0,3.2),(2.25,0,2.85),.25,.13); E((-1.4,0,2.2),(-1.95,0,.7),.16,.10)
    for v,f in((.3,0),(-.3,1)): E((.95,v,1.7),(1.05+f*.55,v,1.0+f*.35),.23,.13); E((1.05+f*.55,v,1.0+f*.3),(1.0+f*.35,v,.05+f*.55),.12,.10); E((-1.15,v,1.7),(-1.35,v,.95),.28,.14); E((-1.35,v,.95),(-1.15,v,.02),.13,.10)
    E((0,0,2.5),(.02,0,3.75),.36,.42); E((.03,0,4.05),(.05,0,4.35),.23,.21); E((-.1,0,3.7),(-1.0,0,2.3),.42,.55); [E((.1,v,2.55),(.35,v*1.5,1.5),.2,.12) for v in(-.45,.45)]; E((.1,.42,3.6),(.75,.75,3.9),.14,.10); E((.75,.75,3.9),(.95,.8,4.55),.10,.09); E((.1,-.42,3.6),(.75,-.6,3.1),.14,.10); E((.8,-.6,3.3),(.8,-.6,3.42),.2,.2)
    for k in range(7): e=(k-3)*.25; E((.05+.05*abs(e),e*.35,4.5),(.0,e*1.0,5.3-abs(e)*.35),.07,.05)
def big_church():
    b=MB(); Wn.n=0; m='bzw'; shell(b,0,0,-8,34,30,21,(9.5,15),m,0,4.2,1.5,2.3,None,'pane'); shell(b,0,0,13,20,20,6.5,(1.6,),m,0,3.6,1.3,2,None,'pane'); drum(b,0,0,19.5,8.2,3.4,16,m,glass='pane'); b.rev((0,0,22.9),[(8.8,-.1),(8.2,1.2),(6.6,3.2),(4,4.7),(.1,5.4)],'lead',28); b.box((0,0,28),(.12,.12,2.6),'gold'); b.box((0,0,29.4),(.9,.12,.14),'gold',.4)
    for e in(-1,1): [b.q([(-17.4,e*10,17.2),(17.4,e*10,17.2),(17.4,e*15.6,12.9),(-17.4,e*15.6,12.9)],[(0,0),(35,0),(35,7),(0,7)],'tile2')]; [b.q([(e*10,-15.6,17.1),(e*10,15.6,17.1),(e*17.6,15.6,13),(e*17.6,-15.6,13)],[(0,0),(31,0),(31,8),(0,8)],'tile2')]
    b.rev((17,0,-8),[(6.4,0),(6.4,20)],m,14,-pi/2,pi/2,smooth=False); b.rev((17,0,12),[(6.8,0),(5,2),(.1,3.4)],'lead',14,-pi/2,pi/2); c=[(-17,-15),(-17,15),(-42,15),(-42,-15)]
    b.box((-30,0,-8),(27,33,7.6),'stone')
    for x,y,dx,dy in((-42,0,5,34),(-30,-15,24,5),(-30,15,24,5)): b.box((x,y,-6),(dx,dy,10),m); b.gable((x,y,4),(max(dx,dy),min(dx,dy),1.6),'tile2',0 if dx>dy else pi/2,.4,m)
    return b
def horreum():
    b=MB(); m='bzw'
    for i in range(5): y=-32+i*16; b.box((0,y,-8),(46,14,15),m); b.gable((0,y,7),(46,14,4),'tile2',0,.5,m); tag(b,len(b.v)-1,i); [win(b,straight((-23,y-7.05),(23,y-7.05))[0],3+k*5,3,1,1.2,'b') for k in range(9)]
    return b
# ---------------------------------------------------------------- where the landmarks stand
FC=LL(41.0086,28.9711); FT=LL(41.0105,28.9645); PH=LL(41.0128,28.9592); HA=LL(41.0197,28.9497); MESE=[(-96,-112),(-230,-190),(-420,-300),FC,(-900,-470),FT,PH,HA]
HX,HY=LL(41.0063,28.9755); HD=math.radians(123-218)
BIGM=[(41.0162,28.9640,1.25,'suley'),(41.0105,28.9649,.95,'bey'),(41.0197,28.9497,1.1,'fatih'),(41.0170,28.9717,.95,'yeni'),(41.0103,28.9705,.75,'nuru'),(41.0135,28.9551,.8,'sehz'),(41.0269,29.0163,.8,'mihr'),(41.0243,29.0158,.8,'valide'),(41.0291,28.9836,.7,'kilic'),(41.0473,29.0270,.5,'orta')]
SMALLM=[(-273,-350),(-420,-140),(-330,60),(215,-300),(150,-520),(-360,-560),(300,-120),(-560,-240),(-240,-660),(60,-640),(-160,-250),(255,30)]
HANS=[(-330,-250,.35),(-480,-60,.2),(-700,-300,.4),(-640,-150,.3),(-560,-420,.35)]
def segd(x,y,L):
    d=np.full(np.shape(x),1e9)
    for a,b in zip(L,L[1:]): a=np.array(a);e=np.array(b)-a; t=np.clip(((x-a[0])*e[0]+(y-a[1])*e[1])/(e@e),0,1); d=np.minimum(d,np.hypot(x-a[0]-t*e[0],y-a[1]-t*e[1]))
    return d
TRAM=[(-420,-330),(-254,-271),(-178,-140),(-205,-17),(-196,110),(-181,201),(-230,420),(-330,620)]
def excl(x,y,era):
    bx=lambda a,b,c,d:(x>a)&(x<b)&(y>c)&(y<d); m=bx(-106,62,-84,62); u=(x-HX)*math.cos(HD)+(y-HY)*math.sin(HD); v=-(x-HX)*math.sin(HD)+(y-HY)*math.cos(HD); near=lambda px,py,r:(np.hypot(x-px,y-py)<r)
    m|=bx(-26,46,125,185)
    if era=='byz':
        m|=(abs(u)<240)&(abs(v)<62); m|=bx(-108,66,-140,-84)|bx(-8,70,-205,-130)|bx(-184,-106,-165,-66)|bx(76,270,-430,-86)|near(*FC,66)|near(*FT,62)|near(*HA,55); [np.logical_or(m,near(*LL(a,o),38*k),out=m) for a,o,k in BIGC]; [np.logical_or(m,near(px,py,44),out=m) for px,py,_ in HORREA]; m|=segd(x,y,MESE)<19
    else:
        m|=(abs(u)<205)&(abs(v)<47)|bx(-128,24,-496,-374)|bx(12,46,-212,-122)
        for a,o,s,_ in BIGM: m|=near(*LL(a,o),58*s)
        for p in SMALLM: m|=near(*p,17)
        for p in HANS: m|=near(p[0],p[1],28)
        m|=(x>-130-(y-58)*.25)&(y>58)&(y<900)&(sd(np.atleast_1d(x),np.atleast_1d(y),POL[0])>0).reshape(np.shape(x))
    if era=='mod': m|=bx(-148,62,-374,20)|bx(130,235,-262,-146)|(segd(x,y,TRAM)<9)|bx(62,130,20,150)
    return m
def pts(P,z=-.1,t0=-50,t1=999,vel=None): 
    P=np.atleast_2d(np.asarray(P,float)); h=height(P[:,0],P[:,1])[0]; s=P[:,3:6] if P.shape[1]>5 else np.repeat(P[:,3:4],3,1) if P.shape[1]>3 else np.ones((len(P),3)); return np.c_[P[:,0],P[:,1],h+z,P[:,2] if P.shape[1]>2 else P[:,0]*0,s,np.full(len(P),t0)+(rg.random(len(P)) if t0>0 else 0),np.full(len(P),t1)]
# ---------------------------------------------------------------- streets of houses
def W(p,q,A0):
    x=p+60*np.sin(q*.004+1)+40*np.sin(p*.006+2)+10*np.sin(q*.021+p*.004); y=q+60*np.sin(p*.0045)+30*np.sin(q*.008)+9*np.sin(p*.024+1); return x*math.cos(A0)-y*math.sin(A0),x*math.sin(A0)+y*math.cos(A0)
def town(A,era,scatter,t0,t1,rad=1150):
    ty=A[era+'_h']; dm=A[era+'_d']; A0,sp,sq,sw={'byz':(.45,60,46,2.6),'ott':(.32,54,44,2.3),'mod':(.25,62,48,4.2)}[era]; n=int(rad*1.15/sp); P=np.arange(-n,n+1)*sp+rg.uniform(-10,10,2*n+1); n2=int(rad*1.15/sq); Q=np.arange(-n2,n2+1)*sq+rg.uniform(-7,7,2*n2+1); H=[[] for _ in ty]; T=[[] for _ in range(5)]; G=[]; B=[]; LM=[]; ST=[]; MEN=[]; CH=[]
    F=lambda p,q:W(p,q,A0)
    for p0,p1 in zip(P,P[1:]):
        for q0,q1 in zip(Q,Q[1:]):
            x,y=F((p0+p1)/2,(q0+q1)/2); dd=math.hypot(x+20,y+150)
            if math.hypot(x,y)>rad: continue
            a0,a1,c0,c1=p0+sw,p1-sw,q0+sw,q1-sw; lots=rg.random(); gb,cb={'byz':(.10,.20),'ott':(.07,.10),'mod':(.08,.105)}[era]; mx,my=(p0+p1)/2,(q0+q1)/2
            if lots<gb:       # walled garden or orchard
                for _ in range(17): cx,cy=F(rg.uniform(a0+3,a1-3),rg.uniform(c0+3,c1-3)); k=int(rg.choice(5,p=(.25,.25,.15,.10,.25))); q=rg.uniform(.5,1.0); T[k].append((cx,cy,rg.uniform(0,6),q,q,q))
                for f,wd,sd_ in((lambda v:(v,c0),a1-a0,0),(lambda v:(v,c1),a1-a0,0)): 
                    for v in np.arange(a0+5,a1-3,10): cx,cy=F(*f(v)); e=F(*f(v+1)); G.append((cx,cy,math.atan2(e[1]-cy,e[0]-cx),1.02,1,1))
                continue
            if lots<cb:       # a church or a mosque in its yard
                cx,cy=F(mx,my); q=rg.uniform(1.25,1.9)
                if era=='byz': H[6 if rg.random()<.45 else 11].append((cx,cy,rg.normal(-.1,.15)-pi/2,q,q,q)); CH.append((cx,cy))
                else: k_=rg.uniform(.7,1.05); CH.append((cx,cy,rg.normal(.6,.1),k_,k_,k_))
                for _ in range(9): cx,cy=F(*[(rg.uniform(a0+2,a1-2),c0+3),(rg.uniform(a0+2,a1-2),c1-3)][rg.integers(0,2)]); q=rg.uniform(.5,.9); T[int(rg.choice(5,p=(.25,.25,.1,.10,.30)))].append((cx,cy,rg.uniform(0,6),q,q,q))
                continue
            for s0,s1,nx,ny,ends in(((a0,c0),(a1,c0),0,-1,0),((a1,c1),(a0,c1),0,1,0),((a0,c1),(a0,c0),-1,0,12),((a1,c0),(a1,c1),1,0,12)):
                L=math.hypot(s1[0]-s0[0],s1[1]-s0[1]); u=ends
                while u<L-ends-5:
                    k=int(rg.integers(0,len(ty))); w,d,h=dm[k]; sc=rg.uniform(.88,1.12); w2=w*sc; gap=rg.random()<{'byz':.12,'ott':.16,'mod':.05}[era]
                    if gap: w2=rg.uniform(5,12)
                    if u+w2>L-ends+1: w2=L-ends-u; sc=w2/w
                    if w2<5: break
                    f=(u+w2/2)/L; px,py=s0[0]+(s1[0]-s0[0])*f,s0[1]+(s1[1]-s0[1])*f; back=.2 if gap else d*.5+rg.uniform(.7,1.9); cx,cy=F(px-nx*back,py-ny*back); fx,fy=F(px,py); bx_,by=F(px-nx*6,py-ny*6); rz=math.atan2(fy-by,fx-bx_)+pi/2
                    if gap: G.append((cx,cy,rz,w2/10,1,rg.uniform(.85,1.15)))
                    else:
                        H[k].append((cx,cy,rz+rg.normal(0,.03 if era!='mod' else .01),min(1.25,max(.62,sc)),rg.uniform(.9,1.1),rg.uniform(.88,1.16))); ST.append((cx,cy,h))
                    u+=w2+rg.choice((.1,.1,.3,1.8 if era!='mod' else .1))
            for _ in range(int(rg.integers(2,{'byz':6,'ott':8,'mod':6}[era]))): cx,cy=F(rg.uniform(a0+14,a1-14),(c0+c1)/2+rg.normal(0,3)); k=int(rg.choice(5,p=(.28,.27,.27,.10,.08))); s=rg.uniform(.45,.95); T[k].append((cx,cy,rg.uniform(0,6),s,s,s*rg.uniform(.85,1.15)))
            for _ in range(5): cx,cy=F(rg.uniform(a0+12,a1-12),rg.uniform(c0+12,c1-12)); s=rg.uniform(.6,1.5); B.append((cx,cy,rg.uniform(0,6),s,s,s*.8))
            if era=='mod' or dd<420:
                for _ in range(3 if era=='mod' else 9): q=rg.uniform(p0,p1); cx,cy=F(q,q0+rg.uniform(-1.6,1.6)); MEN.append((cx,cy,rg.uniform(0,6),1.,1.,1.)); q=rg.uniform(q0,q1); cx,cy=F(p0+rg.uniform(-1.6,1.6),q); MEN.append((cx,cy,rg.uniform(0,6),1.,1.,1.))
            for q in(.2,.7): cx,cy=F(lerp(p0,p1,q),q0+sw-.5); LM.append((cx,cy,0,1,1,1)); cx,cy=F(p0+sw-.5,lerp(q0,q1,q)); LM.append((cx,cy,0,1,1,1))
    def go(name,ob,L,dz=-.3,cut=1e9):
        if not len(L): return 0
        L=np.array(L,float); h,D=height(L[:,0],L[:,1]); k=(D[0]>16)&~excl(L[:,0],L[:,1],era)&(np.hypot(L[:,0]+20,L[:,1]+150)<cut); L,h=L[k],h[k]; m=len(L); j=np.clip(np.hypot(L[:,0],L[:,1])/2500,0,1)*1.2+rg.random(m)*1.0; scatter(name,ob,np.c_[L[:,0],L[:,1],h+dz,L[:,2:6],t0+j if t0>0 else np.full(m,-50),t1+j*.6]); return m
    m=sum(go(f'{era}_h{k}_',ty[k],H[k]) for k in range(len(ty)))
    if era!='mod': go(era+'gw',A['gwall'],G)
    for k,o in enumerate((A['tree'][0],A['tree'][1],A['tree'][2],A['tree'][3],A['cyp'][0])): go(f'{era}gt{k}_',o,T[k],-.1)
    go(era+'gb',A['bush'],B,-.1,600); MEN=np.array(MEN)
    if len(MEN): q=rg.integers(0,7,len(MEN)); [go(f'{era}mn{k}_',A[{'byz':'byzman','ott':'man','mod':'mod_p'}[era]][k],MEN[q==k],.15,430) for k in range(7)]
    if era=='mod': go('slamps',A['slamp'],LM,-.1,900); LM=np.array(LM); q=LM[rg.random(len(LM))<.45]; q[:,2]=A0+rg.integers(0,2,len(q))*pi/2; go('cars',A['car'],q,.15,700)
    if era=='ott': go('mosqt',A['mosq'][0],CH,-.1)
    if era=='mod':
        q=LM[rg.random(len(LM))<.8].copy(); q[:,2]=rg.uniform(0,6,len(q)); q[:,3:6]=rg.uniform(.42,.68,(len(q),1)); q[:,:2]+=1.2; [go(f'stree{k}_',A['tree'][k],q[k::3],-.1) for k in range(3)]
    b=MB(); b.taf=lambda p:t0+.3 if t0>0 else -50; b.tbf=lambda p:t1+.4
    def lane(f,lo,hi,wd):
        u=np.arange(lo,hi,6.); X=np.array([F(*f(v)) for v in u]); d=np.gradient(X,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; N=np.c_[-d[:,1],d[:,0]]*wd/2; h,D=height(X[:,0],X[:,1]); ok=(D[0]>16)&~excl(X[:,0],X[:,1],era)&(np.hypot(X[:,0],X[:,1])<rad)
        for i in range(len(u)-1):
            if ok[i] and ok[i+1]: b.q([(*(X[i]-N[i]),h[i]+.2),(*(X[i+1]-N[i+1]),h[i+1]+.2),(*(X[i+1]+N[i+1]),h[i+1]+.2),(*(X[i]+N[i]),h[i]+.2)],[(u[i],0),(u[i+1],0),(u[i+1],wd),(u[i],wd)],'asph' if era=='mod' else 'street')
    for p in P: lane(lambda v,p=p:(p,v),Q[0],Q[-1],sw*2-.3)
    for q in Q: lane(lambda v,q=q:(v,q),P[0],P[-1],sw*2-.5)
    b.obj(era+'lanes'); print('TOWN',era,m); st=np.array(ST); return st[~excl(st[:,0],st[:,1],era)]
def far(A,era,scatter,t0,t1,rad=1100):
    """rows of house blocks that follow the slope, out to the horizon"""
    out=[]
    for lo,hi,s in((rad,4200,1.),(4200,11000,1.75)):
        g=np.arange(-hi,hi,66*s); x,y=[v.ravel() for v in np.meshgrid(g,g)]; x=x+22*s*np.sin(y*.006/s)+rg.normal(0,5*s,len(x)); y=y+26*s*np.sin(x*.005/s)+rg.normal(0,5*s,len(x)); d=np.hypot(x,y); k=(d>lo-20)&(d<hi); x,y,d=x[k],y[k],d[k]; h,D=height(x,y); land=np.maximum(np.maximum(D[0],D[1]),D[2]); k=(land>38*s)&~excl(x,y,era); x,y,d,h=x[k],y[k],d[k],h[k]; D=[v[k] for v in D]
        nz=.5+.5*np.sin(x*.0023+1.3)*np.cos(y*.0019+.4)+.25*np.sin(x*.0061+y*.0047); shore=np.maximum(D[1],D[2])
        den={'byz':np.where(D[0]>0,np.where(x<-2600,.35,.80),np.where((D[1]>0)&(shore<420)&(x<200),.5,.04*nz)),'ott':np.where(D[0]>0,np.where(x<-3200,.4,.93),np.where(D[1]>0,np.where(y<2200,.9*(shore<900),.55*(shore<200)),np.where(y<2600,.85*(shore<750),.5*(shore<170)))),'mod':np.where(D[2]>0,.70+.35*nz,.96)}[era]
        k=rg.random(len(x))<den; x,y,h=x[k],y[k],h[k]; e=9.; gx=(height(x+e,y)[0]-height(x-e,y)[0]); gy=(height(x,y+e)[0]-height(x,y-e)[0]); rz=np.arctan2(gy,gx)+rg.integers(0,2,len(x))*pi/2+rg.normal(0,.08,len(x)); out.append(np.c_[x,y,h-.2,rz,np.full((len(x),2),s*.98),s**.6*rg.uniform(.9,1.15,len(x)),np.full(len(x),t0)+(rg.random(len(x))*1.5 if t0>0 else 0),t1+rg.random(len(x))])
    P=np.concatenate(out); q=rg.integers(0,6,len(P)); [scatter(f'far{era}{k}_',A['cl_'+era][k],P[q==k]) for k in range(6)]; print('FAR',era,len(P))
# ---------------------------------------------------------------- landmarks
def wall_line(b,L,h,t,m,tw=0,step=55,crenel=True,closed=False):
    L=list(L)+([L[0]] if closed else [])
    for p0,p1 in zip(L,L[1:]):
        D=math.hypot(p1[0]-p0[0],p1[1]-p0[1]); n=max(1,int(D/20)); a=math.atan2(p1[1]-p0[1],p1[0]-p0[0])
        for i in range(n):
            x,y=lerp(p0[0],p1[0],(i+.5)/n),lerp(p0[1],p1[1],(i+.5)/n); z=gz(x,y); b.box((x,y,z-6),(D/n+.6,t,h+6),m,a)
            if crenel: [b.box((x+math.cos(a)*e,y+math.sin(a)*e,z+h),(1.3,t*.45,1.1),m,a) for e in np.arange(-D/n/2+1,D/n/2,2.4)]
        if tw:
            for i in range(int(D/step)+1): x,y=lerp(p0[0],p1[0],min(1,i*step/D)),lerp(p0[1],p1[1],min(1,i*step/D)); z=gz(x,y); b.box((x,y,z-6),(tw,tw*1.1,h*1.45+6),m,a); [b.box((x+math.cos(a+q)*tw*.42,y+math.sin(a+q)*tw*.42,z+h*1.45),(tw*.28,1.2,1.2),m,a+q+pi/2) for q in np.arange(0,2*pi,pi/4)]
def chair(b):      # Hagia Irene: long basilica, two domes, gabled arches
    x,y=10,155; m='wall'; shell(b,x-2,y,-3,58,31,13,(3.,8.),m,0,4.2,1.7,2.4); shell(b,x-2,y,10,56,16,7,(2.2,),m,0,4.,1.7,2.4); b.box((x+11,y,10),(18,24,13),m); drum(b,x+11,y,23,8.4,4.6,20,m); dome(b,x+11,y,27.8,8.7,.62); b.rev((x-13,y,16.8),[(9.6,0),(8.6,2.2),(6,3.9),(.1,4.9)],'lead',20,sy=.8); b.rev((x+27,y,-3),[(7.4,0),(7.4,16)],m,12,-pi/2,pi/2,smooth=False); b.rev((x+27,y,13),[(7.7,0),(5,3),(.1,4.6)],'lead',14,-pi/2,pi/2)
    for s in(-1,1): b.gable((x+11,y+s*8,17),(17,8,4),'lead',0,.4,m); b.box((x-30,y+s*13,-3),(7,5,14),m); stoa(b,(x-36,y+s*17),(x-62,y+s*17),4,5,'white',m)
def byz_marks():
    b=MB(); b.tbf=lambda p:45.6; G=lambda x,y:gz(x,y)
    # Augustaion with its porticoes and the column of Justinian of 543
    b.q([(-104,-138,-.42),(-8,-138,-.42),(-8,-88,-.42),(-104,-88,-.42)],[(0,0),(96,0),(96,50),(0,50)],'plaza'); stoa(b,(-8,-138),(-104,-138),5,5.4); stoa(b,(-104,-138),(-104,-92),5,5.4); stoa(b,(-8,-92),(-8,-138),5,5.4)
    b.taf=lambda p:18.6+max(0,p[2])/60; b.tbf=lambda p:50.9; x,y=-74,-104
    for i in range(7): b.box((x,y,-.5+i*.45),(10.5-i*.95,10.5-i*.95,.46),'white')
    b.box((x,y,2.6),(4.6,4.6,4.6),'white'); b.rev((x,y,7.2),[(2.3,0),(2.3,.7),(1.9,1.1),(1.75,24),(2.7,25.6),(2.9,26.4),(2.9,27.4)],'bronze',16); [b.rev((x,y,7.2+k*2.5),[(1.95,0),(2.02,.12),(1.95,.4)],'bronze',16) for k in range(1,10)]; horseman(b,x,y,34.6,2.0,0.)
    b.taf=lambda p:-9; b.tbf=lambda p:45.6
    # Milion: a small domed arch at the head of the main street
    x,y=-103,-150; [b.box((x+e*4,y+f*4,-.6),(1.8,1.8,8),'stone') for e in(-1,1) for f in(-1,1)]; b.box((x,y,7.4),(10.4,10.4,1.8),'stone'); drum(b,x,y,9.2,4,1.4,8,'stone'); dome(b,x,y,10.6,4.3,.7,fin=False)
    # baths of Zeuxippos
    shell(b,30,-168,-3,60,30,15,(3,9),'wall',0,5,2.2,2.8); shell(b,30,-168,12,34,22,7,(2,),'wall',0,5,2.4,2.4); dome(b,30,-168,18.8,9.4,.6,fin=False); [dome(b,30+e*22,-168,12,6.4,.7,fin=False) for e in(-1,1)]; [b.gable((30+e*12,-190,9),(14,14,3),'tile',pi/2,.5,'wall') for e in(-1,1)]; [b.box((30+e*12,-190,-3),(14,14,12),'wall') for e in(-1,1)]
    # Basilica court over the cistern: four porticoes round a garden
    c=[(-182,-160),(-112,-160),(-112,-70),(-182,-70)]; [stoa(b,c[(i+1)%4],c[i],7,6.4) for i in range(4)]; b.box((-147,-68,-3),(30,16,15),'wall'); b.gable((-147,-68,12),(30,16,4),'tile',0,.6,'wall'); b.rev((-147,-60,-3),[(6,0),(6,12)],'wall',12,0,pi,smooth=False); dome(b,-147,-60,9,6.2,.6,fin=False)
    # the Mese: covered walks on both sides, all the way to the forums
    for p0,p1 in zip(MESE,MESE[1:]):
        L=math.hypot(p1[0]-p0[0],p1[1]-p0[1]); n=max(1,int(L/42)); dx,dy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L
        for i in range(n):
            q0,q1=[(lerp(p0[0],p1[0],v),lerp(p0[1],p1[1],v)) for v in(i/n,(i+.97)/n)]; mx,my=(q0[0]+q1[0])/2,(q0[1]+q1[1])/2
            z0,z1=G(*q0),G(*q1); b.q([(q0[0]+dy*8,q0[1]-dx*8,z0+.25),(q1[0]+dy*8,q1[1]-dx*8,z1+.25),(q1[0]-dy*8,q1[1]+dx*8,z1+.25),(q0[0]-dy*8,q0[1]+dx*8,z0+.25)],[(0,0),(42,0),(42,16),(0,16)],'street')
            if min(math.hypot(mx-c[0],my-c[1]) for c in(FC,FT))<58: continue
            far_=math.hypot(mx,my)>1100; s=lambda k:((q0[0]-dy*k,q0[1]+dx*k),(q1[0]-dy*k,q1[1]+dx*k)); a,e=s(8.5); stoa(b,a,e,5.5,5.6,step=4.4 if far_ else 3.2); a,e=s(-8.5); stoa(b,e,a,5.5,5.6,step=4.4 if far_ else 3.2)
    # Forum of Constantine: round, two storeys of columns, the porphyry column
    x,y=FC; z=G(x,y); b.rev((x,y,z+.1),[(.1,.3),(46,.3)],'plaza',40); b.rev((x,y,z-3),[(56,0),(56,18),(55,18.4)],'wall',56,smooth=False); b.rev((x,y,z),[(47,15.2),(57,17.2)],'tile',56); b.rev((x,y,z),[(47,6.6),(47,7.6),(47.6,7.7),(47.6,14.4),(47,14.4),(47,15.2)],'white',56,smooth=False)
    for i in range(56):
        a=2*pi*i/56; [b.rev((x+47.2*math.cos(a),y+47.2*math.sin(a),z+q),[(.55,0),(.42,.4),(.36,5.6),(.6,6.4)],'white',6) for q in(.2,8)]
    b.box((x,y,z),(9,9,2),'white'); b.box((x,y,z+2),(6,6,5),'white'); b.rev((x,y,z+7),[(1.75,0),(1.6,25)],'porph',14); b.box((x,y,z+32),(3.8,3.8,1.6),'white'); b.rev((x,y,z+33.6),[(.9,0),(.7,2),(.8,3.6),(.35,4.4),(.4,5),(.05,5.6)],'gold',10)
    # Forum of Theodosius: square with a carved column and arches
    x,y=FT; z=G(x,y); [stoa(b,p,q,7,8) for p,q in(((x+50,y-42),(x-50,y-42)),((x-50,y+42),(x+50,y+42)))]; b.box((x+8,y,z),(8,8,7),'white'); b.rev((x+8,y,z+7),[(2.1,0),(1.9,29),(2.9,31),(2.9,32)],'white',14); horseman(b,x+8,y,z+39,1.6,.5); [b.box((x+52,y+e*8,z-2),(5,6,16),'white') for e in(-1,0,1)]; b.box((x+52,y,z+13),(6,24,5),'white')
    for (a,o,h) in((41.0163,28.9502,17),(41.0083,28.9545,42),(41.0136,28.9846,15)): x,y=LL(a,o); z=G(x,y); b.box((x,y,z-1),(5,5,6),'white'); b.rev((x,y,z+5),[(1.8,0),(1.6,h),(2.5,h+2),(2.5,h+3)],'white',12)
    # church of the Holy Apostles: a cross under five domes
    x,y=HA; z=G(x,y); shell(b,x,y,z-3,78,26,19,(5,11),'wall',.4,5,2,3); shell(b,x,y,z-3,26,78,19,(5,11),'wall',.4,5,2,3)
    for i,j in((0,0),(1,0),(-1,0),(0,1),(0,-1)): u,v=(i*26*math.cos(.4)-j*26*math.sin(.4),i*26*math.sin(.4)+j*26*math.cos(.4)); drum(b,x+u,y+v,z+16,9.5,4+2*(i==j==0),16,'wall'); dome(b,x+u,y+v,z+20+2*(i==j==0),9.8,.55)
    # Great Palace: halls and courts on terraces down to the sea
    for (x,y,dx,dy,h,k) in((84,-104,20,24,15,'d'),(108,-150,50,18,13,'g'),(150,-120,22,40,12,'g'),(190,-170,46,20,11,'g'),(120,-215,64,46,0,'c'),(205,-240,26,26,14,'d'),(110,-300,44,20,12,'g'),(170,-320,24,54,11,'g'),(225,-345,28,28,15,'d'),(120,-380,60,36,0,'c'),(250,-120,40,16,10,'g')):
        z=G(x,y); 
        if k=='c': c=[(x-dx/2,y-dy/2),(x+dx/2,y-dy/2),(x+dx/2,y+dy/2),(x-dx/2,y+dy/2)]; [stoa(b,c[(i+1)%4],c[i],5,5.5) for i in range(4)]; continue
        shell(b,x,y,z-6,dx,dy,h+6,(8.5,),'wall',0,4.6,1.8,2.6)
        if k=='g': b.gable((x,y,z+h),(max(dx,dy),min(dx,dy),3.6),'tile',0 if dx>dy else pi/2,.7,'wall')
        else: drum(b,x,y,z+h,min(dx,dy)*.36,3,12,'wall'); dome(b,x,y,z+h+3,min(dx,dy)*.37,.6)
        b.box((x+dx*.6,y,z-14),(3,dy+26,13.6),'stone')
    for (a,o,h) in((41.0093,28.9745,24),(41.0128,28.9720,30),(41.0143,28.9650,33),(41.0118,28.9758,20),(41.0165,28.9590,28)): x,y=LL(a,o); z=G(x,y); b.box((x,y,z-1),(6,6,9),'white'); b.rev((x,y,z+8),[(1.9,0),(1.6,h),(2.6,h+2),(2.6,h+3)],'porph' if h==30 else 'white',12); horseman(b,x,y,z+h+11,1.2,2.)
    b.obj('byzmarks')
def always(A,scatter):
    """things that stand in every age"""
    b=MB(); chair(b); L=[POL[0][i] for i in range(4,14)]; c=np.array([-500,-300]); ins=[]
    for i,p in enumerate(L): v=c-p; ins.append(p+v/np.linalg.norm(v)*34)
    b.tbf=lambda p:60.6 if p[1]>600 or p[0]<-200 else 999; wall_line(b,ins,11,3.6,'stone',9,62); b.obj('seawall')
    n=108; p0,p1=LL(41.0146,28.9588),LL(41.0177,28.9527); a=math.atan2(p1[1]-p0[1],p1[0]-p0[0]); L=math.hypot(p1[0]-p0[0],p1[1]-p0[1]); mz=max(gz(*p0),gz(*p1))+20
    b=MB(); bay=L/n
    for q in(0,): b.panel(lambda u,z,k:(u,k,z),-bay/2,bay/2,-30,0,-2.2,2.2,[(0,-29,bay*.52,14.5,1),(0,-10.5,bay*.46,5.6,1)],('stone','stone','stone'),glass=None,du=9,dz=20)
    ab=None; from city import asset; ab=asset(b,'aqbay'); scatter('aqueduct',ab,[(lerp(p0[0],p1[0],(i+.5)/n),lerp(p0[1],p1[1],(i+.5)/n),mz,a,1,1,1,-50,999) for i in range(n)])
    # Maiden's tower on its rock
    x,y=LL(41.0211,29.0041); b=MB(); b.rev((x,y,-40),[(24,0),(21,3.6),(17,4.4),(.1,4.5)],'stone',14,smooth=False); b.box((x,y,-36),(26,13,7),'washed'); b.hip((x,y,-29),(26,13,3),'tile',0,.5); b.box((x+3,y,-36),(8,8,19),'washed'); b.rev((x+3,y,-17),[(4.6,0),(4.6,1.2),(3.2,1.3),(3.2,5),(3.8,5.1),(2.6,7.5),(.2,11)],'lead',12); b.rev((x+3,y,-6),[(.1,0),(.06,5)],'gold',5); b.box((x+3,y,-13.6),(5.2,5.2,1.6),'bulb'); b.obj('maiden')
def byz_far(A,scatter):
    from city import asset
    scatter('bigc',asset(big_church(),'bigc'),pts([(*LL(a,o),rg.normal(0,.2),k) for a,o,k in BIGC],0,-50,45.8)); scatter('horrea',asset(horreum(),'horreum'),pts([(x,y,r,1) for x,y,r in HORREA],0,-50,45.8))
BIGC=[(41.0097,28.9767,.72),(41.0112,28.9736,.95),(41.0125,28.9700,.85),(41.0140,28.9529,1.3),(41.0108,28.9684,1.0),(41.0148,28.9665,.95),(41.0155,28.9612,1.1),(41.0170,28.9570,1.),(41.0082,28.9735,.8),(41.0190,28.9545,1.1),(41.0130,28.9628,1.0)]
HORREA=[(-760,640,.35),(-880,560,.4),(-1010,560,.4),(-640,700,.3),(-1250,560,.5)]
def galata():
    b=MB(); b.taf=lambda p:44.; x,y=LL(41.0256,28.9741); z=gz(x,y); b.rev((x,y,z-3),[(8.4,0),(8.2,40),(8.9,41),(8.9,42.4),(8.2,42.5),(8.2,48),(9.6,49),(9.6,50.4),(7.0,50.5),(7.0,56)],'washed',28,smooth=False); b.rev((x,y,z+53),[(8.0,0),(.25,16),(.05,21)],'leadd',28)
    for i in range(14): a=2*pi*i/14; b.box((x+8.25*math.cos(a),y+8.25*math.sin(a),z+40.5),(.3,1.6,3.2),'panel_',a); b.box((x+7.05*math.cos(a),y+7.05*math.sin(a),z+48.5),(.3,1.5,3),'panel_',a); b.box((x+9.5*math.cos(a),y+9.5*math.sin(a),z+47.6),(.3,.3,.3),'bulb')
    b.tbf=lambda p:59; wall_line(b,[LL(*q) for q in((41.0232,28.9715),(41.0256,28.9741),(41.0268,28.9790),(41.0245,28.9812))],9,3,'stone',8,60); b.obj('galata')
def topkapi():
    b=MB(); T0=47.2; b.taf=lambda p:T0+max(0,p[2])/28+R.random()*.5; m='palw'
    wall_line(b,[(66,66),(130,128),(205,200),(330,330)],9,2.6,'stone',7,48); wall_line(b,[(66,70),(-70,78),(-150,130),(-190,260),(-250,460),(-280,640)],9,2.6,'stone',8,52)
    x,y=128,130; b.box((x,y,-3),(16,30,17),'stone',.75); b.box((x-5,y-5,-1),(9,5,9),'slit',.75); [dome(b,x+e*4,y+e*4,14,3.2,.7) for e in(-1,1)]
    # middle gate with its two pointed towers
    b.box((0,300,-3),(26,9,14),m); [(b.rev((e*9,293,-3),[(4.6,0),(4.6,17),(5.1,17.3),(5.1,18.2)],m,8,smooth=False),b.rev((e*9,293,15.2),[(5.3,0),(2.2,7),(.1,17)],'leadd',8)) for e in(-1,1)]; [b.box((e*2.2-1,295,11),(1.2,9.4,1.2),m) for e in range(-3,5)]; wall_line(b,[(-110,300),(-14,300)],8,2,m); wall_line(b,[(14,300),(84,300)],8,2,m)
    # second court: porticoes; kitchens with their double row of chimneys
    for p,q in(((-46,304),(58,304)),((58,304),(58,446)),((58,446),(-46,446)),((-46,446),(-46,304))): stoa(b,q,p,6,5.6,'white',m,'lead',3.6)
    b.box((76,375,-3),(26,146,11),m)
    for i in range(10):
        y=309+i*14.6
        for x in(70,83): b.box((x,y,7),(11,12,4.5),m); b.rev((x,y,11.5),[(5.4,0),(4.4,2.4),(2.2,4.4),(1.5,5),(1.5,6.6),(1.9,6.8),(.1,8.6)],'lead',12); b.rev((x+(3 if x>75 else -3),y+5.6,8),[(1.5,0),(1.25,9),(1.7,9.3),(1.7,10.4),(.1,13.4)],m if x>75 else 'lead',9)
    # tower of justice and the council hall
    x,y=-52,398; shell(b,x,y,-3,10,10,27,(12,20),m,0,4,1.,2); shell(b,x,y,24,8.6,8.6,8,(2,),'frame',0,2.4,1.3,3.2,None); b.rev((x,y,32),[(6.6,0),(3.2,3.2),(1.5,9),(.1,17)],'leadd',8); b.rev((x,y,49),[(.3,0),(.05,3)],'gold',6); shell(b,-60,420,-3,24,16,12,(5,),m,0,4); [dome(b,-60+e*7,420,9,5,.7) for e in(-1,1)]
    # harem: a heap of small domes, halls and chimneys
    for i in range(8):
        for j in range(17):
            x,y=-118+i*9.6+R.gauss(0,1),346+j*13+R.gauss(0,1.5); 
            if x>-66 and y<436: continue
            h=R.choice((5,6.5,8,10,12)); w=R.uniform(8,10.5); b.box((x,y,-4),(w,13,h+4),m); 
            if R.random()<.62: dome(b,x,y,h,w*.44,.66,fin=R.random()<.3,n=14)
            else: b.hip((x,y,h),(w,13,2.6),'lead',0,.6)
            if R.random()<.45: b.box((x+3,y+4,h),(.9,.9,4.4),m); b.hip((x+3,y+4,h+4.4),(1.1,1.1,.9),'lead',0,.1)
            if i==0: Wn.n+=1; [win(b,straight((x-w/2,y+6),(x-w/2,y-6))[0],2+q*2.6,h-3.2,1.1,1.8,'a') for q in range(4)]
    # third court with the throne room and library, then the terrace pavilions
    for p,q in(((-46,452),(50,452)),((50,452),(50,566)),((50,566),(-46,566)),((-46,566),(-46,452))): stoa(b,q,p,7,6,'white',m,'lead',3.8)
    for x,y,s,h in((2,470,22,8),(2,512,16,7)): shell(b,x,y,-3,s,s*.8,h+3,(4.5,),m,0,3.4,1,2.2,None); b.hip((x,y,h),(s,s*.8,4.5),'lead',0,3.6); [b.rev((x+e*(s/2+3),y+f*(s*.4+3),-.6),[(.3,0),(.25,h+.4)],'white',7) for e in(-1,1) for f in(-1,1)]
    for x,y,r in((-62,604,8.5),(-30,622,7),(34,628,8),(86,600,7)): z=gz(x,y); shell(b,x,y,z-6,r*1.7,r*1.7,13,(8,),m,0,3,1.1,2,None); b.rev((x,y,z+7),[(r*1.6,-.6),(r*1.0,1.0),(r*.82,1.2)],'lead',8); dome(b,x,y,z+8.2,r*.8,.75)
    for x,y,dx,dy in((66,480,16,60),(66,545,16,50),(-90,585,50,20),(10,600,60,14)): shell(b,x,y,gz(x,y)-6,dx,dy,14,(8,),m,0,4,1,1.8,None); [dome(b,x+(dx*(i+.5)/3-dx/2 if dx>dy else 0),y+(0 if dx>dy else dy*(i+.5)/3-dy/2),gz(x,y)+8,min(dx,dy)*.36,.7,n=16) for i in range(3)]
    b.obj('topkapi')
def ott_marks():
    b=MB(); b.taf=lambda p:50+max(0,p[2])/20; x,y=29,-167      # the double bath of 1556
    for s in(-1,1): shell(b,x,y+s*27,-2,19,19,12,(4.5,8),'hstone',0,4.4,1.2,1.8); drum(b,x,y+s*27,10,8.2,1.6,12,'hstone'); dome(b,x,y+s*27,11.7,8.5,.72); b.rev((x,y+s*27,17.6),[(1.4,0),(1.4,1.6),(1.6,1.7),(.1,3.0)],'panel_',8); [dome(b,x+e*4.6,y+s*11.5,7.4,3.6,.7) for e in(-1,1)]; [dome(b,x+e*6,y+s*4,6.8,2.2,.7,fin=False) for e in(-1,0,1)]
    b.box((x,y,-2),(19,36,9.2),'hstone'); stoa(b,(x+8,y+41.5),(x-8,y+41.5),4,5,'white','hstone','lead',3.2)
    b.taf=lambda p:46.5+max(0,p[2])/20; c,s=math.cos(HD),math.sin(HD); P=lambda u,v:(HX+u*c-v*s,HY+u*s+v*c)       # palace of Ibrahim Pasha on the west side of the old hippodrome
    for u in(-60,-15,30): x,y=P(u,-52 if P(0,-52)[0]<HX else 52); shell(b,x,y,-3,44,18,15,(5,10),'hstone',HD,4,1.2,2); [dome(b,x+c*e,y+s*e,12,4.4,.6,fin=False) for e in(-16,-5,6,17)]
    b.taf=lambda p:58.6; x,y=LL(41.0392,29.0004); a=.62      # Dolmabahce, 1856, and the great barracks across the water
    for e in(-4,-3,-2,-1,1,2,3,4): b.box((x+e*31*math.cos(a),y+e*31*math.sin(a),-38),(30,22,15 if abs(e)!=1 else 18),'washed',a)
    b.box((x,y,-38),(40,42,27),'washed',a); x,y=LL(41.0083,29.0172); z=gz(x,y)
    for e,f,dx,dy in((0,-90,220,24),(0,90,220,24),(-105,0,24,180),(105,0,24,180)): b.box((x+e,y+f,z-8),(dx,dy,28),'washed')
    [(b.box((x+e*108,y+f*92,z-8),(17,17,46),'washed'),b.rev((x+e*108,y+f*92,z+38),[(6,0),(6,10),(6.6,10.4),(.2,24)],'leadd',10)) for e in(-1,1) for f in(-1,1)]
    b.obj('ottmarks')
    b=MB(); b.taf=lambda p:57.7; x,y=88,97      # fountain of Ahmed III: marble kiosk under one wide roof with five little domes
    b.box((x,y,-.6),(14,14,.7),'white',.75); shell(b,x,y,0,9.4,9.4,7,(1.6,),'white',.75,4.4,2.2,2.2,None,'slit'); [b.rev((x+6.2*math.cos(.75+q*pi/2+pi/4),y+6.2*math.sin(.75+q*pi/2+pi/4),0),[(1.9,0),(1.9,7)],'white',12) for q in range(4)]; b.hip((x,y,7),(9.6,9.6,2.6),'lead',.75,4.0,.05); b.box((x,y,6.8),(17.2,17.2,.25),'gold',.75)
    for i in range(5): a=.75+pi/4+i*pi/2; r=0 if i==4 else 5; drum(b,x+r*math.cos(a),y+r*math.sin(a),8.1 if i<4 else 9.2,1.0 if i<4 else 1.5,1.1,8,'leadd'); dome(b,x+r*math.cos(a),y+r*math.sin(a),9.3 if i<4 else 10.4,1.1 if i<4 else 1.7,.9,n=12)
    b.obj('ahmed3')
def modern(A,scatter):
    t0=60.3; b=MB(); b.taf=lambda p:t0+R.random()*.4; cx,cy=-12,-205
    # Sultanahmet park: lawns, crossing paths, beds, hedges round the pool
    z=-.38; Q=lambda x0,x1,y0,y1,zz,m:[b.q([(x,y,zz),(x+(x1-x0)/nx,y,zz),(x+(x1-x0)/nx,y+(y1-y0)/ny,zz),(x,y+(y1-y0)/ny,zz)],[(x,y),(x+9,y),(x+9,y+9),(x,y+9)],m) for nx,ny in((max(1,int((x1-x0)/9)),max(1,int((y1-y0)/9))),) for x in np.linspace(x0,x1,nx+1)[:-1] for y in np.linspace(y0,y1,ny+1)[:-1]]
    Q(-126,62,-374,-86,z,'lawn'); Q(-126,62,-112,-84,z+.05,'plaza'); Q(-126,62,-374,-352,z+.05,'plaza'); Q(-126,-112,-352,-112,z+.05,'plaza'); Q(48,62,-352,-112,z+.05,'plaza')
    def path(p0,p1,w,zz=z+.07): L=math.hypot(p1[0]-p0[0],p1[1]-p0[1]); dx,dy=(p1[0]-p0[0])/L*w/2,(p1[1]-p0[1])/L*w/2; b.q([(p0[0]+dy,p0[1]-dx,zz),(p1[0]+dy,p1[1]-dx,zz),(p1[0]-dy,p1[1]+dx,zz),(p0[0]-dy,p0[1]+dx,zz)],[(0,0),(L,0),(L,w),(0,w)],'plaza')
    path((cx,-112),(cx,-352),9); path((-112,cy),(12,cy),8,z+.075)
    for q in(-1,1): path((cx,cy),(cx+q*62,-112),5,z+.08); path((cx,cy),(cx+q*62 if q>0 else -112,-352),5,z+.085)
    path((-112,-150),(-50,-112),4,z+.06); path((-112,-300),(48,-300),4.5,z+.062); path((-75,-352),(-75,-112),4,z+.064)
    b.rev((cx,cy,z+.09),[(10,0),(31,0)],'plaza',48)
    for i in range(8):
        a0=2*pi*(i+.18)/8; a1=2*pi*(i+.82)/8; b.rev((cx,cy,z),[(33.5,.0),(33.7,.35),(38.5,.35),(38.7,0)],'flower',8,a0,a1); b.rev((cx,cy,z),[(39.6,0),(39.6,.8),(40.6,.8),(40.6,0)],'leafd',8,a0,a1,smooth=False)
    for x in(cx-7,cx+7):
        for y0,y1 in((-160,-118),(-346,-250)):
            for y in np.arange(y0,y1,13): b.box((x,y+5,z),(2.4,10.4,.36),'flower'); [b.box((x+e*1.5,y+5,z),(.45,11,.62),'leafd') for e in(-1,1)]
    # tram line with its two rails, stop and trams
    for p0,p1 in zip(TRAM,TRAM[1:]):
        L=math.hypot(p1[0]-p0[0],p1[1]-p0[1]); n=max(1,int(L/12)); a=math.atan2(p1[1]-p0[1],p1[0]-p0[0])
        for i in range(n):
            q0,q1=[(lerp(p0[0],p1[0],v/n),lerp(p0[1],p1[1],v/n)) for v in(i,i+1.08)]; z0,z1=gz(*q0)+.24,gz(*q1)+.24
            for e,w,m,dz in((0,14,'plaza',0),(-2.4,.12,'slit',.04),(-.9,.12,'slit',.04),(.9,.12,'slit',.04),(2.4,.12,'slit',.04)): X,Y=-math.sin(a),math.cos(a); b.q([(q0[0]+X*(e-w/2),q0[1]+Y*(e-w/2),z0+dz),(q1[0]+X*(e-w/2),q1[1]+Y*(e-w/2),z1+dz),(q1[0]+X*(e+w/2),q1[1]+Y*(e+w/2),z1+dz),(q0[0]+X*(e+w/2),q0[1]+Y*(e+w/2),z0+dz)],[(0,0),(12,0),(12,w),(0,w)],m)
    b.obj('park')
    from city import asset
    def one(f): b=MB(); f(b); return b
    def tram(b):
        for i in range(4): x=-22+i*14.6; b.box((x,0,.3),(14,2.5,2.9),'tramr'); [b.box((x,e*1.27,1.35),(13.2,.05,1.2),'panel_') for e in(-1,1)]; b.box((x,0,3.2),(13.6,2.2,.3),'frame')
        [b.box((e,0,.5),(.2,1.8,.4),'bulb') for e in(-29.2,29.3)]
    tr=asset(one(tram),'tram'); P=[];V=[]
    for (i,f,s) in((1,.2,-1),(4,.3,1)): p0,p1=TRAM[i],TRAM[i+1]; L=math.hypot(p1[0]-p0[0],p1[1]-p0[1]); dx,dy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L; v=6*s; P.append((lerp(p0[0],p1[0],f)-dy*1.65*s-dx*v*63,lerp(p0[1],p1[1],f)+dx*1.65*s-dy*v*63,gz(*p0)+.3,math.atan2(dy,dx),1,1,1,t0,999)); V.append((dx*v,dy*v,0))
    scatter('trams',tr,P,np.array(V))
    def bench(b): b.box((0,0,.45),(1.8,.5,.07),'wood'); b.box((0,.25,.5),(1.8,.06,.5),'wood'); [b.box((e*.7,0,0),(.08,.45,.45),'slit') for e in(-1,1)]
    def cart(b): b.box((0,0,.5),(1.7,1,1.),'tramr'); [b.box((e*.75,0,1.5),(.05,.8,1.),'frame') for e in(-1,1)]; b.hip((0,0,2.5),(2.1,1.5,.4),'awning',0,.2); b.box((0,0,2.3),(.3,.3,.15),'bulb')
    B=[]; LP=[]
    for y in np.arange(-345,-118,11): B+=[(cx-4.6,y,-pi/2,1),(cx+4.6,y,pi/2,1)]
    for x in np.arange(-105,10,12): B+=[(x,cy+4.4,0,1),(x,cy-4.4,pi,1)]
    for i in range(16): a=2*pi*i/16+.1; B.append((cx+29*math.cos(a),cy+29*math.sin(a),a-pi/2,1)); LP.append((cx+31.5*math.cos(a),cy+31.5*math.sin(a),0,1))
    for y in np.arange(-370,-86,15): LP+=[(cx-5.4,y,0,1),(cx+5.4,y,0,1),(-113,y,0,1.2),(49,y,0,1.2),(-76.5,y,0,1)]
    for x in np.arange(-120,60,15): LP+=[(x,-84.5,0,1.2),(x,-113,0,1.2),(x,-302.6,0,1),(x,cy+5,0,1)]
    scatter('benches',asset(one(bench),'bench'),pts(B,.35,t0)); scatter('plamps',A['lamp'],pts(LP,.2,t0)); scatter('simit',asset(one(cart),'simit'),pts([(rg.uniform(-110,45),rg.uniform(-108,-90),rg.uniform(0,6),1) for _ in range(12)]+[(rg.uniform(-110,40),-360+rg.normal(0,3),rg.uniform(0,6),1) for _ in range(6)],.35,t0))
    n=1100; x=np.concatenate([rg.normal(cx,4.,300),rg.uniform(-124,60,500),cx+rg.normal(0,1,300)*20]); y=np.concatenate([rg.uniform(-350,-110,300),rg.uniform(-110,-86,500),cy+rg.normal(0,1,300)*16]); k=np.hypot(x-cx,y-cy)>12; x,y=x[k],y[k]; n=len(x); a=rg.uniform(0,6.28,n); v=np.c_[np.cos(a),np.sin(a),a*0]*.55*(rg.random(n)<.6)[:,None]; q=rg.integers(0,7,n)
    for k in range(7): e=q==k; scatter(f'visit{k}_',A['mod_p'][k],pts(np.c_[x-v[:,0]*64,y-v[:,1]*64,a,a*0+1][e],.35,60.2),v[e])
    b=MB(); b.taf=lambda p:t0; z=-.6; m='mdw'      # the old prison, now a hotel round a garden, ochre walls
    for x,y,dx,dy in((182,-250,92,15),(182,-160,92,15),(143,-205,15,76),(221,-205,15,76)): i0=len(b.v); block(b,x-dx/2,x+dx/2,y-dy/2,y+dy/2,gz(x,y),3,3.7,m,'o',(1.1,2.),3.2); hiproof(b,x-dx/2,x+dx/2,y-dy/2,y+dy/2,gz(x,y)+11.1,2.6,.6)
    b.obj('hotelcourt')
    for i in range(10): x=-62+i*11.6; k=(0,2,4,5,7,9,10,12,8,3)[i]; scatter(f'soguk{i}',A['ott_h'][k],[(x,74+2*math.sin(i),gz(x,74)-.2,rg.normal(0,.03),1.1,.9,1.05,59.6,999)])
    for i in range(7): y=-96+i*17.; k=(9,1,6,3,10,1,0)[i]; scatter(f'cafe{i}',A['ott_h'][k],[(-137-2*(i%2),y,gz(-137,y)-.2,pi/2+rg.normal(0,.04),1.,1.,.95,60.2,999)])       # old houses with lit windows on the west side of the square
    b=MB(); b.taf=lambda p:60.3; c,s=math.cos(HD),math.sin(HD); P=lambda u,v:(HX+u*c-v*s,HY+u*s+v*c)
    for u0,u1 in((-140,-52),(-20,-6),(16,34),(56,140)):
        for v0,v1 in((-9,-3.4),(3.4,9)): b.q([(*P(u0,v0),-.2),(*P(u1,v0),-.2),(*P(u1,v1),-.2),(*P(u0,v1),-.2)],[(0,0),(9,0),(9,5),(0,5)],'lawn')
    b.q([(*P(-160,-34),-.27),(*P(160,-34),-.27),(*P(160,34),-.27),(*P(-160,34),-.27)],[(0,0)]*4,'plaza'); b.obj('hippo2'); L=[(*P(u,v),0,1) for u in np.arange(-150,151,14) for v in(-11,11)]; scatter('hlamps',A['lamp'],pts(L,.2,60.3)); n=70; q=P(rg.uniform(-150,150,n),rg.choice((-1,1),n)*rg.uniform(14,26,n)); [scatter(f'htree{k}_',A['tree'][k],pts(np.c_[q[0],q[1],rg.uniform(0,6,n),rg.uniform(.6,.95,n)][k::3],-.1,60.2)) for k in range(3)]
    q=P(rg.uniform(-150,150,420),rg.normal(0,13,420)); k=rg.integers(0,7,420); [scatter(f'hvis{i}_',A['mod_p'][i],pts(np.c_[q[0],q[1],rg.uniform(0,6,420),q[0]*0+1][k==i],.35,60.2)) for i in range(7)]
    L=[(x,y,0,1.1) for x,y in zip(rg.uniform(-240,60,230),rg.uniform(84,640,230))]+[(x,y,0,1.) for x,y in zip(rg.uniform(-112,-58,34),rg.uniform(-84,60,34))]; scatter('glamps',A['lamp'],pts(L,.0,60.4))
    # bridges, towers, port, hilltop mosque and mast
    b=MB(); b.taf=lambda p:60.9; p0,p1=LL(41.0178,28.9738),LL(41.0222,28.9743); L=math.hypot(p1[0]-p0[0],p1[1]-p0[1]); a=math.atan2(p1[1]-p0[1],p1[0]-p0[0]); b.box(((p0[0]+p1[0])/2,(p0[1]+p1[1])/2,-31),(L+40,42,2.2),'asph',a)
    for i in range(14): x,y=lerp(p0[0],p1[0],i/13),lerp(p0[1],p1[1],i/13); b.box((x,y,-40),(5,36,9),'stone',a); [b.box((x-math.sin(a)*e,y+math.cos(a)*e,-22.5),(.6,.6,.6),'bulb') for e in(-20,20)]; [(b.box((x+8*math.cos(a)-math.sin(a)*e,y+8*math.sin(a)+math.cos(a)*e,-35.5),(9,.5,3),'panel_',a)) for e in(-21.2,21.2)]
    for _ in range(95):
        c=R.choice(((41.078,29.011,.007,.0035),(41.066,29.010,.006,.004),(41.0445,28.989,.004,.004),(41.110,29.022,.006,.005))); x,y=LL(c[0]+R.gauss(0,c[2]),c[1]+R.gauss(0,c[3])); h=R.uniform(60,150)*(1.35 if R.random()<.2 else 1); w=R.uniform(26,42); i0=len(b.v); b.box((x,y,gz(x,y)-5),(w,w*R.uniform(.7,1.1),h),'twr',R.random()); 
        if R.random()<.5: b.box((x,y,gz(x,y)-5+h),(w*.6,w*.5,R.uniform(6,24)),'twr',R.random()); 
        tag(b,i0,R.randrange(1,400)); b.box((x,y,gz(x,y)+h+18),(1.6,1.6,1.6),'redl')
    p0,p1=[np.array(LL(*q)) for q in((41.0478,29.0300),(41.0432,29.0385))]; d=(p1-p0); L=np.linalg.norm(d); d/=L; nn=np.array([-d[1],d[0]]); a=math.atan2(d[1],d[0]); ch=lambda t:30+96*(2*t-1)**2 if 0<=t<=1 else max(28,126-100*3.4*(abs(t-.5)-.5))
    for p in(p0,p1):
        for e in(-15,15): b.box((*(p+nn*e),-38),(6.5,7.5,166),'violet',a)
        for zz in(26,72,122): b.box((*p,zz),(5,34,6),'violet',a)
        [b.box((*(p+nn*e),128.5),(2.6,2.6,2.6),'redl') for e in(-15,15)]
    N=54
    for i in range(-12,N+12):
        t,u=i/N,(i+1)/N; q0,q1=p0+d*L*t,p0+d*L*u; zz=26+3*math.sin(pi*min(1,max(0,t)))
        for e in(-16,16): b.q([(*(q0+nn*e),ch(t)-.9),(*(q1+nn*e),ch(u)-.9),(*(q1+nn*e),ch(u)+.9),(*(q0+nn*e),ch(t)+.9)],[(0,0)]*4,'violet'); b.q([(*(q0+nn*e),zz),(*(q1+nn*e),zz),(*(q1+nn*e),zz+3),(*(q0+nn*e),zz+3)],[(0,0)]*4,'violet'); b.box((*(q0+nn*e),zz+4.6),(1.5,1.5,1.5),'bulb'); (b.box((*(q0+nn*e),zz),(.7,.7,max(.1,ch(t)-zz)),'violet') if 0<t<1 else None)
        b.q([(*(q0-nn*16),zz),(*(q1-nn*16),zz),(*(q1+nn*16),zz),(*(q0+nn*16),zz)],[(0,0)]*4,'hullc')
    x,y=LL(41.0277,29.0697); z=gz(x,y); b.rev((x,y,z-8),[(17,0),(11,70),(9.5,150),(17,175),(22,205),(20,236),(9,268),(4.5,300),(3.4,340),(.6,377)],'hullc',16); [b.rev((x,y,z-8+q),[(r,0),(r+.6,1),(r,2.4)],'bulb',16) for q,r in((182,18.6),(200,21.5),(222,21.5),(238,20))]; b.box((x,y,z+369),(3,3,3),'redl')
    x,y=LL(41.0262,28.9836); a=.95      # a cruise ship at the quay
    for i,(l,w,h) in enumerate(((290,34,11),(262,33,4),(255,33,4),(246,32,4),(238,32,4),(226,31,4),(190,28,4),(60,20,7))): zz=-37+(0 if i==0 else 11+(i-1)*4); b.box((x+18,y-6,zz),(l,w,h),'whull',a); (b.box((x+18,y-6,zz+1.1),(l-6,w+.5,1.7),'panel_',a) if 0<i<7 else None)
    b.obj('modern')
