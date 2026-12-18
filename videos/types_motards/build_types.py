import subprocess, json, re, wave
import numpy as np
exec(open('/tmp/claude-0/s/068533681997/scratchpad/ct/helpers.py').read())
from PIL import ImageEnhance
TD = D + 'types/'
U = '/root/.claude/uploads/9dcf852d-f8a0-598c-9038-8425617bc837/'
FPS = 30
# ---------- voix : pauses longues raccourcies, tempo ----------
SRC = TD + 'vo_dl/vo_full.wav'
out = subprocess.run(['ffmpeg', '-i', SRC, '-af', 'silencedetect=n=-40dB:d=0.45', '-f', 'null', '-'], capture_output=True, text=True).stderr
ss = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', out)]; se = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', out)]
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', SRC]))
KEEPP = 0.36
cuts = []   # intervalles a retirer
for a, b in zip(ss, se):
    if b - a > KEEPP: cuts.append((a + KEEPP / 2, b - KEEPP / 2))
TEMPO = 1.07
def remap(t):
    r = t
    for a, b in cuts:
        if t >= b: r -= (b - a)
        elif t > a: r -= (t - a)
    return r / TEMPO
keep = []; p = 0
for a, b in cuts: keep.append((p, a)); p = b
keep.append((p, dur))
fc = ''.join(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={max(0,b-a-0.02):.3f}:d=0.02[k{i}];" for i, (a, b) in enumerate(keep))
fc += ''.join(f"[k{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1,aresample=48000,atempo={TEMPO},highpass=f=60,acompressor=threshold=-20dB:ratio=2.5:attack=5:release=120,loudnorm=I=-14:TP=-1.5[o]"
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-filter_complex', fc, '-map', '[o]', '-ac', '2', TD + 'voice.wav'])
VEND = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', TD + 'voice.wav']))

# phrases (temps d'origine, transcription Gemini) avec le texte exact du script
S = [(0.25, 1.47, "Le motard."), (1.82, 5.93, "Une espèce fascinante... qu'on peut observer dans trois situations."),
     (6.68, 8.0, "Première observation :"), (8.23, 9.15, "la pluie."), (9.6, 11.02, "Le motard sort le grand jeu :"),
     (11.3, 13.28, "la combinaison jaune intégrale."), (13.6, 14.9, "Il ressemble à une banane."), (15.2, 17.07, "Mais une banane au sec."),
     (17.6, 20.2, "Ses gants, eux, ont abandonné depuis longtemps."), (20.9, 22.58, "Au feu rouge, il fume."), (23.03, 23.64, "Littéralement."),
     (24.38, 27.88, "Et quand l'averse redouble, la meute se regroupe sous le même pont."), (28.57, 29.62, "Personne ne parle."),
     (29.9, 31.36, "Tout le monde regarde la météo."), (32.6, 36.4, "Puis un matin, miracle : le soleil."),
     (37.1, 40.6, "Le motard sort de son garage comme un ours de sa grotte."), (41.3, 43.7, "En quelques heures, toutes les routes sont envahies."),
     (44.35, 48.1, "Le soir, il rentre fier... et rouge comme une tomate."), (49.38, 51.6, "Mais son vrai rituel, c'est le V."),
     (51.9, 54.34, "Entre motards, c'est sacré."), (54.8, 56.15, "Mais le motard est généreux."), (56.6, 58.1, "Le jeune en scooter ?"),
     (58.5, 58.8, "V."), (59.2, 60.8, "Il répond avec une fierté immense."), (61.3, 62.08, "Le cycliste ?"), (62.5, 62.9, "V."),
     (63.35, 64.1, "Il n'a pas compris."), (64.55, 66.2, "L'enfant sur son tricycle ?"), (66.5, 66.9, "V."), (67.1, 68.66, "Lui, il a tout compris."),
     (69.2, 71.4, "Et même la mamie en scooter électrique..."), (71.9, 72.25, "V."), (72.4, 73.12, "La légende."),
     (73.7, 76.95, "Et toi, t'es quel motard ? Identifie le pote qui fait le V à tout le monde !")]
PH = [(remap(a), remap(b), t) for a, b, t in S]
p = lambda i: PH[i][0]

# ---------- plans : (debut, image, cadrage depart (cx,cy,zoom), cadrage fin) ----------
IMG = {i: ImageEnhance.Contrast(ImageEnhance.Color(Image.open(TD + f'img{i:02d}.jpg').convert('RGB')).enhance(1.12)).enhance(1.05) for i in range(1, 14)}
SH = [(0, 2, (0.5, 0.45, 1.25), (0.5, 0.40, 1.05)),
      (p(1), 13, (0.5, 0.5, 1.0), (0.5, 0.5, 1.12)),
      (p(2), 1, (0.5, 0.5, 1.0), (0.45, 0.35, 1.25)),
      (p(4), 2, (0.5, 0.6, 1.0), (0.5, 0.35, 1.35)),
      (p(6), 2, (0.5, 0.3, 1.6), (0.5, 0.35, 1.3)),
      (p(8), 4, (0.55, 0.55, 1.6), (0.55, 0.5, 1.35)),
      (p(9), 4, (0.5, 0.5, 1.0), (0.5, 0.35, 1.25)),
      (p(11), 3, (0.5, 0.5, 1.0), (0.45, 0.55, 1.2)),
      (p(13), 3, (0.35, 0.55, 1.6), (0.3, 0.55, 1.8)),
      (p(14), 5, (0.5, 0.5, 1.0), (0.45, 0.5, 1.2)),
      (p(16), 6, (0.5, 0.6, 1.3), (0.5, 0.45, 1.0)),
      (p(17), 7, (0.5, 0.4, 1.0), (0.4, 0.35, 1.5)),
      (p(18), 8, (0.5, 0.5, 1.0), (0.5, 0.5, 1.15)),
      (p(21), 9, (0.5, 0.5, 1.0), (0.7, 0.4, 1.4)),
      (p(24), 10, (0.5, 0.5, 1.0), (0.72, 0.35, 1.5)),
      (p(27), 11, (0.5, 0.5, 1.0), (0.6, 0.66, 1.4)),
      (p(30), 12, (0.5, 0.5, 1.0), (0.38, 0.5, 1.5)),
      (p(33), 13, (0.5, 0.5, 1.15), (0.5, 0.5, 1.0))]
LOGO_T = PH[-1][1] + 0.3
END = LOGO_T + 1.6
TOTAL = round(END * FPS)
CUTS = [round(s[0] * FPS) for s in SH] + [round(LOGO_T * FPS), TOTAL]

def blur_bg(img):
    k = ('bg', id(img))
    if k not in _c:
        b = img.resize((1920, 1920), Image.BILINEAR).crop((420, 0, 1500, 1920)).filter(ImageFilter.GaussianBlur(50))
        _c[k] = ImageEnhance.Brightness(b).enhance(0.45).convert('RGBA')
    return _c[k]
_c = {}
IMY = 300 + 60   # haut de l'image carree
def shot_frame(i, k):
    t0, im_i, a, b = SH[i]; img = IMG[im_i]
    e = k * k * (3 - 2 * k)
    cx, cy, z = [a[j] + (b[j] - a[j]) * e for j in range(3)]
    W0 = 1024 / z; x = min(max(cx * 1024 - W0 / 2, 0), 1024 - W0); y = min(max(cy * 1024 - W0 / 2, 0), 1024 - W0)
    sq = img.crop((int(x), int(y), int(x + W0), int(y + W0))).resize((1080, 1080), Image.BILINEAR).convert('RGBA')
    fr = blur_bg(img).copy(); fr.alpha_composite(sq, (0, IMY)); return fr

E = []
def add(t0, t1, img, cx, cy, anim='pop'): E.append((t0, t1, img, cx, cy, anim))
TY = 215
def chapter(n, txt):
    return text_img([(f"{n}. {txt}", anton(120), YEL)], maxw=1000, stroke=10)
add(0, p(2), text_img([("LES TYPES", anton(110), WHITE), ("DE MOTARDS", anton(120), YEL)], maxw=1000, stroke=10), 540, 220, 'none')
add(p(2), p(14), chapter(1, "LA PLUIE"), 540, TY)
add(p(6), p(8), sticker("LA BANANE", 90, (230, 180, 0, 255), -5), 760, 1300)
add(p(9), p(11), sticker("IL FUME", 90, RED, -5), 760, 1300)
add(p(13), p(14), sticker("MÉTÉO...", 80, (40, 110, 230, 255), 4), 300, 1300)
add(p(14), p(18), chapter(2, "LE SOLEIL"), 540, TY)
add(p(17) + 1.0, p(18), sticker("TOMATE", 100, RED, -6), 300, 1300)
add(p(18), PH[-1][0], chapter(3, "LE V"), 540, TY)
for i, lab in [(22, "V !"), (25, "V ?"), (28, "V !"), (31, "V. LÉGENDE")]:
    add(p(i), p(i) + 1.3, sticker(lab, 120, RED, -6), 540, 900)
add(p(33), LOGO_T, text_img([("T'ES QUEL MOTARD ?", anton(110), YEL)], maxw=1000, stroke=10), 540, TY)
add(p(33) + 1.4, LOGO_T, sticker("IDENTIFIE TON POTE", 84, RED, -3), 540, 1340)
add(LOGO_T, END, sticker("ABONNE-TOI", 100, RED, 0), 540, 1420)

# sous-titres mot a mot
words = []
for a, b, txt in PH:
    ws = txt.split(); wts = [max(2, len(re.sub(r'\W', '', w))) + 1 for w in ws]; tot = sum(wts); t = a
    for w, k in zip(ws, wts):
        d = (b - a) * k / tot; words.append((t, t + d, w)); t += d
groups = []; cur = []
for i, w in enumerate(words):
    cur.append(i)
    if len(cur) == 3 or w[2][-1] in ',.!?:' or i == len(words) - 1: groups.append(cur); cur = []
SUBF = mont(56, 'Black'); sc = {}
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

# ---------- bruitages originaux ----------
SR = 48000; aud = np.zeros(int((END + 1) * SR))
def addsnd(t, s, g):
    i = int(t * SR); aud[i:i + len(s)] += s[:len(aud) - i] * g
def noise(d, k=8):
    n = int(d * SR); return np.convolve(np.random.randn(n), np.ones(k) / k, 'same')
rain = noise(p(14) - p(2), 3) * 0.35; rain[:SR] *= np.linspace(0, 1, SR); rain[-SR:] *= np.linspace(1, 0, SR); addsnd(p(2), rain, 0.6)
def ding(f=1320, d=0.5):
    tt = np.arange(int(d * SR)) / SR; return (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt * 7)
def chirp():
    tt = np.arange(int(0.12 * SR)) / SR; return np.sin(2 * np.pi * (2500 + 3000 * tt / 0.12) * tt) * np.exp(-tt * 25)
for j in range(6): addsnd(p(14) + 0.3 + j * 0.35 + (j % 2) * 0.1, chirp(), 0.25)
for i in (22, 25, 28, 31): addsnd(p(i), ding(), 0.45)
def whoosh(d=0.3):
    x = noise(d, 50); return x * np.sin(np.linspace(0, np.pi, len(x))) ** 2
for c in CUTS[1:-1]: addsnd(max(0, c / FPS - 0.1), whoosh(), 0.5)
aud = aud / max(1e-6, np.abs(aud).max()) * 0.9
with wave.open(TD + 'sfx.wav', 'w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((aud * 32767).astype(np.int16).tobytes())

# ---------- rendu ----------
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-ss', '4.6', '-i', U + '64e128a8-copy_BF987F93-A288-4648-B6F3-B4547255FFDF.mov', '-vf',
                       'scale=1080:-2,pad=1080:1920:0:(oh-ih)/2-120:black,fps=30', '-frames:v', str(TOTAL - CUTS[-2] + 2), '-pix_fmt', 'rgb24', '-f', 'rawvideo', TD + 'logo.rgb'])
LOGOV = np.fromfile(TD + 'logo.rgb', dtype=np.uint8).reshape(-1, H, W, 3)
LOGO = logo_small(96)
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
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-i', TD + 'voice.wav', '-i', TD + 'sfx.wav',
                        '-filter_complex', '[2:a]volume=0.10,aformat=channel_layouts=stereo[s];[1:a]apad[v];[v][s]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]',
                        '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', '30',
                        '-c:a', 'aac', '-b:a', '192k', '-t', f'{TOTAL / FPS:.3f}', '-movflags', '+faststart', TD + 'types_de_motards_v1.mp4'], stdin=subprocess.PIPE)
