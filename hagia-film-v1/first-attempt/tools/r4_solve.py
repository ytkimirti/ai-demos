"""bundle adjustment by hand picked points: cameras of the photos plus the main dimensions of the building"""
import numpy as np, json
W=1920
PH=dict(south=dict(h=1280,s=1.28,o=(0,0)),sw=dict(h=1280,s=1.28,o=(0,0)),east=dict(h=1316,s=1920/1300,o=(0,0)),air=dict(h=1282,s=.8,o=(550,150)))
S0=dict(ha=4.5,zap=26.5,zcr=56.6,zfin=61.5,rd=19.6,zd=46.0,X0=20.,Y0=20.5,zs=41.8,X1=11.2,X2=18.7,Yt=34.,zsh=38.,zt=44.5,tx0=13.,tx1=17.,ty=29.5,zb=24.,zr=48.5,rc=15.8,Yf=20.5,zac=39.5,ra=11.3,zas=26.,
 sw_x=-45,sw_y=-42,sw_z=72,nw_x=-45,nw_y=42,nw_z=72,se_x=42,se_y=-40,se_z=62,ne_x=42,ne_y=40,ne_z=62, zcs=60.,zbs=50.,zcb=52.,zbb=46.,pw=.75,pl=.6)
SD=dict(ha=1.5,zap=3,zcr=.7,X1=.6,X2=.6,Yt=1.5,rd=1.5,zd=.8,X0=2,Y0=2,zs=1.0,zfin=2,zsh=3,zt=3,tx0=2,tx1=2,ty=3,zb=4,zr=1.5,rc=1.,Yf=1.5,zac=2,ra=.3,zas=5)
CAM0=dict(south=(-25,-150,3,82,14,0,2300),sw=(-70,-150,2,62,12,0,1500),east=(125,0,0,180,14,0,1500),air=(260,-330,190,128,-22,0,3000))
P=lambda s:dict(
 south=[('fin',(0,0,56.6),(709,181)),('tip',(0,0,s['zfin']),(709,50)),('drumL',None,(287,412)),('drumR',None,(1138,407)),
  ('b1',(-s['X0'],-s['Y0'],s['zs']),(352,438)),
  ('w1',(-s['X2'],-s['Yt'],s['zb']),(441,858)),('w2',(-s['X1'],-s['Yt'],s['zb']),(635,858)),('w3',(-s['X2'],-s['Yt'],s['zsh']),(447,508)),('e1',(s['X1'],-s['Yt'],s['zsh']),(1201,546)),('e2',(s['X2'],-s['Yt'],s['zsh']),(1380,553)),
  ('wt',(-(s['tx0']+s['tx1'])/2,-s['Yt'],s['zt']),(537,380)),('et',((s['tx0']+s['tx1'])/2,-s['Yt'],s['zt']),(1295,419)),('wt0',(-s['tx1'],-s['Yt'],s['zsh']+.1),(483,500)),('wt1',(-s['tx0'],-s['Yt'],s['zsh']+.1),(590,505)),('et0',(s['tx0'],-s['Yt'],s['zsh']+.1),(1245,535)),('et1',(s['tx1'],-s['Yt'],s['zsh']+.1),(1345,545)),
  *[('arc',None,q) for q in((632,636),(700,583),(820,558),(1015,636),(1060,695),(1095,765))]],
 sw=[('fin',(0,0,56.6),(756,413)),('tip',(0,0,s['zfin']),(756,368)),('drumL',None,(584,498)),('drumR',None,(927,497)),
  ('w2',(-s['X1'],-s['Yt'],s['zb']),(733,656)),('w1',(-s['X2'],-s['Yt'],s['zb']),(655,656)),('wt',(-(s['tx0']+s['tx1'])/2,-s['Yt'],s['zt']),(691,447)),('et',((s['tx0']+s['tx1'])/2,-s['Yt'],s['zt']),(1021,474)),('et1',(s['tx1'],-s['Yt'],s['zsh']+.1),(1040,518)),('wt0',(-s['tx1'],-s['Yt'],s['zsh']+.1),(669,498)),('wt1',(-s['tx0'],-s['Yt'],s['zsh']+.1),(714,499)),
  *[('arc',None,q) for q in((735,583),(770,552),(815,545),(870,564),(905,605),(922,650))],
  ('SW',(s['sw_x'],s['sw_y'],s['sw_z']),(272,98)),('NW',(s['nw_x'],s['nw_y'],s['nw_z']),(316,372)),('SE',(s['se_x'],s['se_y'],s['se_z']),(1273,243)),('NE',(s['ne_x'],s['ne_y'],s['ne_z']),(1047,445)),
  ('SWb',(s['sw_x'],s['sw_y'],s['zcs']),(262,224)),('SWg',(s['sw_x'],s['sw_y'],s['zbs']),(254,308)),('NWb',(s['nw_x'],s['nw_y'],s['zcs']),(311,461)),('NWg',(s['nw_x'],s['nw_y'],s['zbs']),(306,519))],
 east=[('apL',(45.5,-s['ha'],s['zap']),(480,385)),('apR',(45.5,s['ha'],s['zap']),(637,385)),('fin',(0,0,56.6),(623,173)),('tip',(0,0,s['zfin']),(623,128)),
  ('b3',(s['X0'],-s['Y0'],s['zs']),(343,277)),('b4',(s['X0'],s['Y0'],s['zs']),(873,273)),('t1',(s['X2'],-s['Yt'],s['zsh']),(190,362)),('t2',(s['X2'],s['Yt'],s['zsh']),(1042,362)),
  ('q1',(s['tx1'],-s['Yt'],s['zt']),(197,309)),('q2',(s['tx1'],-s['ty'],s['zt']),(263,309)),('q3',(s['tx1'],s['Yt'],s['zt']),(1036,309)),('q4',(s['tx1'],s['ty'],s['zt']),(971,309)),('NW',(s['nw_x'],s['nw_y'],s['nw_z']),(889,270))],
 air=[('fin',(0,0,56.6),(503,206)),('tip',(0,0,s['zfin']),(503,170)),('drumL',None,(378,292)),('drumR',None,(629,292)),
  ('SW',(s['sw_x'],s['sw_y'],s['sw_z']),(122,75)),('NW',(s['nw_x'],s['nw_y'],s['nw_z']),(478,57)),('SE',(s['se_x'],s['se_y'],s['se_z']),(520,230)),('NE',(s['ne_x'],s['ne_y'],s['ne_z']),(948,168)),
  ('SWg',(s['sw_x'],s['sw_y'],s['zbs']),(122,212)),('b4',(s['X0'],s['Y0'],s['zs']),(697,322)),('b1',(-s['X0'],-s['Y0'],s['zs']),(302,312)),
  ('q1',(s['tx1'],-s['Yt'],s['zt']),(380,364)),('q0',(-s['tx1'],-s['Yt'],s['zt']),(258,320)),('t2',(s['X2'],s['Yt'],s['zsh']),(757,328))])
