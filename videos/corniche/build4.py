import subprocess, re
exec(open('/tmp/claude-0/s/068533681997/scratchpad/ct/helpers.py').read())
from PIL import ImageOps
C4 = D + 'corn4/'
RC = '/home/user/QAHIR/rushes/corniche/'
RV = '/home/user/QAHIR/rushes/videos/'
U = '/root/.claude/uploads/9dcf852d-f8a0-598c-9038-8425617bc837/'
FPS = 30; XF = 0.2
GR = "eq=contrast=1.07:saturation=1.18:brightness=0.015"
P, V, L_ = 'p', 'v', 'l'
# (type, source, debut source, duree, options) : plans dans l'ordre de la timeline
SEG = [
 (P, RC + 'photo_08.jpg', 0, 2.2, {'kb': (1.0, 1.10)}),                  # 0  accroche
 (V, RC + 'video_IMG_3526.mov', 0.5, 2.6, {}),                           # 1
 (L_, RV + 'pov_route_etang_foret_35s.mp4', 22.0, 1.2, {}),              # 2  tu sais pas ou aller
 (L_, RV + 'pov_route_guidon_gants_24s.mp4', 8.0, 1.3, {}),              # 3
 (V, RC + 'video_IMG_3530.mp4', 0.5, 3.0, {}),                           # 4  le spot
 (P, RC + 'photo_06.jpg', 0, 2.3, {'kb': (1.0, 1.08)}),                  # 5
 (V, RC + 'video_IMG_3522.mp4', 9.0, 2.4, {}),                           # 6  domaine
 (P, RC + 'photo_04.jpg', 0, 2.0, {'kb': (1.0, 1.08)}),                  # 7  cafe
 (P, RC + 'photo_05.jpg', 0, 1.6, {'kb': (1.08, 1.0)}),                  # 8  jeux billard
 (P, RC + 'photo_01.jpg', 0, 2.0, {'kb': (1.0, 1.08), 'focus': (0.5, 0.6)}),  # 9 parking
 (V, RC + 'video_IMG_3534.mp4', 0.3, 1.8, {}),                           # 10 famille amis
 (P, RC + 'photo_07.jpg', 0, 1.8, {'kb': (1.08, 1.0)}),                  # 11
 (L_, RV + 'pov_route_etang_foret_35s.mp4', 4.0, 1.8, {}),               # 12 moto, virages
 (L_, RC + 'video_route_2.mp4', 31.0, 1.4, {}),                          # 13
 (L_, RV + 'pov_route_campagne_38s.mp4', 14.0, 1.6, {}),                 # 14
 (L_, RV + 'pov_route_guidon_gants_24s.mp4', 15.0, 1.4, {}),             # 15
 (L_, RV + 'pov_route_etang_foret_35s.mp4', 28.0, 1.6, {}),              # 16
 (L_, RV + 'pov_compteur_47_a_100kmh_62s.mp4', 30.0, 1.4, {}),           # 17
 (V, RC + 'video_IMG_3526.mov', 4.5, 3.5, {}),                           # 18 question finale
 ('logo', U + '64e128a8-copy_BF987F93-A288-4648-B6F3-B4547255FFDF.mov', 3.4, 2.4, {}),  # 19
]
st = []; t = 0
for s in SEG: st.append(t); t += s[3]
TOTAL_S = t; TOTAL = round(TOTAL_S * FPS)
E_ = "-an -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p -r 30".split()
files = []
for i, (typ, src, ss, dur, o) in enumerate(SEG):
    d = dur + (XF if i < len(SEG) - 1 else 0); n = round(d * FPS) + 1; out = C4 + f'g{i:02d}.mp4'
    if typ == P:
        im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
        s = max(2160 / im.width, 3840 / im.height); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        fx, fy = o.get('focus', (0.5, 0.5)); x = int((im.width - 2160) * fx); y = int((im.height - 3840) * fy)
        im.crop((x, y, x + 2160, y + 3840)).save(C4 + f'st{i:02d}.jpg', quality=95)
        z0, z1 = o['kb']
        vf = f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,{GR},setsar=1"
        cmd = ['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', C4 + f'st{i:02d}.jpg', '-vf', vf, '-frames:v', str(n)] + E_ + [out]
    elif typ == 'logo':
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', src, '-vf', 'scale=1080:-2,pad=1080:1920:0:(oh-ih)/2-120:black,setsar=1,fps=30', '-frames:v', str(n)] + E_ + [out]
    elif typ == L_:   # paysage : image entiere, nette, sur fond flou
        vf = (f"split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=50:2,eq=brightness=-0.1[bg];"
              f"[b]scale=1080:-2:flags=lanczos,{GR}[fg];[bg][fg]overlay=0:(H-h)/2,setsar=1,fps=30")
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', src, '-vf', vf, '-frames:v', str(n)] + E_ + [out]
    else:
        vf = f"scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,{GR},setsar=1,fps=30"
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', src, '-vf', vf, '-frames:v', str(n)] + E_ + [out]
    subprocess.check_call(cmd); files.append(out)
