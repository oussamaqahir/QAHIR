import subprocess, re
exec(open('/tmp/claude-0/s/068533681997/scratchpad/ct/helpers.py').read())
from PIL import ImageOps
C2 = D + 'corn2/'
R = '/home/user/QAHIR/rushes/corniche/'
U = '/root/.claude/uploads/9dcf852d-f8a0-598c-9038-8425617bc837/'
FPS = 30; XF = 0.4
GRADE = "eq=contrast=1.06:saturation=1.15:brightness=0.01,colorbalance=rs=0.03:bs=-0.02"
GRADEN = "eq=contrast=1.12:saturation=1.25"
P = 'p'; V = 'v'
# (type, source, debut source, duree du plan, options)
SEG = [
 (P, R + 'photo_10.jpg', 0, 3.5, {'kb': (1.0, 1.10)}),                 # accroche : vue de jour
 (V, R + 'video_IMG_3526.mov', 0.3, 4.0, {}),
 (P, R + 'photo_08.jpg', 0, 2.5, {'kb': (1.0, 1.08)}),
 (V, R + 'video_route_3.mp4', 2.0, 4.0, {}),                           # depart
 (V, R + 'video_route_3.mp4', 15.5, 4.0, {}),
 (V, R + 'video_route_3.mp4', 27.5, 3.0, {}),
 (V, R + 'video_route_2.mp4', 9.0, 4.0, {}),                           # route
 (V, R + 'video_route_2.mp4', 31.0, 4.0, {'slow': 0.6}),
 (V, R + 'video_route_2.mp4', 50.0, 4.0, {}),
 (V, R + 'video_route_2.mp4', 68.0, 4.0, {'slow': 0.6}),
 (V, R + 'video_route_2.mp4', 79.0, 3.0, {}),
 (V, R + 'video_IMG_3522.mp4', 0.5, 5.0, {}),                          # arrivee
 (P, R + 'photo_11.jpg', 0, 2.5, {'kb': (1.0, 1.08), 'focus': (0.35, 0.5)}),
 (P, R + 'photo_01.jpg', 0, 2.5, {'kb': (1.08, 1.0), 'focus': (0.5, 0.6)}),
 (V, R + 'video_IMG_3530.mp4', 0.5, 4.0, {}),                          # le spot
 (V, R + 'video_IMG_3530.mp4', 9.5, 4.0, {}),
 (P, R + 'photo_04.jpg', 0, 2.5, {'kb': (1.0, 1.08)}),
 (V, R + 'video_IMG_3534.mp4', 0.3, 3.5, {}),
 (P, R + 'photo_05.jpg', 0, 2.5, {'kb': (1.08, 1.0)}),
 (V, R + 'video_IMG_3526.mov', 3.5, 4.5, {}),
 (P, R + 'photo_03.jpg', 0, 2.5, {'kb': (1.0, 1.08)}),
 (V, R + 'video_IMG_3530.mp4', 21.0, 4.5, {}),
 (P, R + 'photo_06.jpg', 0, 2.5, {'kb': (1.0, 1.08)}),
 (P, R + 'photo_09.jpg', 0, 2.5, {'kb': (1.08, 1.0)}),
 (V, R + 'video_route_1.mov', 0.0, 6.0, {'night': True}),             # retour de nuit
 (V, R + 'video_route_1.mov', 6.5, 6.0, {'night': True, 'slow': 0.8}),
 (P, R + 'photo_07.jpg', 0, 4.0, {'kb': (1.0, 1.08)}),                 # fin
 (P, R + 'photo_10.jpg', 0, 4.0, {'kb': (1.10, 1.0)}),
 ('logo', U + '64e128a8-copy_BF987F93-A288-4648-B6F3-B4547255FFDF.mov', 3.4, 2.6, {}),
]
starts = []; t = 0
for s in SEG: starts.append(t); t += s[3]
TOTAL_S = t; TOTAL = round(TOTAL_S * FPS)
E_ = "-an -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p -r 30".split()
files = []
for i, (typ, src, ss, dur, o) in enumerate(SEG):
    d = dur + (XF if i < len(SEG) - 1 else 0); n = round(d * FPS); out = C2 + f'g{i:02d}.mp4'
    g = GRADEN if o.get('night') else GRADE
    if typ == P:
        im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
        s = max(2160 / im.width, 3840 / im.height); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        fx, fy = o.get('focus', (0.5, 0.5)); x = int((im.width - 2160) * fx); y = int((im.height - 3840) * fy)
        im.crop((x, y, x + 2160, y + 3840)).save(C2 + f'st{i:02d}.jpg', quality=94)
        z0, z1 = o['kb']
        vf = f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,{g},setsar=1"
        cmd = ['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', C2 + f'st{i:02d}.jpg', '-vf', vf, '-frames:v', str(n)] + E_ + [out]
    elif typ == 'logo':
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', src, '-vf', 'scale=1080:-2,pad=1080:1920:0:(oh-ih)/2-120:black,setsar=1,fps=30', '-frames:v', str(n)] + E_ + [out]
    else:
        sl = o.get('slow', 1.0)
        vf = (f"setpts=PTS/{sl}," if sl != 1 else "") + f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,{g},setsar=1,fps=30"
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', src, '-vf', vf, '-frames:v', str(n)] + E_ + [out]
    subprocess.check_call(cmd); files.append(out)
