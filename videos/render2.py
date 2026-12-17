import subprocess, json, re
exec(open('/tmp/claude-0/s/068533681997/scratchpad/ct/helpers.py').read())
D2 = D + 'ct/'
CUTS = [0, 62, 109, 141, 176, 205, 248, 330, 389, 434, 504, 529, 591, 627, 664, 720, 765]
TOTAL = CUTS[-1]
PH = json.load(open(D2 + 'phrases.json'))
DIMSH = {6: 0.40, 7: 0.40}   # plans sous cartes
E = []
def add(t0, t1, img, cx, cy, anim='pop'):
    E.append((t0, t1, img, cx, cy, anim))
c = lambda i: CUTS[i] / FPS
p = lambda i: PH[i]['t0']

# A accroche, visible frame 0
add(0, c(1), text_img([("TA MOTO EST DE", anton(100), WHITE), ("2020 OU 2021 ?", anton(176), YEL)]), 540, 520, 'none')
# B
add(p(1), c(2), sticker("HORS LA LOI ?", 140, RED, -5), 540, 760)
# C
add(p(2), c(4), text_img([("CT MOTO", anton(170), WHITE), ("OBLIGATOIRE", anton(150), YEL)]), 540, 500)
# D
add(p(3), c(6), text_img([("TA DATE LIMITE", anton(120), WHITE)]), 540, 420)
add(p(4), c(6), card([("C'EST PAS", mont(70), BLACK), ("LE 31/12 !", mont(120, 'Black'), RED)]), 540, 900)
# E
add(p(5), c(7), text_img([("TA VRAIE DATE LIMITE", anton(112), YEL)]), 540, 400)
add(p(5) + 0.15, c(7), card([("1re IMMAT", mont(110, 'Black'), BLACK), ("+ 4 MOIS", mont(130, 'Black'), RED)]), 540, 860)
# F
add(p(6), c(8), text_img([("REGARDE LA CASE B", anton(112), YEL)]), 540, 400)
add(p(6) + 0.1, c(8), carte_grise(), 540, 800)
add(p(6) + 0.9, c(8), sticker("CT AVANT LE 20/10/2026", 84, RED, -4), 540, 1110)
# G
add(p(7), c(9), text_img([("AUCUN", anton(150), WHITE), ("RAPPEL", anton(190), YEL)]), 540, 520)
# H
add(p(8), c(11), text_img([("AU CONTRÔLE", anton(130), WHITE)]), 540, 420)
add(p(9) + 0.3, c(11), sticker("135 € D'AMENDE", 130, RED, -6), 540, 760)
add(p(10), c(11), sticker("+ FOURRIÈRE", 110, BLACK, 4), 540, 1010)
# I
add(p(11), c(13), text_img([("L'EUROPE LÂCHE", anton(120), WHITE), ("LE CT OBLIGATOIRE", anton(110), WHITE)]), 540, 430)
add(p(12), c(13), card([("LA FRANCE", mont(80, 'Black'), BLACK), ("LE GARDE !", mont(130, 'Black'), RED)]), 540, 1020)
# J
add(p(13), c(15), text_img([("VÉRIFIE", anton(130), WHITE), ("TA CASE B", anton(170), YEL)]), 540, 470)
add(p(14), c(15), card([("T'ES DANS LES CLOUS ?", mont(72, 'Black'), BLACK), ("DIS-LE EN COMMENTAIRE", mont(54), RED)]), 540, 1050)
# K
add(c(15), c(16), sticker("ABONNE-TOI", 110, RED, 0), 540, 1420)

# ---- sous-titres mot a mot (style v3 : jaune sur mot actif) ----
SUBF = mont(64, 'Black')
words = []
for ph in PH:
    ws = ph['txt'].replace('...', '').split()
    wts = [max(2, len(re.sub(r'\W', '', w))) + 1 for w in ws]
    tot = sum(wts); t = ph['t0']; dur = ph['t1'] - ph['t0']
    for w, k in zip(ws, wts):
        d = dur * k / tot; words.append((t, t + d, w)); t += d
