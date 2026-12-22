import re
def ed(p,*prs):
    s=open(p).read()
    for a,b in prs:
        assert a in s,(p,a[:70]); s=s.replace(a,b)
    open(p,'w').write(s)
ed('src/lib.py',
 ("                Q([(a,o[1],d0),(b,o[1],d0),(b,o[1],d1),(a,o[1],d1)],mats[2])\n","                if o[1]>z0+.01: Q([(a,o[1],d0),(b,o[1],d0),(b,o[1],d1),(a,o[1],d1)],mats[2])\n"),
 ("    def mosaic(t):","    def mosaic(t,plain=False):"),("bnd=t.M('LESS_THAN',bandv,.10)","bnd=0.0 if plain else t.M('LESS_THAN',bandv,.10)"),
 ("    mat('mosaic',mosaic)","    mat('mosaic',mosaic); mat('mosaicp',lambda t:mosaic(t,True))"),("(.34,.34,.34)","(.55,.55,.55)"),("return bsdf(t,c,.34,","return bsdf(t,c,.30,"),
 ("c=t.mix(t.M('MULTIPLY',t.ss(n,.5,.8),.5),c,(.25,.14,.05))\n        nn","c=t.mix(t.M('MULTIPLY',t.ss(n,.40,.75),.75),c,(.24,.12,.045))\n        nn"))
s=open('src/hagia.py').read()
s=s.replace("(2.2,3.2),(.1,3.4)],'lead',28)","(2.2,3.2),(.1,3.4)],'lead',20,-pi/2,pi/2,True,a)")
s=s.replace("('wall','mosaic','mosaic')","('wall','mosaicp','mosaicp')").replace("for q in np.linspace(.03,1.35,14)],'mosaic',-.22","for q in np.linspace(.03,1.35,14)],'mosaicp',-.22")
i=s.index("        for i in range(6): a=2*pi*i/6; b.q([(cx+r*math.cos(a),cy+r*math.sin(a),z)"); j=s.index("\n",i)
s=s[:i]+"        for i in range(8): a=2*pi*i/8; X,Y=cx+r*math.cos(a),cy+r*math.sin(a); H=40 if cx else 46; b.q([(X,Y,z),(X+.02,Y+.02,z),(X+.02,Y+.02,H),(X,Y,H)],[(0,0)]*4,'gold')"+s[j:]
open('src/hagia.py','w').write(s)
ed('src/film.py',("(11,(118,12)),(16,(152,24)),(20.5,(205,24)),(24,(262,13))","(11,(112,9)),(18.6,(132,19)),(21.3,(205,30)),(24,(262,13))"),
 ("(66,(661,-2.6))","(66,(661,-1.9))"),("AgX - Medium High Contrast","AgX - High Contrast"),("{0:col,1:.125}","{0:col,1:.10}"),("float(7.5*sm","float(9.5*sm"),("5200.,5200.","2800.,2800."),
 ("(35,(1.9,3,","(35,(1.7,3,"),("(42.6,(1.9,3,","(42.6,(1.8,3,"),("(66,(1.75,15,.12,0,1.0,0,.7))","(66,(2.1,15,.12,0,1.0,0,.7))"),
 ("l.shadow_soft_size=.6; fr","l.shadow_soft_size=.6; l.use_shadow=False; fr"),("e*230000*","e*600000*"))
