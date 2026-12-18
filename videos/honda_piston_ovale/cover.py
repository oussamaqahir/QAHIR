exec(open('/tmp/claude-0/s/068533681997/scratchpad/ct/helpers.py').read())
from PIL import ImageEnhance
IMG='/tmp/claude-0/-home-user-QAHIR/9dcf852d-f8a0-598c-9038-8425617bc837/images/'
def base():
    im=Image.open(IMG+'3.webp').convert('RGB')
    s=max(W/im.width,H/im.height); im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    x=(im.width-W)//2; y=int((im.height-H)*0.5); im=im.crop((x,y,x+W,y+H))
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.25)).enhance(1.1).convert('RGBA')
    # degrade sombre haut et bas pour le texte
    g=Image.new('L',(1,H))
    for yy in range(H):
        a=0
        if yy<760: a=int(235*(1-yy/760)**1.2)
        if yy>1350: a=int(220*((yy-1350)/570)**1.3)
        g.putpixel((0,yy),a)
    sh=Image.new('RGBA',(W,H),(0,0,0,255)); sh.putalpha(g.resize((W,H))); im.alpha_composite(sh)
    return im
def piston_inset(size=430):
    p=Image.open(IMG+'5.png').convert('RGB'); s=size/min(p.size)*1.05
    p=p.resize((int(p.width*s),int(p.height*s)),Image.LANCZOS)
    p=p.crop(((p.width-size)//2,int((p.height-size)*0.25),(p.width-size)//2+size,int((p.height-size)*0.25)+size))
    m=Image.new('L',(size,size),0); ImageDraw.Draw(m).ellipse((0,0,size-1,size-1),fill=255)
    out=Image.new('RGBA',(size+24,size+24),(0,0,0,0)); d=ImageDraw.Draw(out)
    d.ellipse((0,0,size+23,size+23),fill=(255,212,0,255))
    p=p.convert('RGBA'); p.putalpha(m); out.alpha_composite(p,(12,12)); return out
def arrow(d, x0,y0,x1,y1,col=(255,212,0,255),w=22):
    import math
    d.line((x0,y0,x1,y1),fill=col,width=w)
    a=math.atan2(y1-y0,x1-x0); L=60
    for s in (-0.5,0.5): d.line((x1,y1,x1-L*math.cos(a+s),y1-L*math.sin(a+s)),fill=col,width=w)
def make(lines_top, tag, bottom, out):
    im=base()
    t=text_img(lines_top, maxw=1000, stroke=10); im.alpha_composite(t,((W-t.width)//2,250))
    ins=piston_inset(); im.alpha_composite(ins,(W-ins.width-40,760))
    d=ImageDraw.Draw(im); arrow(d,640,1000,520,1080)
    st=sticker(tag,88,RED,-5); im.alpha_composite(st,(W-ins.width-40+ (ins.width-st.width)//2, 760+ins.height-40))
    b=text_img(bottom, maxw=980, stroke=9); im.alpha_composite(b,((W-b.width)//2,1430))
    im.alpha_composite(logo_small(120),(40,90))
    im.convert('RGB').save(out,quality=95)
make([("LA SEULE MOTO", anton(130), WHITE),("AUX PISTONS", anton(150), YEL),("OVALES", anton(210), YEL)],
     "8 SOUPAPES !", [("HONDA NR750", anton(120), WHITE),("1 PISTON = 2 BIELLES", anton(80), YEL)], 'cover_FR.jpg')
make([("THE ONLY BIKE", anton(130), WHITE),("WITH OVAL", anton(150), YEL),("PISTONS", anton(210), YEL)],
     "8 VALVES!", [("HONDA NR750", anton(120), WHITE),("1 PISTON = 2 CON-RODS", anton(80), YEL)], 'cover_EN.jpg')
from PIL import Image as I
a=I.open('cover_FR.jpg').resize((540,960)); b=I.open('cover_EN.jpg').resize((540,960))
o=I.new('RGB',(1080,960)); o.paste(a,(0,0)); o.paste(b,(540,0)); o.save('cover_check.jpg')

# version bilingue : anglais en gros, francais en dessous
def make_bi(out):
    im=base()
    t=text_img([("THE ONLY BIKE", anton(120), WHITE),("WITH OVAL PISTONS", anton(130), YEL)], maxw=1000, stroke=10)
    im.alpha_composite(t,((W-t.width)//2,230))
    f=text_img([("La seule moto aux pistons ovales", mont(54,'Black'), WHITE)], maxw=980, stroke=7)
    im.alpha_composite(f,((W-f.width)//2,230+t.height-10))
    ins=piston_inset(); im.alpha_composite(ins,(W-ins.width-40,800))
    d=ImageDraw.Draw(im); arrow(d,640,1040,520,1120)
    st=sticker("8 VALVES · 8 SOUPAPES",64,RED,-5); im.alpha_composite(st,(W-st.width-30, 800+ins.height-40))
    b=text_img([("HONDA NR750", anton(120), WHITE),("1 PISTON = 2 CON-RODS", anton(76), YEL)], maxw=980, stroke=9)
    im.alpha_composite(b,((W-b.width)//2,1420))
    f2=text_img([("1 piston = 2 bielles", mont(50,'Black'), WHITE)], maxw=980, stroke=7)
    im.alpha_composite(f2,((W-f2.width)//2,1420+b.height-10))
    im.alpha_composite(logo_small(120),(40,90))
    im.convert('RGB').save(out,quality=95)
make_bi('cover_FR_EN.jpg')
I.open('cover_FR_EN.jpg').resize((540,960)).save('cover_bi_check.jpg')