# chaine de fondus enchaines
inp = []; [inp.extend(['-i', f]) for f in files]
fc = ''; prev = '[0:v]'; acc = 0
for i in range(1, len(files)):
    acc += SEG[i - 1][3]
    lab = f'[x{i}]'
    fc += f"{prev}[{i}:v]xfade=transition=fade:duration={XF}:offset={acc:.3f}{lab};"; prev = lab
fc = fc.rstrip(';')
subprocess.check_call(['ffmpeg', '-v', 'error', '-y'] + inp + ['-filter_complex', fc, '-map', prev, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', '-r', '30', C2 + 'bg.mp4'])

# ---------- voix : phrases placees sur la timeline ----------
VO = C2 + 'vo/corn_vo'
# (fichier, debut, fin, texte, position timeline)
L = [(1, 0.25, 3.85, "À 40 minutes de Paris, il y a une terrasse avec cette vue sur la Seine.", 0.4),
     (1, 4.05, 6.15, "Et le mieux, c'est que tu peux y aller à moto.", 4.6),
     (1, 6.4, 11.0, "Samedi après-midi, je récupère la moto au parking, petit tour de chauffe, et c'est parti.", starts[3] + 0.6),
     (1, 11.35, 17.7, "40 minutes de route, et Paris est déjà loin. Le ciel se dégage… c'est exactement le genre de balade qui fait du bien.", starts[6] + 1.2),
     (2, 0.0, 2.3, "On arrive au Domaine de la Corniche.", starts[11] + 0.8),
     (2, 2.45, 4.62, "On se gare juste devant, et le parking est gratuit.", starts[13] + 0.1),
     (2, 4.9, 5.85, "Direction la terrasse.", starts[14] + 0.6),
     (2, 6.05, 8.85, "Un café, et cette vue sur les méandres de la Seine.", starts[16] + 0.2),
     (2, 9.1, 11.95, "Franchement, c'est l'un des plus beaux points de vue autour de Paris.", starts[19] + 0.4),
     (2, 12.2, 16.25, "Et quand le jour tombe, les lanternes s'allument… l'ambiance devient magique.", starts[21] + 0.5),
     (3, 0.0, 7.5, "Pour le retour, il fait nuit. Et là, les feux additionnels font tout le travail : la route est bien éclairée, je vois loin, je suis rassuré.", starts[24] + 0.6),
     (3, 7.8, 11.7, "40 minutes de Paris, un café, une vue incroyable, et le parking gratuit.", starts[26] + 0.3),
     (3, 11.85, 16.2, "Tu connaissais ce spot ? Dis-le en commentaire, et envoie la vidéo à ton pote motard !", starts[27] + 0.3)]
fc = ''; ins = []
for k, (f, a, b, txt, pos) in enumerate(L):
    fc += f"[{f-1}:a]aresample=48000,atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b-a-0.05:.2f}:d=0.05,adelay={int(pos*1000)},apad=whole_dur={TOTAL_S:.2f}[v{k}];"
    ins.append(f'[v{k}]')
fc += ''.join(ins) + f"amix=inputs={len(L)}:normalize=0,atrim=0:{TOTAL_S:.2f},highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=5:release=120,loudnorm=I=-15:TP=-1.5[vo]"
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', VO + '1.wav', '-i', VO + '2.wav', '-i', VO + '3.wav', '-filter_complex', fc, '-map', '[vo]', '-ac', '2', C2 + 'voice.wav'])

# ---------- musique (2 pistes HeyGen enchainees) + son moteur + ducking ----------
eng = starts[4]
mfc = (f"[0:a]aresample=48000,volume=1.0[m1];[1:a]aresample=48000,volume=1.0[m2];"
       f"[m1][m2]acrossfade=d=3:c1=tri:c2=tri,atrim=0:{TOTAL_S:.2f},afade=t=out:st={TOTAL_S-2.5:.2f}:d=2.5,loudnorm=I=-17[mus];"
       f"[3:a]asplit[vk][vsc];[mus][vsc]sidechaincompress=threshold=0.04:ratio=7:attack=30:release=500[mduck];"
       f"[2:a]aresample=48000,atrim=15.5:22.5,asetpts=PTS-STARTPTS,volume=2.0,afade=t=in:d=0.5,afade=t=out:st=6.2:d=0.8,adelay={int(eng*1000)}|{int(eng*1000)},apad=whole_dur={TOTAL_S:.2f}[eng];"
       f"[mduck][eng][vk]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.95[a]")
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', C2 + 'm1.wav', '-i', C2 + 'm2.wav', '-i', R + 'video_route_3.mp4', '-i', C2 + 'voice.wav',
                       '-filter_complex', mfc, '-map', '[a]', '-ac', '2', C2 + 'mix.wav'])

