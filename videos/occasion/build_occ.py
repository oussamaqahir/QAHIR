import subprocess, math, wave, struct, random
import numpy as np
exec(open('/tmp/claude-0/s/068533681997/scratchpad/ct/helpers.py').read())
from PIL import ImageOps, ImageEnhance
O = D + 'occ/'
U = '/root/.claude/uploads/9dcf852d-f8a0-598c-9038-8425617bc837/'
FPS = 30
GREEN = (40, 190, 90, 255); ORANGE = (255, 140, 30, 255); GREY = (60, 64, 74, 255)
SC = [0, 3.6, 8.4, 12.9, 17.4, 21.9, 26.4, 30.6, 32.0]   # bornes de scenes (s)
TOTAL = round(SC[-1] * FPS)
ease = lambda x: 0 if x <= 0 else 1 if x >= 1 else x * x * (3 - 2 * x)
def pop(t, t0, d=0.22):
    k = (t - t0) / d
    if k < 0: return 0
    if k >= 1: return 1.0
    return 0.6 + 0.5 * k if k < 0.6 else 1.1 - 0.1 * (k - 0.6) / 0.4

# ---------- fonds ----------
def dark_bg():
    im = Image.new('RGBA', (W, H), (8, 9, 13, 255)); g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.ellipse((-300, 1100, 700, 2100), fill=(255, 110, 20, 70)); d.ellipse((500, 200, 1400, 1100), fill=(60, 100, 255, 45))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(160))); return im
DARK = dark_bg()
PH = ImageOps.exif_transpose(Image.open(U + '7664aa39-image.jpg')).convert('RGB')
PH = ImageEnhance.Contrast(ImageEnhance.Color(PH).enhance(1.2)).enhance(1.08)
def kb(img, box0, box1, k, dim=0.0):
    b = [box0[i] + (box1[i] - box0[i]) * k for i in range(3)]   # x, y, largeur ; hauteur 16/9
    x, y, w = b; h = w * 16 / 9
    im = img.crop((int(x), int(y), int(x + w), int(y + h))).resize((W, H), Image.BILINEAR).convert('RGBA')
    if dim: im.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * dim))))
    return im
# video d'accroche (tour du trail)
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-ss', '0.5', '-i', U + 'ece1086c-IMG_3406.mov', '-vf',
    'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,eq=brightness=-0.02:contrast=1.1:saturation=1.2,fps=30',
    '-frames:v', str(round(SC[1] * FPS)), '-pix_fmt', 'rgb24', '-f', 'rawvideo', O + 'hook.rgb'])
HOOK = np.fromfile(O + 'hook.rgb', dtype=np.uint8).reshape(-1, H, W, 3)

# ---------- elements graphiques ----------
def paste_c(fr, im, cx, cy, s=1.0):
    if s <= 0: return
    if s != 1.0: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
_c = {}
def cached(key, fn):
    if key not in _c: _c[key] = fn()
    return _c[key]
def header(num, txt):
    return cached(('h', num), lambda: text_img([(f"{num}. {txt}", anton(118), YEL)], maxw=1000, stroke=9))
def line(txt, size=62, col=WHITE, font='Black'):
    return cached(('l', txt, size, col), lambda: text_img([(txt, mont(size, font), col)], maxw=1000, stroke=7))
def checkmark(size, col=GREEN):
    def f():
        im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((0, 0, size - 1, size - 1), fill=col)
        w = size // 9; d.line((size * .27, size * .52, size * .44, size * .70, size * .75, size * .32), fill=WHITE, width=w, joint='curve')
        return im
    return cached(('ck', size, col), f)
def cross(size):
    def f():
        im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((0, 0, size - 1, size - 1), fill=RED); w = size // 9; a, b = size * .3, size * .7
        d.line((a, a, b, b), fill=WHITE, width=w); d.line((a, b, b, a), fill=WHITE, width=w); return im
    return cached(('x', size), f)

