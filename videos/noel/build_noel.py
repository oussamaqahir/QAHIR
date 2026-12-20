import subprocess, re, json, random, math
exec(open('/tmp/claude-0/s/068533681997/scratchpad/ct/helpers.py').read())
from PIL import ImageOps, ImageEnhance
N = D + 'noel/'
UP = '/root/.claude/uploads/9dcf852d-f8a0-598c-9038-8425617bc837/'
RC = '/home/user/QAHIR/rushes/corniche/'; RV = '/home/user/QAHIR/rushes/videos/'; RP = '/home/user/QAHIR/rushes/photos/'
FPS = 30; XF = 0.2
GR = "eq=contrast=1.07:saturation=1.18:brightness=0.015"
# ---------- mots (timestamps Gemini recales sur les silences detectes) ----------
GW = json.load(open(N + 'words.json'))
A = [(0, 0), (3.40, 2.94), (10.33, 8.78), (16.92, 14.10), (27.24, 22.80), (36.31, 29.96), (45.71, 38.09), (50.04, 41.40)]
def mp(t):
    for (g0, a0), (g1, a1) in zip(A, A[1:]):
        if t <= g1: return a0 + (t - g0) * (a1 - a0) / (g1 - g0)
    return A[-1][1]
words = [(mp(w['start']), mp(w['end']), w['text']) for w in GW]
SEC = {'n5': 2.94, 'n4': 8.78, 'n3': 14.10, 'n2': 22.80, 'n1': 29.96, 'out': 38.09}
VO_END = 41.65; LOGO_T = 41.9; TOTAL_S = LOGO_T + 2.4

# ---------- fond festif et fiches produits ----------
def festive_bg(w=2160, h=3840):
    im = Image.new('RGB', (w, h), (18, 8, 10)); d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / h; d.line((0, y, w, y), fill=(int(70 - 40 * k), int(10 + 8 * k), int(16 + 6 * k)))
    g = Image.new('RGBA', (w, h), (0, 0, 0, 0)); gd = ImageDraw.Draw(g); random.seed(3)
    for _ in range(26):
        x, y, r = random.randint(0, w), random.randint(0, h), random.randint(60, 220)
        col = random.choice([(255, 200, 80, 60), (255, 80, 60, 45), (120, 220, 140, 40)])
        gd.ellipse((x - r, y - r, x + r, y + r), fill=col)
    im = im.convert('RGBA'); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(70))); return im
