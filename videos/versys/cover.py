exec(open('/tmp/claude-0/s/068533681997/scratchpad/ct/helpers.py').read())
from PIL import ImageOps, ImageEnhance, ImageChops
import numpy as np
from scipy import ndimage
# --- detourage moto
b=np.array(Image.open('bikeframe.png').convert('RGB')).astype(int)[330:650,60:480]
bg=np.median(np.concatenate([b[:5].reshape(-1,3),b[-5:].reshape(-1,3)]),0)
d=np.abs(b-bg).sum(2)
fg=d>22
fg=ndimage.binary_closing(fg,iterations=3)
fg=ndimage.binary_fill_holes(fg)
lab,n=ndimage.label(fg); sizes=ndimage.sum(fg,lab,range(1,n+1)); fg=lab==(1+np.argmax(sizes))
fg=ndimage.binary_fill_holes(ndimage.binary_closing(fg,iterations=6))
a=Image.fromarray((fg*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1))
bike=Image.fromarray(b.astype('uint8')).convert('RGBA'); bike.putalpha(a)
bike=bike.crop(bike.getbbox()); s=900/bike.width; bike=bike.resize((900,int(bike.height*s)),Image.LANCZOS)
bike=bike.filter(ImageFilter.UnsharpMask(2,120,2)); bike.save('bike_cut.png')
# --- fond photo
ph=ImageOps.exif_transpose(Image.open('/root/.claude/uploads/9dcf852d-f8a0-598c-9038-8425617bc837/e9c7fafb-image.jpg')).convert('RGB')
H0=ph.height; W0=int(H0*9/16); ph=ph.crop((0,0,W0,H0)).resize((1080,1920),Image.LANCZOS)
top=ph.crop((0,0,1080,300)).resize((1080,300)).filter(ImageFilter.GaussianBlur(30)); c2=Image.new('RGB',(1080,1920)); c2.paste(ph.crop((0,0,1080,1640)),(0,280)); c2.paste(top,(0,0)); ph=c2
ph=ImageEnhance.Contrast(ph).enhance(1.08); ph=ImageEnhance.Color(ph).enhance(1.1)
# floute et assombrit la partie droite (BMW) pour faire ressortir la moto
blur=ph.filter(ImageFilter.GaussianBlur(14)); blur=ImageEnhance.Brightness(blur).enhance(0.55)
m=Image.new('L',(1080,1920),0); ImageDraw.Draw(m).rectangle((470,0,1080,1920),fill=255); m=m.filter(ImageFilter.GaussianBlur(60))
im=Image.composite(blur,ph,m).convert('RGBA')
# assombrir haut pour texte
g=Image.new('L',(1,1920))
for y in range(1920): g.putpixel((0,y),int(max(0,200*(1-y/820))))
im.alpha_composite(Image.merge('RGBA',[Image.new('L',(1080,1920),0)]*3+[g.resize((1080,1920))]))
# halo rouge derriere moto
glow=Image.new('RGBA',(1080,1920),(0,0,0,0)); ImageDraw.Draw(glow).ellipse((380,980,1180,1620),fill=(215,20,26,150)); im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
# moto + ombre
bk=bike.resize((820,int(bike.height*820/900)),Image.LANCZOS); bx,by=330,1880-bk.height-170
sh=Image.new('RGBA',(1080,1920),(0,0,0,0)); ImageDraw.Draw(sh).ellipse((bx+40,by+bk.height-40,bx+bk.width-20,by+bk.height+25),fill=(0,0,0,170)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
im.alpha_composite(bk,(bx,by))
def put(img,cx,cy): im.alpha_composite(img,(int(cx-img.width/2),int(cy-img.height/2)))
put(text_img([("ELLE PÈSE",anton(120),WHITE),("246 KG ?!",anton(230),RED)],maxw=1020,stroke=12),540,300)
put(text_img([("NOUVELLE VERSYS 900",anton(80),YEL),("TOO HEAVY?",mont(46,'Black'),WHITE)],maxw=1000,stroke=8),540,610)
put(sticker("+30 KG",95,RED,8),860,1080)
put(sticker("12 899 €",70,BLACK,-5) if False else sticker("12 899 €",72,(20,20,20),-5),230,1560)
# fleche
ar=Image.new('RGBA',(1080,1920),(0,0,0,0)); ad=ImageDraw.Draw(ar)
ad.line([(860,1150),(800,1260),(740,1330)],fill=WHITE,width=26,joint='curve'); ad.polygon([(705,1365),(790,1345),(735,1290)],fill=WHITE)
ad2=Image.new('RGBA',(1080,1920),(0,0,0,0)); d2=ImageDraw.Draw(ad2)
d2.line([(860,1150),(800,1260),(740,1330)],fill=RED,width=14,joint='curve'); d2.polygon([(718,1352),(775,1338),(738,1300)],fill=RED)
im.alpha_composite(ar); im.alpha_composite(ad2)
im.alpha_composite(logo_small(110),(40,40))
im.convert('RGB').save('/home/user/QAHIR/videos/versys900_couverture_FR_EN.jpg',quality=94)
im.convert('RGB').resize((540,960)).save('cprev.png')
