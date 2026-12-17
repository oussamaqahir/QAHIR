import subprocess, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
D = '/tmp/claude-0/s/068533681997/scratchpad/'
ANTON = D + 'fonts/Anton-Regular.ttf'
MONT = D + 'fonts/Montserrat'
YEL = (255, 212, 0, 255); WHITE = (255, 255, 255, 255); BLACK = (0, 0, 0, 255)
RED = (230, 30, 40, 255)

# bornes de scenes (frames) : 78 119 204 114 150 120 119 60
B = [0, 78, 197, 401, 515, 665, 785, 904, 964]
T = [b / FPS for b in B]
TOTAL = B[-1]


def anton(size):
    return ImageFont.truetype(ANTON, size)


def mont(size, w='ExtraBold'):
    f = ImageFont.truetype(MONT, size)
    try:
        f.set_variation_by_name(w)
    except Exception:
        pass
    return f


def text_img(lines, maxw=900, stroke=9, shadow=True):
    """lines: list of (text, font, color). Texte centre avec contour noir."""
    rendered = []
    for txt, font, col in lines:
        bb = font.getbbox(txt, stroke_width=stroke)
        w, h = bb[2] - bb[0], bb[3] - bb[1]
        im = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.text((10 - bb[0], 10 - bb[1]), txt, font=font, fill=col, stroke_width=stroke, stroke_fill=BLACK)
        if im.width > maxw:
            im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
        rendered.append(im)
    gap = 6
    tw = max(i.width for i in rendered); th = sum(i.height for i in rendered) + gap * (len(rendered) - 1)
    out = Image.new('RGBA', (tw + 30, th + 30), (0, 0, 0, 0))
    y = 15
    for i in rendered:
        out.alpha_composite(i, ((out.width - i.width) // 2, y)); y += i.height + gap
    if shadow:
        sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
        sh.putalpha(out.getchannel('A').filter(ImageFilter.GaussianBlur(10)).point(lambda a: a * 0.6))
        base = Image.new('RGBA', out.size, (0, 0, 0, 0)); base.alpha_composite(sh, (0, 6)); base.alpha_composite(out)
        out = base
    return out


def card(lines, bg=WHITE, pad=(48, 34), radius=34, maxw=960):
    """carte arrondie. lines: list of (text, font, color)"""
    imgs = []
    for txt, font, col in lines:
        bb = font.getbbox(txt)
        im = Image.new('RGBA', (bb[2] - bb[0] + 4, bb[3] - bb[1] + 4), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((2 - bb[0], 2 - bb[1]), txt, font=font, fill=col)
        if im.width > maxw - 2 * pad[0]:
            r = (maxw - 2 * pad[0]) / im.width
            im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
        imgs.append(im)
    gap = 16
    cw = max(i.width for i in imgs) + 2 * pad[0]
    ch = sum(i.height for i in imgs) + gap * (len(imgs) - 1) + 2 * pad[1]
    out = Image.new('RGBA', (cw + 40, ch + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 28, 20 + cw, 28 + ch), radius, fill=(0, 0, 0, 150))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    ImageDraw.Draw(out).rounded_rectangle((20, 20, 20 + cw, 20 + ch), radius, fill=bg)
    y = 20 + pad[1]
    for i in imgs:
        out.alpha_composite(i, (20 + (cw - i.width) // 2, y)); y += i.height + gap
    return out


def sticker(txt, size=120, bg=RED, angle=-6):
    f = anton(size)
    bb = f.getbbox(txt)
    w, h = bb[2] - bb[0] + 70, bb[3] - bb[1] + 50
    im = Image.new('RGBA', (w + 16, h + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, 8 + w, 8 + h), 22, fill=bg, outline=WHITE, width=7)
    d.text((8 + 35 - bb[0], 8 + 25 - bb[1]), txt, font=f, fill=WHITE)
    return im.rotate(angle, expand=True, resample=Image.BICUBIC)


def carte_grise():
    """extrait stylise de carte grise, case B mise en evidence"""
    w, h = 820, 330
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 30, 20 + w, 30 + h), 22, fill=(0, 0, 0, 160))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), 22, fill=(214, 236, 228, 255), outline=(120, 160, 150, 255), width=4)
    d.text((50, 40), "CERTIFICAT D'IMMATRICULATION", font=mont(30, 'Bold'), fill=(60, 90, 85, 255))
    fl = mont(34, 'SemiBold'); fv = mont(40, 'ExtraBold')
    d.text((50, 105), "A", font=fl, fill=(90, 110, 105, 255)); d.text((110, 100), "XX-XXX-XX", font=fv, fill=(70, 80, 80, 255))
    # case B
    d.rounded_rectangle((36, 168, 20 + w - 16, 250), 14, fill=(255, 236, 120, 255), outline=(230, 30, 40, 255), width=6)
    d.text((54, 185), "B", font=mont(44, 'Black'), fill=RED)
    d.text((120, 183), "20/06/2021", font=mont(48, 'Black'), fill=BLACK)
    d.text((440, 194), "1re immatriculation", font=mont(30, 'Bold'), fill=(60, 60, 60, 255))
    d.text((50, 275), "D.1  ...", font=fl, fill=(150, 170, 165, 255))
    return im


def logo_small(size):
    src = Image.open(D + 'rush/logo_frame.png').convert('RGBA').crop((592, 60, 1332, 800))
    src = src.resize((size, size), Image.LANCZOS)
    m = Image.new('L', (size, size), 0); ImageDraw.Draw(m).ellipse((0, 0, size - 1, size - 1), fill=255)
    out = Image.new('RGBA', (size + 8, size + 8), (0, 0, 0, 0))
    ImageDraw.Draw(out).ellipse((0, 0, size + 7, size + 7), fill=WHITE)
    src.putalpha(m); out.alpha_composite(src, (4, 4))
    return out


# ---------- elements : (debut s, fin s, image, centre x, centre y, anim) ----------
E = []
def add(t0, t1, img, cx, cy, anim='pop'):
    E.append((t0, t1, img, cx, cy, anim))

# S1 accroche (visible des la frame 0)
add(0, T[1], text_img([("TA MOTO EST DE", anton(104), WHITE), ("2020 OU 2021 ?", anton(170), YEL)]), 540, 530, 'none')
add(0.35, T[1], card([("T'ES PEUT-ÊTRE DÉJÀ", mont(62), WHITE), ("HORS LA LOI", mont(86, 'Black'), WHITE)], bg=RED), 540, 1260)
# S2
add(T[1], T[2], text_img([("CONTRÔLE TECHNIQUE MOTO", anton(92), WHITE), ("OBLIGATOIRE", anton(150), YEL)]), 540, 430)
add(T[1] + 1.4, T[2], card([("ET TA DATE LIMITE,", mont(58), BLACK), ("C'EST PAS LE 31/12", mont(76, 'Black'), RED)]), 540, 1640)
# S3 (fond assombri)
add(T[2], T[3], text_img([("TA VRAIE DATE LIMITE", anton(116), YEL)]), 540, 380)
add(T[2] + 0.3, T[3], card([("4 MOIS APRÈS LA DATE", mont(58), BLACK), ("ANNIVERSAIRE DE TA", mont(58), BLACK), ("1re IMMAT", mont(80, 'Black'), RED)]), 540, 690)
add(T[2] + 2.3, T[3], carte_grise(), 540, 1090)
add(T[2] + 4.1, T[3], sticker("CT AVANT LE 20/10/2026", 84, RED, -4), 540, 1410)
add(T[2] + 4.1, T[3], text_img([("Exemple : 1re immat le 20/06/2021", mont(40, 'Bold'), WHITE)], stroke=5), 540, 1550)
# S4
add(T[3], T[4], text_img([("31/12/2026", anton(200), YEL)]), 540, 520)
add(T[3] + 0.6, T[4], card([("= DATE BUTOIR", mont(80, 'Black'), BLACK), ("POUR TOUT LE MONDE", mont(56), BLACK)]), 540, 800)
# S5
add(T[4], T[5], text_img([("AUCUN COURRIER", anton(130), WHITE), ("DE RAPPEL", anton(130), WHITE)]), 540, 480)
add(T[4] + 1.5, T[5], sticker("135 € D'AMENDE", 130, RED, -6), 540, 1000)
add(T[4] + 2.9, T[5], sticker("+ FOURRIÈRE POSSIBLE", 86, BLACK, 4), 540, 1250)
# S6
add(T[5], T[6], text_img([("L'EUROPE LÂCHE", anton(120), WHITE), ("LE CT OBLIGATOIRE", anton(110), WHITE)]), 540, 420)
add(T[5] + 1.8, T[6], card([("MAIS LA FRANCE", mont(66), BLACK), ("LE GARDE", mont(110, 'Black'), RED)]), 540, 1620)
# S7
add(T[6], T[7], text_img([("VA CHECKER", anton(130), WHITE), ("TA CASE B", anton(160), YEL)]), 540, 430)
add(T[6] + 1.4, T[7], card([("T'ES DANS LES CLOUS ?", mont(66, 'Black'), BLACK), ("DIS-LE EN COMMENTAIRE", mont(52), RED)]), 540, 1640)
# S8
add(T[7], T[8], sticker("ABONNE-TOI", 110, RED, 0), 540, 1420)

LOGO = logo_small(120)
DIM = {2: 0.55}  # scenes a assombrir (index scene -> opacite du voile noir)


def scale_for(t, t0, anim):
    if anim == 'none':
        dt = t - t0
        return 1.0 + 0.06 * max(0, 1 - dt / 0.25)
    dt = t - t0
    if dt < 0.12:
        return 0.6 + 0.5 * dt / 0.12        # 0.6 -> 1.1
    if dt < 0.24:
        return 1.1 - 0.1 * (dt - 0.12) / 0.12  # 1.1 -> 1.0
    return 1.0


cache = {}
def scaled(idx, img, s):
    k = (idx, round(s, 3))
    if k not in cache:
        cache[k] = img if s == 1.0 else img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.BILINEAR)
    return cache[k]


dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', D + 'ct/bg.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', D + 'ct/amb.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', D + 'ct/ct_moto_v1.mp4'], stdin=subprocess.PIPE)
fsz = W * H * 3
for n in range(TOTAL):
    raw = dec.stdout.read(fsz)
    if len(raw) < fsz:
        break
    t = n / FPS
    fr = Image.frombytes('RGB', (W, H), raw).convert('RGBA')
    sc = max(i for i in range(8) if B[i] <= n)
    if sc in DIM:
        fr.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * DIM[sc]))))
    # degrade haut/bas pour lisibilite
    for idx, (t0, t1, img, cx, cy, anim) in enumerate(E):
        if t0 <= t < t1:
            im = scaled(idx, img, scale_for(t, t0, anim))
            fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
    if sc < 7:
        fr.alpha_composite(LOGO, (36, 150))
        d = ImageDraw.Draw(fr)
        d.rectangle((0, 0, W, 12), fill=(0, 0, 0, 255))
        d.rectangle((0, 0, int(W * (n + 1) / TOTAL), 12), fill=YEL)
    enc.stdin.write(fr.convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); dec.wait()
print('ok', n + 1)
