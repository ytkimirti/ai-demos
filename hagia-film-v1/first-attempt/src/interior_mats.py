"""Interior materials. All procedural: gold tesserae, ornament bands, book-matched marble, carved lace, glass, light shafts."""
from lib import *
NAVY=(.018,.045,.13); CREAM=(.62,.56,.42); RED=(.23,.045,.03); GREEN=(.05,.14,.085); SKY=(.13,.30,.42); BROWN=(.10,.055,.035); GOLD=(.86,.65,.27)
def build():
    uv=lambda t:t.attr('uvm').outputs['Vector']; pos=lambda t:t.add('ShaderNodeNewGeometry').outputs[0]
    sep=lambda t,v:t.add('ShaderNodeSeparateXYZ',{0:v}).outputs; xyz=lambda t,x,y=0,z=0:t.add('ShaderNodeCombineXYZ',{0:x,1:y,2:z}).outputs[0]
    lt=lambda t,a,b:t.M('LESS_THAN',a,b); gt=lambda t,a,b:t.M('GREATER_THAN',a,b); mul=lambda t,a,b:t.M('MULTIPLY',a,b); add=lambda t,a,b:t.M('ADD',a,b); sub=lambda t,a,b:t.M('SUBTRACT',a,b)
    btw=lambda t,x,a,b:mul(t,gt(t,x,a),lt(t,x,b)); ab=lambda t,x:t.M('ABSOLUTE',x)
    def saw(t,x,w): return mul(t,ab(t,sub(t,t.M('FRACT',t.M('DIVIDE',x,w)),.5)),w)   # 0 at cell centre, w/2 at its edge
    V=lambda t,op,a,b:t.add('ShaderNodeVectorMath',{0:a,1:b},operation=op).outputs[0]
    def tess(t,sc=12.,tilt=.36,und=.24):
        """hand-set tesserae: every cell has its own tilt, on a plaster bed that is not flat"""
        p=pos(t); vo=t.add('ShaderNodeTexVoronoi',{'Vector':p,'Scale':sc}); w=t.add('ShaderNodeTexNoise',{'Vector':p,'Scale':.75,'Detail':3.}).outputs[1]
        n=V(t,'ADD',t.add('ShaderNodeNewGeometry').outputs['Normal'],V(t,'ADD',t.vmul(V(t,'SUBTRACT',vo.outputs[1],(.5,.5,.5)),(tilt*2,)*3),t.vmul(V(t,'SUBTRACT',w,(.5,.5,.5)),(und*2,)*3)))
        return sep(t,vo.outputs[1]),t.add('ShaderNodeVectorMath',{0:n},operation='NORMALIZE').outputs[0]
    def goldc(t,r):
        c=t.mix(r[0],(.80,.50,.14),(1.,.76,.32)); c=t.mix(gt(t,r[1],.95),c,(.20,.11,.05)); return t.mix(gt(t,r[2],.93),c,(.80,.80,.74))
    def gold_mosaic(t):
        r,n=tess(t); c=goldc(t,r); age=t.noise(pos(t),.22,5,.65); c=t.mix(mul(t,t.ss(age,.52,.75),.55),c,(.24,.16,.08),); p=pos(t); I=t.add('ShaderNodeNewGeometry').outputs['Incoming']
        near=t.ramp(t.M('DIVIDE',sub(t,sep(t,p)[2],19.),37.),[(x,(k,k,k)) for x,k in((0,.72),(.135,.80),(.26,1.),(.38,.84),(.52,.58),(.60,.82),(.675,1.),(.78,.84),(.89,.60),(1.,.80))]).outputs[0]; c=t.mix(1.,c,near,'MULTIPLY')
        fl=t.add('ShaderNodeTexVoronoi',{'Vector':p,'Scale':11.5}); rv=V(t,'SUBTRACT',fl.outputs[1],(.5,.5,.5)); rs=sep(t,fl.outputs[1]); ph=add(t,mul(t,t.add('ShaderNodeVectorMath',{0:I,1:rv},operation='DOT_PRODUCT').outputs['Value'],210.),mul(t,rs[0],61.))
        fl=mul(t,mul(t,t.ss(t.M('COSINE',ph),.90,1.),lt(t,rs[1],.085)),mul(t,t.M('POWER',near,2.2),mul(t,mul(t,t.scn('shaft'),t.M('POWER',rs[2],3.)),95.))); return bsdf(t,c,t.M('ADD',.20,mul(t,r[2],.14)),.88,normal=n,em=(1,.86,.52),ems=fl)
    mat('mosaic',gold_mosaic); mat('mosaicp',gold_mosaic)
    def orn(kind,g1=NAVY,g2=GREEN):
        def f(t):
            s=sep(t,uv(t)); u,v=s[0],s[1]; av=ab(t,v); r,n=tess(t,14.,.22,.12)
            if kind=='A':
                fu=saw(t,u,1.7); d=add(t,t.M('DIVIDE',fu,.80),t.M('DIVIDE',av,.70)); alt=gt(t,t.M('FRACT',t.M('DIVIDE',u,3.4)),.5)
                c=t.mix(lt(t,d,1.),g1,GOLD); c=t.mix(lt(t,d,.74),c,t.mix(alt,g2,RED)); c=t.mix(lt(t,d,.34),c,CREAM); g=btw(t,d,.74,1.)
            elif kind=='B':
                w=mul(t,t.M('SINE',mul(t,u,2.6)),.40); a=ab(t,sub(t,v,w)); b=ab(t,add(t,v,w)); e=add(t,mul(t,v,v),t.M('POWER',saw(t,add(t,u,.6),1.2083),2.))
                c=t.mix(lt(t,b,.15),g1,(.40,.13,.06)); c=t.mix(lt(t,b,.05),c,CREAM); g=lt(t,a,.15); c=t.mix(g,c,GOLD); c=t.mix(lt(t,e,.022),c,CREAM)
            elif kind=='C':
                fu=saw(t,u,1.6); q=t.M('MAXIMUM',t.M('DIVIDE',fu,.60),t.M('DIVIDE',av,.56)); d=t.M('SQRT',add(t,mul(t,fu,fu),mul(t,v,v))); alt=gt(t,t.M('FRACT',t.M('DIVIDE',u,3.2)),.5)
                g=0.; c=t.mix(gt(t,q,1.),CREAM,(.055,.032,.026)); c=t.mix(lt(t,q,.84),c,t.mix(alt,(.045,.13,.26),(.10,.045,.03))); c=t.mix(lt(t,d,.30),c,t.mix(alt,CREAM,SKY)); c=t.mix(lt(t,d,.13),c,RED)
                tooth=gt(t,av,add(t,.68,saw(t,u,.4))); c=t.mix(tooth,c,g1)
            else: fu=saw(t,u,.9); d=add(t,mul(t,fu,fu),mul(t,v,v)); c=t.mix(lt(t,d,.10),g1,CREAM); g=0.
            if kind!='C': c=t.mix(btw(t,av,.76,.90),c,RED if g1!=RED else NAVY)
            c=t.mix(gt(t,av,.90),c,CREAM); c=t.mix(mul(t,r[0],.35),c,(.10,.08,.06)); return bsdf(t,c,.30,mul(t,g,.85) if g!=0. else 0.,normal=n)
        return f
    mat('ornA',orn('A')); mat('ornB',orn('B',BROWN)); mat('ornC',orn('C')); mat('ornD',orn('D',RED)); mat('ornE',orn('A',GREEN,NAVY))
    def medal(t):
        s=sep(t,pos(t)); x,y=s[0],s[1]; ax,ay=ab(t,x),ab(t,y); d=t.M('SQRT',add(t,mul(t,x,x),mul(t,y,y))); r,n=tess(t,12.,.30,.15)
        arm=t.M('MAXIMUM',mul(t,lt(t,ay,add(t,.20,mul(t,ax,.13))),lt(t,ax,3.35)),mul(t,lt(t,ax,add(t,.20,mul(t,ay,.13))),lt(t,ay,2.55)))
        st=t.add('ShaderNodeTexVoronoi',{'Vector':xyz(t,x,y),'Scale':1.05}).outputs[0]; star=mul(t,lt(t,st,.10),gt(t,d,.9)); ring=t.M('MAXIMUM',btw(t,d,3.75,3.95),gt(t,d,4.55)); gm=t.M('MAXIMUM',t.M('MAXIMUM',arm,star),ring)
        c=t.mix(t.ss(d,.5,4.),(.03,.10,.26),(.010,.028,.10)); c=t.mix(btw(t,d,3.95,4.55),c,t.mix(lt(t,ab(t,sub(t,t.M('FRACT',mul(t,t.M('ARCTAN2',y,x),7.0)),.5)),.22),RED,CREAM)); c=t.mix(gm,c,goldc(t,r)); return bsdf(t,c,.24,mul(t,gm,.9),normal=n)
    mat('medal',medal)
    def feather(base,edge):
        def f(t):
            s=sep(t,uv(t)); av=ab(t,s[1]); r,n=tess(t,16.,.18,.05); fu=t.M('FRACT',s[2]); c=t.mix(mul(t,fu,.55),base,tuple(min(1,k*2.0) for k in base)); c=t.mix(t.M('MAXIMUM',t.ss(av,.40,.72),t.ss(s[0],.72,.90)),c,edge); c=t.mix(gt(t,av,.84),c,(.010,.009,.012)); c=t.mix(gt(t,s[0],.965),c,(.010,.009,.012))
            return bsdf(t,t.mix(mul(t,r[0],.4),c,(.05,.04,.035)),.35,normal=n)
        return f
    mat('fea1',feather((.11,.25,.31),(.55,.70,.66))); mat('fea2',feather((.115,.050,.038),(.44,.27,.20))); mat('fea3',feather((.20,.11,.08),(.58,.40,.28)))
    def face(t):
        s=sep(t,uv(t)); x,y=s[0],s[1]; ax=ab(t,x); d=t.M('SQRT',add(t,mul(t,t.M('DIVIDE',x,.60),t.M('DIVIDE',x,.60)),mul(t,t.M('DIVIDE',y,.76),t.M('DIVIDE',y,.76)))); r,n=tess(t,18.,.12,.05)
        c=t.mix(lt(t,d,1.),(.07,.035,.02),(.80,.58,.41)); c=t.mix(mul(t,gt(t,y,.42),lt(t,d,1.)),c,(.07,.035,.02)); eye=lt(t,add(t,t.M('POWER',t.M('DIVIDE',sub(t,ax,.25),.145),2.),t.M('POWER',t.M('DIVIDE',sub(t,y,.10),.075),2.)),1.); c=t.mix(eye,c,(.02,.012,.01))
        c=t.mix(mul(t,lt(t,ab(t,sub(t,ax,.07)),.025),btw(t,y,-.20,.12)),c,(.30,.16,.10)); c=t.mix(mul(t,lt(t,ax,.14),btw(t,y,-.38,-.31)),c,(.35,.08,.06)); return bsdf(t,c,.4,normal=n)
    mat('face',face)
    # ---- marble. Contour lines of a mirrored field: this is how sawn and opened slabs look
    def slab(t,px,y,cell,sel,band):
        p=xyz(t,mul(t,px,.75),mul(t,y,.30),mul(t,cell,7.31)); h=t.noise(p,1.25,3,.45); ln=t.ss(ab(t,t.M('SINE',mul(t,h,34.))),.10,.62); fine=t.noise(xyz(t,mul(t,px,3.),mul(t,y,1.1),mul(t,cell,3.7)),1.6,7,.68); crack=t.ss(ab(t,sub(t,t.noise(p,3.1,6,.6),.5)),.0,.035)
        A=t.mix(t.ss(fine,.3,.7),(.33,.34,.35),(.62,.615,.60)); A=t.mix(mul(t,sub(t,1,ln),.45),A,(.19,.20,.22))
        B=t.mix(t.ss(fine,.42,.62),(.045,.075,.062),(.13,.20,.165)); B=t.mix(sub(t,1,crack),B,(.40,.45,.40))
        Cc=t.mix(ln,(.50,.41,.36),(.17,.07,.062)); D=t.mix(mul(t,sub(t,1,ln),.8),t.mix(fine,(.42,.32,.22),(.58,.49,.37)),(.20,.12,.08)); P=t.mix(t.ss(t.noise(None,30,2),.55,.7),(.085,.022,.034),(.22,.12,.12))
        c=t.mix(gt(t,sel,.60),A,B); c=t.mix(gt(t,sel,.76),c,Cc); c=t.mix(gt(t,sel,.86),c,D); return t.mix(band,c,t.mix(gt(t,sel,.5),P,B)),fine
    def revet(t):
        s=sep(t,uv(t)); x,y=s[0],s[1]; ym=t.M('FLOORED_MODULO',y,11.6); row=0
        for k in(1.2,4.6,5.3,8.6,9.3): row=add(t,row,gt(t,ym,k))
        band=t.M('MAXIMUM',btw(t,row,1.5,2.5),btw(t,row,3.5,4.5)); band=t.M('MAXIMUM',band,lt(t,row,.5)); W=1.28; px=t.M('PINGPONG',x,W); cell=t.M('FLOOR',t.M('DIVIDE',add(t,x,W),W*2)); cc=t.add('ShaderNodeTexWhiteNoise',{0:xyz(t,cell,row,t.M('FLOOR',t.M('DIVIDE',y,11.6)))},noise_dimensions='3D')
        c,fine=slab(t,px,y,add(t,cell,mul(t,row,13.)),cc.outputs[0],band); dy=None
        for k in(1.2,4.6,5.3,8.6,9.3): q=ab(t,sub(t,ym,k)); dy=q if dy is None else t.M('MINIMUM',dy,q)
        dx=t.M('MAXIMUM',sub(t,W,px),mul(t,band,9)); nd=t.M('MINIMUM',dx,dy); teeth=gt(t,t.M('FRACT',mul(t,add(t,x,y),7.)),.35); fr=lt(t,nd,.065); c=t.mix(fr,c,t.mix(teeth,(.16,.15,.14),(.55,.53,.49))); c=t.mix(btw(t,nd,.065,.085),c,(.03,.028,.025)); c=t.mix(mul(t,lt(t,px,.010),sub(t,1,band)),c,(.05,.045,.04))
        pat=t.noise(pos(t),.18,5,.65); c=t.mix(mul(t,t.ss(pat,.45,.75),.42),c,(.11,.10,.085)); return bsdf(t,c,add(t,.16,mul(t,fine,.22)),h=mul(t,fr,teeth),bs=.5,bd=.03,spec=.5)
    mat('inner',revet)
    def floor(t):
        """Proconnesian slabs opened like a book: grey waves run on from slab to slab, with four green bands"""
        s=sep(t,pos(t)); x,y=s[0],s[1]; W=1.9; px=t.M('PINGPONG',y,W); row=t.M('FLOOR',t.M('DIVIDE',x,1.15)); col=t.M('FLOOR',t.M('DIVIDE',add(t,y,W),2*W)); wn=t.add('ShaderNodeTexWhiteNoise',{0:xyz(t,col,row)},noise_dimensions='3D').outputs[0]
        w=t.noise(xyz(t,mul(t,x,.16),mul(t,px,.42),mul(t,col,3.1)),1.3,5,.55); f1=t.noise(xyz(t,mul(t,x,.55),mul(t,px,2.6),wn),1.6,7,.62); wave=t.M('SINE',add(t,mul(t,add(t,x,mul(t,w,7.5)),4.3),mul(t,f1,3.2))); v=mul(t,t.ss(wave,.25,1.),mul(t,t.ss(t.noise(pos(t),.13,3),.30,.62),add(t,.30,mul(t,f1,.9)))); th=t.ss(ab(t,sub(t,t.noise(xyz(t,x,px,col),.8,6,.6),.5)),.0,.02)
        c=t.mix(wn,(.56,.58,.60),(.76,.765,.755)); c=t.mix(v,c,(.24,.265,.295)); c=t.mix(mul(t,sub(t,1,th),.5),c,(.25,.27,.30)); riv=lt(t,ab(t,sub(t,t.M('FRACT',t.M('DIVIDE',add(t,x,3.),9.2)),.5)),.062); fi=t.noise(pos(t),1.7,7,.68); c=t.mix(riv,c,t.mix(t.ss(fi,.42,.62),(.022,.060,.043),(.12,.24,.175)))
        jt=t.M('MINIMUM',sub(t,.575,saw(t,x,1.15)),sub(t,W,px)); c=t.mix(lt(t,jt,.014),c,(.05,.05,.05)); wear=t.noise(pos(t),.35,5,.6)
        nn=t.add('ShaderNodeBump',{'Strength':.10,'Distance':.05,'Height':add(t,mul(t,wn,.8),t.noise(pos(t),.8,3))}); return bsdf(t,c,add(t,.045,mul(t,t.ss(wear,.35,.8),.18)),normal=nn,spec=.85)
    mat('floor',floor)
    def shaftstone(a,b,c_,sc=1.5):
        def f(t):
            p=pos(t); n=t.noise(p,sc*1.7,7,.7); w=t.noise(p,sc*.8,6,.6); c=t.mix(t.ss(n,.40,.62),a,b); c=t.mix(sub(t,1,t.ss(ab(t,sub(t,w,.5)),0,.03)),c,c_); return bsdf(t,c,.16,spec=.55)
        return f
    mat('column',shaftstone((.030,.058,.046),(.115,.185,.145),(.42,.47,.42))); mat('porph',shaftstone((.105,.026,.036),(.20,.075,.08),(.32,.20,.19),3.)); mat('greycol',shaftstone((.20,.21,.22),(.42,.42,.41),(.10,.10,.11)))
    def carve(c0,holes):
        def f(t):
            s=sep(t,uv(t)); u,v=s[0],s[1]; pu=t.M('PINGPONG',u,1.); lf=mul(t,pu,1.); st=t.M('SINE',add(t,mul(t,v,15.),mul(t,lf,-6.5))); hole=mul(t,gt(t,st,.12),btw(t,lf,.13,.90)); st2=t.noise(xyz(t,pu,v),7.,2); hole=mul(t,hole,gt(t,st2,.36)); fi=t.noise(pos(t),2.5,5,.65)
            c=t.mix(t.ss(fi,.35,.75),c0,tuple(k*.62 for k in c0)); c=t.mix(mul(t,hole,holes),c,(.022,.02,.018)); return bsdf(t,c,.62,h=sub(t,1,hole),bs=.9,bd=.06)
        return f
    mat('lace',carve((.62,.60,.55),1.)); mat('frieze',carve((.40,.39,.365),.85))
    def white(t):
        p=pos(t); n=t.noise(p,1.4,7,.62); v=t.ss(ab(t,sub(t,n,.5)),0,.07); c=t.mix(v,(.33,.33,.33),(.56,.545,.51)); c=t.mix(mul(t,t.ss(t.noise(p,.25,5,.65),.45,.75),.45),c,(.24,.22,.19)); return bsdf(t,c,.42)
    mat('white',white)
    def sectile(t):
        """inlaid scrolls of white marble in dark ground, as on the arcade spandrels"""
        s=sep(t,uv(t)); x,y=s[0],s[1]; a=.66; ix=t.M('FLOOR',t.M('DIVIDE',x,a)); iy=t.M('FLOOR',t.M('DIVIDE',y,a)); fx=sub(t,t.M('FRACT',t.M('DIVIDE',x,a)),.5); fy=sub(t,t.M('FRACT',t.M('DIVIDE',y,a)),.5); d=t.M('SQRT',add(t,mul(t,fx,fx),mul(t,fy,fy))); th=t.M('ARCTAN2',fy,fx); sg=sub(t,mul(t,t.M('FLOORED_MODULO',add(t,ix,iy),2.),2.),1.)
        ring=btw(t,d,.41,.47); sp=mul(t,lt(t,ab(t,sub(t,t.M('FRACT',add(t,mul(t,mul(t,th,sg),.159),mul(t,d,2.6))),.5)),.13),btw(t,d,.17,.39)); pet=lt(t,d,add(t,.10,mul(t,t.M('SINE',mul(t,th,6.)),.045))); cor=t.M('LESS_THAN',sub(t,1.0,add(t,ab(t,fx),ab(t,fy))),.16); m=t.M('MAXIMUM',t.M('MAXIMUM',ring,sp),t.M('MAXIMUM',pet,cor)); fi=t.noise(pos(t),1.5,6,.65)
        wn=t.add('ShaderNodeTexWhiteNoise',{0:xyz(t,ix,iy)},noise_dimensions='3D').outputs[0]; bg=t.mix(fi,(.07,.073,.08),(.15,.15,.155)); disc=mul(t,lt(t,d,.40),gt(t,wn,.62)); bg=t.mix(disc,bg,t.mix(gt(t,wn,.82),(.14,.045,.045),(.05,.12,.09))); c=t.mix(m,bg,t.mix(fi,(.36,.345,.31),(.68,.655,.60))); c=t.mix(mul(t,t.ss(t.noise(pos(t),.3,5,.65),.45,.75),.45),c,(.13,.12,.105)); return bsdf(t,c,.30,h=m,bs=.25,bd=.02)
    mat('sectile',sectile)
    def mono(t):
        s=sep(t,uv(t)); ax,ay=ab(t,s[0]),ab(t,s[1]); d=t.M('SQRT',add(t,mul(t,ax,ax),mul(t,ay,ay))); m=t.M('MAXIMUM',btw(t,d,.80,1.),mul(t,lt(t,t.M('MINIMUM',ax,ay),.08),lt(t,d,.72))); m=t.M('MAXIMUM',m,mul(t,btw(t,t.M('SQRT',add(t,mul(t,ax,ax),t.M('POWER',sub(t,s[1],.5),2.))),.14,.25),lt(t,d,.8))); m=t.M('MAXIMUM',m,mul(t,btw(t,ax,.46,.60),lt(t,ay,.22)))
        return bsdf(t,t.mix(m,(.05,.046,.04),(.62,.60,.55)),.6,h=m,bs=.8,bd=.05)
    mat('mono',mono)
    # ---- metal, glass, light
    mat('gold',lambda t:bsdf(t,(.80,.55,.22),.28,1)); mat('bronze',lambda t:bsdf(t,t.mix(t.noise(pos(t),2.,5),(.10,.065,.035),(.24,.17,.09)),.42,.85)); mat('silver',lambda t:bsdf(t,(.90,.84,.72),t.M('ADD',.08,mul(t,t.noise(pos(t),3.,4),.22)),1)); mat('iron',lambda t:bsdf(t,(.05,.045,.04),.5,.6))
    mat('oil',lambda t:t.add('ShaderNodeEmission',{0:(1,.56,.20),1:22.0}),haze=False)
    mat('bowl',lambda t:bsdf(t,(.75,.55,.28),.12,em=(1,.55,.2),ems=.55))
    def glass(t):
        s=sep(t,uv(t)); bar=lambda x,w,k:lt(t,ab(t,sub(t,t.M('FRACT',x),.5)),k); a=bar(add(t,t.M('DIVIDE',s[0],.55),.5),0,.075); b=bar(t.M('DIVIDE',s[1],.62),0,.07)
        g=t.add('ShaderNodeMixShader',{0:.22,1:t.add('ShaderNodeBsdfTransparent',{0:(.86,.86,.82)}),2:t.add('ShaderNodeBsdfGlossy',{0:(.6,.65,.7),1:.12})})
        pn=t.add('ShaderNodeTexWhiteNoise',{0:xyz(t,t.M('FLOOR',add(t,t.M('DIVIDE',s[0],.55),.5)),t.M('FLOOR',t.M('DIVIDE',s[1],.62)))},noise_dimensions='3D').outputs[0]
        cam=t.add('ShaderNodeLightPath').outputs['Is Camera Ray']; cl=t.ss(t.noise(pos(t),.35,5,.6),.42,.64); sky=t.mix(cl,t.mix(t.ss(s[1],0.,3.6),(.62,.78,.95),(.24,.46,.86)),(.95,.96,.98)); w=t.add('ShaderNodeEmission',{0:(1,.55,.2),1:mul(t,t.scn('lights'),1.6)}); day=t.add('ShaderNodeEmission',{0:t.mix(cam,t.mix(pn,(.66,.83,1.),(.88,.95,1.)),sky),1:mul(t,t.scn('shaft'),mul(t,add(t,.7,mul(t,pn,.6)),t.M('SUBTRACT',34.,mul(t,cam,28.0))))}); g=t.add('ShaderNodeAddShader',{0:g,1:t.add('ShaderNodeAddShader',{0:w,1:day})})
        t.last=t.add('ShaderNodeMixShader',{0:t.M('MAXIMUM',a,b),1:g,2:t.add('ShaderNodeBsdfDiffuse',{0:t.mix(t.ss(t.scn('shaft'),0,.05),(.28,.25,.21),(.07,.065,.06))})}); return t.last
    mat('glass',glass); MATS['glass'].cycles.emission_sampling='FRONT_BACK'
    def beam(t):
        """sunbeam as a tube: brightness follows the chord through it, so the edges are soft from every side"""
        ge=t.add('ShaderNodeNewGeometry'); s=sep(t,uv(t)); dp=lambda a:t.add('ShaderNodeVectorMath',{0:t.attr(a).outputs['Vector'],1:ge.outputs['Incoming']},operation='DOT_PRODUCT').outputs['Value']; vx,vy=dp('bt'),dp('bu'); bc=sep(t,t.attr('bc').outputs['Vector']); dot=t.M('DIVIDE',add(t,mul(t,bc[0],vx),mul(t,bc[1],vy)),t.M('SQRT',add(t,add(t,mul(t,vx,vx),mul(t,vy,vy)),1e-6))); f=t.M('POWER',t.M('MAXIMUM',dot,0.),3.)
        f=mul(t,mul(t,f,t.ss(t.add('ShaderNodeCameraData').outputs['View Distance'],3.,20.)),add(t,add(t,.35,mul(t,t.ss(t.scn('T'),34.2,36.4),.65)),mul(t,t.ss(t.scn('T'),40.2,41.4),.9))); dr=V(t,'ADD',ge.outputs[0],xyz(t,mul(t,t.scn('T'),.10),mul(t,t.scn('T'),.06),mul(t,t.scn('T'),-.08))); n=add(t,.45,mul(t,mul(t,t.ss(t.noise(dr,.11,3,.5),.32,.68),add(t,.5,t.ss(t.noise(dr,.9,6,.68),.35,.72))),.8)); f=mul(t,mul(t,f,n),mul(t,t.M('EXPONENT',mul(t,s[1],-2.3)),t.ss(s[1],0,.05)))
        t.last=t.add('ShaderNodeAddShader',{0:t.add('ShaderNodeBsdfTransparent'),1:t.add('ShaderNodeEmission',{0:(1,.80,.52),1:mul(t,f,mul(t,t.scn('shaft'),mul(t,s[2],2.5)))})}); return t.last
    mat('beam',beam,False,False); MATS['beam'].cycles.emission_sampling='NONE'
    mat('robe',lambda t:bsdf(t,t.ramp(t.M('FRACT',mul(t,t.add('ShaderNodeObjectInfo').outputs['Random'],7.7)),[(0,(.52,.48,.40)),(.22,(.24,.055,.045)),(.38,(.40,.33,.23)),(.55,(.06,.085,.17)),(.70,(.36,.22,.09)),(.85,(.10,.12,.07)),(1,(.60,.57,.50))]),.88),chrono=False)
    mat('skin',lambda t:bsdf(t,(.38,.23,.15),.6),chrono=False); mat('hair',lambda t:bsdf(t,t.ramp(t.add('ShaderNodeObjectInfo').outputs['Random'],[(0,(.03,.02,.015)),(.6,(.10,.06,.035)),(1,(.5,.45,.38))]),.8),chrono=False)
    def cloth(seed,rp):
        def f(t):
            q=t.M('FRACT',mul(t,t.add('ShaderNodeObjectInfo').outputs['Random'],seed)); c=t.ramp(q,rp); c.color_ramp.interpolation='CONSTANT'; tc=t.add('ShaderNodeTexCoord').outputs['Object']; w=t.noise(tc,7.,5,.65); c=t.mix(mul(t,w,.6),c,(.05,.04,.035)); return bsdf(t,c,.92,h=w,bs=.25,bd=.02,spec=.15)
        return f
    mat('robe',cloth(7.7,[(0,(.50,.46,.38)),(.24,(.30,.24,.17)),(.42,(.19,.05,.04)),(.54,(.40,.35,.27)),(.72,(.10,.12,.16)),(.86,(.27,.17,.08))]),chrono=False)
    mat('cloak',cloth(13.3,[(0,(.13,.045,.05)),(.18,(.42,.38,.31)),(.36,(.045,.06,.11)),(.50,(.20,.14,.09)),(.66,(.09,.105,.07)),(.80,(.34,.20,.08)),(.92,(.55,.52,.46))]),chrono=False)
    mat('dark',lambda t:bsdf(t,(.015,.01,.008),.5),chrono=False)
    def carv(t):
        n=t.noise(pos(t),1.1,6,.65); c=t.mix(t.ss(n,.35,.7),(.80,.78,.72),(.52,.49,.43)); return bsdf(t,c,.55)
    mat('carv',carv); mat('slate',lambda t:bsdf(t,t.mix(t.noise(pos(t),1.6,6,.65),(.045,.048,.054),(.14,.145,.15)),.5)); mat('wax',lambda t:bsdf(t,(.75,.66,.45),.5),chrono=False); mat('flame',lambda t:t.add('ShaderNodeEmission',{0:(1,.55,.18),1:26.0}),False,False)
    mat('plaster',lambda t:bsdf(t,t.mix(t.ss(t.noise(pos(t),.35,6,.65),.4,.7),(.52,.43,.31),(.36,.28,.20)),.9)); mat('soil',lambda t:bsdf(t,(.07,.05,.03),.95)); mat('pond',lambda t:bsdf(t,(.018,.04,.042),.03,h=t.noise(t.add('ShaderNodeVectorMath',{0:pos(t),1:xyz(t,0,0,mul(t,t.scn('T'),.6))},operation='ADD').outputs[0],3.,3),bs=.35,bd=.06,spec=.8)); mat('jetw',lambda t:bsdf(t,(.85,.90,.92),.15,spec=.9))
    def courtm(t):
        s=sep(t,pos(t)); x,y=add(t,s[0],70.),s[1]; r=t.M('SQRT',add(t,mul(t,x,x),mul(t,y,y))); b=t.add('ShaderNodeTexBrick',{'Vector':xyz(t,s[0],y),'Color1':(.50,.47,.41),'Color2':(.33,.31,.275),'Mortar':(.10,.095,.075),'Scale':1.,'Mortar Size':.018,'Brick Width':1.75,'Row Height':.92,'Bias':0.},offset=.5)
        fi=t.noise(pos(t),1.3,7,.66); big=t.noise(pos(t),.12,5,.6); c=t.mix(mul(t,t.ss(fi,.40,.72),.5),b.outputs[0],(.20,.185,.16)); band=t.M('MAXIMUM',btw(t,r,6.1,6.7),mul(t,btw(t,ab(t,y),2.1,2.6),gt(t,r,6.7))); band=t.M('MAXIMUM',band,mul(t,btw(t,ab(t,x),2.1,2.6),gt(t,r,6.7))); band=t.M('MAXIMUM',band,btw(t,ab(t,y),18.6,19.2)); c=t.mix(mul(t,band,.85),c,t.mix(fi,(.10,.075,.07),(.24,.17,.15)))
        ray=mul(t,btw(t,r,4.9,6.1),gt(t,t.M('SINE',mul(t,t.M('ARCTAN2',y,x),24.)),0.)); c=t.mix(mul(t,ray,.7),c,(.17,.20,.185)); wet=mul(t,sub(t,1,t.ss(add(t,r,mul(t,big,3.)),6.2,8.2)),.8); c=t.mix(wet,c,t.vmul(c,(.55,.56,.58))); c=t.mix(mul(t,t.ss(big,.5,.7),.35),c,(.16,.16,.11))
        return bsdf(t,c,sub(t,.72,mul(t,wet,.5)),h=add(t,mul(t,b.outputs[1],-1.),mul(t,fi,.5)),bs=.5,bd=.03)
    mat('court',courtm)
