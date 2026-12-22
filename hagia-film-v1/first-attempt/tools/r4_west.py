"""camera of the west photo from the solved building, then measures on the west front"""
import sys,json,numpy as np; sys.path.insert(0,'tools'); import r4_solve as R
R.PH['west']=dict(h=1280,s=1.28,o=(0,0))
P=[((0,0,63.3),(645,298)),((-15.2,-33,40.3),(932,597)),((15.2,-33,40.3),(1210,629)),((-18.6,-33,22.2),(889,898)),((-11.4,-33,22.2),(963,895)),((11.4,-33,22.2),(1172,912)),((18.7,-33,22.2),(1233,910)),((-20.4,-20.6,41.0),(703,583)),((-20.4,20.6,41.0),(204,605)),((-52.3,-33.1,69.8),(487,14)),((46.5,-33,68.3),(1430,268)),((52,36.4,69.9),(726,306)),((-18.7,-33,35.4),(889,676)),((18.7,-33,35.4),(1234,709))]
def f(v): return np.concatenate([np.clip(R.proj(v*np.array([1,1,1,.1,.1,.1,20]),'west',X)[0]-np.array(u)*1.28,-25,25) for X,u in P])
best=None
for st in((-150,-110,25,36,5,0,2500),(-200,-150,25,37,5,0,3500),(-250,-150,30,31,4,0,4500)):
    v=np.array(st,float)/np.array([1,1,1,.1,.1,.1,20]); lam=1; r=f(v)
    for _ in range(300):
        J=np.stack([(f(v+np.eye(7)[i]*1e-4)-r)/1e-4 for i in range(7)],1); H=J.T@J; d=np.linalg.solve(H+lam*np.diag(np.diag(H)+1e-9),J.T@r); n=f(v-d)
        if n@n<r@r: v,r,lam=v-d,n,max(lam*.4,1e-9)
        else: lam*=3
        if lam>1e12: break
    if best is None or r@r<best[1]@best[1]: best=(v,r)
v,r=best; c=v*np.array([1,1,1,.1,.1,.1,20]); print(c.round(2),r.reshape(-1,2).round(0).tolist())
D=json.load(open('ref/r4/solve.json')); D['cams']['west']=c.tolist(); json.dump(D,open('ref/r4/solve.json','w'))
def on(ax,val,pts):
    x,y,z,a,p,q,F=c; a,p,q=np.radians([a,p,q]); A=np.array([np.cos(p)*np.cos(a),np.cos(p)*np.sin(a),np.sin(p)]); B=np.array([np.sin(a),-np.cos(a),0]); U=np.cross(B,A); B,U=B*np.cos(q)+U*np.sin(q),U*np.cos(q)-B*np.sin(q)
    for u,w in pts: d=A*F+B*(u*1.28-960)-U*(w*1.28-640); print((u,w),(np.array([x,y,z])+d*(val-c[ax])/d[ax]).round(1).tolist())
print('W wall x=-37.6'); on(0,-37.6,[(68,690),(68,772),(133,840),(155,840),(228,737),(228,762),(300,835),(313,835),(155,772),(360,772),(422,760),(200,790),(262,790),(12,850)])
print('turrets x=-34.5'); on(0,-34.5,[(155,686),(124,717),(187,717),(377,684),(347,712),(407,712),(377,765)])
print('ring x=-31'); on(0,-31,[(340,665),(320,690),(245,655)]); print('S side x=-18.9'); on(0,-18.9,[(705,670),(830,675),(830,628),(757,632),(705,785)]); print('gallery z=22'); on(2,22,[(555,900),(745,855),(850,905),(660,825),(600,850)]); on(1,-36,[(735,910),(855,910),(790,862),(870,925),(1070,940)])