for n in range(TOTAL):
    t = n / FPS
    sh = max(i for i in range(len(CUTS) - 1) if CUTS[i] <= n); kf = n - CUTS[sh]
    if sh < len(SH):
        fr = shot_frame(sh, kf / max(1, CUTS[sh + 1] - CUTS[sh]))
    else:
        fr = Image.fromarray(LOGOV[min(kf, len(LOGOV) - 1)]).convert('RGBA')
    if sh > 0 and kf < 5:
        z = 1.08 - 0.08 * kf / 5; cw, ch = int(W / z), int(H / z)
        fr = fr.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BILINEAR)
        if kf < 2: fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, 50 if kf == 0 else 20)))
    for idx, (t0, t1, img, cx, cy, anim) in enumerate(E):
        if t0 <= t < t1:
            im = scaled(idx, img, scale_for(t, t0, anim)); fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
    if sh < len(SH):
        for g0, g1, g in gsp:
            if g0 <= t < g1:
                act = max([i for i in g if words[i][0] <= t] or [g[0]]); im = sub_img(g, act); fr.alpha_composite(im, ((W - im.width) // 2, 1530)); break
        fr.alpha_composite(LOGO, (30, 90))
        d = ImageDraw.Draw(fr); d.rectangle((0, 0, W, 12), fill=(0, 0, 0, 255)); d.rectangle((0, 0, int(W * (n + 1) / TOTAL), 12), fill=YEL)
    enc.stdin.write(fr.convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); print('ok', TOTAL, 'voice', VEND)