def doc_card(title, rows, col):
    im = Image.new('RGBA', (560, 340), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 559, 339), 26, fill=col); d.rounded_rectangle((0, 0, 559, 70), 26, fill=(255, 255, 255, 60))
    d.text((24, 14), title, font=mont(36, 'Black'), fill=(30, 40, 40, 255))
    for i, (k, v) in enumerate(rows):
        d.text((24, 100 + i * 70), k, font=mont(30, 'Bold'), fill=(60, 70, 70, 255))
        d.rounded_rectangle((190, 96 + i * 70, 530, 140 + i * 70), 10, fill=(255, 255, 255, 170))
        d.text((204, 101 + i * 70), v, font=mont(30, 'Black'), fill=(20, 20, 20, 255))
    return im
CG = doc_card("CARTE GRISE", [("C.1 Nom", "VENDEUR X"), ("A Immat.", "XX-XXX-XX"), ("B Date", "--/--/----")], (205, 232, 222, 255))
ID = doc_card("PIÈCE D'IDENTITÉ", [("Nom", "VENDEUR X"), ("Prénom", "........"), ("Né(e)", "--/--/----")], (230, 225, 250, 255))
def folder(open_k):
    im = Image.new('RGBA', (760, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 80, 720, 540), 34, fill=(214, 120, 20, 255)); d.rounded_rectangle((40, 50, 330, 140), 26, fill=(214, 120, 20, 255))
    return im
