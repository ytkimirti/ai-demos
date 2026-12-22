"""titles.py IN_DIR OUT_DIR : film grain, halation and the year counter. All drawn by code. Font: Marcellus (SIL OFL)."""
import sys,os,glob,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
H=os.path.dirname(os.path.abspath(__file__)); FT=H+'/../assets/Marcellus-Regular.ttf'
YR=[(0,532),(9,532),(17.4,537),(20.4,558),(29.4,558),(33.6,562),(36.6,562),(38.4,1000),(45,1453),(48.2,1481),(49.6,1570),(52,1577),(56.5,1609),(58.3,1617),(59.2,1849),(59.9,1849),(61.8,2024),(99,2024)]
LB=[(0.4,7.4,'THE SECOND CHURCH'),(9.6,16.8,'UNDER CONSTRUCTION'),(17.6,20.2,'THE FIRST DOME'),(20.8,26.5,'THE DOME FALLS'),(30.5,34,'A HIGHER DOME'),(35.0,37.0,'FORTY WINDOWS'),(45.2,47.6,'A MOSQUE'),(48.6,52.8,'MINARETS AND BUTTRESSES'),(57.1,58.9,'BLUE MOSQUE'),(59.2,60.4,'NEW PLASTER'),(62.0,66.0,'ISTANBUL')]
def year(t):
    for (a,y),(b,z) in zip(YR,YR[1:]):
        if t<=b: return int(round(y+(z-y)*(t-a)/(b-a)))
    return 2024
def grade(im,f,scale=1):
    a=np.asarray(im.convert('RGB')).astype(np.float32)/255; h,w=a.shape[:2]; t=f/30
    hi=np.clip(a-.78,0,1)*np.array([1.,.42,.16]); b=np.asarray(Image.fromarray((np.clip(hi*3,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w/110))).astype(np.float32)/255; a=1-(1-a)*(1-b*.30)
    g=np.random.default_rng(f).normal(0,1,(h,w)).astype(np.float32); g=(g+np.roll(g,1,0)+np.roll(g,1,1)+np.roll(g,(1,1),(0,1)))/2; l=a.mean(-1,keepdims=True); a=a+(g[...,None]*.013*(1-abs(l-.45)))
    y,x=np.mgrid[0:h,0:w]; a*=(1-.20*(((x/w-.5)**2+(y/h-.5)**2)*2)**1.2)[...,None]
    im=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); u=h/1080; lay=Image.new('L',(w,h),0); d=ImageDraw.Draw(lay); m=int(72*u); d.text((m,m-14*u),str(year(t)),font=ImageFont.truetype(FT,int(112*u)),fill=255)
    for s,e,tx in LB:
        k=min(1,max(0,(t-s)/.35),max(0,(e-t)/.35))
        if s<=t<=e:
            xx=m+4*u; fo=ImageFont.truetype(FT,int(36*u))
            for ch in tx: d.text((xx,m+118*u),ch,font=fo,fill=int(235*k)); xx+=d.textlength(ch,font=fo)+4.5*u
    sh=lay.filter(ImageFilter.GaussianBlur(12*u)); im=Image.composite(Image.new('RGB',(w,h),(0,0,0)),im,sh.point(lambda v:int(v*.55))); return Image.composite(Image.new('RGB',(w,h),(250,246,238)),im,lay)
if __name__=='__main__':
    os.makedirs(sys.argv[2],exist_ok=True)
    for p in sorted(glob.glob(sys.argv[1]+'/*.png')): f=int(os.path.basename(p)[:4]); grade(Image.open(p),f).save(f'{sys.argv[2]}/{f:04d}.png')
