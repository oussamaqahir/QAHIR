import subprocess, re
exec(open('/tmp/claude-0/s/068533681997/scratchpad/ct/helpers.py').read())
from PIL import ImageOps
C3 = D + 'corn3/'
R = '/home/user/QAHIR/rushes/corniche/'
U = '/root/.claude/uploads/9dcf852d-f8a0-598c-9038-8425617bc837/'
FPS = 30; XF = 0.25
GR = "eq=contrast=1.08:saturation=1.2:brightness=0.015"
GRN = "eq=contrast=1.12:saturation=1.25"
P, V, L_ = 'p', 'v', 'l'   # photo, video portrait, video paysage (fond flou)
SEG = [
 # accroche : 7 plans rapides
 (P, 'photo_10.jpg', 0, 0.8, {'kb': (1.15, 1.0)}), (V, 'video_IMG_3526.mov', 1.0, 0.8, {}), (P, 'photo_08.jpg', 0, 0.8, {'kb': (1.0, 1.12)}),
 (V, 'video_IMG_3530.mp4', 26.0, 0.8, {}), (P, 'photo_06.jpg', 0, 0.8, {'kb': (1.12, 1.0)}), (P, 'photo_05.jpg', 0, 0.8, {'kb': (1.0, 1.1)}),
 (P, 'photo_07.jpg', 0, 0.8, {'kb': (1.12, 1.0)}),
 # 1. la vue
 (V, 'video_IMG_3526.mov', 3.0, 2.4, {}), (P, 'photo_10.jpg', 0, 1.6, {'kb': (1.0, 1.15)}), (V, 'video_IMG_3530.mp4', 22.0, 2.4, {}), (P, 'photo_08.jpg', 0, 1.6, {'kb': (1.15, 1.0)}),
 # 2. le cafe
 (P, 'photo_04.jpg', 0, 1.6, {'kb': (1.0, 1.12)}), (P, 'photo_05.jpg', 0, 1.6, {'kb': (1.12, 1.0)}), (V, 'video_IMG_3534.mp4', 0.3, 2.4, {}), (P, 'photo_09.jpg', 0, 1.6, {'kb': (1.0, 1.12)}),
 # 3. parking
 (V, 'video_IMG_3522.mp4', 1.5, 2.4, {}), (P, 'photo_11.jpg', 0, 1.6, {'kb': (1.0, 1.1), 'focus': (0.35, 0.5)}), (P, 'photo_01.jpg', 0, 2.4, {'kb': (1.1, 1.0), 'focus': (0.5, 0.6)}),
 # la route
 (L_, 'video_route_3.mp4', 16.0, 2.4, {}), (L_, 'video_route_3.mp4', 27.5, 1.6, {}), (L_, 'video_route_2.mp4', 9.0, 2.4, {}),
 (L_, 'video_route_2.mp4', 50.0, 1.6, {}), (L_, 'video_route_2.mp4', 70.0, 2.4, {}),
 # bonus nuit
 (L_, 'video_route_1.mov', 0.0, 4.0, {'night': True}), (L_, 'video_route_1.mov', 7.0, 4.0, {'night': True}),
 # fin
 (P, 'photo_07.jpg', 0, 2.4, {'kb': (1.0, 1.1)}), (P, 'photo_10.jpg', 0, 3.2, {'kb': (1.1, 1.0)}),
 ('logo', U + '64e128a8-copy_BF987F93-A288-4648-B6F3-B4547255FFDF.mov', 3.4, 2.4, {}),
]
starts = []; t = 0
for s in SEG: starts.append(t); t += s[3]
TOTAL_S = t; TOTAL = round(TOTAL_S * FPS)
SEC = {'h': 0, 'vue': 7, 'cafe': 11, 'park': 15, 'route': 18, 'nuit': 23, 'fin': 25, 'logo': 27}
S = lambda k: starts[SEC[k]]
E_ = "-an -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p -r 30".split()
files = []
for i, (typ, src, ss, dur, o) in enumerate(SEG):
    d = dur + (XF if i < len(SEG) - 1 else 0); n = round(d * FPS) + 1; out = C3 + f'g{i:02d}.mp4'
    g = GRN if o.get('night') else GR
    if typ == P:
        im = ImageOps.exif_transpose(Image.open(R + src)).convert('RGB')
        s = max(2160 / im.width, 3840 / im.height); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        fx, fy = o.get('focus', (0.5, 0.5)); x = int((im.width - 2160) * fx); y = int((im.height - 3840) * fy)
        im.crop((x, y, x + 2160, y + 3840)).save(C3 + f'st{i:02d}.jpg', quality=94)
        z0, z1 = o['kb']
        vf = f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,{g},setsar=1"
        cmd = ['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', C3 + f'st{i:02d}.jpg', '-vf', vf, '-frames:v', str(n)] + E_ + [out]
    elif typ == 'logo':
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', src, '-vf', 'scale=1080:-2,pad=1080:1920:0:(oh-ih)/2-120:black,setsar=1,fps=30', '-frames:v', str(n)] + E_ + [out]
    elif typ == L_:
        vf = (f"split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:2,eq=brightness=-0.08[bg];"
              f"[b]scale=-2:1100,crop=1080:1100,{g}[fg];[bg][fg]overlay=0:(H-h)/2-60,setsar=1,fps=30")
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', R + src, '-vf', vf, '-frames:v', str(n)] + E_ + [out]
    else:
        vf = f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,{g},setsar=1,fps=30"
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', R + src, '-vf', vf, '-frames:v', str(n)] + E_ + [out]
    subprocess.check_call(cmd); files.append(out)
