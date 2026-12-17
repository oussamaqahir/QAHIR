import subprocess, json, re
exec(open('/tmp/claude-0/s/068533681997/scratchpad/ct/helpers.py').read())
Q = D + 'eq/'
TL = json.load(open(Q + 'timeline.json'))
CUTS = TL['cuts']; TOTAL = CUTS[-1]; WORDS = TL['words']; R = {float(k): v for k, v in TL['remap'].items()}
SPEED = 1.08
c = lambda orig: R[min(R, key=lambda x: abs(x - orig))]   # temps de debut de cue remappe
ICON = lambda n, s: Image.open(Q + 'icons/' + n).convert('RGBA').resize((s, s), Image.LANCZOS)
GREEN = (30, 170, 80, 255)

def icon_card(icon, title, sub, tag=None, tagcol=RED):
    w, h = 940, 250
    im = Image.new('RGBA', (w + 40, h + 70), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 38, 20 + w, 38 + h), 36, fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 30, 20 + w, 30 + h), 36, fill=WHITE)
    if icon is not None:
        im.alpha_composite(icon, (50, 30 + (h - icon.height) // 2))
    tx = 50 + (icon.width + 30 if icon is not None else 0)
    d.text((tx, 70), title, font=mont(64, 'Black'), fill=BLACK)
    d.text((tx, 160), sub, font=mont(38, 'Bold'), fill=(90, 90, 90, 255))
    if tag:
        f = mont(30, 'Black'); tw = f.getlength(tag)
        d.rounded_rectangle((44, 8, 44 + tw + 36, 56), 14, fill=tagcol)
        d.text((62, 14), tag, font=f, fill=WHITE)
    return im

def checklist_frames():
    items = [('coat_3d.png', 'BLOUSON À COQUES'), ('shield_3d.png', 'DORSALE'), ('jeans_3d.png', 'PANTALON RENFORCÉ'), ('hiking_boot_3d.png', 'BOTTES MONTANTES')]
    imgs = []
    for nchecked in range(5):
        w, h = 940, 4 * 125 + 90
        im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((20, 28, 20 + w, 28 + h), 36, fill=(0, 0, 0, 150))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
        d = ImageDraw.Draw(im); d.rounded_rectangle((20, 20, 20 + w, 20 + h), 36, fill=WHITE)
        f = mont(30, 'Black'); tag = "CE QUI TE PROTÈGE VRAIMENT"; tw = f.getlength(tag)
        d.rounded_rectangle((44, 38, 44 + tw + 36, 84), 14, fill=GREEN); d.text((62, 44), tag, font=f, fill=WHITE)
        for i, (ic, txt) in enumerate(items):
            y = 100 + i * 125; on = i < nchecked
            ico = ICON(ic, 100)
            if not on:
                ico = ico.copy(); ico.putalpha(ico.getchannel('A').point(lambda a: a * 0.3))
            im.alpha_composite(ico, (50, y))
            d.text((175, y + 26), txt, font=mont(52, 'Black'), fill=BLACK if on else (190, 190, 190, 255))
            if on: im.alpha_composite(ICON('check_mark_button_3d.png', 80), (w - 90, y + 10))
        imgs.append(im)
    return imgs

E = []
def add(t0, t1, img, cx, cy, anim='pop'):
    E.append((t0, t1, img, cx, cy, anim))
T = lambda i: CUTS[i] / FPS
ENDV = TL['voice_end']

SC = lambda im, f: im.resize((int(im.width * f), int(im.height * f)), Image.LANCZOS)
CARD_Y = 1110      # zone torse / bas : jamais sur le visage
TOP_Y = 330        # bandeau haut, plans rushs uniquement
STK_Y = 1290
# accroche frame 0 (plan avatar -> zone torse)
add(0, T(1), text_img([("TU ROULES AVEC", anton(84), WHITE), ("JUSTE UN CASQUE ?", anton(118), YEL)]), 540, 1080, 'none')
# G2 boutique (rush)
add(T(1), T(2), text_img([("2 ÉQUIPEMENTS OBLIGATOIRES", anton(92), YEL)], maxw=980), 540, TOP_Y)
# G3 casque
add(c(5.42), T(4), SC(icon_card(None, "CASQUE HOMOLOGUÉ", "Norme ECE 22.05 ou 22.06", "OBLIGATOIRE"), 0.78), 540, CARD_Y)
add(c(6.78) + 0.6, T(4), sticker("135 € + 3 POINTS", 84, RED, -4), 540, STK_Y)
# G4 gants (rush POV)
add(c(9.38), T(6), SC(icon_card(ICON('gloves_3d.png', 170), "GANTS CE", "Norme EN 13594", "OBLIGATOIRE"), 0.78), 540, CARD_Y)
add(c(10.32) + 0.5, T(6), sticker("68 € + 1 POINT", 84, RED, -4), 540, STK_Y)
# G5 gilet (avatar)
add(c(13.90), T(8), SC(icon_card(ICON('safety_vest_3d.png', 170), "GILET HAUTE VISI.", "Sur toi, à enfiler si arrêt", "À AVOIR SUR SOI", (240, 130, 0, 255)), 0.78), 540, CARD_Y)
# G6 (avatar) : textes successifs, zone torse
add(c(18.45), c(19.31) + 0.4, text_img([("PAS OBLIGATOIRE...", anton(100), WHITE)]), 540, CARD_Y)
add(c(19.31) + 0.4, T(10), text_img([("MAIS VITAL", anton(140), YEL)]), 540, CARD_Y)
# G7 checklist (rushs photos) : bandeau haut, compact
CL = [SC(im, 0.72) for im in checklist_frames()]
ck = [c(21.91), c(23.45) + 0.85, c(25.15) + 0.15, c(26.52) + 0.25]
for j in range(4):
    add(ck[j], (ck[j + 1] if j < 3 else T(13)), CL[j + 1], 540, 470, 'pop' if j == 0 else 'none')
# G8 airbag (avatar)
add(c(27.67), T(14), SC(icon_card(ICON('shield_3d.png', 170), "GILET AIRBAG", "Se gonfle en une fraction de s.", "NIVEAU SUPÉRIEUR", (40, 110, 220, 255)), 0.78), 540, CARD_Y)
# G9 POV route (rush)
add(c(29.91), T(15), text_img([("LE CASQUE = TA TÊTE", anton(96), YEL)], maxw=980), 540, TOP_Y)
add(c(31.36), T(15), SC(card([("L'ÉQUIPEMENT", mont(70, 'Black'), BLACK), ("= TOUT LE RESTE", mont(80, 'Black'), RED)]), 0.75), 540, CARD_Y)
# G10 avatar + fin
add(c(33.58), T(16), sticker("ABONNE-TOI", 90, RED, -4), 540, CARD_Y)
add(T(16), T(17), sticker("ABONNE-TOI", 110, RED, 0), 540, 1420)

# sous-titres mot a mot
SUBF = mont(56, 'Black')
groups = []; cur = []
for i, w in enumerate(WORDS):
    cur.append(i)
    if len(cur) == 3 or w[2][-1] in ',.!?:' or i == len(WORDS) - 1:
        groups.append(cur); cur = []
sub_cache = {}
def sub_img(g, active):
    key = (tuple(g), active)
    if key in sub_cache: return sub_cache[key]
    parts = [(WORDS[i][2].upper(), YEL if i == active else WHITE) for i in g]
    sp = SUBF.getlength(' '); widths = [SUBF.getbbox(t, stroke_width=8)[2] for t, _ in parts]
    im = Image.new('RGBA', (int(sum(widths) + sp * (len(parts) - 1)) + 40, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 20
    for (t, col), w in zip(parts, widths):
        d.text((x, 20), t, font=SUBF, fill=col, stroke_width=8, stroke_fill=BLACK); x += w + sp
    if im.width > 1000: im = im.resize((1000, int(im.height * 1000 / im.width)), Image.LANCZOS)
    sub_cache[key] = im; return im
gspan = [(WORDS[g[0]][0], (WORDS[g[-1]][1] if j == len(groups) - 1 else max(WORDS[g[-1]][1], WORDS[groups[j + 1][0]][0])), g) for j, g in enumerate(groups)]

LOGO = logo_small(96)
def scale_for(t, t0, anim):
    dt = t - t0
    if anim == 'none': return 1.0 + 0.06 * max(0, 1 - dt / 0.25)
    if dt < 0.10: return 0.6 + 0.5 * dt / 0.10
    if dt < 0.20: return 1.1 - 0.1 * (dt - 0.10) / 0.10
    return 1.0
cache = {}
def scaled(idx, img, s):
    key = (idx, round(s, 3))
    if key not in cache:
        cache[key] = img if s == 1.0 else img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.BILINEAR)
    return cache[key]

dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', Q + 'bg.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', Q + 'voice.wav', '-filter_complex', f'[0:v]setpts=PTS/{SPEED}[v];[1:a]atempo={SPEED},apad[a]',
                        '-map', '[v]', '-map', '[a]', '-r', '30', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', Q + 'equipement_v5.mp4'], stdin=subprocess.PIPE)
fsz = W * H * 3
for n in range(TOTAL):
    raw = dec.stdout.read(fsz)
    if len(raw) < fsz: break
    t = n / FPS
    fr = Image.frombytes('RGB', (W, H), raw)
    sh = max(i for i in range(len(CUTS) - 1) if CUTS[i] <= n); kf = n - CUTS[sh]
    if sh > 0 and kf < 6:
        z = 1.12 - 0.12 * (kf / 6); cw, ch = int(W / z), int(H / z)
        fr = fr.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BILINEAR)
    fr = fr.convert('RGBA')
    if sh > 0 and kf < 2:
        fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, 70 if kf == 0 else 30)))
    for idx, (t0, t1, img, cx, cy, anim) in enumerate(E):
        if t0 <= t < t1:
            im = scaled(idx, img, scale_for(t, t0, anim))
            fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
    for (g0, g1, g) in gspan:
        if g0 <= t < g1:
            act = max([i for i in g if WORDS[i][0] <= t] or [g[0]])
            im = sub_img(g, act); fr.alpha_composite(im, ((W - im.width) // 2, 1430)); break
    if sh < len(CUTS) - 2:
        fr.alpha_composite(LOGO, (30, 140))
        d = ImageDraw.Draw(fr)
        d.rectangle((0, 0, W, 12), fill=(0, 0, 0, 255)); d.rectangle((0, 0, int(W * (n + 1) / TOTAL), 12), fill=YEL)
    enc.stdin.write(fr.convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); dec.wait()
print('ok', n + 1)