# ---------- habillage : 6 titres uniques, sous-titres discrets, logo ----------
T = []
def title(t0, t1, l1, l2=None, y=330):
    T.append((t0, t1, [(l1, WHITE)] + ([(l2, YEL)] if l2 else []), y))
title(0.0, starts[1], "À 40 MIN", "DE PARIS")
title(starts[12] + 0.1, starts[13], "DOMAINE", "DE LA CORNICHE")
title(starts[13] + 0.1, starts[14], "PARKING", "GRATUIT")
title(starts[16] + 0.1, starts[17] + 1.5, "UN CAFÉ", "AVEC VUE")
title(starts[24] + 2.2, starts[25] + 1.5, "FEUX ADDITIONNELS", "ALLUMÉS")
title(starts[27] + 0.3, starts[28], "TU CONNAISSAIS", "CE SPOT ?")
FT = mont(92, 'Black'); FT2 = mont(104, 'Black')
tc = {}
def line_img(txt, col, f):
    k = (txt, col)
    if k not in tc:
        bb = f.getbbox(txt, stroke_width=5)
        im = Image.new('RGBA', (bb[2] - bb[0] + 40, bb[3] - bb[1] + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.text((20 - bb[0], 25 - bb[1]), txt, font=f, fill=col, stroke_width=5, stroke_fill=(0, 0, 0, 170))
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(14)).point(lambda a: a * 0.6))
        o = Image.new('RGBA', im.size, (0, 0, 0, 0)); o.alpha_composite(sh, (0, 5)); o.alpha_composite(im)
        if o.width > 1000: o = o.resize((1000, int(o.height * 1000 / o.width)), Image.LANCZOS)
        tc[k] = o
    return tc[k]
def draw_title(fr, t, t0, t1, lines, y):
    for li, (txt, col) in enumerate(lines):
        im = line_img(txt, col, FT if li == 0 else FT2)
        dt = t - t0 - li * 0.12
        if dt <= 0: continue
        k = min(1, dt / 0.45); e = 1 - (1 - k) ** 3; a = e * min(1, max(0, (t1 - t) / 0.35))
        tmp = im.copy(); tmp.putalpha(tmp.getchannel('A').point(lambda v: int(v * a)))
        fr.alpha_composite(tmp, ((W - im.width) // 2, int(y + li * 105 + (1 - e) * 30)))
# sous-titres discrets (phrase par phrase, decoupes en morceaux de 6 mots max)
SUBF = mont(46, 'Bold'); subs = []
for f, a, b, txt, pos in L:
    ws = txt.split(); chunks = [ws[i:i + 6] for i in range(0, len(ws), 6)]
    tot = sum(len(' '.join(c)) for c in chunks); t = pos
    for c in chunks:
        d = (b - a) * len(' '.join(c)) / tot; subs.append((t, t + d, ' '.join(c))); t += d
sc = {}
def sub_img(txt):
    if txt not in sc:
        w = SUBF.getlength(txt); im = Image.new('RGBA', (int(w) + 60, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 8, im.width - 1, 82), 20, fill=(0, 0, 0, 120))
        d.text((30, 20), txt, font=SUBF, fill=WHITE)
        if im.width > 1000: im = im.resize((1000, int(im.height * 1000 / im.width)), Image.LANCZOS)
        sc[txt] = im
    return sc[txt]
LOGO = logo_small(86)
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', C2 + 'bg.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', C2 + 'mix.wav',
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', '30',
                        '-c:a', 'aac', '-b:a', '192k', '-t', f'{TOTAL_S:.3f}', '-movflags', '+faststart', C2 + 'corniche_v2.mp4'], stdin=subprocess.PIPE)
LOGO_T = starts[-1]; fsz = W * H * 3
for n in range(TOTAL):
    raw = dec.stdout.read(fsz)
    if len(raw) < fsz: break
    t = n / FPS; fr = Image.frombytes('RGB', (W, H), raw).convert('RGBA')
    for t0, t1, lines, y in T:
        if t0 <= t < t1: draw_title(fr, t, t0, t1, lines, y)
    if t < LOGO_T:
        for s0, s1, txt in subs:
            if s0 <= t < s1: im = sub_img(txt); fr.alpha_composite(im, ((W - im.width) // 2, 1500)); break
        fr.alpha_composite(LOGO, (30, 90))
    else:
        st = sticker("COMMENTE & PARTAGE", 76, RED, 0); fr.alpha_composite(st, ((W - st.width) // 2, 1380))
    enc.stdin.write(fr.convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); dec.wait(); print('ok', TOTAL_S)