TR = ['smoothleft', 'smoothup', 'smoothright', 'smoothdown']
inp = []; [inp.extend(['-i', f]) for f in files]
fc = ''; prev = '[0:v]'; acc = 0
for i in range(1, len(files)):
    acc += SEG[i - 1][3]
    tr = 'zoomin' if i in SEC.values() else TR[i % 4]
    fc += f"{prev}[{i}:v]xfade=transition={tr}:duration={XF}:offset={acc:.3f}[x{i}];"; prev = f'[x{i}]'
subprocess.check_call(['ffmpeg', '-v', 'error', '-y'] + inp + ['-filter_complex', fc.rstrip(';'), '-map', prev, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', '-r', '30', C3 + 'bg.mp4'])

# ---------- voix ----------
VO = C3 + 'vo/c3_vo'
L = [(1, 0.0, 3.95, "Ce spot est à 40 minutes de Paris, et il est parfait pour une balade à moto.", 0.15),
     (1, 4.2, 5.92, "Voilà trois raisons d'y aller ce week-end.", 4.35),
     (1, 6.35, 7.25, "Un : la vue.", S('vue') + 0.15),
     (1, 7.6, 12.72, "Depuis la terrasse, tu domines toute la vallée de la Seine. Et au coucher du soleil… c'est juste incroyable.", S('vue') + 1.1),
     (1, 13.1, 14.0, "Deux : le café.", S('cafe') + 0.1),
     (1, 14.25, 18.21, "Tu te poses en terrasse ou dans la véranda, bien au chaud, avec cette vue en face.", S('cafe') + 1.1),
     (2, 0.28, 5.15, "Trois : le parking gratuit, juste devant l'entrée. Zéro stress pour la moto.", S('park') + 0.15),
     (2, 5.5, 9.55, "Et la route ? 40 minutes depuis Paris : assez pour profiter de la moto, sans y passer des heures.", S('route') + 0.3),
     (2, 9.95, 13.45, "Bonus : au retour de nuit, mes feux additionnels éclairent toute la route.", S('nuit') + 0.3),
     (2, 13.7, 18.29, "Enregistre la vidéo pour ta prochaine sortie, et dis-moi en commentaire : tu connaissais ce spot ?", S('fin') + 0.2)]
fc = ''; ins = []
for k, (f, a, b, txt, pos) in enumerate(L):
    fc += f"[{f-1}:a]aresample=48000,atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-0.04:.2f}:d=0.04,adelay={int(pos*1000)},apad=whole_dur={TOTAL_S:.2f}[v{k}];"; ins.append(f'[v{k}]')
fc += ''.join(ins) + f"amix=inputs={len(L)}:normalize=0,atrim=0:{TOTAL_S:.2f},highpass=f=70,equalizer=f=3000:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=5:release=100,loudnorm=I=-14:TP=-1.5[vo]"
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', VO + '1.wav', '-i', VO + '2.wav', '-filter_complex', fc, '-map', '[vo]', '-ac', '2', C3 + 'voice.wav'])
mfc = (f"[0:a]aresample=48000,atrim=0:{TOTAL_S:.2f},afade=t=out:st={TOTAL_S-2:.2f}:d=2,loudnorm=I=-16[mus];"
       f"[1:a]asplit[vk][vsc];[mus][vsc]sidechaincompress=threshold=0.05:ratio=5:attack=20:release=350[md];"
       f"[md][vk]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]")
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', C3 + 'm1.wav', '-i', C3 + 'voice.wav', '-filter_complex', mfc, '-map', '[a]', '-ac', '2', C3 + 'mix.wav'])

# ---------- habillage ----------
def num_badge(n, label):
    f = mont(70, 'Black'); lw = int(f.getlength(label)); h = 150
    im = Image.new('RGBA', (h + lw + 90, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((h // 2, 22, h + lw + 70, h - 8), 30, fill=WHITE)
    d.ellipse((0, 0, h, h), fill=YEL, outline=BLACK, width=6)
    d.text((h // 2, h // 2 + 2), str(n), font=anton(110), fill=BLACK, anchor='mm')
    d.text((h + 25, h // 2 + 2), label, font=f, fill=BLACK, anchor='lm')
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(12)).point(lambda a: a * 0.5))
    o = Image.new('RGBA', im.size, (0, 0, 0, 0)); o.alpha_composite(sh, (0, 8)); o.alpha_composite(im); return o
def chip(txt, bg=WHITE, fg=BLACK, size=62):
    f = mont(size, 'Black'); w = int(f.getlength(txt))
    im = Image.new('RGBA', (w + 80, size + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w + 79, size + 59), 26, fill=bg); d.text((40, 28), txt, font=f, fill=fg, anchor='lt')
    if im.width > 1000: im = im.resize((1000, int(im.height * 1000 / im.width)), Image.LANCZOS)
    return im
E = []
def add(t0, t1, img, cx, cy, anim='pop'): E.append((t0, t1, img, cx, cy, anim))
add(0, 4.3, text_img([("À 40 MIN", anton(150), WHITE), ("DE PARIS", anton(150), YEL)], maxw=1000, stroke=10), 540, 420, 'none')
add(4.35, S('vue'), text_img([("3 RAISONS", anton(150), YEL), ("D'Y ALLER À MOTO", anton(96), WHITE)], maxw=1000, stroke=10), 540, 420)
add(S('vue') + 0.1, S('cafe'), num_badge(1, "LA VUE"), 540, 330)
add(S('cafe') + 0.05, S('park'), num_badge(2, "LE CAFÉ"), 540, 330)
add(S('park') + 0.1, S('route'), num_badge(3, "PARKING GRATUIT"), 540, 330)
add(S('route') + 0.25, S('nuit'), chip("LA ROUTE : 40 MIN"), 540, 300)
add(S('nuit') + 0.25, S('fin'), chip("BONUS : FEUX ADDITIONNELS", YEL), 540, 300)
add(S('fin') + 0.2, S('logo'), chip("ENREGISTRE CE SPOT", RED, WHITE, 66), 540, 330)
add(S('fin') + 3.3, S('logo'), text_img([("TU CONNAISSAIS ?", anton(120), YEL)], maxw=1000, stroke=10), 540, 560)
add(S('logo'), TOTAL_S, sticker("COMMENTE & PARTAGE", 76, RED, 0), 540, 1380)
# sous-titres mot a mot (style valide : jaune sur le mot actif)
words = []
for f, a, b, txt, pos in L:
    ws = []
    for w in txt.split():
        if re.fullmatch(r'[?!:;…]+', w) and ws: ws[-1] += '\u00a0' + w
        else: ws.append(w)
    wts = [max(2, len(re.sub(r'\W', '', w))) + 1 for w in ws]; tot = sum(wts); t = pos
    for w, k in zip(ws, wts):
        d = (b - a) * k / tot; words.append((t, t + d, w)); t += d
groups = []; cur = []
for i, w in enumerate(words):
    cur.append(i)
    if len(cur) == 3 or w[2][-1] in ',.!?:…' or i == len(words) - 1: groups.append(cur); cur = []
SUBF = mont(60, 'Black'); sc = {}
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
LOGO = logo_small(90)
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', C3 + 'bg.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', C3 + 'mix.wav',
                       '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '30',
                       '-c:a', 'aac', '-b:a', '192k', '-t', f'{TOTAL_S:.3f}', '-movflags', '+faststart', C3 + 'corniche_v3.mp4'], stdin=subprocess.PIPE)
fsz = W * H * 3
for n in range(TOTAL):
    raw = dec.stdout.read(fsz)
    if len(raw) < fsz: break
    t = n / FPS; fr = Image.frombytes('RGB', (W, H), raw).convert('RGBA')
    for idx, (t0, t1, img, cx, cy, anim) in enumerate(E):
        if t0 <= t < t1:
            im = scaled(idx, img, scale_for(t, t0, anim)); fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
    if t < S('logo'):
        for g0, g1, g in gsp:
            if g0 <= t < g1:
                act = max([i for i in g if words[i][0] <= t] or [g[0]]); im = sub_img(g, act); fr.alpha_composite(im, ((W - im.width) // 2, 1460)); break
        fr.alpha_composite(LOGO, (30, 90))
    enc.stdin.write(fr.convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); dec.kill(); print('ok', TOTAL_S)
