import numpy as np,time
from skimage import io,filters,segmentation,measure,morphology,color,transform
T0=time.time()
from scipy import ndimage as ndi
im=io.imread('ref/deesis_pd.jpg')[...,:3]/255.; x0,y0,x1,y1=380,120,2060,1560; im=im[y0:y1,x0:x1]
U=2; big=transform.resize(im,(im.shape[0]*U,im.shape[1]*U),order=3); lab=color.rgb2lab(big).astype(np.float32)
L=lab[...,0]; bg=ndi.gaussian_filter(L,U*4.5); hp=ndi.gaussian_filter(L,U*.55)-bg            # light tiles: ridges bright, joints dark
g=np.sqrt(sum(ndi.gaussian_gradient_magnitude(lab[...,c],U*.75)**2 for c in range(3)))
dist=-ndi.gaussian_filter(hp,U*1.0); cost=g/ (g.std())+ .55*dist/dist.std(); cost=ndi.gaussian_filter(cost,U*.55)
print("cost",time.time()-T0,flush=True)
from skimage.feature import peak_local_max
pk=peak_local_max(-cost,min_distance=int(U*1.5),exclude_border=False); ml=np.zeros(L.shape,np.int32); ml[tuple(pk.T)]=np.arange(1,len(pk)+1); W=segmentation.watershed(cost,ml)
print('ws',time.time()-T0,flush=True)
from scipy.spatial import ConvexHull
w=W.ravel(); order=np.argsort(w,kind='stable'); ws=w[order]; st=np.nonzero(np.r_[True,ws[1:]!=ws[:-1]])[0]; en=np.r_[st[1:],len(ws)]; print('tiles',len(st),'median',np.median(en-st)/U**2,flush=True)
flat=big.reshape(-1,3); cols=[];cent=[];pts=[];off=[0]
for a_,b_ in zip(st,en):
    n=(b_-a_)/U**2
    if n<9 or n>260: continue
    ix=order[a_:b_]; yx=np.stack(np.unravel_index(ix,W.shape),1).astype(float)
    try: hv=yx[ConvexHull(yx).vertices]
    except Exception: continue
    while len(hv)>5:      # drop the corner that changes the outline least
        p,q=np.roll(hv,1,0),np.roll(hv,-1,0); ar=abs((p[:,0]-hv[:,0])*(q[:,1]-hv[:,1])-(p[:,1]-hv[:,1])*(q[:,0]-hv[:,0])); k=ar.argmin()
        if len(hv)<=6 and ar[k]>U*U*2.2: break
        hv=np.delete(hv,k,0)
    q=(hv+.5)/U; ct=yx.mean(0)/U; q=ct+(q-ct)*(1-.9/np.sqrt(n)); cols.append(np.percentile(flat[ix[::2]],60,axis=0)); pts.append(q[:,::-1]); off.append(off[-1]+len(q)); cent.append(ct[::-1])
print('hulls',time.time()-T0,flush=True)
cols=np.array(cols); P=np.concatenate(pts); np.savez('assets/tess.npz',P=P.astype(np.float32),off=np.array(off),col=cols.astype(np.float32),cen=np.array(cent,np.float32),size=np.array([im.shape[1],im.shape[0]])); print(len(cols),im.shape)
from PIL import Image,ImageDraw
I=Image.new('RGB',(1400,900),(60,50,40)); d=ImageDraw.Draw(I); ox,oy=900-x0,560-y0
for i in range(len(cols)):
    q=(P[off[i]:off[i+1]]-[ox,oy])*2
    if q.max()<0 or q[:,0].min()>1400 or q[:,1].min()>900: continue
    d.polygon([tuple(v) for v in q],fill=tuple(int(255*v) for v in cols[i]))
I.save('out/seg.png')
