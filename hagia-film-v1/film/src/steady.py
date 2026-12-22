import bpy,math,json
from mathutils import Vector,noise,Matrix
def smooth(a,b,x): u=max(0,min(1,(x-a)/(b-a))); return u*u*u*(u*(6*u-15)+10)
SH={'fallIn':(108,lambda u:((-15.5+1.2*u,2.2,1.6),(6.5+1.*u,0,40-3*smooth(.55,1,u))),19,lambda u:.35+2.6*smooth(.28,.5,u)),
'quake':(88,lambda u:((-26.6+.5*u,-1.9,11.45),(-14,.9,17.6)),30,lambda u:.12+1.9*smooth(.10,.22,u)*(1-.5*smooth(.6,1,u)))}
old=lambda i,s,sk:sk*(noise.noise(Vector((i*.23,s,0)))+.6*noise.noise(Vector((i*.61,s,3))))
new=lambda i,s,sk:min(sk,.5)*1.0*(noise.noise(Vector((i*.035,s,0)))+.4*noise.noise(Vector((i*.10,s,3))))+.45*max(0,sk-.3)*(noise.noise(Vector((i*.23,s,0)))+.12*noise.noise(Vector((i*.61,s,3))))
out={}
for k,(n,fn,lens,shk) in SH.items():
    R=[]; f=lens/36*1920; 
    for i in range(n):
        u=i/n; p,t=map(Vector,fn(u)); e=(t-p).to_track_quat('-Z','Y').to_euler(); M=[]
        for h in(old,new): q=e.copy(); s=shk(u); q.x+=.02*h(i,1,s); q.z+=.02*h(i,5,s); q.y+=.012*h(i,9,s); M.append(q.to_matrix())
        zoom=1.075; Ko=Matrix(((f,0,-960),(0,-f,-540),(0,0,-1))); Kn=Matrix(((f*zoom,0,-960),(0,-f*zoom,-540),(0,0,-1)))   # camera looks along -Z, y up
        H=Ko@M[0].transposed()@M[1]@Kn.inverted(); z_=H[2][2]; R.append([[v/z_ for v in r] for r in H])       # new pixel -> old pixel
    out[k]=R; w=0
    for H in R:
        H=Matrix(H)
        for c in((0,0),(1920,0),(0,1080),(1920,1080)): v=H@Vector((*c,1)); x,y=v.x/v.z,v.y/v.z; w=max(w,-x,x-1920,-y,y-1080)
    print('H',k,'worst overshoot px',round(w))
json.dump(out,open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'steady.json'),'w'))
