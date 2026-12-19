import subprocess, json
import numpy as np
exec(open('/tmp/claude-0/s/068533681997/scratchpad/ct/helpers.py').read())
from PIL import ImageEnhance, ImageOps
C = D + 'corn/'
R = '/home/user/QAHIR/rushes/corniche/'
U = '/root/.claude/uploads/9dcf852d-f8a0-598c-9038-8425617bc837/'
FPS = 30; BEAT = 0.6
EQ = "eq=brightness=0.02:contrast=1.08:saturation=1.22"
EQN = "eq=brightness=0.0:contrast=1.15:saturation=1.3"
# (id, type, source, debut, duree, options)
P = 'photo'; V = 'video'
SEG = [
 # 1. accroche
 ('a1', V, R + 'video_IMG_3526.mov', 0.3, 2.4, {}),
 ('a2', P, R + 'photo_08.jpg', 0, 2.4, {'kb': (1.0, 1.12)}),
 ('a3', V, R + 'video_IMG_3530.mp4', 27.0, 2.4, {}),
 ('a4', P, R + 'photo_02.jpg', 0, 2.4, {'kb': (1.12, 1.0), 'focus': (0.55, 0.62)}),
 # 2. preparation / depart
 ('p1', V, R + 'video_route_3.mp4', 2.0, 3.6, {'land': True}),
 ('p2', V, U + '04e6031b-IMG_3405.mov', 0.0, 2.4, {}),
 ('p3', V, R + 'video_route_3.mp4', 16.0, 3.6, {'land': True}),
 ('p4', V, U + 'ece1086c-IMG_3406.mov', 3.0, 2.4, {}),
 ('p5', V, R + 'video_route_3.mp4', 28.0, 2.4, {'land': True}),
 # 3. road trip
 ('r1', V, R + 'video_route_2.mp4', 10.0, 3.6, {'land': True}),
 ('r2', V, R + 'video_route_2.mp4', 31.0, 2.4, {'land': True, 'slow': 0.5}),
 ('r3', V, R + 'video_route_2.mp4', 52.0, 2.4, {'land': True}),
 ('r4', V, R + 'video_route_2.mp4', 70.0, 2.4, {'land': True, 'slow': 0.6}),
 ('r5', V, R + 'video_IMG_3522.mp4', 1.0, 3.6, {}),
 ('r6', V, R + 'video_IMG_3522.mp4', 12.0, 2.4, {}),
 # 4. le spot
 ('s1', P, R + 'photo_01.jpg', 0, 2.4, {'kb': (1.0, 1.1), 'focus': (0.5, 0.62)}),
 ('s2', V, R + 'video_IMG_3530.mp4', 0.5, 3.6, {}),
 ('s3', V, R + 'video_IMG_3530.mp4', 10.0, 3.6, {}),
 ('s4', V, R + 'video_IMG_3530.mp4', 20.0, 3.6, {}),
 ('s5', P, R + 'photo_04.jpg', 0, 2.4, {'kb': (1.0, 1.1)}),
 ('s6', V, R + 'video_IMG_3534.mp4', 0.5, 3.6, {}),
 ('s7', P, R + 'photo_05.jpg', 0, 2.4, {'kb': (1.08, 1.0)}),
 ('s8', P, R + 'photo_09.jpg', 0, 2.4, {'kb': (1.0, 1.1)}),
 ('s9', P, R + 'photo_07.jpg', 0, 2.4, {'kb': (1.12, 1.0)}),
 ('s10', V, R + 'video_IMG_3526.mov', 3.0, 4.8, {}),
 ('s11', P, R + 'photo_03.jpg', 0, 2.4, {'kb': (1.0, 1.1)}),
 # 5. retour de nuit
 ('n1', P, U + 'a52ef719-image.jpg', 0, 2.4, {'kb': (1.0, 1.15), 'night': True}),
 ('n2', P, U + '01dad173-image.jpg', 0, 2.4, {'kb': (1.0, 1.12), 'night': True, 'focus': (0.5, 0.55)}),
 ('n3', V, R + 'video_route_1.mov', 0.0, 4.8, {'land': True, 'night': True}),
 ('n4', P, U + '01dad173-image.jpg', 0, 2.4, {'kb': (1.35, 1.6), 'night': True, 'focus': (0.5, 0.52)}),
 ('n5', V, R + 'video_route_1.mov', 6.0, 4.8, {'land': True, 'night': True}),
 # 6. conclusion
 ('c1', V, R + 'video_route_1.mov', 10.5, 4.6, {'land': True, 'night': True, 'slow': 0.7}),
 ('c2', P, U + 'a52ef719-image.jpg', 0, 4.4, {'kb': (1.1, 1.0), 'night': True}),
 ('logo', 'logo', U + '64e128a8-copy_BF987F93-A288-4648-B6F3-B4547255FFDF.mov', 4.6, 2.4, {}),
]
E_ = "-an -c:v libx264 -preset veryfast -crf 15 -pix_fmt yuv420p".split()
files = []; CUTS = [0]
for sid, typ, src, ss, dur, o in SEG:
    n = round(dur * FPS); out = C + f'g_{sid}.mp4'; eq = EQN if o.get('night') else EQ
    if typ == P:
        im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
        s = max(2160 / im.width, 3840 / im.height); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        fx, fy = o.get('focus', (0.5, 0.5)); x = int((im.width - 2160) * fx); y = int((im.height - 3840) * fy)
        im.crop((x, y, x + 2160, y + 3840)).save(C + f'st_{sid}.jpg', quality=93)
        z0, z1 = o['kb']
        vf = f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,{eq},setsar=1"
        cmd = ['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', C + f'st_{sid}.jpg', '-vf', vf, '-frames:v', str(n)] + E_ + [out]
    elif typ == 'logo':
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', src, '-vf', 'scale=1080:-2,pad=1080:1920:0:(oh-ih)/2-120:black,setsar=1,fps=30', '-frames:v', str(n)] + E_ + [out]
    else:
        slow = o.get('slow', 1.0)
        vf = (f"setpts=PTS/{slow}," if slow != 1.0 else "") + "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920," + eq + ",setsar=1,fps=30"
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', src, '-vf', vf, '-frames:v', str(n)] + E_ + [out]
    subprocess.check_call(cmd); files.append(out); CUTS.append(CUTS[-1] + n)
