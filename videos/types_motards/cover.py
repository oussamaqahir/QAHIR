exec(open('/tmp/claude-0/s/068533681997/scratchpad/ct/helpers.py').read())
from PIL import ImageEnhance
def load(i): return ImageEnhance.Contrast(ImageEnhance.Color(Image.open(f'img{i:02d}.jpg').convert('RGB')).enhance(1.2)).enhance(1.08)
bg = load(2).resize((1920, 1920), Image.LANCZOS).crop((440, 0, 1520, 1920)).convert('RGBA')
g = Image.new('L', (1, H))
for y in range(H):
    a = 0
    if y < 700: a = int(225 * (1 - y / 700) ** 1.1)
    if y > 1050: a = int(240 * ((y - 1050) / 870) ** 0.9)
    g.putpixel((0, y), a)
sh = Image.new('RGBA', (W, H), (0, 0, 0, 255)); sh.putalpha(g.resize((W, H))); bg.alpha_composite(sh)
im = bg
t = text_img([("LES TYPES", anton(150), WHITE), ("DE MOTARDS", anton(170), YEL)], maxw=1020, stroke=11)
im.alpha_composite(t, ((W - t.width) // 2, 140))
f = text_img([("TYPES OF BIKERS", anton(80), WHITE)], maxw=980, stroke=8); im.alpha_composite(f, ((W - f.width) // 2, 140 + t.height - 15))
def medal(i, crop, size=270):
    p = load(i); x, y, w = crop; p = p.crop((x, y, x + w, y + w)).resize((size, size), Image.LANCZOS)
    m = Image.new('L', (size, size), 0); ImageDraw.Draw(m).ellipse((0, 0, size - 1, size - 1), fill=255)
    o = Image.new('RGBA', (size + 20, size + 20), (0, 0, 0, 0)); ImageDraw.Draw(o).ellipse((0, 0, size + 19, size + 19), fill=YEL)
    p = p.convert('RGBA'); p.putalpha(m); o.alpha_composite(p, (10, 10)); return o
meds = [(1, (230, 60, 560), "LA PLUIE", "RAIN"), (7, (230, 60, 560), "LE SOLEIL", "SUN"), (12, (40, 230, 520), "LE V", "THE V SIGN")]
for k, (i, c, fr_, en) in enumerate(meds):
    md = medal(i, c); cx = 190 + k * 350; cy = 1210
    im.alpha_composite(md, (cx - md.width // 2, cy - md.height // 2))
    lab = text_img([(fr_, anton(62), WHITE), (en, mont(34, 'Black'), YEL)], maxw=340, stroke=6)
    im.alpha_composite(lab, (cx - lab.width // 2, cy + 150))
st = sticker("T'ES LEQUEL ? · WHICH ONE ARE YOU?", 62, RED, -3); im.alpha_composite(st, ((W - st.width) // 2, 1590))
im.alpha_composite(logo_small(100), (30, 40))
im.convert('RGB').save('cover_types_FR_EN.jpg', quality=95)
Image.open('cover_types_FR_EN.jpg').resize((540, 960)).save('cover_check.jpg')
