def ed(p,*prs):
    s=open(p).read()
    for a,b in prs:
        assert a in s,(p,a[:70]); s=s.replace(a,b)
    open(p,'w').write(s)
ed('src/film.py',("(27.6,(278,8)),(29.4,(290,-4)),(30.4,(450,-3)),(31.6,(465,18))","(28.2,(280,6)),(29.3,(292,-3.5)),(30.0,(448,-3.5)),(30.8,(458,5)),(31.8,(468,20))"),
 ("(29.8,(.8,30,.05,0,0,0,.5))","(29.6,(2.3,24,.06,0,0,0,.5))"),("(31.6,(.2,20,.4,","(31.0,(.7,20,.35,"),
 ("    l=bpy.data.lights.new('bounce'","    l=bpy.data.lights.new('moon','SUN'); o=bpy.data.objects.new('moon',l); sc.collection.objects.link(o); l.color=(.42,.58,1); l.angle=.01; o.rotation_euler=(math.radians(48),0,math.radians(-20)); fr=[0,int(28.4*FPS),int(29.3*FPS),int(30.1*FPS),int(31.0*FPS)]; fc(l,'energy',[.02,0.,.42,.42,0.],frames=fr)\n    l=bpy.data.lights.new('bounce'"))
ed('src/fx.py',("for k in range(150): tb=R.uniform(8.5,20)","for k in range(45): tb=R.uniform(9.5,20)"))