open(C + 'lst.txt', 'w').write(''.join(f'file {f}\n' for f in files))
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', C + 'lst.txt', '-c', 'copy', C + 'bg.mp4'])
TOTAL = CUTS[-1]; IDS = [s[0] for s in SEG]
T = lambda sid: CUTS[IDS.index(sid)] / FPS
TE = lambda sid: CUTS[IDS.index(sid) + 1] / FPS

# ---------- textes animes (mot par mot, glissement + fondu) ----------
TXT = []
def say(t0, t1, lines, y, big=False):
    TXT.append((t0, t1, lines, y, big))
say(0.15, T('a3'), [("À 40 MIN", YEL), ("DE PARIS…", WHITE)], 640, True)
say(T('a3') - 0.05, T('a4'), [("UN SPOT", WHITE), ("PANORAMIQUE", YEL), ("À DÉCOUVRIR !", WHITE)], 640, True)
say(T('a4'), TE('a4'), [("ET EN PLUS…", WHITE), ("PARKING GRATUIT !", YEL)], 560, True)
say(T('p1') + 0.3, T('p3'), [("ON PREND", WHITE), ("LA MOTO…", YEL)], 420)
say(T('p3') + 0.2, TE('p5'), [("DIRECTION UN PETIT", WHITE), ("COIN DE PARADIS !", YEL)], 420)
say(T('r1') + 0.2, TE('r2'), [("40 MINUTES POUR", WHITE), ("S'ÉVADER DE PARIS", YEL)], 380)
say(T('r3') + 0.1, TE('r4'), [("UNE PETITE BALADE", WHITE), ("QUI VAUT LE DÉTOUR", YEL)], 380)
say(T('s1') + 0.1, TE('s1'), [("PARKING", WHITE), ("GRATUIT", YEL)], 520)
say(T('s5') + 0.1, TE('s6'), [("UN CAFÉ", WHITE), ("AVEC CETTE VUE…", YEL)], 420)
say(T('s7') + 0.1, TE('s8'), [("ON PREND LE TEMPS", WHITE), ("DE PROFITER", YEL)], 420)
say(T('s10') + 0.3, TE('s11'), [("UN SPOT À GARDER", WHITE), ("DANS SES FAVORIS", YEL)], 420)
say(T('n1') + 0.1, TE('n2') - 0.6, [("ET POUR", WHITE), ("LE RETOUR…", YEL)], 440)
say(TE('n2') - 0.5, TE('n4'), [("LES FEUX ADDITIONNELS", WHITE), ("FONT LEUR SHOW !", YEL)], 400)
say(T('c1') + 0.1, T('c1') + 2.4, [("40 MIN", YEL), ("DE PARIS", WHITE)], 560, True)
say(T('c1') + 2.4, T('c2') + 1.6, [("CAFÉ", WHITE), ("VUE PANORAMIQUE", YEL), ("PARKING GRATUIT", WHITE)], 500)
say(T('c2') + 1.6, TE('c2'), [("TU CONNAISSAIS", WHITE), ("CE SPOT ?", YEL)], 520, True)
FB = mont(84, 'Black'); FBB = mont(118, 'Black')
wcache = {}
def word_img(w, col, big):
    k = (w, col, big)
    if k not in wcache:
        f = FBB if big else FB; bb = f.getbbox(w, stroke_width=6)
        im = Image.new('RGBA', (bb[2] - bb[0] + 40, bb[3] - bb[1] + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.text((20 - bb[0], 25 - bb[1]), w, font=f, fill=col, stroke_width=6, stroke_fill=(0, 0, 0, 200))
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(12)).point(lambda a: a * 0.55))
        o = Image.new('RGBA', im.size, (0, 0, 0, 0)); o.alpha_composite(sh, (0, 6)); o.alpha_composite(im); wcache[k] = o
    return wcache[k]