BG = festive_bg()
def product_still(src, crop, name, brand, out):
    p = Image.open(src).convert('RGB').crop(crop)
    im = BG.copy(); cw, ch = 1700, 1900
    card = Image.new('RGBA', (cw, ch), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 0, cw - 1, ch - 1), 90, fill=(255, 255, 255, 255))
    s = min((cw - 220) / p.width, (ch - 520) / p.height); p = p.resize((int(p.width * s), int(p.height * s)), Image.LANCZOS)
    card.paste(p, ((cw - p.width) // 2, 110 + (ch - 520 - p.height) // 2))
    cd.text((cw // 2, ch - 330), brand, font=mont(70, 'Bold'), fill=(120, 120, 120), anchor='mm')
    f = mont(96, 'Black'); 
    while f.getlength(name) > cw - 160: f = mont(f.size - 4, 'Black')
    cd.text((cw // 2, ch - 210), name, font=f, fill=(15, 15, 15), anchor='mm')
    sh = Image.new('RGBA', (cw + 200, ch + 200), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((100, 130, cw + 100, ch + 130), 90, fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(40)), ((2160 - cw) // 2 - 100, 960 - 100))
    im.alpha_composite(card, ((2160 - cw) // 2, 960))
    im.convert('RGB').save(out, quality=95)
product_still(UP + 'a52a17cc-image.jpg', (60, 320, 1260, 1560), 'Feux additionnels LED', 'EXEMPLE : BRAVEWAY 60W', N + 'p_feux.jpg')
product_still(UP + '3a3f6c86-image.png', (126, 922, 1160, 1523), 'Intercom Sena Vortex', 'SENA', N + 'p_sena.jpg')
product_still(UP + '9f364038-image.png', (377, 587, 866, 1677), 'Gants chauffants Heat X Kevlar', 'FURYGAN', N + 'p_gants.jpg')
product_still(UP + '377e9577-image.png', (321, 615, 978, 1677), 'Gilet airbag IX-Airbag U04', 'IXON', N + 'p_airbag.jpg')

P, V, L_, S_ = 'p', 'v', 'l', 's'   # photo, video portrait, video paysage, fiche produit
SEG = [
 (S_, RP + 'trail_nuit_parking_feux_face.jpg', 0, SEC['n5'], {'kb': (1.12, 1.0), 'dark': True}),
 (L_, RC + 'video_route_2.mp4', 9.0, 2.7, {}),
 (L_, RV + 'pov_route_campagne_38s.mp4', 12.0, SEC['n4'] - SEC['n5'] - 2.7, {}),
 (P, N + 'p_feux.jpg', 0, 1.9, {'kb': (1.0, 1.06)}),
 (L_, RC + 'video_route_1.mov', 1.0, 1.8, {}),
 (P, RP + 'trail_nuit_parking_feux_profil.jpg', 0, SEC['n3'] - SEC['n4'] - 3.7, {'kb': (1.0, 1.1)}),
 (P, N + 'p_sena.jpg', 0, 3.0, {'kb': (1.0, 1.06)}),
 (L_, RC + 'video_route_2.mp4', 40.0, 2.7, {}),
 (L_, RV + 'pov_balade_groupe_45s.mp4', 8.0, SEC['n2'] - SEC['n3'] - 5.7, {}),
 (L_, RV + 'pov_route_guidon_gants_24s.mp4', 6.0, 2.2, {}),
 (P, N + 'p_gants.jpg', 0, 3.0, {'kb': (1.0, 1.06)}),
 (P, RP + 'peugeot_pm01_assis_bottes_gants.jpg', 0, SEC['n1'] - SEC['n2'] - 5.2, {'kb': (1.15, 1.3), 'focus': (0.6, 0.55)}),
 (P, N + 'p_airbag.jpg', 0, 3.6, {'kb': (1.0, 1.06)}),
 (P, RP + 'de_dos_casque_main_chateau.jpg', 0, SEC['out'] - SEC['n1'] - 3.6, {'kb': (1.0, 1.12)}),
 (S_, RP + 'trail_mur_pierre.jpg', 0, LOGO_T - SEC['out'], {'kb': (1.0, 1.1), 'dark': True}),
 ('logo', UP + '64e128a8-copy_BF987F93-A288-4648-B6F3-B4547255FFDF.mov', 3.4, TOTAL_S - LOGO_T, {}),
]
st = []; t = 0
for s in SEG: st.append(t); t += s[3]
assert abs(t - TOTAL_S) < 0.01, (t, TOTAL_S)
TOTAL = round(TOTAL_S * FPS)
E_ = "-an -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p -r 30".split()
files = []
for i, (typ, src, ss, dur, o) in enumerate(SEG):
    d = dur + (XF if i < len(SEG) - 1 else 0); n = round(d * FPS) + 1; out = N + f'g{i:02d}.mp4'
    if typ in (P, S_):
        im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
        s = max(2160 / im.width, 3840 / im.height); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        fx, fy = o.get('focus', (0.5, 0.5)); x = int((im.width - 2160) * fx); y = int((im.height - 3840) * fy)
        im = im.crop((x, y, x + 2160, y + 3840))
        if o.get('dark'): im = ImageEnhance.Brightness(im).enhance(0.55)
        im.save(N + f'st{i:02d}.jpg', quality=95)
        z0, z1 = o['kb']
        vf = f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,{GR},setsar=1"
        cmd = ['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', N + f'st{i:02d}.jpg', '-vf', vf, '-frames:v', str(n)] + E_ + [out]
    elif typ == 'logo':
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', src, '-vf', 'scale=1080:-2,pad=1080:1920:0:(oh-ih)/2-120:black,setsar=1,fps=30', '-frames:v', str(n)] + E_ + [out]
    else:
        vf = (f"split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=50:2,eq=brightness=-0.1[bg];"
              f"[b]scale=1080:-2:flags=lanczos,{GR}[fg];[bg][fg]overlay=0:(H-h)/2,setsar=1,fps=30")
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', src, '-vf', vf, '-frames:v', str(n)] + E_ + [out]
    subprocess.check_call(cmd); files.append(out)
inp = []; [inp.extend(['-i', f]) for f in files]
fc = ''; prev = '[0:v]'; acc = 0
for i in range(1, len(files)):
    acc += SEG[i - 1][3]; tr = 'smoothleft' if i % 2 else 'smoothup'
    fc += f"{prev}[{i}:v]xfade=transition={tr}:duration={XF}:offset={acc:.3f}[x{i}];"; prev = f'[x{i}]'
subprocess.check_call(['ffmpeg', '-v', 'error', '-y'] + inp + ['-filter_complex', fc.rstrip(';'), '-map', prev, '-t', f'{TOTAL_S:.3f}',
                       '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', '-r', '30', N + 'bg.mp4'])
# ---------- son ----------
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', N + 'vo.wav', '-i', N + 'music.wav', '-filter_complex',
    f"[0:a]aresample=48000,highpass=f=70,equalizer=f=3000:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=5:release=100,loudnorm=I=-14:TP=-1.5,apad=whole_dur={TOTAL_S:.2f},asplit[vk][vsc];"
    f"[1:a]aresample=48000,atrim=0:{TOTAL_S:.2f},volume=0.22,afade=t=in:d=0.8,afade=t=out:st={TOTAL_S - 2:.2f}:d=2[mus];"
    f"[mus][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];[md][vk]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.92[a]",
    '-map', '[a]', '-ac', '2', N + 'mix.wav'])
# ---------- habillage ----------
def badge(n, label, col=YEL):
    f = mont(64, 'Black'); lw = int(f.getlength(label)); h = 140
    im = Image.new('RGBA', (h + lw + 90, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((h // 2, 20, h + lw + 70, h - 6), 30, fill=WHITE)
    d.ellipse((0, 0, h, h), fill=RED, outline=WHITE, width=6)
    d.text((h // 2, h // 2 + 2), f"{n}", font=anton(100), fill=WHITE, anchor='mm')
    d.text((h + 25, h // 2 + 4), label, font=f, fill=BLACK, anchor='lm')
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(12)).point(lambda a: a * 0.5))
    o = Image.new('RGBA', im.size, (0, 0, 0, 0)); o.alpha_composite(sh, (0, 8)); o.alpha_composite(im)
    if o.width > 1020: o = o.resize((1020, int(o.height * 1020 / o.width)), Image.LANCZOS)
    return o
def price(txt): return sticker(txt, 110, RED, -6)
E = []
def add(t0, t1, img, cx, cy, anim='pop'): E.append((t0, t1, img, cx, cy, anim))
add(0, SEC['n5'], text_img([("CADEAUX DE NOËL", anton(120), YEL), ("POUR UN MOTARD", anton(130), WHITE)], maxw=1000, stroke=10), 540, 760, 'none')
add(0.6, SEC['n5'], sticker("TOP 5", 120, RED, -5), 540, 1120)
add(SEC['n5'] + 0.05, SEC['n4'], badge(5, "CAMÉRA EMBARQUÉE"), 540, 300)
add(SEC['n4'] + 0.05, SEC['n3'], badge(4, "FEUX ADDITIONNELS"), 540, 300)
add(SEC['n3'] + 0.05, SEC['n2'], badge(3, "INTERCOM"), 540, 300)
add(SEC['n3'] + 1.6, st[7], price("169 €"), 830, 1470)
add(SEC['n2'] + 0.05, SEC['n1'], badge(2, "GANTS CHAUFFANTS"), 540, 300)
add(st[10] + 0.6, st[11], price("235,50 €"), 800, 1470)
add(SEC['n1'] + 0.05, SEC['out'], badge(1, "GILET AIRBAG"), 540, 300)
add(st[12] + 1.6, st[13], price("289 €"), 830, 1470)
add(SEC['out'] + 0.1, LOGO_T, text_img([("ET TOI ?", anton(170), YEL), ("TON CADEAU DE RÊVE ?", anton(96), WHITE)], maxw=1000, stroke=10), 540, 700)
add(SEC['out'] + 1.0, LOGO_T, sticker("DIS-LE EN COMMENTAIRE", 80, RED, -3), 540, 1080)
add(LOGO_T, TOTAL_S, sticker("JOYEUX NOËL", 100, RED, 0), 540, 1400)
NOTE = text_img([("Prix constatés le 20/12/2026 sur Motoblouz", mont(30, 'Bold'), WHITE)], stroke=4, shadow=False)
# sous-titres mot a mot (hors fiches produits pour ne pas les cacher)
ws = []
for a, b, w in words:
    if re.fullmatch(r'[?!:;…]+', w) and ws: ws[-1] = (ws[-1][0], b, ws[-1][2] + '\u00a0' + w)
    else: ws.append((a, b, w))
groups = []; cur = []
for i, w in enumerate(ws):
    cur.append(i)
    if len(cur) == 3 or w[2][-1] in ',.!?:' or i == len(ws) - 1: groups.append(cur); cur = []
SUBF = mont(58, 'Black'); sc = {}
def sub_img(g, act):
    k = (tuple(g), act)
    if k in sc: return sc[k]
    parts = [(ws[i][2].upper(), YEL if i == act else WHITE) for i in g]
    sp = SUBF.getlength(' '); wd = [SUBF.getbbox(t, stroke_width=8)[2] for t, _ in parts]
    im = Image.new('RGBA', (int(sum(wd) + sp * (len(parts) - 1)) + 40, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 20
    for (t, c), w in zip(parts, wd): d.text((x, 20), t, font=SUBF, fill=c, stroke_width=8, stroke_fill=BLACK); x += w + sp
    if im.width > 1000: im = im.resize((1000, int(im.height * 1000 / im.width)), Image.LANCZOS)
    sc[k] = im; return im
gsp = [(ws[g[0]][0], (ws[g[-1]][1] if j == len(groups) - 1 else max(ws[g[-1]][1], ws[groups[j + 1][0]][0])), g) for j, g in enumerate(groups)]
PROD = [3, 6, 10, 12]
random.seed(7); FLAKES = [(random.uniform(0, W), random.uniform(0, H), random.uniform(3, 9), random.uniform(60, 160), random.uniform(0, 6.28)) for _ in range(140)]
def snow(fr, t, card=False):
    d = ImageDraw.Draw(fr)
    for x0, y0, r, v, ph in FLAKES:
        y = (y0 + v * t) % H; x = x0 + 25 * math.sin(t * 1.3 + ph)
        if card and 70 < x < 1010 and 440 < y < 1480: continue
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 200))
def scale_for(t, t0, anim):
    dt = t - t0
    if anim == 'none': return 1.0
    if dt < 0.10: return 0.6 + 0.5 * dt / 0.10
    if dt < 0.20: return 1.1 - 0.1 * (dt - 0.10) / 0.10
    return 1.0
cache = {}
def scaled(idx, img, s):
    k = (idx, round(s, 3))
    if k not in cache: cache[k] = img if s == 1.0 else img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.BILINEAR)
    return cache[k]
LOGO = logo_small(90)
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', N + 'bg.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', N + 'mix.wav',
                       '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', '30',
                       '-c:a', 'aac', '-b:a', '192k', '-t', f'{TOTAL_S:.3f}', '-movflags', '+faststart', N + 'cadeaux_noel_motard.mp4'], stdin=subprocess.PIPE)
fsz = W * H * 3
for n in range(TOTAL):
    raw = dec.stdout.read(fsz)
    if len(raw) < fsz: break
    t = n / FPS; fr = Image.frombytes('RGB', (W, H), raw).convert('RGBA')
    sh = max(i for i in range(len(st)) if st[i] <= t + 1e-6)
    if sh in (0, 14) or sh in PROD: snow(fr, t, sh in PROD)
    for idx, (t0, t1, img, cx, cy, anim) in enumerate(E):
        if t0 <= t < t1:
            im = scaled(idx, img, scale_for(t, t0, anim)); fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
    if sh in PROD and sh != 3: fr.alpha_composite(NOTE, ((W - NOTE.width) // 2, 1830))
    if t < LOGO_T:
        if sh not in PROD:
            for g0, g1, g in gsp:
                if g0 <= t < g1:
                    act = max([i for i in g if ws[i][0] <= t] or [g[0]]); im = sub_img(g, act); fr.alpha_composite(im, ((W - im.width) // 2, 1500)); break
        fr.alpha_composite(LOGO, (30, 90))
    enc.stdin.write(fr.convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); dec.kill(); print('ok', TOTAL_S)
