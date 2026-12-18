exec(open('/tmp/claude-0/s/068533681997/scratchpad/honda/cover3.py').read().split("im=bg")[0].replace("Brightness(ImageEnhance.Contrast(bg).enhance(1.3)).enhance(0.45)","Brightness(ImageEnhance.Contrast(bg).enhance(1.2)).enhance(0.9)").replace("Image.blend(bg,red,0.25)","Image.blend(bg,red,0.08)").replace("point(lambda a:int(a*0.85))","point(lambda a:int(a*0.75))"))
im=bg
# degrade haut/bas pour textes
g=Image.new('L',(1,H))
for yy in range(H):
    a=0
    if yy<640: a=int(230*(1-yy/640)**1.1)
    if yy>1380: a=int(235*((yy-1380)/540)**1.1)
    g.putpixel((0,yy),a)
sh=Image.new('RGBA',(W,H),(0,0,0,255)); sh.putalpha(g.resize((W,H))); im.alpha_composite(sh)
def tape(y,h=64,ang=-4):
    t=Image.new('RGBA',(W+400,h),(255,212,0,255)); d=ImageDraw.Draw(t)
    for x in range(-h,W+400,110): d.polygon([(x,h),(x+55,h),(x+55+h,0),(x+h,0)],fill=(15,15,15,255))
    t=t.rotate(ang,expand=True,resample=Image.BICUBIC); im.alpha_composite(t,(-200,y))
tape(50); tape(1800,ang=4)
# medaillon piston, bord rouge + halo
size=400
p=Image.open(IMG+'5.png').convert('RGB'); s=size/min(p.size)*1.05
p=p.resize((int(p.width*s),int(p.height*s)),Image.LANCZOS)
p=p.crop(((p.width-size)//2,int((p.height-size)*0.3),(p.width-size)//2+size,int((p.height-size)*0.3)+size))
m=Image.new('L',(size,size),0); ImageDraw.Draw(m).ellipse((0,0,size-1,size-1),fill=255)
glow=Image.new('RGBA',(size+200,size+200),(0,0,0,0)); ImageDraw.Draw(glow).ellipse((70,70,size+130,size+130),fill=(255,30,30,240)); glow=glow.filter(ImageFilter.GaussianBlur(35))
cx,cy=W-size//2-40, 1130
im.alpha_composite(glow,(cx-glow.width//2,cy-glow.height//2))
ring=Image.new('RGBA',(size+28,size+28),(0,0,0,0)); ImageDraw.Draw(ring).ellipse((0,0,size+27,size+27),fill=(255,40,40,255))
im.alpha_composite(ring,(cx-ring.width//2,cy-ring.height//2)); pp=p.convert('RGBA'); pp.putalpha(m); im.alpha_composite(pp,(cx-size//2,cy-size//2))
def stamp(txt,size,ang):
    f=anton(size); bb=f.getbbox(txt); w,h=bb[2]-bb[0]+70,bb[3]-bb[1]+50
    st=Image.new('RGBA',(w+20,h+20),(0,0,0,0)); d=ImageDraw.Draw(st)
    d.rounded_rectangle((10,10,10+w,10+h),16,outline=(255,40,40,255),width=12,fill=(20,0,0,170))
    d.text((10+35-bb[0],10+25-bb[1]),txt,font=f,fill=(255,40,40,255))
    return st.rotate(ang,expand=True,resample=Image.BICUBIC)
sp=stamp("BANNED",150,14); im.alpha_composite(sp,(cx-sp.width//2-20,cy+size//2-sp.height//2-40))
d=ImageDraw.Draw(im)
t=text_img([("THIS PISTON IS", anton(112), WHITE),("ILLEGAL IN MOTOGP", anton(120), YEL)], maxw=1000, stroke=10); im.alpha_composite(t,((W-t.width)//2,160))
f=text_img([("Ce piston est interdit en MotoGP", mont(50,'Black'), WHITE)], maxw=980, stroke=7); im.alpha_composite(f,((W-f.width)//2,160+t.height-10))
b=text_img([("HONDA NR750", anton(130), WHITE),("32 VALVES · ONLY 4 PISTONS", anton(70), YEL)], maxw=980, stroke=9); im.alpha_composite(b,((W-b.width)//2,1440))
f2=text_img([("32 soupapes, seulement 4 pistons", mont(46,'Black'), WHITE)], maxw=980, stroke=7); im.alpha_composite(f2,((W-f2.width)//2,1440+b.height-12))
im.alpha_composite(logo_small(96),(30,150))
im.convert('RGB').save('cover_banned2.jpg',quality=95)
Image.open('cover_banned2.jpg').resize((540,960)).save('cover_banned2_check.jpg')
