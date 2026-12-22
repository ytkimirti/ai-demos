import re
def ed(p,*prs):
    s=open(p).read()
    for a,b in prs:
        assert a in s,(p,a[:60]); s=s.replace(a,b)
    open(p,'w').write(s)
ed('src/lib.py',
 ("(.85,.55,.18),.25,1),chrono=False)","(.85,.55,.18),.25,1))"),
 ("(.25,(.15,.165,.18)),(.55,(.27,.29,.30)),(.8,(.40,.41,.40))","(.25,(.15,.15,.145)),(.55,(.27,.268,.255)),(.8,(.41,.40,.375))"),
 ("return bsdf(t,t.mix(k,dirt,green),.95,h=f,bs=.6,bd=.3)","""s=t.add('ShaderNodeSeparateXYZ',{0:p}); X,Y=s.outputs[0],s.outputs[1]; now=t.ss(T,55,57.5)
        inb=lambda v,a,b:t.M('MULTIPLY',t.ss(v,a-14,a+14),t.M('SUBTRACT',1,t.ss(v,b-14,b+14))); park=t.M('MULTIPLY',inb(X,-112,54),inb(Y,-352,-74)); path=t.ss(t.M('ABSOLUTE',t.M('SUBTRACT',t.noise(p,.018,2,.4),.5)),.012,.03)
        north=t.M('MULTIPLY',t.ss(Y,66,95),t.M('MULTIPLY',t.ss(X,-190,-120),t.M('SUBTRACT',1,t.ss(Y,860,960)))); dirt=t.mix(now,dirt,t.mix(f,(.13,.125,.12),(.24,.23,.21))); c=t.mix(k,dirt,green)
        c=t.mix(t.M('MULTIPLY',t.ss(T,46,48),north),c,t.mix(f,(.05,.07,.02),(.12,.13,.05))); c=t.mix(t.M('MULTIPLY',now,park),c,t.mix(path,(.42,.38,.32),t.mix(f,(.045,.085,.02),(.12,.16,.05))))
        return bsdf(t,c,.95,h=f,bs=.6,bd=.3)"""),
 ("(.60,.55,.46),(.52,.36,.29)],2.4,3.1,.42)","(.60,.55,.46),(.52,.36,.29)],2.4,3.1,.20)"),("(1,.72,.40)),ems=t.M('MULTIPLY',on,3.0))","(1,.78,.50)),ems=t.M('MULTIPLY',on,6.0))"),
 ("    mat('hull',","    mat('oil',lambda t:t.add('ShaderNodeEmission',{0:(1,.58,.22),1:14.0}),haze=False)\n    mat('hull',"))
ed('src/hagia.py',
 ("wedge(b,x,sy*32.6,sy*pi/2,6.4,4.6,29.2,31.5","wedge(b,x,sy*32.6,sy*pi/2,6.6,4.75,29.2,31.5"),
 ("        while z<z1+1:\n            for i in range(n):","        while z<z1+1:\n            for i in range(n):\n                if R.random()<.30: continue"),
 ("R.random()<.35:\n","R.random()<.13:\n"),("R.random()<.75:\n","R.random()<.5:\n"),
 ("def atrium():","""def lamps():
    b=MB(); b.taf=lambda p:33.2+R.random()*.1   # hanging rings of oil lamps
    for cx,cy,r,z,n in((0,0,9.5,6.2,48),(0,0,5.2,7.4,28),(19,0,4.5,6.2,24),(-19,0,4.5,6.2,24)):
        b.rev((cx,cy,z),[(r-.06,0),(r+.06,0),(r+.06,.14),(r-.06,.14),(r-.06,0)],'gold',64,smooth=False)
        for i in range(n): a=2*pi*i/n; b.rev((cx+r*math.cos(a),cy+r*math.sin(a),z+.16),[(.05,0),(.09,.08),(.07,.22),(.01,.30)],'oil',6)
        for i in range(6): a=2*pi*i/6; b.q([(cx+r*math.cos(a),cy+r*math.sin(a),z),(cx+r*math.cos(a)+.03,cy+r*math.sin(a)+.03,z),(cx+.03,cy+.03,z+15),(cx,cy,z+15)],[(0,0)]*4,'gold')
    b.obj('oil_lamps')
def atrium():"""),("basilica(); atrium()","basilica(); atrium(); lamps()"))
ed('src/fx.py',("t.M('MULTIPLY',i,7.5)","t.M('MULTIPLY',i,5.5)"),
 ("for k in range(330):\n        a=R.gauss(0,1.1); tb=25.2+abs(R.gauss(0,1.2)); low=R.random()<.6","for k in range(300):\n        a=R.gauss(0,1.1); low=R.random()<.78; tb=(26.0 if low else 26.6)+abs(R.gauss(0,1.0))"),
 ("R.uniform(1.2,3),R.uniform(7,17),tb","R.uniform(1.,2.4),R.uniform(6,14),tb"),
 ("hw*max(.35,nrm.dot(-d))*1.3","hw*max(.35,nrm.dot(-d))*.8"),("ax,wd in((sd","ax,wd in(((sd"),("),(sd.cross(d),hw*1.6)): ax","),(sd.cross(d),hw))): ax"),
 ("nolight.append(b.obj('shafts'))","so=b.obj('shafts'); nolight.append(so)\n    for f,h in((0,True),(int(32.8*FPS),False),(int(44.6*FPS),True)): so.hide_render=h; so.keyframe_insert('hide_render',frame=f)"))
ed('src/film.py',
 ("(33.4,(.8,14,.5,0,0,.3,.3)),(35,(2.1,8,.5,0,0,1.0,.3)),(43.2,(1.9,8,.5,0,0,1.0,.3))","(33.4,(.5,14,.5,0,0,.05,.3)),(35,(1.3,3,.5,0,0,.16,.3)),(42.6,(1.4,3,.5,0,0,.16,.3))"),
 ("transparent_max_bounces=40","transparent_max_bounces=160"),("float(4.6*sm(-1.5,14,e)**.8)","float(7.5*sm(-1.5,14,e)**.8)"),("{0:col,1:.16}","{0:col,1:.125}"),
 ("(12,(-36,-108,30)),(16,(36,-104,50))","(12,(-34,-104,40)),(16,(36,-98,58))"),("(46.3,(-76,-7,9.5))","(46.3,(-74,-7,14))"),("(48,(-108,-34,25))","(48,(-104,-34,30))"),
 ("(62,(-40,-660,134)),(66,(-72,-745,138))","(62,(-28,-640,118)),(66,(-52,-700,112))"),("(62,(-10,-60,2)),(66,(-10,-60,8))","(62,(-10,-30,8)),(66,(-6,0,14))"),("(58,30),(66,36)","(58,31),(66,54)"),
 ("(28,(.25,34,.4,0,0,0,.6))","(28,(.55,34,.4,0,0,0,.6))"),("(28,(282,5)),(29.3,(290,-4))","(27.6,(278,8)),(29.4,(290,-4))"))
