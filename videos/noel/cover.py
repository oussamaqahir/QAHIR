exec(open('/tmp/claude-0/s/068533681997/scratchpad/ct/helpers.py').read())
from PIL import ImageOps, ImageEnhance, ImageChops
import random, math
N='/tmp/claude-0/s/068533681997/scratchpad/noel/'
im=ImageOps.exif_transpose(Image.open('/home/user/QAHIR/rushes/photos/trail_nuit_parking_feux_face.jpg')).convert('RGB')
s=1920/im.height*1.0; im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
x=(im.width-1080)//2; y=0; im=im.crop((x,y,x+1080,y+1920)); top=im.crop((0,0,1080,240)).filter(ImageFilter.GaussianBlur(25)); c2=Image.new('RGB',(1080,1920)); c2.paste(im.crop((0,0,1080,1680)),(0,240)); c2.paste(top,(0,0)); im=c2
im=ImageEnhance.Brightness(im).enhance(1.35); im=ImageEnhance.Contrast(im).enhance(1.12); im=ImageEnhance.Color(im).enhance(1.2)
# teinte chaude rouge sur les bords
tint=Image.new('RGB',im.size,(120,20,25)); m=Image.new('L',im.size,0); d=ImageDraw.Draw(m)
d.ellipse((-200,350,1280,1900),fill=255); m=ImageOps.invert(m.filter(ImageFilter.GaussianBlur(220)))
im=Image.composite(Image.blend(im,tint,0.55),im,m).convert('RGBA')
# bokeh guirlande
random.seed(11); g=Image.new('RGBA',im.size,(0,0,0,0)); gd=ImageDraw.Draw(g)
for _ in range(60):
    bx=random.randint(0,1080); by=random.choice([random.randint(0,700),random.randint(1450,1920)]); r=random.randint(18,55)
    c=random.choice([(255,190,70),(255,70,60),(90,230,120),(255,230,170)]); gd.ellipse((bx-r,by-r,bx+r,by+r),fill=c+(110,))
im.alpha_composite(g.filter(ImageFilter.GaussianBlur(9)))
# guirlande lumineuse en haut
gl=Image.new('RGBA',im.size,(0,0,0,0)); gd=ImageDraw.Draw(gl); pts=[]
for i in range(0,1101,6): pts.append((i,40+70*math.sin(i/1080*math.pi*2.0)**2))
gd.line(pts,fill=(30,60,30,255),width=5)
cols=[(255,60,50),(255,200,60),(80,230,110),(90,160,255)]
for k,i in enumerate(range(20,1080,72)):
    yy=40+70*math.sin(i/1080*math.pi*2.0)**2+14
    glow=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(glow).ellipse((i-34,yy-34,i+34,yy+34),fill=cols[k%4]+(170,)); im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
    gd.ellipse((i-11,yy-14,i+11,yy+14),fill=cols[k%4]+(255,)); gd.ellipse((i-4,yy-9,i+3,yy-2),fill=(255,255,255,220))
im.alpha_composite(gl)
# neige
sn=Image.new('RGBA',im.size,(0,0,0,0)); sd=ImageDraw.Draw(sn)
for _ in range(260):
    fx,fy,r=random.randint(0,1080),random.randint(0,1920),random.uniform(2,8); sd.ellipse((fx-r,fy-r,fx+r,fy+r),fill=(255,255,255,random.randint(140,230)))
im.alpha_composite(sn.filter(ImageFilter.GaussianBlur(0.8)))
# assombrir haut pour le texte
gr=Image.new('L',(1,1920)); 
for yy in range(1920): gr.putpixel((0,yy),int(max(0,190*(1-yy/820)) if yy<820 else 0))
im.alpha_composite(Image.merge('RGBA',[Image.new('L',im.size,0)]*3+[gr.resize(im.size)]))
# textes
def put(img,cx,cy): im.alpha_composite(img,(int(cx-img.width/2),int(cy-img.height/2)))
put(text_img([("CADEAUX À OFFRIR",anton(132),YEL),("À UN MOTARD",anton(150),WHITE),("POUR NOËL",anton(132),YEL)],maxw=1020,stroke=12),540,370)
put(text_img([("CHRISTMAS GIFTS FOR BIKERS",mont(46,'Black'),WHITE)],maxw=1000,stroke=7),540,675)
# mini fiches produits
def mini(p,price,ang):
    c=Image.open(N+p).convert('RGB'); c=c.crop((330,1010,1830,2350)); c.thumbnail((250,250),Image.LANCZOS)
    card=Image.new('RGBA',(c.width+24,c.height+24),(255,255,255,255)); card.paste(c,(12,12))
    mk=Image.new('L',card.size,0); ImageDraw.Draw(mk).rounded_rectangle((0,0,card.width-1,card.height-1),28,fill=255); card.putalpha(mk)
    st=sticker(price,64,RED,0); o=Image.new('RGBA',(card.width+40,card.height+60),(0,0,0,0)); o.alpha_composite(card,(20,0)); o.alpha_composite(st,((o.width-st.width)//2,o.height-st.height))
    sh=Image.new('RGBA',(o.width+80,o.height+80),(0,0,0,0)); sh.putalpha(Image.new('L',sh.size,0)); a=Image.new('L',sh.size,0); a.paste(o.getchannel('A'),(40,50)); sh=Image.merge('RGBA',[Image.new('L',sh.size,0)]*3+[a.filter(ImageFilter.GaussianBlur(18)).point(lambda v:v*0.6)])
    sh.alpha_composite(o,(40,40)); return sh.rotate(ang,resample=Image.BICUBIC,expand=True)
put(mini('p_airbag.jpg','289 €',7),165,1500)
put(mini('p_gants.jpg','235,50 €',-7),915,1500)
put(sticker("TOP 5",110,RED,-5),540,1760)
im.alpha_composite(logo_small(110),(40,1770))
im.convert('RGB').save('/home/user/QAHIR/videos/noel_couverture_FR_EN.jpg',quality=94)
im.convert('RGB').resize((540,960)).save('prev.png')
