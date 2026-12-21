exec(open('/tmp/claude-0/s/068533681997/scratchpad/ct/helpers.py').read())
from rembg import remove, new_session
import numpy as np
REF='/root/.claude/uploads/9dcf852d-f8a0-598c-9038-8425617bc837/891bbf2e-image.jpg'
# moto HD depuis la maquette fournie
ref=Image.open(REF).convert('RGB'); print(ref.size)
bk=remove(ref.crop((20,1300,790,1850)),session=new_session('isnet-general-use')); bk=bk.crop(bk.getbbox()); bk.save('bike_hd.png')
# personne : nettoyage du haut (corde au-dessus des cheveux)
p=Image.open('person_cut.png'); a=np.array(p).copy()
lum=a[...,:3].mean(2)
yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]
e=((xx-272)/80.0)**2+((yy-114)/80.0)**2
cap=np.clip((1.0-e)*12,0,1)
reg=yy<125
al=a[...,3].astype(float)
al[reg]=np.where(e[reg]<1,np.where(yy[reg]<88,np.maximum(al[reg],255*cap[reg]),al[reg]*cap[reg]),0)
al[(yy<46)&(lum>70)]=0
a[...,3]=al.astype('uint8')
p=Image.fromarray(a); p=p.crop(p.getbbox())
W,H=1080,1920; im=Image.new('RGBA',(W,H),(244,244,244,255))
g=Image.new('RGBA',(W,H),(0,0,0,0)); gd=ImageDraw.Draw(g)
for y in range(1200,H): gd.line((0,y,W,y),fill=(0,0,0,int(22*(y-1200)/720)))
im.alpha_composite(g)
ImageDraw.Draw(im).rectangle((0,H-26,W,H),fill=RED)
d=ImageDraw.Draw(im)
# pilule haut gauche
f=mont(44,'Medium') if True else None
try: f=mont(44,'Medium')
except Exception: f=mont(44,'Bold')
t="KAWASAKI VERSYS 900"; tw=f.getlength(t)
d.rounded_rectangle((55,64,55+tw+60,142),39,fill=(15,15,15)); d.text((85,103),t,font=f,fill=WHITE,anchor='lm')
# logo haut droite dans cercle blanc
d.ellipse((922,48,1032,158),fill=WHITE); lg=logo_small(92); im.alpha_composite(lg,(977-lg.width//2,103-lg.height//2))
# titre
def line(txt,size,col,y):
    ft=mont(size,'Black')
    while ft.getlength(txt)>960: ft=mont(ft.size-4,'Black')
    d.text((62,y),txt,font=ft,fill=col,anchor='ls')
line("LE PRIX VA TE",112,(15,15,15),330)
line("CHOQUER...",160,RED,515)
line("ET SON POIDS",112,(15,15,15),655)
line("ENCORE PLUS",142,RED,815)
# pilules prix / poids
def pill(txt,col,y):
    ft=mont(64,'Black'); w=ft.getlength(txt)
    d.rounded_rectangle((60,y,60+w+64,y+104),52,fill=col); d.text((92,y+54),txt,font=ft,fill=WHITE,anchor='lm')
pill("12 899 €",RED,955); pill("246 KG",(15,15,15),1098)
# personne a droite, en pied
s=1050/p.height; pp=p.resize((int(p.width*s),1050),Image.LANCZOS)
px=W-pp.width+70; py=H-26-pp.height-15
sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).ellipse((px+40,py+pp.height-30,px+pp.width-40,py+pp.height+20),fill=(0,0,0,110)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
im.alpha_composite(pp,(px,py))
# moto devant, bas gauche
s=760/bk.width; b2=bk.resize((760,int(bk.height*s)),Image.LANCZOS); bx,by=20,H-26-b2.height-60
sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).ellipse((bx+30,by+b2.height-35,bx+b2.width-10,by+b2.height+30),fill=(0,0,0,140)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
im.alpha_composite(b2,(bx,by))
im.convert('RGB').save('/home/user/QAHIR/videos/versys900_couverture_v2.jpg',quality=95)
im.convert('RGB').resize((540,960)).save('c2prev.png')
