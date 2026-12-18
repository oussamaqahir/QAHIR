import subprocess, json, re, wave
import numpy as np
exec(open('/tmp/claude-0/s/068533681997/scratchpad/ct/helpers.py').read())
O = D + 'occ/'
U = '/root/.claude/uploads/9dcf852d-f8a0-598c-9038-8425617bc837/'
SEG = json.load(open(O + 'segs_fr.json')); PH = json.load(open(O + 'phr_fr.json'))
E_ = "-an -c:v libx264 -preset veryfast -crf 15 -pix_fmt yuv420p".split()
files = []
for sid, a, b in SEG:
    n = b - a; out = O + f'sf_{sid}.mp4'
    if sid == 'hook':
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', '0.5', '-i', U + 'ece1086c-IMG_3406.mov', '-vf',
               'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,eq=brightness=0.02:contrast=1.08:saturation=1.2,fps=30,setsar=1', '-frames:v', str(n)] + E_ + [out]
    elif sid == 'logo':
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', '4.6', '-i', U + '64e128a8-copy_BF987F93-A288-4648-B6F3-B4547255FFDF.mov', '-vf',
               'scale=1080:-2,pad=1080:1920:0:(oh-ih)/2-120:black,setsar=1,fps=30', '-frames:v', str(n)] + E_ + [out]
    else:
        cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', O + f'f3_{sid}/f%04d.jpg', '-vf', 'tpad=stop_mode=clone:stop=5,setsar=1', '-frames:v', str(n)] + E_ + [out]
    subprocess.check_call(cmd); files.append(out)
open(O + 'lst_fr.txt', 'w').write(''.join(f'file {f}\n' for f in files))
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', O + 'lst_fr.txt', '-c', 'copy', O + 'bg_fr.mp4'])

CUTS = [s[1] for s in SEG] + [SEG[-1][2]]; TOTAL = CUTS[-1]; IDS = [s[0] for s in SEG]
T = lambda sid: CUTS[IDS.index(sid)] / 30
TE = lambda sid: CUTS[IDS.index(sid) + 1] / 30
p = lambda i: PH[i]['t0']
E = []
def add(t0, t1, img, cx, cy, anim='pop'): E.append((t0, t1, img, cx, cy, anim))
def chip(lines): return card(lines)
TY = 330; CY = 1200
add(0, TE('hook'), text_img([("VOUS ACHETEZ UNE", anton(110), WHITE), ("MOTO D'OCCASION ?", anton(130), YEL)], maxw=1000, stroke=10), 540, 420, 'none')
add(T('tiles'), TE('tiles'), text_img([("5 POINTS À VÉRIFIER", anton(110), YEL), ("AVANT DE PAYER", anton(100), WHITE)], maxw=1000, stroke=9), 540, TY)
add(T('docs'), TE('docs'), text_img([("1. LES PAPIERS", anton(120), YEL)], stroke=9), 540, TY)
add(p(3) + 1.0, TE('docs'), chip([("NOM CARTE GRISE", mont(54, 'Black'), BLACK), ("= NOM DU VENDEUR", mont(60, 'Black'), (30, 150, 70, 255))]), 540, CY)
add(T('engine'), TE('engine'), text_img([("2. LE MOTEUR", anton(120), YEL)], stroke=9), 540, TY)
add(p(5), p(5) + 1.5, chip([("EXIGEZ-LE FROID", mont(64, 'Black'), (40, 110, 230, 255))]), 540, CY)
add(p(5) + 1.5, TE('engine'), chip([("DÉJÀ CHAUD ?", mont(64, 'Black'), RED), ("= défaut caché possible", mont(46, 'Black'), BLACK)]), 540, CY)
add(T('gears'), TE('gears'), text_img([("3. CHAÎNE & PIGNONS", anton(110), YEL)], maxw=1000, stroke=9), 540, TY)
add(p(7), p(8), chip([("DENTS POINTUES ?", mont(64, 'Black'), RED)]), 540, CY)
add(p(8), TE('gears'), chip([("= TOUT CHANGER", mont(64, 'Black'), RED), ("chaîne + pignons", mont(46, 'Black'), BLACK)]), 540, CY)
add(T('tire'), TE('tire'), text_img([("4. LES PNEUS", anton(120), YEL)], stroke=9), 540, TY)
add(p(10) + 0.4, p(10) + 1.6, chip([("22 = SEMAINE · 19 = 2019", mont(54, 'Black'), BLACK)]), 540, CY)
add(p(10) + 1.6, TE('tire'), chip([("+ DE 5 ANS", mont(64, 'Black'), RED), ("= on remplace", mont(50, 'Black'), BLACK)]), 540, CY)
add(T('lever'), TE('lever'), text_img([("5. TRACES DE CHUTE", anton(112), YEL)], maxw=1000, stroke=9), 540, TY)
add(p(11) + 1.4, TE('lever'), chip([("LEVIERS · RÉTROS · EMBOUTS", mont(50, 'Black'), BLACK), ("rayés = la moto est tombée", mont(44, 'Black'), RED)]), 540, CY)
add(T('done'), TE('done'), text_img([("ET VOUS ?", anton(150), YEL), ("QUE VÉRIFIEZ-VOUS EN 1er ?", anton(84), WHITE)], maxw=1000, stroke=9), 540, 400)
add(p(13), TE('done'), sticker("DITES-LE EN COMMENTAIRE", 76, RED, -3), 540, 1330)
add(T('logo'), TE('logo'), sticker("ABONNE-TOI", 100, RED, 0), 540, 1420)