def draw_text(fr, t, t0, t1, lines, y, big):
    gap = 4; wi = 0; ycur = y
    for li, (txt, col) in enumerate(lines):
        ws = txt.split(); ims = [word_img(w, col, big) for w in ws]
        sp = 18 if not big else 26; tw = sum(i.width for i in ims) - 40 * len(ims) + sp * (len(ims) - 1) + 40
        if tw > 960:
            sc = 960 / tw; key = ('fit', txt, col, big)
            if key not in wcache: wcache[key] = [im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS) for im in ims]
            ims = wcache[key]; tw = 960
        x = (W - tw) / 2 - 20
        for im in ims:
            dt = t - t0 - wi * 0.07; wi += 1
            if dt <= 0: x += im.width - 40 + sp; continue
            k = min(1, dt / 0.32); e = 1 - (1 - k) ** 3
            out = min(1, max(0, (t1 - t) / 0.25))
            a = e * out; dy = int((1 - e) * 40)
            if a > 0:
                tmp = im.copy(); tmp.putalpha(tmp.getchannel('A').point(lambda v: int(v * a)))
                fr.alpha_composite(tmp, (int(x), int(ycur + dy)))
            x += im.width - 40 + sp
        ycur += ims[0].height - 30 + gap if ims else 0

LOGO = logo_small(92)
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', C + 'bg.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
# ---------- audio : musique + vrai son moteur au depart + nuit ----------
eng1, eng2 = T('p1'), T('p3'); ngt = T('n3')
af = (f"[1:a]atrim=2.0:5.6,asetpts=PTS-STARTPTS,volume=1.6,adelay={int(eng1*1000)}|{int(eng1*1000)},apad[e1];"
      f"[1:a]atrim=16.0:19.6,asetpts=PTS-STARTPTS,volume=1.6,adelay={int(eng2*1000)}|{int(eng2*1000)},apad[e2];"
      f"[2:a]atrim=0:4.8,asetpts=PTS-STARTPTS,volume=0.8,adelay={int(ngt*1000)}|{int(ngt*1000)},apad[e3];"
      f"[3:a]volume=0.9,apad[m];[m][e1][e2][e3]amix=inputs=4:duration=first:normalize=0,afade=t=out:st={TOTAL/FPS-1.5:.2f}:d=1.5,loudnorm=I=-14:TP=-1.5[a]")
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-i', R + 'video_route_3.mp4', '-i', R + 'video_route_1.mov', '-i', C + 'music.wav',
                        '-filter_complex', af, '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                        '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-t', f'{TOTAL / FPS:.3f}', '-movflags', '+faststart',
                        C + 'corniche_v1.mp4'], stdin=subprocess.PIPE)
fsz = W * H * 3
for n in range(TOTAL):
    raw = dec.stdout.read(fsz)
    if len(raw) < fsz: break
    t = n / FPS
    fr = Image.frombytes('RGB', (W, H), raw)
    sh = max(i for i in range(len(CUTS) - 1) if CUTS[i] <= n); kf = n - CUTS[sh]
    if sh > 0 and kf < 6:   # transition : leger zoom + fondu blanc tres court
        z = 1.06 - 0.06 * (kf / 6); cw, ch = int(W / z), int(H / z)
        fr = fr.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BILINEAR)
    fr = fr.convert('RGBA')
    if sh > 0 and kf < 2: fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, 35 if kf == 0 else 12)))
    for t0, t1, lines, y, big in TXT:
        if t0 <= t < t1: draw_text(fr, t, t0, t1, lines, y, big)
    if IDS[sh] == 'logo':
        st = sticker("COMMENTE & PARTAGE", 80, RED, 0); fr.alpha_composite(st, ((W - st.width) // 2, 1380))
    else:
        fr.alpha_composite(LOGO, (30, 90))
    enc.stdin.write(fr.convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); dec.wait()
print('ok', TOTAL, TOTAL / FPS)
json.dump({'cuts': CUTS, 'ids': IDS}, open(C + 'cuts.json', 'w'))