CN=list(CAM0); KN=list(S0)
def proj(c,ph,X):
    x,y,z,yaw,pit,rol,f=c; X=np.atleast_2d(X)-np.array([x,y,z]); a,p,r=np.radians([yaw,pit,rol]); F=np.array([np.cos(p)*np.cos(a),np.cos(p)*np.sin(a),np.sin(p)]); R=np.array([np.sin(a),-np.cos(a),0]); U=np.cross(R,F); R,U=R*np.cos(r)+U*np.sin(r),U*np.cos(r)-R*np.sin(r)
    d=X@F; h=PH[ph]['h']; return np.stack([W/2+f*(X@R)/d,h/2-f*(X@U)/d],1)
def unpack(v): n=len(CN)*7; return {k:v[i*7:i*7+7]*np.array([1,1,1,.1,.1,.1,20]) for i,k in enumerate(CN)},dict(zip(KN,v[n:]))
A_=np.linspace(0,2*np.pi,180,endpoint=False)
def resid(v,full=False):
    C,s=unpack(v); r=[]; out=[]; PP=P(s)
    for k in CN:
        m=PH[k]; circ=proj(C[k],k,np.stack([s['rd']*np.cos(A_),s['rd']*np.sin(A_),0*A_+s['zd']],1))
        for n,X,(u,w) in PP[k]:
            u,w=u*m['s']+m['o'][0],w*m['s']+m['o'][1]
            if n[:4]=='drum': q=circ[circ[:,0].argmin() if n[-1]=='L' else circ[:,0].argmax()]; e=np.array([q[0]-u,(q[1]-w)*.3])
            elif n=='arc': a=np.linspace(0,np.pi,90); q=proj(C[k],k,np.stack([s['ra']*np.cos(a),0*a-s['Y0']+.4,s['zas']+s['ra']*np.sin(a)],1))-np.array([u,w]); e=q[(q**2).sum(1).argmin()]
            elif n=='fin':
                d=C[k][:2]/np.hypot(*C[k][:2]); a=np.linspace(.6,np.pi/2,60); Rr=16.9; q=proj(C[k],k,np.stack([d[0]*Rr*np.cos(a),d[1]*Rr*np.cos(a),s['zcr']-Rr+Rr*np.sin(a)],1)); e=q[q[:,1].argmin()]-np.array([u,w])
            else: q=proj(C[k],k,X)[0]; e=q-np.array([u,w])
            e=e*(1. if k!='air' else 1.6); r+=list(np.sign(e)*np.minimum(abs(e),12*np.sqrt(np.abs(e)/12+1e-9))/4); out.append((k,n,e.round(1)))
        r.append(C[k][5]/1.5)
        if k!='air': r.append((C[k][2]-1)/6)
   
    for n,sd in SD.items(): r.append((s[n]-S0[n])/sd*1.)
    for a,b in(('sw_x','nw_x'),('se_x','ne_x'),('sw_z','nw_z')): r.append((s[a]-s[b])/1.5)
    r.append((s['sw_y']+s['nw_y'])/2.); r.append((np.log(C['air'][6])-np.log(3000))/.12); r+= [(s[k]-S0[k])/20 for k in KN]
    return (np.array(r),out) if full else np.array(r)