# sous-titres mot a mot (texte du script, timings repartis dans chaque phrase)
words = []
for ph in PH:
    ws = ph['txt'].split(); wts = [max(2, len(re.sub(r'\W', '', w))) + 1 for w in ws]; tot = sum(wts); t = ph['t0']
    for w, k in zip(ws, wts):
        d = (ph['t1'] - ph['t0']) * k / tot; words.append((t, t + d, w)); t += d
groups = []; cur = []
for i, w in enumerate(words):
    cur.append(i)
    if len(cur) == 3 or w[2][-1] in ',.!?:' or i == len(words) - 1: groups.append(cur); cur = []
SUBF = mont(58, 'Black'); sc = {}
def sub_img(g, act):
    k = (tuple(g), act)
    if k in sc: return sc[k]
    parts = [(words[i][2].upper(), YEL if i == act else WHITE) for i in g]
    sp = SUBF.getlength(' '); ws = [SUBF.getbbox(t, stroke_width=8)[2] for t, _ in parts]
    im = Image.new('RGBA', (int(sum(ws) + sp * (len(parts) - 1)) + 40, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 20
    for (t, c), w in zip(parts, ws): d.text((x, 20), t, font=SUBF, fill=c, stroke_width=8, stroke_fill=BLACK); x += w + sp
    if im.width > 1000: im = im.resize((1000, int(im.height * 1000 / im.width)), Image.LANCZOS)
    sc[k] = im; return im
gsp = [(words[g[0]][0], (words[g[-1]][1] if j == len(groups) - 1 else max(words[g[-1]][1], words[groups[j + 1][0]][0])), g) for j, g in enumerate(groups)]

# SFX originaux discrets
SR = 48000; aud = np.zeros(int((TOTAL / 30 + 1) * SR))
def addsnd(t, s, g):
    i = int(t * SR); aud[i:i + len(s)] += s[:len(aud) - i] * g
def whoosh(d=0.3):
    n = int(d * SR); x = np.convolve(np.random.randn(n), np.ones(50) / 50, 'same'); return x * np.sin(np.linspace(0, np.pi, n)) ** 2
def tick(f=1200, d=0.06):
    tt = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * tt) * np.exp(-tt * 70)
for c in CUTS[1:-1]: addsnd(max(0, c / 30 - 0.1), whoosh(), 0.5)
for t0, t1, img, cx, cy, anim in E:
    if anim == 'pop' and t0 > 0.5: addsnd(t0, tick(), 0.35)
for i in range(5): addsnd(T('done') + 0.15 + i * 0.22, tick(1500), 0.35)
aud = aud / max(1e-6, np.abs(aud).max()) * 0.9
with wave.open(O + 'sfx_fr.wav', 'w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((aud * 32767).astype(np.int16).tobytes())

LOGO = logo_small(96)
def counter(n): return sticker(f"{n}/5", 60, RED if n < 5 else (30, 150, 70, 255), 0)
CNT = {i: counter(i) for i in range(1, 6)}
def scale_for(t, t0, anim):
    dt = t - t0
    if anim == 'none': return 1.0 + 0.06 * max(0, 1 - dt / 0.25)
    if dt < 0.10: return 0.6 + 0.5 * dt / 0.10
    if dt < 0.20: return 1.1 - 0.1 * (dt - 0.10) / 0.10
    return 1.0
cache = {}
def scaled(idx, img, s):
    k = (idx, round(s, 3))
    if k not in cache: cache[k] = img if s == 1.0 else img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.BILINEAR)
    return cache[k]
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', O + 'bg_fr.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-i', O + 'vofr.wav', '-i', O + 'sfx_fr.wav',
                        '-filter_complex', '[2:a]volume=0.12,aformat=channel_layouts=stereo[s];[1:a]apad[v];[v][s]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]',
                        '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', '30',
                        '-c:a', 'aac', '-b:a', '192k', '-t', f'{TOTAL / 30:.3f}', '-movflags', '+faststart', O + 'moto_occasion_FR_v1.mp4'], stdin=subprocess.PIPE)
fsz = W * H * 3
for n in range(TOTAL):
    raw = dec.stdout.read(fsz)
    if len(raw) < fsz: break
    t = n / 30
    fr = Image.frombytes('RGB', (W, H), raw)
    sh = max(i for i in range(len(CUTS) - 1) if CUTS[i] <= n); kf = n - CUTS[sh]
    if sh > 0 and kf < 5:
        z = 1.08 - 0.08 * (kf / 5); cw, ch = int(W / z), int(H / z)
        fr = fr.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BILINEAR)
    fr = fr.convert('RGBA')
    if sh == 0: fr.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, 70)))
    if sh > 0 and kf < 2: fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, 45 if kf == 0 else 18)))
    for idx, (t0, t1, img, cx, cy, anim) in enumerate(E):
        if t0 <= t < t1:
            im = scaled(idx, img, scale_for(t, t0, anim)); fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
    for g0, g1, g in gsp:
        if g0 <= t < g1:
            act = max([i for i in g if words[i][0] <= t] or [g[0]]); im = sub_img(g, act); fr.alpha_composite(im, ((W - im.width) // 2, 1440)); break
    sid = IDS[sh]
    if sid != 'logo':
        fr.alpha_composite(LOGO, (30, 140))
        d = ImageDraw.Draw(fr); d.rectangle((0, 0, W, 12), fill=(0, 0, 0, 255)); d.rectangle((0, 0, int(W * (n + 1) / TOTAL), 12), fill=YEL)
        num = {'docs': 1, 'engine': 2, 'gears': 3, 'tire': 4, 'lever': 5, 'done': 5}.get(sid)
        if num: im = CNT[num]; fr.alpha_composite(im, (1040 - im.width, 150))
    enc.stdin.write(fr.convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); dec.wait(); print('ok', n + 1)