inp = []; [inp.extend(['-i', f]) for f in files]
fc = ''; prev = '[0:v]'; acc = 0
for i in range(1, len(files)):
    acc += SEG[i - 1][3]
    tr = 'smoothleft' if 12 <= i <= 17 else ('wiperight' if i in (2, 12) else 'fade')
    fc += f"{prev}[{i}:v]xfade=transition={tr}:duration={XF}:offset={acc:.3f}[x{i}];"; prev = f'[x{i}]'
subprocess.check_call(['ffmpeg', '-v', 'error', '-y'] + inp + ['-filter_complex', fc.rstrip(';'), '-map', prev, '-t', f'{TOTAL_S:.3f}',
                       '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', '-r', '30', C4 + 'bg.mp4'])

# ---------- voix (phrases placees) ----------
L = [(0.23, 3.33, "J'ai roulé jusqu'à un spot à 40 minutes de Paris…", 0.15),
     (3.63, 4.74, "juste pour cette vue.", 3.5),
     (5.39, 7.36, "Tu veux sortir à moto, mais tu sais pas où aller ?", st[2] + 0.1),
     (7.88, 12.88, "Voilà un spot où tu peux profiter d'un café, pas loin de Paris, avec une vue panoramique.", st[4] + 0.2),
     (13.31, 14.8, "Le Domaine de la Corniche.", st[6] + 0.5),
     (15.53, 16.75, "Le café est bon et pas cher,", st[7] + 0.15),
     (16.85, 20.77, "il y a des jeux de société, un billard… et le parking est gratuit.", st[8] - 0.35),
     (21.36, 24.41, "L'endroit idéal pour passer une journée en famille ou entre amis.", st[10] + 0.15),
     (25.06, 30.13, "Et en bonus, tu profites de la moto : des virages, et des vues comme ça tout le long.", st[12] + 0.3),
     (30.36, 31.48, "Tu connaissais ce spot ?", st[18] + 0.25),
     (31.78, 32.81, "Dis-le en commentaire !", st[18] + 1.5)]
fc = ''; ins = []
for k, (a, b, txt, pos) in enumerate(L):
    fc += f"[0:a]aresample=48000,atrim={a - 0.04:.2f}:{b + 0.06:.2f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b - a + 0.02:.2f}:d=0.04,adelay={int(pos*1000)},apad=whole_dur={TOTAL_S:.2f}[v{k}];"; ins.append(f'[v{k}]')
fc += ''.join(ins) + f"amix=inputs={len(L)}:normalize=0,atrim=0:{TOTAL_S:.2f},highpass=f=70,equalizer=f=3000:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=5:release=100,loudnorm=I=-14:TP=-1.5[vo]"
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', C4 + 'vo.wav', '-filter_complex', fc, '-map', '[vo]', '-ac', '2', C4 + 'voice.wav'])
# ---------- mixage : musique basse, montee pendant les virages, vrais sons moteur, effets ----------
m0, m1 = st[12], st[18]
vol = f"if(lt(t,{m0 - 1.2:.2f}),0.18,if(lt(t,{m1:.2f}),0.42,0.2))"
eng_parts = []; k = 0; efc = ''
for i in range(12, 18):
    typ, src, ss, dur, o = SEG[i]
    efc += (f"[{3 + k}:a]aresample=48000,atrim=0:{dur + 0.2:.2f},asetpts=PTS-STARTPTS,lowpass=f=1400,highpass=f=60,volume=0.55,"
            f"afade=t=in:d=0.1,afade=t=out:st={dur:.2f}:d=0.2,adelay={int(st[i]*1000)}|{int(st[i]*1000)},apad=whole_dur={TOTAL_S:.2f}[e{k}];")
    eng_parts.append((ss, src)); k += 1
riser_t = m0 - 2.3; rev_t = m0 - 0.45
mfc = (f"[0:a]aresample=48000,atrim=0:{TOTAL_S:.2f},volume='{vol}':eval=frame,afade=t=in:d=1.5,afade=t=out:st={TOTAL_S - 2:.2f}:d=2[mus];"
       f"[1:a]aresample=48000,volume=0.45,adelay={int(riser_t*1000)}|{int(riser_t*1000)},apad=whole_dur={TOTAL_S:.2f}[ris];"
       f"[2:a]aresample=48000,volume=0.7,adelay={int(rev_t*1000)}|{int(rev_t*1000)},apad=whole_dur={TOTAL_S:.2f}[rev];" + efc +
       f"[{3 + k}:a]asplit[vk][vsc];[mus][vsc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[md];"
       f"[md][ris][rev]" + ''.join(f'[e{j}]' for j in range(k)) + f"[vk]amix=inputs={4 + k}:normalize=0:duration=first,alimiter=limit=0.9[a]")
