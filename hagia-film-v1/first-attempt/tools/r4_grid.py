from PIL import Image,ImageDraw
def grid(f,step=100,box=None,w=None):
    im=Image.open(f).convert('RGB'); 
    if box: im=im.crop(box)
    ox,oy=(box[0],box[1]) if box else (0,0); k=(w or im.width)/im.width; im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS); d=ImageDraw.Draw(im)
    for x in range((ox//step+1)*step,int(ox+im.width/k),step): d.line([((x-ox)*k,0),((x-ox)*k,im.height)],fill=(0,255,255) if x%(step*5)==0 else (0,130,160)); d.text(((x-ox)*k+2,1),str(x),fill=(255,0,0))
    for y in range((oy//step+1)*step,int(oy+im.height/k),step): d.line([(0,(y-oy)*k),(im.width,(y-oy)*k)],fill=(0,255,255) if y%(step*5)==0 else (0,130,160)); d.text((2,(y-oy)*k+1),str(y),fill=(255,0,0))
    return im
if __name__=='__main__':
    import sys; f,o,st,w=sys.argv[1:5]; b=tuple(map(int,sys.argv[5].split(','))) if len(sys.argv)>5 else None; grid(f,int(st),b,int(w)).save(o,quality=88)