def folder_front(open_k):
    im = Image.new('RGBA', (760, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    skew = int(120 * open_k)
    d.polygon([(40 - skew // 3, 200 + skew), (720 + skew // 3, 200 + skew), (720, 540), (40, 540)], fill=(255, 160, 40, 255))
    d.text((380, 420), "PAPIERS", font=anton(64), fill=(120, 60, 0, 255), anchor='mm'); return im

def gear(teeth, r, worn, rot):
    s = int(r * 2 + 80); im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = s / 2
    pts = []
    for i in range(teeth):
        a0 = rot + i * 2 * math.pi / teeth; step = 2 * math.pi / teeth
        if worn:   # dent en crochet pointu
            prof = [(0.0, r - 8), (0.18, r + 4), (0.62, r + 40), (0.70, r + 6), (1.0, r - 8)]
        else:
            prof = [(0.0, r - 8), (0.22, r + 26), (0.78, r + 26), (1.0, r - 8)]
        for f, rr in prof:
            a = a0 + f * step; pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    d.polygon(pts, fill=(185, 190, 198, 255), outline=(90, 95, 105, 255))
    d.ellipse((c - r * .55, c - r * .55, c + r * .55, c + r * .55), fill=(70, 74, 84, 255))
    for i in range(5):
        a = rot + i * 2 * math.pi / 5; x, y = c + r * .36 * math.cos(a), c + r * .36 * math.sin(a)
        d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(30, 32, 38, 255))
    d.ellipse((c - 26, c - 26, c + 26, c + 26), fill=(30, 32, 38, 255)); return im

def thermo(level):
    im = Image.new('RGBA', (170, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((55, 10, 115, 520), 30, fill=(240, 240, 240, 255)); d.ellipse((20, 470, 150, 600), fill=(240, 240, 240, 255))
    col = (int(60 + 195 * level), int(140 - 100 * level), int(255 - 225 * level), 255)
    top = int(500 - 470 * level); d.rounded_rectangle((70, top, 100, 520), 15, fill=col); d.ellipse((35, 485, 135, 585), fill=col)
    for i in range(6): d.line((120, 60 + i * 80, 140, 60 + i * 80), fill=(240, 240, 240, 255), width=5)
    return im

def ring(r, k, col=RED, w=12):
    im = Image.new('RGBA', (2 * r + 30, 2 * r + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.arc((15, 15, 2 * r + 15, 2 * r + 15), -90, -90 + 360 * ease(k), fill=col, width=w); return im

def checklist(n, hl=-1):
    items = ["Les papiers", "L'moteur à froid", "Chaîne & pignons", "Les pneus", "Traces de chute"]
    im = Image.new('RGBA', (860, 5 * 118 + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 859, im.height - 1), 36, fill=(255, 255, 255, 245))
    for i, t in enumerate(items):
        y = 40 + i * 118; on = i < n
        im.alpha_composite(checkmark(80) if on else cached(('empty',), lambda: (lambda e: (ImageDraw.Draw(e).ellipse((0, 0, 79, 79), outline=(190, 190, 190, 255), width=8), e)[1])(Image.new('RGBA', (80, 80), (0, 0, 0, 0)))), (40, y))
        d.text((150, y + 14), t, font=mont(50, 'Black'), fill=BLACK if on else (170, 170, 170, 255))
    return im

LOGO = logo_small(96)
def counter(n):
    return cached(('cnt', n), lambda: sticker(f"{n}/5", 64, RED if n < 5 else (30, 150, 70, 255), 0))

# ---------- scenes ----------
def frame(n):
    t = n / FPS
    s = max(i for i in range(len(SC) - 1) if SC[i] <= t); lt = t - SC[s]; dur = SC[s + 1] - SC[s]; k = lt / dur
    if s == 0:
        fr = Image.fromarray(HOOK[min(n, len(HOOK) - 1)]).convert('RGBA')
        fr.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, 90)))
        paste_c(fr, cached('hk1', lambda: text_img([("BGHITI TCHRI", anton(130), WHITE), ("MOTO D'OCCASION ?", anton(130), YEL)], maxw=1000, stroke=10)), 540, 470, 1 + 0.06 * max(0, 1 - lt / 0.25))
        paste_c(fr, cached('hk2', lambda: card([("CHOUF HAD 5 POINTS", mont(64, 'Black'), BLACK), ("9BEL MA TKHELLESS", mont(64, 'Black'), RED)])), 540, 1180, pop(t, 1.1))
    elif s == 1:   # papiers
        fr = DARK.copy(); paste_c(fr, header(1, "LES PAPIERS"), 540, 330, pop(t, SC[1]))
        o = ease((lt - 0.3) / 0.6)
        F = folder(o); fr.alpha_composite(F, (160, 760))
        for i, c in enumerate((CG, ID)):
            kk = ease((lt - 0.5 - i * 0.35) / 0.5); x = 540 + (i - 0.5) * 300 * kk; y = 980 - 400 * kk
            paste_c(fr, c.rotate((i - 0.5) * -8 * kk, expand=True, resample=Image.BICUBIC), x, y, 0.62 + 0.18 * kk)
        fr.alpha_composite(folder_front(o), (160, 760))
        if lt > 1.6:
            paste_c(fr, ring(60, (lt - 1.6) / 0.4, GREEN), 540, 1520, 1)
            paste_c(fr, line("Smiya f la carte grise", 58), 540, 1380, pop(t, SC[1] + 1.6))
        if lt > 2.2:
            paste_c(fr, line("= smiyt l'vendeur", 66, YEL), 470, 1470, pop(t, SC[1] + 2.2)); paste_c(fr, checkmark(100), 900, 1470, pop(t, SC[1] + 2.2))
        if lt > 3.1:
            paste_c(fr, card([("F FRANCE :", mont(44, 'Black'), BLACK), ("certificat de non-gage", mont(54, 'Black'), RED)]), 540, 1650, pop(t, SC[1] + 3.1))
    elif s == 2:   # moteur
        fr = kb(PH, (135, 685, 760), (215, 800, 600), k, 0.35); paste_c(fr, header(2, "L'MOTEUR"), 540, 330, pop(t, SC[2]))
        paste_c(fr, line("Goul lih ma ych3elch moto", 54), 540, 470, pop(t, SC[2] + 0.3)); paste_c(fr, line("9bel ma tji", 54), 540, 545, pop(t, SC[2] + 0.3))
        lev = ease((lt - 1.4) / 1.4) if lt > 1.4 else 0; fr.alpha_composite(thermo(0.15 + 0.8 * lev), (800, 760))
        if lt > 1.6: paste_c(fr, line("Moteur skhoun ?", 62, YEL), 420, 900, pop(t, SC[2] + 1.6))
        if lt > 2.4:
            paste_c(fr, card([("= KAYKHBBI", mont(70, 'Black'), BLACK), ("chi problème", mont(56, 'Black'), RED)]), 420, 1150, pop(t, SC[2] + 2.4))
            paste_c(fr, sticker("DÉMARRAGE À FROID", 70, RED, -4), 540, 1450, pop(t, SC[2] + 3.0))
    elif s == 3:   # chaine
        fr = DARK.copy(); paste_c(fr, header(3, "CHAÎNE & PIGNONS"), 540, 330, pop(t, SC[3]))
        rot = lt * 1.2
        paste_c(fr, gear(16, 170, False, rot), 290, 860, pop(t, SC[3] + 0.3)); paste_c(fr, gear(16, 170, True, rot), 790, 860, pop(t, SC[3] + 0.9))
        if lt > 0.6: paste_c(fr, line("MZYAN", 64, (60, 210, 110, 255)), 290, 1130, pop(t, SC[3] + 0.6)); paste_c(fr, checkmark(100), 290, 620, pop(t, SC[3] + 0.6))
        if lt > 1.2: paste_c(fr, line("M9EWSIN b7al sbo3", 52, (255, 80, 80, 255)), 790, 1130, pop(t, SC[3] + 1.2)); paste_c(fr, cross(100), 790, 620, pop(t, SC[3] + 1.2))
        if lt > 2.3: paste_c(fr, card([("= TBEDDEL KOLCHI", mont(70, 'Black'), BLACK), ("chaîne + pignons = flous", mont(50, 'Black'), RED)]), 540, 1400, pop(t, SC[3] + 2.3))
    elif s == 4:   # pneus
        fr = kb(PH, (650, 1220, 760), (800, 1480, 600), k, 0.25); paste_c(fr, header(4, "LES PNEUS"), 540, 330, pop(t, SC[4]))
        paste_c(fr, line("Chouf la date 3la l'pneu", 56), 540, 460, pop(t, SC[4] + 0.3))
        tag = cached('dot', lambda: (lambda im: (ImageDraw.Draw(im).rounded_rectangle((0, 0, 619, 159), 22, fill=(25, 25, 28, 235), outline=(255, 212, 0, 255), width=6),
                     ImageDraw.Draw(im).text((310, 80), "DOT XXXX 2219", font=anton(96), fill=(230, 230, 230, 255), anchor='mm'), im)[2])(Image.new('RGBA', (620, 160), (0, 0, 0, 0))))
        paste_c(fr, tag, 540, 900, pop(t, SC[4] + 0.7))
        if lt > 1.4:
            fdot = anton(96); full = fdot.getlength("DOT XXXX 2219"); x0 = 540 - full / 2; pre = fdot.getlength("DOT XXXX ")
            c22 = x0 + pre + fdot.getlength("22") / 2; c19 = x0 + pre + fdot.getlength("22") + fdot.getlength("19") / 2
            paste_c(fr, ring(62, (lt - 1.4) / 0.4, YEL, 10), c22, 900, 1); paste_c(fr, ring(62, (lt - 1.6) / 0.4, YEL, 10), c19, 900, 1)
            paste_c(fr, card([("22 = simana  ·  19 = 2019", mont(52, 'Black'), BLACK)]), 540, 1110, pop(t, SC[4] + 1.6))
        if lt > 2.7: paste_c(fr, sticker("+5 SNIN ? BEDDELHOM", 82, RED, -4), 540, 1380, pop(t, SC[4] + 2.7))
    elif s == 5:   # chute
        fr = DARK.copy(); z = 1 + 0.06 * k; sq = PH.crop((560, 0, 1260, 700)).resize((int(1080 * z), int(1080 * z)), Image.BILINEAR).convert('RGBA'); fr.alpha_composite(sq, ((W - sq.width) // 2, 990 - sq.height // 2)); paste_c(fr, header(5, "TRACES DE CHUTE"), 540, 330, pop(t, SC[5]))
        spots = [(0.4, "PROTÈGE-MAIN", 494, 900), (1.2, "LEVIER", 636, 1150)]
        for t0, lab, x, y in spots:
            if lt > t0:
                paste_c(fr, ring(95, (lt - t0) / 0.4, RED, 14), x, y, 1)
                paste_c(fr, cached(('lab', lab), lambda: sticker(lab, 54, RED, 0)), x, y + 140, pop(t, SC[5] + t0 + 0.2))
        if lt > 1.9: paste_c(fr, line("Leviers, rétros, embouts", 56), 540, 1450, pop(t, SC[5] + 1.9))
        if lt > 2.7: paste_c(fr, card([("MKHERBCHIN ?", mont(70, 'Black'), BLACK), ("= moto tay7at", mont(60, 'Black'), RED)]), 540, 1640, pop(t, SC[5] + 2.7))
    elif s == 6:   # conclusion
        fr = DARK.copy(); nck = min(5, int(lt / 0.25) + 1)
        paste_c(fr, checklist(nck), 540, 640, pop(t, SC[6]))
        if lt > 1.5:
            paste_c(fr, cached('q', lambda: text_img([("W NTA, CHNO", anton(110), WHITE), ("KAT9ELLEB 3LIH LOWEL ?", anton(96), YEL)], maxw=1000, stroke=9)), 540, 1180, pop(t, SC[6] + 1.5))
        if lt > 2.4: paste_c(fr, sticker("KTEB F COMMENTAIRE", 84, RED, -3), 540, 1440, pop(t, SC[6] + 2.4))
    else:          # logo de fin
        fr = Image.new('RGBA', (W, H), (0, 0, 0, 255)); lg = cached('lgbig', lambda: logo_small(460)); paste_c(fr, lg, 540, 820, pop(t, SC[7], 0.3))
        paste_c(fr, cached('or', lambda: text_img([("OUSSAMA RIDER", anton(120), (230, 30, 30, 255))], stroke=8)), 540, 1150, pop(t, SC[7] + 0.15))
        paste_c(fr, sticker("ABONNE-TOI", 90, RED, 0), 540, 1360, pop(t, SC[7] + 0.4))
    # flash + punch a chaque coupe
    if s > 0 and n - round(SC[s] * FPS) < 5:
        kf = n - round(SC[s] * FPS); z = 1.10 - 0.10 * kf / 5; cw, ch = int(W / z), int(H / z)
        fr = fr.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BILINEAR)
        if kf < 2: fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, 60 if kf == 0 else 25)))
    if s < 7:
        fr.alpha_composite(LOGO, (30, 140)); d = ImageDraw.Draw(fr)
        d.rectangle((0, 0, W, 12), fill=(0, 0, 0, 255)); d.rectangle((0, 0, int(W * (n + 1) / TOTAL), 12), fill=YEL)
        if 1 <= s <= 5: paste_c(fr, counter(s), 960, 190)
        if s == 6: paste_c(fr, counter(5), 960, 190)
    return fr

# ---------- SFX originaux (synthese) ----------
SR = 48000
audio = np.zeros(int(SC[-1] * SR) + SR)
def add_snd(t, sig, gain):
    i = int(t * SR); audio[i:i + len(sig)] += sig[:len(audio) - i] * gain
def whoosh(d=0.35):
    n = int(d * SR); x = np.random.randn(n); env = np.sin(np.linspace(0, np.pi, n)) ** 2
    y = np.convolve(x, np.ones(40) / 40, 'same'); return y * env
def popsnd(f=900, d=0.09):
    tt = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * tt * (1 - tt * 3)) * np.exp(-tt * 45)
for b in SC[1:8]: add_snd(max(0, b - 0.12), whoosh(), 0.35)
for t0 in [1.1, SC[1] + 2.2, SC[2] + 2.4, SC[3] + 0.6, SC[3] + 1.2, SC[4] + 2.7, SC[5] + 0.4, SC[5] + 1.2, SC[5] + 2.7] + [SC[6] + i * 0.25 for i in range(5)]:
    add_snd(t0, popsnd(), 0.30)
audio = audio / max(1e-6, np.abs(audio).max()) * 0.5
with wave.open(O + 'sfx.wav', 'w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((audio * 32767).astype(np.int16).tobytes())

enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', O + 'sfx.wav',
                        '-filter_complex', '[1:a]loudnorm=I=-20:TP=-2,aformat=channel_layouts=stereo[a]', '-map', '0:v', '-map', '[a]',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '192k',
                        '-t', f'{TOTAL / FPS:.3f}', '-movflags', '+faststart', O + 'moto_occasion_darija_v1.mp4'], stdin=subprocess.PIPE)
for n in range(TOTAL): enc.stdin.write(frame(n).convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); print('ok', TOTAL)