cmd = ['ffmpeg', '-v', 'error', '-y', '-i', C4 + 'music.wav', '-i', C4 + 'riser.mp3', '-i', C4 + 'rev.mp3']
for ss, src in eng_parts: cmd += ['-ss', str(ss), '-i', src]
cmd += ['-i', C4 + 'voice.wav', '-filter_complex', mfc, '-map', '[a]', '-ac', '2', C4 + 'mix.wav']
subprocess.check_call(cmd)

# ---------- habillage ----------
E = []
def add(t0, t1, img, cx, cy, anim='pop'): E.append((t0, t1, img, cx, cy, anim))
def chip(txt, bg=WHITE, fg=BLACK, size=60):
    f = mont(size, 'Black'); w = int(f.getlength(txt))
    im = Image.new('RGBA', (w + 80, size + 56), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w + 79, size + 55), 24, fill=bg); d.text((40, 26), txt, font=f, fill=fg, anchor='lt')
    if im.width > 1000: im = im.resize((1000, int(im.height * 1000 / im.width)), Image.LANCZOS)
    return im
add(0, st[2], text_img([("40 MIN DE PARIS", anton(120), WHITE), ("POUR CETTE VUE", anton(140), YEL)], maxw=1000, stroke=10), 540, 400, 'none')
add(st[2], st[4], text_img([("TU SAIS PAS", anton(120), WHITE), ("OÙ ROULER ?", anton(150), YEL)], maxw=1000, stroke=10), 540, 330)
add(st[6] + 0.5, st[7], text_img([("DOMAINE", anton(130), WHITE), ("DE LA CORNICHE", anton(120), YEL)], maxw=1000, stroke=10), 540, 360)
add(st[7] + 0.15, st[8], chip("CAFÉ BON & PAS CHER"), 540, 330)
add(st[8] + 0.1, st[9], chip("JEUX DE SOCIÉTÉ & BILLARD"), 540, 330)
add(st[9] + 0.3, st[10], chip("PARKING GRATUIT", YEL), 540, 330)
add(st[10] + 0.15, st[12], chip("EN FAMILLE OU ENTRE AMIS"), 540, 330)
add(st[12] + 0.3, st[18], text_img([("VIRAGES", anton(140), YEL), ("+ VUES", anton(120), WHITE)], maxw=1000, stroke=10), 540, 330)
add(st[18] + 0.25, st[19], text_img([("TU CONNAISSAIS", anton(110), WHITE), ("CE SPOT ?", anton(150), YEL)], maxw=1000, stroke=10), 540, 400)
add(st[18] + 1.5, st[19], sticker("DIS-LE EN COMMENTAIRE", 72, RED, -3), 540, 1250)
add(st[19], TOTAL_S, sticker("ABONNE-TOI", 100, RED, 0), 540, 1400)
words = []
for a, b, txt, pos in L:
    ws = []
    for w in txt.split():
        if re.fullmatch(r'[?!:;…]+', w) and ws: ws[-1] += '\u00a0' + w
        else: ws.append(w)
    wts = [max(2, len(re.sub(r'\W', '', w))) + 1 for w in ws]; tot = sum(wts); t = pos
    for w, k_ in zip(ws, wts):
        d = (b - a) * k_ / tot; words.append((t, t + d, w)); t += d
groups = []; cur = []
for i, w in enumerate(words):
    cur.append(i)
    if len(cur) == 3 or w[2][-1] in ',.!?:…' or i == len(words) - 1: groups.append(cur); cur = []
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
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', C4 + 'bg.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', C4 + 'mix.wav',
                       '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', '30',
                       '-c:a', 'aac', '-b:a', '192k', '-t', f'{TOTAL_S:.3f}', '-movflags', '+faststart', C4 + 'corniche_v4.mp4'], stdin=subprocess.PIPE)
fsz = W * H * 3
for n in range(TOTAL):
    raw = dec.stdout.read(fsz)
    if len(raw) < fsz: break
    t = n / FPS; fr = Image.frombytes('RGB', (W, H), raw).convert('RGBA')
    for idx, (t0, t1, img, cx, cy, anim) in enumerate(E):
        if t0 <= t < t1:
            im = scaled(idx, img, scale_for(t, t0, anim)); fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
    if t < st[19]:
        for g0, g1, g in gsp:
            if g0 <= t < g1:
                act = max([i for i in g if words[i][0] <= t] or [g[0]]); im = sub_img(g, act); fr.alpha_composite(im, ((W - im.width) // 2, 1460)); break
        fr.alpha_composite(LOGO, (30, 90))
    enc.stdin.write(fr.convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); dec.kill(); print('ok', TOTAL_S)
