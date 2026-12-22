"""photo beside render, and the render's edges over the photo: r4_sheet.py OUT DIR view,view [w]"""
import sys; from PIL import Image,ImageFilter,ImageOps,ImageChops
o,d,vs=sys.argv[1:4]; w=int(sys.argv[4]) if len(sys.argv)>4 else 760; rows=[]
crop=dict(air=(550/1920,150/1282,1360/1920,690/1282))
for v in vs.split(','):
    a=Image.open(f'ref/r4/{v}.jpg').convert('RGB'); b=Image.open(f'{d}/{v}.png').convert('RGB').resize(a.size,Image.LANCZOS)
    if v in crop: c=crop[v]; bx=(int(c[0]*a.width),int(c[1]*a.height),int(c[2]*a.width),int(c[3]*a.height)); a,b=a.crop(bx),b.crop(bx)
    h=round(w*a.height/a.width); a,b=a.resize((w,h),Image.LANCZOS),b.resize((w,h),Image.LANCZOS)
    e=ImageOps.autocontrast(b.convert('L').filter(ImageFilter.GaussianBlur(.8)).filter(ImageFilter.FIND_EDGES)).point(lambda x:255 if x>60 else 0); q=Image.blend(a,Image.new('RGB',a.size,(255,255,255)),.25); q.paste((0,90,255),mask=e); r=Image.new('RGB',(w*3+8,h)); [r.paste(i,(k*(w+4),0)) for k,i in enumerate((a,b,q))]; rows.append(r)
s=Image.new('RGB',(rows[0].width,sum(r.height+4 for r in rows))); y=0
for r in rows: s.paste(r,(0,y)); y+=r.height+4
s.save(o,quality=88); print(s.size)
