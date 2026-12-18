exec(open('/tmp/claude-0/s/068533681997/scratchpad/honda/cover.py').read().split("make([(\"LA SEULE")[0])
from PIL import ImageEnhance, ImageOps
import math
# fond : NR assombrie, teinte rouge, vignette
bg=Image.open(IMG+'3.webp').convert('RGB')
s=max(W/bg.width,H/bg.height); bg=bg.resize((int(bg.width*s),int(bg.height*s)),Image.LANCZOS)
bg=bg.crop(((bg.width-W)//2,(bg.height-H)//2,(bg.width-W)//2+W,(bg.height-H)//2+H))
bg=ImageEnhance.Brightness(ImageEnhance.Contrast(bg).enhance(1.3)).enhance(0.45)
red=Image.new('RGB',(W,H),(120,0,0)); bg=Image.blend(bg,red,0.25).convert('RGBA')
vig=Image.new('L',(W,H),0); dv=ImageDraw.Draw(vig)
for i in range(60): dv.ellipse((-300+i*8,-200+i*10,W+300-i*8,H+200-i*10),fill=int(255*i/60))
vig=vig.filter(ImageFilter.GaussianBlur(80)); dark=Image.new('RGBA',(W,H),(0,0,0,255)); dark.putalpha(ImageOps.invert(vig).point(lambda a:int(a*0.85))); bg.alpha_composite(dark)
im=bg
# bandes danger
def tape(y,h=70,ang=-4):
    t=Image.new('RGBA',(W+400,h),(255,212,0,255)); d=ImageDraw.Draw(t)
    for x in range(-h,W+400,110): d.polygon([(x,h),(x+55,h),(x+55+h,0),(x+h,0)],fill=(15,15,15,255))
    t=t.rotate(ang,expand=True,resample=Image.BICUBIC); im.alpha_composite(t,(-200,y))
tape(60); tape(1790,ang=4)
# piston reel au centre avec halo rouge
p=Image.open(IMG+'5.png').convert('RGB'); p=ImageEnhance.Contrast(p).enhance(1.15)
pw=640; p=p.resize((pw,int(p.height*pw/p.width)),Image.LANCZOS)
m=Image.new('L',p.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,p.width-1,p.height-1),40,fill=255)
glow=Image.new('RGBA',(p.width+160,p.height+160),(0,0,0,0)); ImageDraw.Draw(glow).rounded_rectangle((60,60,p.width+100,p.height+100),60,fill=(255,30,30,230))
glow=glow.filter(ImageFilter.GaussianBlur(40)); gx=(W-glow.width)//2; gy=560
im.alpha_composite(glow,(gx,gy)); pp=p.convert('RGBA'); pp.putalpha(m)
fr=Image.new('RGBA',(p.width+16,p.height+16),(0,0,0,0)); ImageDraw.Draw(fr).rounded_rectangle((0,0,p.width+15,p.height+15),46,fill=(255,40,40,255))
im.alpha_composite(fr,(gx+72,gy+72)); im.alpha_composite(pp,(gx+80,gy+80))
# tampon BANNED
def stamp(txt,size,ang):
    f=anton(size); bb=f.getbbox(txt); w,h=bb[2]-bb[0]+80,bb[3]-bb[1]+60
    st=Image.new('RGBA',(w+20,h+20),(0,0,0,0)); d=ImageDraw.Draw(st)
    d.rounded_rectangle((10,10,10+w,10+h),18,outline=(255,40,40,255),width=14,fill=(255,40,40,60))
    d.text((10+40-bb[0],10+30-bb[1]),txt,font=f,fill=(255,40,40,255))
    return st.rotate(ang,expand=True,resample=Image.BICUBIC)
sp=stamp("BANNED",230,12); im.alpha_composite(sp,((W-sp.width)//2,820))
# textes
t=text_img([("THIS PISTON IS", anton(118), WHITE)], maxw=1000, stroke=10); im.alpha_composite(t,((W-t.width)//2,190))
t2=text_img([("ILLEGAL IN MOTOGP", anton(120), YEL)], maxw=1000, stroke=10); im.alpha_composite(t2,((W-t2.width)//2,330))
f=text_img([("Ce piston est interdit en MotoGP", mont(50,'Black'), WHITE)], maxw=980, stroke=7); im.alpha_composite(f,((W-f.width)//2,480))
b=text_img([("HONDA NR750", anton(130), WHITE),("32 VALVES · ONLY 4 PISTONS", anton(70), YEL)], maxw=980, stroke=9); im.alpha_composite(b,((W-b.width)//2,1420))
f2=text_img([("32 soupapes, seulement 4 pistons", mont(46,'Black'), WHITE)], maxw=980, stroke=7); im.alpha_composite(f2,((W-f2.width)//2,1420+b.height-12))
im.alpha_composite(logo_small(100),(36,170))
im.convert('RGB').save('cover_banned.jpg',quality=95)
Image.open('cover_banned.jpg').resize((540,960)).save('cover_banned_check.jpg')