def solve():
    v=np.concatenate([np.array(CAM0[k],float)/np.array([1,1,1,.1,.1,.1,20]) for k in CN]+[np.array([S0[k] for k in KN],float)]); lam=1.
    r=resid(v); c=r@r
    for it in range(400):
        J=np.empty((len(r),len(v)))
        for i in range(len(v)): d=v.copy(); d[i]+=1e-4; J[:,i]=(resid(d)-r)/1e-4
        H=J.T@J; g=J.T@r
        for _ in range(12):
            nv=v-np.linalg.solve(H+lam*np.diag(np.diag(H)+1e-6),g); nr=resid(nv); nc=nr@nr
            if nc<c: lam=max(lam*.3,1e-9); break
            lam*=4
        else: break
        done=c-nc<1e-6*c; v,r,c=nv,nr,nc
        if done: break
    return v,c,it
if __name__=='__main__':
    v,c,it=solve(); C,s=unpack(v); print('cost',round(c,1),it)
    for k in CN: print(k,C[k].round(2).tolist())
    print({k:round(float(x),2) for k,x in s.items()}); print([o for o in resid(v,True)[1] if max(abs(o[2]))>7])
    json.dump(dict(cams={k:C[k].tolist() for k in CN},s={k:float(x) for k,x in s.items()}),open('ref/r4/solve.json','w'))
    def ray(k,u,w):
        m=PH[k]; u,w=u*m['s']+m['o'][0],w*m['s']+m['o'][1]; x,y,z,a,p,r,f=C[k]; a,p,r=np.radians([a,p,r]); F=np.array([np.cos(p)*np.cos(a),np.cos(p)*np.sin(a),np.sin(p)]); R=np.array([np.sin(a),-np.cos(a),0]); U=np.cross(R,F); R,U=R*np.cos(r)+U*np.sin(r),U*np.cos(r)-R*np.sin(r); d=F*f+R*(u-W/2)-U*(w-m['h']/2); return np.array([x,y,z]),d
    def on(k,ax,val,pts):
        for u,w in pts: o,d=ray(k,u,w); t=(val-o[ax])/d[ax]; print('  ',k,(u,w),'->',(o+d*t).round(1).tolist())
    Yt,Y0,X0,X2=s['Yt'],s['Y0'],s['X0'],s['X2']
    print('drum on x=0 plane'); on('south',1,0,[(393,350),(1030,345),(709,319),(300,404),(265,480),(1138,440)]); on('east',0,0,[(505,223),(740,235),(470,238),(438,272)])
    print('arch face'); on('south',1,-Y0,[(709,465),(709,480),(1037,465),(1037,480),(795,558)])
    print('tymp windows, plane y=-17.2'); on('south',1,-17.2,[(642,707),(670,707),(656,652),(722,702),(750,702),(736,622),(787,702),(828,702),(806,597),(878,627),(960,660),(960,712),(641,800),(669,800),(655,750),(870,808),(900,808),(884,757),(960,757),(1036,757)])
    print('tower front'); on('south',1,-Yt,[(443,858),(537,380),(483,420),(590,420),(505,433),(567,433),(536,475),(536,510),(535,610)]); print('SE tower west side x=X1'); on('south',0,s['X1'],[(1201,546),(1201,700),(1100,775),(1140,543),(1140,465),(1055,520),(1205,470)])
    print('SW tower side in sw'); on('sw',0,-X2,[(625,655),(625,545),(655,500),(668,460)])
    print('east tower face'); on('east',0,X2,[(190,362),(343,362),(343,350),(313,350),(313,328),(343,328),(270,350),(268,320),(197,362)])
    print('east block, x=X0'); on('east',0,X0,[(343,277),(343,290),(873,273),(415,318),(445,318)])
    print('semidome/apse east, x=33'); on('east',0,33,[(500,335),(640,335),(405,372),(790,372),(405,400),(557,345),(557,374),(330,410),(865,410),(330,435)]); print('apse x=45'); on('east',0,45,[(480,385),(637,385),(480,672),(535,480),(583,480),(535,586),(535,620),(583,672),(315,440),(385,415),(810,672)])
    print('air: roofs'); 
    for z,p in((41.4,[(302,312),(517,345),(697,322)]),(38,[(562,415),(690,390),(625,440),(630,350)]),(24,[(275,515),(380,528),(62,440)]),(0,[(125,415),(930,545)])): on('air',2,z,p)
