"""python tools/sheet.py OUT.jpg W COLS img..."""
import sys; from PIL import Image,ImageDraw
o,w,c=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); f=sys.argv[4:]; h=w*9//16; S=Image.new('RGB',(w*c,h*-(-len(f)//c)))
for i,p in enumerate(f): im=Image.open(p).convert('RGB').resize((w,h)); ImageDraw.Draw(im).text((4,4),'/'.join(p.split('/')[-2:]),fill='yellow'); S.paste(im,(i%c*w,i//c*h))
S.save(o,quality=88)
