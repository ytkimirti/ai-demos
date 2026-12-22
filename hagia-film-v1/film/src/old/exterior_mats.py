"""outside materials: exposed brick and ashlar with failing plaster, sheet lead, weathered stone, ground, dust volume"""
from lib import *
def build():
    uv=lambda t:t.attr('uvm').outputs['Vector']; pos=lambda t:t.add('ShaderNodeNewGeometry').outputs[0]
    def sep(t,v): s=t.add('ShaderNodeSeparateXYZ',{0:v}); return s.outputs[0],s.outputs[1],s.outputs[2]
    def brick(t,v,w,h,mort,c1,c2,cm,off=.5):
        return t.add('ShaderNodeTexBrick',{'Vector':v,'Color1':c1,'Color2':c2,'Mortar':cm,'Scale':1.0,'Mortar Size':mort,'Brick Width':w,'Row Height':h,'Bias':0.0},offset=off)
    def cell(t,x,y,w,h):
        """random value per block, rows shifted by half a block"""
        r=t.M('FLOOR',t.M('DIVIDE',y,h)); c=t.M('FLOOR',t.M('ADD',t.M('DIVIDE',x,w),t.M('MULTIPLY',r,.5)))
        n=t.add('ShaderNodeTexWhiteNoise',{0:t.add('ShaderNodeCombineXYZ',{0:c,1:r,2:3})},noise_dimensions='3D'); return n.outputs[0]
    up=lambda t:t.ss(sep(t,t.add('ShaderNodeNewGeometry').outputs['True Normal'])[2],.25,.7)
    def wall(t):
        v=uv(t); T=t.scn('T'); p=pos(t); X,Y,Z=sep(t,p); x,y,_=sep(t,v)
        big=t.noise(p,.16,8,.68); fine=t.noise(p,2.2,6,.65); st=t.noise(t.vmul(v,(.9,.07,1)),1.0,6,.62); st2=t.noise(t.vmul(v,(3.2,.10,1)),1.0,4,.6)
        b=brick(t,v,.62,.13,.022,(.345,.155,.098),(.235,.105,.068),(.40,.325,.24)); band=brick(t,v,1.5,.46,.016,(.47,.40,.30),(.33,.275,.205),(.22,.18,.14))
        # bands of ashlar between the brick, at the real spacing of a few courses per storey
        course=t.M('GREATER_THAN',t.M('FRACT',t.M('DIVIDE',y,3.22)),.714); raw=t.mix(course,b.outputs[0],band.outputs[0]); raw=t.mix(t.M('MULTIPLY',cell(t,x,y,1.5,.46),.35),raw,(.13,.10,.08))
        raw=t.mix(t.ss(t.noise(p,.35,5,.7),.52,.70),raw,(.40,.33,.27))
        lime=(.46,.385,.30); oldp=t.mix(t.ss(big,.35,.65),(.29,.155,.098),(.345,.225,.13)); stripe=t.M('GREATER_THAN',t.M('FRACT',t.M('DIVIDE',y,1.6)),.5)
        # today: dark red tympana, pale great arch, salmon east and west, faded pink towers
        aY=t.M('ABSOLUTE',Y); hi=t.M('GREATER_THAN',Z,23.0); aX=t.M('ABSOLUTE',X)
        M=t.M; gt=lambda v,k:M('GREATER_THAN',v,k); lt=lambda v,k:M('LESS_THAN',v,k); al=lambda *q:q[0] if len(q)==1 else M('MULTIPLY',q[0],al(*q[1:])); hi=gt(Z,20.9)
        ty=al(hi,lt(aX,11.36),gt(aY,16.5),lt(aY,20.72)); ar=al(hi,lt(aX,21.5),gt(aY,20.72),lt(aY,21.7)); gal=M('MULTIPLY',gt(aY,33.3),lt(Z,26.)); wst=M('MULTIPLY',lt(X,-21.),gt(Z,20.)); apx=M('MULTIPLY',gt(X,36.2),lt(aY,8.9)); est=M('MULTIPLY',gt(aX,20.72),lt(aY,33.2))
        fade=t.ss(M('ADD',M('MULTIPLY',big,.8),M('MULTIPLY',st,.35)),.42,.72); f2=t.ss(t.noise(p,.42,6,.7),.40,.66)
        pink=t.mix(fade,t.mix(f2,(.60,.30,.235),(.66,.41,.335)),t.mix(f2,(.63,.52,.43),(.50,.40,.325))); salm=t.mix(fade,(.52,.215,.125),(.58,.35,.235)); now=t.mix(est,pink,salm)
        now=t.mix(ar,now,t.mix(fade,(.64,.55,.45),t.mix(f2,(.50,.40,.32),(.60,.42,.33)))); now=t.mix(ty,now,t.mix(M('MULTIPLY',fade,.8),(.135,.024,.016),(.19,.050,.034))); now=t.mix(apx,now,t.mix(M('MULTIPLY',fade,.8),(.36,.085,.045),(.45,.16,.095)))
        c=t.mix(t.ss(T,30,44),lime,oldp); c=t.mix(t.ss(T,59.2,59.7),c,t.mix(stripe,(.58,.43,.24),(.44,.17,.10))); c=t.mix(t.ss(T,60.6,61.8),c,now)
        # how much render is left: whole in 537, patchy after centuries, renewed in 1849
        lim=t.M('ADD',.395,t.M('SUBTRACT',t.M('MULTIPLY',t.ss(T,26,44),.125),t.M('MULTIPLY',t.ss(T,59.2,59.7),t.M('ADD',.02,t.M('MULTIPLY',t.ss(Z,18,24),.10)))))
        gone=M('ADD',M('MULTIPLY',.085,M('SUBTRACT',1,t.ss(T,59.2,61.8))),M('ADD',M('MULTIPLY',gal,.115),M('MULTIPLY',wst,.10))); lim=M('ADD',lim,M('MULTIPLY',t.ss(T,30,44),gone)); lim=M('SUBTRACT',lim,M('MULTIPLY',ty,.12))
        k=t.M('ADD',t.M('MULTIPLY',big,.72),t.M('MULTIPLY',fine,.28)); cover=t.M('MULTIPLY',t.ss(k,lim,t.M('ADD',lim,.035)),t.ss(T,17.0,19.0)); rim=t.M('MULTIPLY',cover,t.M('SUBTRACT',1,t.ss(k,t.M('ADD',lim,.02),t.M('ADD',lim,.09))))
        c=t.mix(cover,raw,c); c=t.mix(t.M('MULTIPLY',rim,.45),c,(.20,.15,.11)); wet=t.ss(T,24,44)
        c=t.mix(t.M('MULTIPLY',t.ss(st,.48,.74),t.M('ADD',.50,t.M('MULTIPLY',wet,.24))),c,(.13,.105,.085)); c=t.mix(t.M('MULTIPLY',t.ss(st2,.52,.75),t.M('MULTIPLY',wet,.40)),c,(.62,.55,.46)); c=t.mix(.45,c,t.ramp(fine,[(.2,(.28,.27,.26)),(.8,(.78,.78,.78))]),'SOFT_LIGHT')
        h=t.M('ADD',t.M('MULTIPLY',t.M('SUBTRACT',1,b.outputs[1]),t.M('SUBTRACT',1,t.M('MULTIPLY',cover,.85))),t.M('ADD',t.M('MULTIPLY',cover,.9),t.M('MULTIPLY',fine,.8)))
        return bsdf(t,c,.9,h=h,bs=.8,bd=.07,spec=.2)
    mat('wall',wall)
    def stone(c1,c2,w,h,dark=.5,moss=.5,band=False):
        def f(t):
            v=uv(t); p=pos(t); x,y,_=sep(t,v); v=t.add('ShaderNodeVectorMath',{0:v,1:t.vmul(t.add('ShaderNodeVectorMath',{0:t.add('ShaderNodeTexNoise',{'Vector':v,'Scale':.55,'Detail':3.}).outputs[1],1:(.5,.5,.5)},operation='SUBTRACT').outputs[0],(.55,.16,0))},operation='ADD').outputs[0]; b=brick(t,v,w,h,.018,c1,c2,tuple(k*(.42 if w<1.04 or w>1.06 else .60) for k in c2)); x,y,_=sep(t,v); fi=t.noise(p,2.6,7,.7); big=t.noise(p,.22,7,.68); st=t.noise(t.vmul(v,(.8,.06,1)),1.0,6,.62); st2=t.noise(t.vmul(v,(2.8,.09,1)),1.0,4,.6); rn=cell(t,x,y,w,h)
            if w in(1.05,1.3):      # repairs of other centuries: smaller, redder or paler stones in patches
                b2=brick(t,v,w*.66,h*.74,.02,tuple(k*q for k,q in zip(c1,(1.0,.88,.76))),tuple(k*.72 for k in c2),tuple(k*.5 for k in c2)); pm=t.ss(t.noise(p,.17,5,.6),.53,.55); r2_=cell(t,x,y,w*.66,h*.74)
                c=t.mix(pm,t.mix(t.M('MULTIPLY',rn,.60),b.outputs[0],tuple(k*.40 for k in c2)),t.mix(t.M('MULTIPLY',r2_,.60),b2.outputs[0],tuple(k*.45 for k in c2)))
            else: c=t.mix(t.M('MULTIPLY',rn,.42),b.outputs[0],tuple(k*.45 for k in c2)); c=t.mix(t.M('MULTIPLY',t.ss(big,.45,.68),.55),c,(.20,.175,.145))
            c=t.mix(t.M('MULTIPLY',t.ss(st,.47,.72),dark),c,(.085,.078,.066)); c=t.mix(t.M('MULTIPLY',t.ss(st2,.55,.75),dark*.5),c,(.66,.60,.50))
            c=t.mix(t.M('MULTIPLY',t.M('MULTIPLY',t.ss(fi,.42,.6),t.ss(big,.44,.6)),t.M('MULTIPLY',t.M('ADD',.35,up(t)),moss)),c,(.075,.085,.030)); c=t.mix(.5,c,t.ramp(fi,[(.15,(.25,.25,.25)),(.85,(.80,.80,.80))]),'SOFT_LIGHT')
            return bsdf(t,c,.88,h=t.M('ADD',t.M('MULTIPLY',t.M('SUBTRACT',1,b.outputs[1]),1.2),t.M('ADD',t.M('MULTIPLY',fi,.7),t.M('MULTIPLY',rn,.5))),bs=.85,bd=.06,spec=.2)
        return f
    mat('stone',stone((.52,.45,.36),(.38,.33,.26),1.3,.55,.6)); mat('minstone',stone((.52,.435,.325),(.365,.30,.22),1.05,.46,.52,.35)); mat('minbrick',stone((.40,.165,.095),(.28,.105,.062),.4,.12,.45,.1)); mat('paving',stone((.40,.36,.31),(.27,.245,.21),1.4,.9,.3,.5))
    mat('marb',stone((.60,.555,.475),(.53,.485,.41),1.5,.62,.38,.10))
    def paint(c1,c2):
        def f(t):
            p=pos(t); v=uv(t); n=t.noise(p,.5,6,.7); st=t.noise(t.vmul(v,(1.2,.07,1)),1.0,6,.62); c=t.mix(t.ss(n,.38,.66),c1,c2); c=t.mix(t.M('MULTIPLY',t.ss(st,.48,.72),.55),c,(.13,.10,.075)); return bsdf(t,t.mix(t.M('GREATER_THAN',t.scn('T'),58.),(.42,.35,.27),c),.9,h=t.noise(p,3,6,.7),bs=.6,bd=.04,spec=.2)
        return f
    mat('tymst',paint((.56,.47,.35),(.40,.31,.22))); mat('apst',paint((.60,.36,.17),(.50,.24,.12)))
    def pane(gx,gy,bar,cb):
        def f(t):
            v=uv(t); x,y,_=sep(t,v); M=t.M; fr=lambda a,g:M('ABSOLUTE',M('SUBTRACT',M('FRACT',M('ADD',M('DIVIDE',a,g),.5)),.5)); bx=M('MAXIMUM',M('LESS_THAN',fr(x,gx),bar),M('LESS_THAN',fr(y,gy),bar))
            r=t.add('ShaderNodeTexWhiteNoise',{0:t.add('ShaderNodeCombineXYZ',{0:M('FLOOR',M('ADD',M('DIVIDE',x,gx),.0)),1:M('FLOOR',M('DIVIDE',y,gy)),2:1})},noise_dimensions='3D').outputs[0]
            c=t.mix(bx,t.mix(r,(.012,.014,.017),(.05,.055,.06)),cb); h=M('MULTIPLY',bx,1.); P_=pos(t); Z_=sep(t,P_)[2]; room=M('ADD',.05,M('MULTIPLY',t.ss(t.noise(P_,.16,2,.5),.50,.60),.55)); room=t.mix(t.ss(Z_,24.5,26.),room,(.13,.13,.13)); lit=M('MULTIPLY',M('MULTIPLY',M('SUBTRACT',1,bx),t.scn('lights')),M('MULTIPLY',room,M('ADD',.55,M('MULTIPLY',r,.7))))
            return bsdf(t,c,M('ADD',.16,M('MULTIPLY',bx,.7)),h=h,bs=.8,bd=.05,em=(1,.55,.20),ems=lit)
        return f
    mat('glassx',pane(.36,.36,.13,(.50,.46,.39))); mat('lattice',pane(.24,.24,.22,(.50,.45,.36)))
    mat('weed',lambda t:bsdf(t,t.mix(t.noise(pos(t),1.7,3),(.045,.075,.018),(.19,.19,.06)),.85,spec=.15))
    mat('hstone',stone((.52,.45,.36),(.38,.33,.26),1.9,1.2,.2),chrono=False)
    def lead(tone,dirt):
        def f(t):
            v=uv(t); p=pos(t); x,y,_=sep(t,v); fx=t.M('ABSOLUTE',t.M('SUBTRACT',t.M('FRACT',t.M('DIVIDE',x,.95)),.5)); seam=t.ss(fx,.42,.475); lap=t.ss(t.M('ABSOLUTE',t.M('SUBTRACT',t.M('FRACT',t.M('ADD',t.M('DIVIDE',y,1.9),t.M('MULTIPLY',t.M('FLOOR',t.M('DIVIDE',x,.95)),.37))),.5)),.475,.495)
            n=t.noise(p,.45,7,.68); st=t.noise(t.vmul(v,(1.3,.10,1)),1.0,6,.62); r=t.add('ShaderNodeTexWhiteNoise',{0:t.add('ShaderNodeCombineXYZ',{0:t.M('FLOOR',t.M('ADD',t.M('DIVIDE',x,.95),.0)),1:t.M('FLOOR',t.M('ADD',t.M('DIVIDE',y,1.9),t.M('MULTIPLY',t.M('FLOOR',t.M('DIVIDE',x,.95)),.37)))})},noise_dimensions='3D').outputs[0]
            c=t.ramp(t.M('ADD',t.M('MULTIPLY',n,.65 if tone<.6 else .42),t.M('MULTIPLY',r,.35 if tone<.6 else .55)),[(.22,tuple(tone*k for k in(.40,.41,.42))),(.5,tuple(tone*k for k in(.68,.69,.69))),(.8,tuple(tone*k for k in(1.0,1.0,.98)))])
            c=t.mix(t.M('MULTIPLY',t.ss(st,.50,.78),.55),c,tuple(tone*k for k in(1.25,1.24,1.18))); c=t.mix(t.M('MULTIPLY',t.ss(t.noise(t.vmul(v,(2.6,.12,1)),1.0,5,.6),.52,.72),dirt),c,(.055,.053,.050)); c=t.mix(t.M('MULTIPLY',t.M('MAXIMUM',seam,lap),.6),c,(.05,.055,.06))
            return bsdf(t,c,t.M('ADD',.42,t.M('MULTIPLY',n,.25)),.35,h=t.M('ADD',t.M('ADD',t.M('MULTIPLY',seam,1.3),t.M('MULTIPLY',lap,.4)),t.M('ADD',t.M('MULTIPLY',n,.6),t.M('MULTIPLY',r,.25))),bs=.8,bd=.07)
        return f
    mat('lead',lead(.36,.5)); mat('leadp',lead(.50,.34)); mat('leadd',lead(.095,.4))
    def tile(t):
        v=uv(t); x,y,_=sep(t,v); w=t.M('SINE',t.M('MULTIPLY',x,24)); lap=t.ss(t.M('FRACT',t.M('DIVIDE',y,.42)),.0,.25); n=t.noise(pos(t),.5,6,.7); o=t.add('ShaderNodeObjectInfo'); r=o.outputs['Random']; r2=t.M('FRACT',t.M('MULTIPLY',r,17.3)); rn=t.add('ShaderNodeTexWhiteNoise',{0:t.add('ShaderNodeCombineXYZ',{0:t.M('FLOOR',t.M('DIVIDE',x,.262)),1:t.M('FLOOR',t.M('DIVIDE',y,.42)),2:r})},noise_dimensions='3D').outputs[0]
        c=t.ramp(t.M('ADD',t.M('ADD',t.M('MULTIPLY',n,.40),t.M('MULTIPLY',r,.48)),t.M('MULTIPLY',rn,.12)),[(.16,(.085,.050,.036)),(.36,(.185,.078,.045)),(.55,(.27,.115,.062)),(.70,(.27,.165,.105)),(.88,(.36,.25,.165))]); c=t.mix(t.M('MULTIPLY',r2,.35),c,(.15,.135,.115)); c=t.mix(t.M('MULTIPLY',t.ss(t.noise(pos(t),.9,5,.7),.52,.68),.5),c,(.07,.066,.045))
        return bsdf(t,t.mix(t.M('MULTIPLY',t.M('SUBTRACT',1,t.M('MULTIPLY',t.ss(w,-1,.2),t.M('ADD',.4,t.M('MULTIPLY',lap,.6)))),.65),c,(.045,.026,.02)),.88,h=t.M('ADD',w,t.M('MULTIPLY',lap,.6)),bs=.6,bd=.07,spec=.2)
    mat('tile',tile)
    def timber(t):
        v=uv(t); x,y,_=sep(t,v); r=t.add('ShaderNodeObjectInfo').outputs['Random']; r2_=t.M('FRACT',t.M('MULTIPLY',r,13.7)); fx=t.M('ABSOLUTE',t.M('SUBTRACT',t.M('FRACT',t.M('DIVIDE',x,1.55)),.5)); fy=t.M('ABSOLUTE',t.M('SUBTRACT',t.M('FRACT',t.M('DIVIDE',t.M('SUBTRACT',y,.55),3.0)),.52))
        win=t.M('MULTIPLY',t.M('LESS_THAN',fx,.22),t.M('LESS_THAN',fy,.27)); fr=t.M('MULTIPLY',t.M('LESS_THAN',fx,.285),t.M('LESS_THAN',fy,.31)); shut=t.M('GREATER_THAN',t.add('ShaderNodeTexWhiteNoise',{0:t.add('ShaderNodeCombineXYZ',{0:t.M('FLOOR',t.M('DIVIDE',x,1.55)),1:t.M('FLOOR',t.M('DIVIDE',y,3.0)),2:t.M('MULTIPLY',r,99)})},noise_dimensions='3D').outputs[0],.62)
        pal=t.ramp(r2_,[(0,(.125,.075,.045)),(.12,(.25,.19,.135)),(.24,(.36,.24,.10)),(.36,(.27,.075,.045)),(.48,(.40,.35,.27)),(.60,(.16,.115,.085)),(.70,(.17,.20,.19)),(.80,(.44,.33,.20)),(.90,(.21,.155,.12)),(1.,(.33,.145,.09))]); pal.color_ramp.interpolation='CONSTANT'
        pl=t.ss(t.M('FRACT',t.M('DIVIDE',y,.24)),.0,.18); n=t.noise(t.vmul(pos(t),(1,1,.25)),1.1,6,.68); c=t.mix(t.M('MULTIPLY',t.ss(n,.45,.72),.55),pal,(.11,.095,.08)); c=t.mix(t.M('MULTIPLY',t.M('SUBTRACT',1,pl),.45),c,(.04,.03,.02)); c=t.mix(fr,c,t.mix(.5,pal,(.50,.44,.35))); c=t.mix(win,c,t.mix(shut,(.022,.024,.028),(.17,.12,.08)))
        return bsdf(t,c,t.M('SUBTRACT',.88,t.M('MULTIPLY',win,.45)),h=t.M('ADD',pl,t.M('MULTIPLY',fr,2)),bs=.5,bd=.05,spec=.25)
    mat('hott',timber,chrono=False)
    mat('hmas',lambda t:bsdf(t,t.mix(t.ss(t.noise(pos(t),.7,6,.7),.42,.66),t.mix(t.M('FRACT',t.M('MULTIPLY',t.add('ShaderNodeObjectInfo').outputs['Random'],5.3)),(.44,.39,.31),(.35,.27,.195)),(.21,.17,.135)),.92,h=t.noise(pos(t),3,5,.7),bs=.7,bd=.08,spec=.2),chrono=False)
    mat('htrim',lambda t:bsdf(t,t.mix(t.noise(pos(t),1.3,4),(.12,.085,.055),(.30,.24,.17)),.85,spec=.2),chrono=False)
    mat('street',stone((.30,.265,.22),(.20,.175,.145),.55,.40,.25,.35))
    def ground(t):
        p=pos(t); n=t.noise(p,.012,8,.6); f=t.noise(p,.35,8,.72); g=t.noise(p,3.0,5,.7); T=t.scn('T'); X,Y,_=sep(t,p); green=t.mix(t.M('MULTIPLY',t.M('ADD',f,g),.5),(.030,.042,.012),(.20,.175,.085)); dirt=t.mix(f,(.085,.062,.042),(.25,.20,.145)); dirt=t.mix(t.M('MULTIPLY',t.ss(g,.45,.7),.5),dirt,(.30,.25,.19))
        inb=lambda v,a,b,s=14:t.M('MULTIPLY',t.ss(v,a-s,a+s),t.M('SUBTRACT',1,t.ss(v,b-s,b+s)))
        k=t.ss(t.M('ADD',t.M('MULTIPLY',t.noise(p,.045,7,.65),.7),t.M('MULTIPLY',f,.3)),t.M('SUBTRACT',.66,t.M('MULTIPLY',t.ss(T,44,48),.16)),.62); now=t.ss(T,59.8,61.4); park=t.M('MULTIPLY',inb(X,-112,54),inb(Y,-352,-74)); path=t.ss(t.M('ABSOLUTE',t.M('SUBTRACT',t.noise(p,.018,2,.4),.5)),.012,.03)
        # trodden ways between the houses
        way=t.M('SUBTRACT',1,t.ss(t.M('ABSOLUTE',t.M('SUBTRACT',t.noise(p,.011,3,.5),.5)),.010,.028))
        north=t.M('MULTIPLY',t.ss(Y,66,95),t.M('MULTIPLY',t.ss(X,-190,-120),t.M('SUBTRACT',1,t.ss(Y,860,960)))); c=t.mix(k,dirt,green); c=t.mix(t.M('MULTIPLY',t.ss(t.M('ADD',way,t.M('MULTIPLY',t.M('SUBTRACT',f,.5),1.6)),.35,.75),.55),c,t.mix(g,(.17,.135,.095),(.28,.235,.18))); c=t.mix(now,c,t.mix(f,(.10,.10,.10),(.22,.21,.20)))
        c=t.mix(t.M('MULTIPLY',t.ss(T,46,48),north),c,t.mix(f,(.040,.058,.016),(.11,.12,.045))); c=t.mix(t.M('MULTIPLY',now,park),c,t.mix(path,(.42,.38,.32),t.mix(f,(.035,.075,.015),(.11,.15,.045))))
        return bsdf(t,c,.95,h=t.M('ADD',f,t.M('MULTIPLY',g,.4)),bs=.8,bd=.4,spec=.15)
    mat('ground',ground,chrono=False)
    rnd=lambda t:t.add('ShaderNodeObjectInfo').outputs['Random']; r2=lambda t,k:t.M('FRACT',t.M('MULTIPLY',rnd(t),k))
    mat('cloth',lambda t:bsdf(t,t.ramp(rnd(t),[(0,(.42,.34,.24)),(.22,(.26,.07,.045)),(.42,(.05,.075,.14)),(.58,(.11,.13,.06)),(.75,(.46,.41,.34)),(.9,(.05,.045,.04))]),.95,spec=.1),chrono=False)
    mat('cloth2',lambda t:bsdf(t,t.ramp(r2(t,7.3),[(0,(.07,.05,.04)),(.25,(.33,.20,.09)),(.5,(.13,.05,.05)),(.7,(.07,.10,.12)),(.85,(.50,.44,.36))]),.95,spec=.1),chrono=False)
    mat('skin',lambda t:bsdf(t,t.mix(r2(t,3.1),(.42,.24,.15),(.24,.125,.075)),.6),chrono=False); mat('linen',lambda t:bsdf(t,t.mix(t.ss(r2(t,5.7),.75,.8),(.62,.58,.50),(.32,.08,.05)),.95,spec=.1),chrono=False)
    mat('hair',lambda t:bsdf(t,t.mix(r2(t,2.7),(.018,.012,.008),(.10,.06,.035)),.8),chrono=False); mat('fireglow',lambda t:t.add('ShaderNodeEmission',{0:(1,.30,.045),1:t.M('MULTIPLY',t.M('MULTIPLY',t.scn('fire'),6),t.ss(t.noise(t.add('ShaderNodeVectorMath',{0:t.vmul(pos(t),(1,1,.6)),1:t.add('ShaderNodeCombineXYZ',{2:t.M('MULTIPLY',t.scn('T'),-3)})},operation='ADD').outputs[0],.45,4,.65),.32,.72))}),haze=False)
    mat('awning',lambda t:bsdf(t,t.mix(t.M('GREATER_THAN',t.M('FRACT',t.M('DIVIDE',sep(t,uv(t))[0],.9)),.5),t.ramp(r2(t,4.1),[(0,(.40,.10,.05)),(.5,(.10,.16,.20)),(.8,(.36,.26,.10))]),(.55,.49,.39)),.95,spec=.1),chrono=False)
    mat('jet',lambda t:t.add('ShaderNodeMixShader',{0:t.M('MULTIPLY',t.ss(t.noise(t.add('ShaderNodeVectorMath',{0:t.vmul(pos(t),(2,2,.5)),1:t.add('ShaderNodeCombineXYZ',{2:t.M('MULTIPLY',t.scn('T'),-6)})},operation='ADD').outputs[0],1.6,4,.7),.40,.70),.55),1:t.add('ShaderNodeBsdfTransparent'),2:t.add('ShaderNodeEmission',{0:(.70,.85,1.),1:t.M('ADD',.15,t.M('MULTIPLY',t.scn('lights'),.8))})}),haze=False)
    # the dust of 558: a cloud that grows self similarly, lit by the real sun, as a true volume
    m=bpy.data.materials.new('dustvol'); m.use_nodes=True; m.node_tree.nodes.clear(); t=NT(m.node_tree); T=t.scn('T'); p=t.add('ShaderNodeNewGeometry').outputs[0]; X,Y,Z=sep(t,p); a=t.M('MAXIMUM',0,t.M('SUBTRACT',T,24.0)); b=t.M('MAXIMUM',0,t.M('SUBTRACT',T,26.15))
    grow=lambda s,r0,r1,k:t.M('ADD',r0,t.M('MULTIPLY',r1,t.M('SUBTRACT',1,t.M('EXPONENT',t.M('MULTIPLY',s,-k)))))
    rx=t.M('ADD',grow(a,5,9,.8),grow(b,0,58,.62)); ry=t.M('ADD',grow(a,7,7,.8),grow(b,0,40,.62)); rz=t.M('ADD',grow(a,7,7,.8),grow(b,0,44,.55)); cz=t.M('ADD',t.M('SUBTRACT',34,t.M('MULTIPLY',t.ss(T,24.1,26.4),20)),t.M('MULTIPLY',b,3.2)); cx=t.M('ADD',11,t.M('MULTIPLY',t.ss(T,25.7,28.4),9))
    q=t.add('ShaderNodeCombineXYZ',{0:t.M('DIVIDE',t.M('SUBTRACT',X,cx),rx),1:t.M('DIVIDE',Y,ry),2:t.M('DIVIDE',t.M('SUBTRACT',Z,cz),rz)}).outputs[0]; r=t.add('ShaderNodeVectorMath',{0:q},operation='LENGTH').outputs['Value']
    dr=t.add('ShaderNodeVectorMath',{0:q,1:t.add('ShaderNodeCombineXYZ',{0:t.M('MULTIPLY',T,.05),2:t.M('MULTIPLY',T,-.22)})},operation='ADD').outputs[0]
    n=t.noise(dr,1.55,3,.5); n2=t.noise(dr,4.2,6,.62); w=t.M('ADD',t.M('MULTIPLY',t.M('SUBTRACT',n,.5),1.5),t.M('MULTIPLY',t.M('ABSOLUTE',t.M('SUBTRACT',n2,.5)),-1.15)); f=t.ss(t.M('ADD',t.M('SUBTRACT',1.05,r),w),.0,.20)
    D=t.M('MULTIPLY',t.M('ADD',t.M('MULTIPLY',t.ss(T,24.1,25.4),.035),t.M('MULTIPLY',t.ss(T,26.0,27.0),.17)),t.M('SUBTRACT',1,t.ss(T,29.2,31.1))); f=t.M('MULTIPLY',f,t.M('GREATER_THAN',Z,-1))
    vs=t.add('ShaderNodeVolumePrincipled'); vs.inputs['Color'].default_value=(.90,.75,.57,1); t.put(vs.inputs['Density'],t.M('MULTIPLY',f,D)); vs.inputs['Anisotropy'].default_value=.25; t.l.new(vs.outputs[0],t.add('ShaderNodeOutputMaterial').inputs['Volume']); MATS['dustvol']=m
    # the fire of 532: flames and smoke as one volume that hugs the two roof levels and leans with the wind
    m=bpy.data.materials.new('firevol'); m.use_nodes=True; m.node_tree.nodes.clear(); t=NT(m.node_tree); T=t.scn('T'); X,Y,Z=sep(t,t.add('ShaderNodeNewGeometry').outputs[0]); aY=t.M('ABSOLUTE',Y); M=t.M
    nave=M('LESS_THAN',aY,12.); roof=M('ADD',M('MULTIPLY',nave,M('SUBTRACT',24.2,M('MULTIPLY',aY,.55))),M('MULTIPLY',M('SUBTRACT',1,nave),M('SUBTRACT',13.7,M('MULTIPLY',M('SUBTRACT',aY,12),.30)))); dz=M('SUBTRACT',Z,roof); up_=M('MAXIMUM',dz,0)
    x1=M('SUBTRACT',X,M('MULTIPLY',up_,.30)); y1=M('SUBTRACT',Y,M('MULTIPLY',up_,.14)); V=lambda a,b,c:t.add('ShaderNodeCombineXYZ',{0:a,1:b,2:c}).outputs[0]; box=lambda v,a,b,s:M('MULTIPLY',t.ss(v,a,a+s),M('SUBTRACT',1,t.ss(v,b-s,b)))
    life=M('SUBTRACT',1,M('MULTIPLY',.95,t.ss(T,4.4,7.6))); patch=t.ss(t.noise(V(x1,y1,M('MULTIPLY',T,2.2)),.105,2,.55),.36,.60); Hf=M('ADD',.6,M('MULTIPLY',M('MULTIPLY',patch,11.5),life))
    wob=t.add('ShaderNodeTexNoise',{'Vector':V(M('MULTIPLY',x1,.30),M('MULTIPLY',y1,.30),M('SUBTRACT',M('MULTIPLY',dz,.16),M('MULTIPLY',T,1.1))),'Scale':1.0,'Detail':2.0}); wv=t.add('ShaderNodeVectorMath',{0:t.add('ShaderNodeVectorMath',{0:wob.outputs[1],1:(.5,.5,.5)},operation='SUBTRACT').outputs[0],1:(1.5,1.5,.6)},operation='MULTIPLY').outputs[0]
    q=t.add('ShaderNodeVectorMath',{0:V(M('MULTIPLY',x1,.52),M('MULTIPLY',y1,.52),M('SUBTRACT',M('MULTIPLY',dz,.15),M('MULTIPLY',T,1.7))),1:wv},operation='ADD').outputs[0]; rd=M('SUBTRACT',1,M('MULTIPLY',2,M('ABSOLUTE',M('SUBTRACT',t.noise(q,1.0,4,.60),.5))))
    I=M('SUBTRACT',1,M('DIVIDE',up_,Hf)); foot=M('MULTIPLY',box(x1,-49,32,2.),box(y1,-28,28,1.5)); f=M('MULTIPLY',M('MULTIPLY',t.ss(M('ADD',rd,M('MULTIPLY',I,.75)),1.28,1.50),t.ss(dz,-.9,.2)),M('MULTIPLY',foot,t.ss(Hf,.7,2.))); heat=M('MULTIPLY',f,M('ADD',.30,M('MULTIPLY',.7,M('MAXIMUM',I,0))))
    x2=M('SUBTRACT',X,M('MULTIPLY',up_,.62)); y2=M('SUBTRACT',Y,M('MULTIPLY',up_,.28)); w2=M('MULTIPLY',up_,.22); bl=t.noise(V(M('MULTIPLY',x2,.055),M('MULTIPLY',y2,.055),M('SUBTRACT',M('MULTIPLY',Z,.050),M('MULTIPLY',T,.42))),1.0,4,.62)
    fo2=M('MULTIPLY',t.ss(M('ADD',x2,w2),-48,-36),M('MULTIPLY',M('SUBTRACT',1,t.ss(M('SUBTRACT',x2,w2),20,34)),M('MULTIPLY',t.ss(M('ADD',y2,w2),-26,-14),M('SUBTRACT',1,t.ss(M('SUBTRACT',y2,w2),14,26)))))
    sm_=M('MULTIPLY',M('MULTIPLY',t.ss(bl,.45,.60),t.ss(dz,1.5,11)),M('MULTIPLY',fo2,M('MULTIPLY',M('SUBTRACT',1,t.ss(Z,46,75)),M('SUBTRACT',1,t.ss(T,6.6,9.4)))))
    vs=t.add('ShaderNodeVolumePrincipled'); vs.inputs['Color'].default_value=(.34,.31,.29,1); vs.inputs['Anisotropy'].default_value=.3; t.put(vs.inputs['Density'],M('ADD',M('MULTIPLY',sm_,.20),M('MULTIPLY',f,.06)))
    t.put(vs.inputs['Emission Color'],t.ramp(heat,[(.0,(1,.19,.008)),(.30,(1,.26,.02)),(.60,(1,.36,.045)),(1.,(1,.50,.11))]).outputs[0]); t.put(vs.inputs['Emission Strength'],M('MULTIPLY',M('ADD',M('MULTIPLY',heat,.12),M('MULTIPLY',M('MULTIPLY',sm_,t.ss(bl,.44,.66)),M('MULTIPLY',.022,M('EXPONENT',M('DIVIDE',up_,-9))))),t.scn('fire'))); t.l.new(vs.outputs[0],t.add('ShaderNodeOutputMaterial').inputs['Volume']); MATS['firevol']=m