# groupes de 3 mots max, coupes en fin de phrase
groups = []; cur = []
for i, w in enumerate(words):
    cur.append(i)
    if len(cur) == 3 or w[2][-1] in ',.!?:' or i == len(words) - 1:
        groups.append(cur); cur = []
sub_cache = {}
def sub_img(g, active):
    k = (tuple(g), active)
    if k in sub_cache: return sub_cache[k]
    parts = [(words[i][2].upper(), YEL if i == active else WHITE) for i in g]
    sp = SUBF.getlength(' ')
    widths = [SUBF.getbbox(t, stroke_width=8)[2] for t, _ in parts]
    tw = int(sum(widths) + sp * (len(parts) - 1)) + 40
    im = Image.new('RGBA', (tw, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 20
    for (t, col), w in zip(parts, widths):
        d.text((x, 20), t, font=SUBF, fill=col, stroke_width=8, stroke_fill=BLACK); x += w + sp
    if im.width > 1000: im = im.resize((1000, int(im.height * 1000 / im.width)), Image.LANCZOS)
    sub_cache[k] = im; return im
gstart = [(words[g[0]][0], (words[g[-1]][1] if j == len(groups) - 1 else max(words[g[-1]][1], words[groups[j + 1][0]][0])), g) for j, g in enumerate(groups)]

LOGO = logo_small(120)
def scale_for(t, t0, anim):
    dt = t - t0
    if anim == 'none': return 1.0 + 0.06 * max(0, 1 - dt / 0.25)
    if dt < 0.10: return 0.6 + 0.5 * dt / 0.10
    if dt < 0.20: return 1.1 - 0.1 * (dt - 0.10) / 0.10
    return 1.0
cache = {}
def scaled(idx, img, s):
    k = (idx, round(s, 3))
    if k not in cache:
        cache[k] = img if s == 1.0 else img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.BILINEAR)
    return cache[k]

dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', D2 + 'bg2.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', D2 + 'vo2_tight.wav', '-filter_complex', '[1:a]apad[a]', '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', D2 + 'ct_moto_v3.mp4'], stdin=subprocess.PIPE)
fsz = W * H * 3
for n in range(TOTAL):
    raw = dec.stdout.read(fsz)
    if len(raw) < fsz: break
    t = n / FPS
    fr = Image.frombytes('RGB', (W, H), raw)
    sh = max(i for i in range(len(CUTS) - 1) if CUTS[i] <= n)
    k = n - CUTS[sh]
    if sh > 0 and k < 6:   # punch zoom a chaque coupe
        z = 1.12 - 0.12 * (k / 6)
        cw, ch = int(W / z), int(H / z)
        fr = fr.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BILINEAR)
    fr = fr.convert('RGBA')
    if sh in DIMSH:
        fr.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * DIMSH[sh]))))
    if sh > 0 and k < 2:
        fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, 70 if k == 0 else 30)))
    for idx, (t0, t1, img, cx, cy, anim) in enumerate(E):
        if t0 <= t < t1:
            im = scaled(idx, img, scale_for(t, t0, anim))
            fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
    for (g0, g1, g) in gstart:
        if g0 <= t < g1:
            act = max([i for i in g if words[i][0] <= t] or [g[0]])
            im = sub_img(g, act); fr.alpha_composite(im, ((W - im.width) // 2, 1430)); break
    if sh < len(CUTS) - 2:
        fr.alpha_composite(LOGO, (36, 150))
        d = ImageDraw.Draw(fr)
        d.rectangle((0, 0, W, 12), fill=(0, 0, 0, 255)); d.rectangle((0, 0, int(W * (n + 1) / TOTAL), 12), fill=YEL)
    enc.stdin.write(fr.convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); dec.wait()
print('ok', n + 1)
