"""flicker / jump check: temporal second difference of blurred luma, and frame-to-frame jumps"""
import sys,glob,numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as G
for d in sys.argv[1:]:
    f=sorted(glob.glob(d+'/*.png')); X=np.stack([np.asarray(Image.open(p).convert('RGB').resize((480,270)),np.float32).mean(-1) for p in f]); B=np.stack([G(x,2) for x in X]); dd=B[1:-1]-(B[:-2]+B[2:])/2; e=np.abs(dd).mean((1,2)); j=np.abs(np.diff(X,axis=0)).mean((1,2)); m=X.mean((1,2)); print(d.split('/')[-1],len(f),'2nd diff med %.2f max %.2f at %d'%(np.median(e),e.max(),e.argmax()+1),'| jump med %.2f max %.2f at %d'%(np.median(j),j.max(),j.argmax()),'| mean luma %.0f..%.0f'%(m.min(),m.max()),'p90 pix %.2f'%np.percentile(np.abs(dd),99))
