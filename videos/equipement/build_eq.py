import subprocess, re, json
exec(open('/tmp/claude-0/s/068533681997/scratchpad/ct/helpers.py').read())
Q = D + 'eq/'
U = '/root/.claude/uploads/9dcf852d-f8a0-598c-9038-8425617bc837/'
RAW = Q + 'raw.mp4'
EQF = "eq=brightness=0.04:contrast=1.08:saturation=1.25:gamma=1.08"

# ---------- SRT -> mots ----------
def ts(s):
    h, m, r = s.split(':'); sec, ms = r.split(','); return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000
cues = []
for blk in open(Q + 'raw.srt', encoding='utf-8').read().strip().split('\n\n'):
    l = blk.strip().split('\n'); a, b = l[1].split(' --> '); cues.append((ts(a), ts(b), ' '.join(l[2:])))
words = []
for a, b, txt in cues:
    ws = txt.split(); wts = [max(2, len(re.sub(r'\W', '', w))) + 1 for w in ws]; tot = sum(wts); t = a
    for w, k in zip(ws, wts):
        d = (b - a) * k / tot; words.append([t, t + d, w]); t += d

# ---------- intervalles gardes (phrases), silences resserres ----------
G = [(1, 3), (4, 6), (7, 9), (10, 13), (14, 18), (19, 22), (23, 27), (28, 29), (30, 33), (34, 35)]
KEEP = [(cues[a - 1][0] - 0.06, cues[b - 1][1] + 0.10) for a, b in G]
GAP = 0.06
def remap(t):
    acc = 0.0
    for i, (a, b) in enumerate(KEEP):
        if t < a: return acc
        if t <= b: return acc + t - a
        acc += b - a + (GAP if i < len(KEEP) - 1 else 0)
    return acc
VOICE_END = remap(KEEP[-1][1])
END = VOICE_END + 1.3
FPS = 30

# ---------- plans (temps d'origine) ----------
def AV(z):   # avatar recadre, ancre sur le visage (x=380, haut)
    w = int(720 / z) // 2 * 2; h = int(1280 / z) // 2 * 2; x = 380 - w // 2; y = 30 if z < 1.8 else 60
    return f"crop={w}:{h}:{x}:{y},scale=1080:1920:flags=lanczos,unsharp=5:5:0.8,{EQF},setsar=1,fps={FPS}"
def PF(z=1.0):  # video portrait plein cadre
    return f"scale={int(1080*z)}:{int(1920*z)}:force_original_aspect_ratio=increase,crop=1080:1920,{EQF},setsar=1,fps={FPS}"
def L(z=1.0):
    h = int(1300 * z)
    return (f"split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:2,eq=brightness=-0.05[bg];"
            f"[b]scale=-2:{h},crop=1080:1300,{EQF}[fg];[bg][fg]overlay=0:(H-h)/2,setsar=1,fps={FPS}")
def KB(n, crop0, crop1):  # photo : interpolation entre deux cadrages (x,y,w) au ratio 9:16
    x0, y0, w0 = crop0; x1, y1, w1 = crop1
    return (f"crop=w='{w0}+({w1}-{w0})*n/{n}':h='({w0}+({w1}-{w0})*n/{n})*16/9':x='{x0}+({x1}-{x0})*n/{n}':y='{y0}+({y1}-{y0})*n/{n}':exact=1,"
            f"scale=1080:1920:flags=bicubic,{EQF},setsar=1,fps={FPS}")
k = lambda i: KEEP[i]
shots = [  # (t0 orig, t1 orig, type, source, ss, filtre)
    (k(0)[0], k(0)[1], 'raw', None, None, AV(1.6)),
    (k(1)[0], k(1)[1], 'img', 'd444e152-image.jpg', None, ((250, 150, 1000), (400, 350, 700))),
    (k(2)[0], 7.0, 'raw', None, None, AV(1.9)),
    (7.0, k(2)[1], 'vid', '274442fa-player_export.mp4', 3.0, L(1.15)),
    (k(3)[0], 11.6, 'vid', 'f0b9e557-player_export.mp4', 6.0, PF(1.0)),
    (11.6, k(3)[1], 'vid', 'f0b9e557-player_export.mp4', 14.0, PF(1.3)),
    (k(4)[0], 16.0, 'raw', None, None, AV(1.6)),
    (16.0, k(4)[1], 'raw', None, None, AV(1.9)),
    (k(5)[0], 20.0, 'raw', None, None, AV(1.9)),
    (20.0, k(5)[1], 'raw', None, None, AV(1.6)),
    (k(6)[0], 23.45, 'img', '0c2c75ac-image.jpg', None, ((500, 200, 1000), (650, 640, 760))),
    (23.45, 25.15, 'img', '94ac6929-image.jpg', None, ((300, 200, 1000), (420, 500, 800))),
    (25.15, k(6)[1], 'img', '94ac6929-image.jpg', None, ((500, 890, 620), (600, 1004, 560))),
    (k(7)[0], k(7)[1], 'raw', None, None, AV(1.9)),
    (k(8)[0], k(8)[1], 'vid', 'fa426be2-player_export.mp4', 22.0, PF(1.0)),
    (k(9)[0], k(9)[1], 'raw', None, None, AV(1.6)),
]
cuts = [round(remap(s[0]) * FPS) for s in shots] + [round(VOICE_END * FPS)]
cuts[0] = 0
E_ = "-an -c:v libx264 -preset veryfast -crf 15 -pix_fmt yuv420p".split()
files = []
for i, (t0, t1, typ, src, ss, flt) in enumerate(shots):
    n = cuts[i + 1] - cuts[i]; out = Q + f'sh{i:02d}.mp4'
    if typ == 'raw':
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{t0:.3f}', '-i', RAW, '-vf', flt, '-frames:v', str(n)] + E_ + [out]
    elif typ == 'vid':
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', U + src, '-vf', flt, '-frames:v', str(n)] + E_ + [out]
    else:
        cmd = ['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', U + src, '-vf', KB(n, *flt), '-frames:v', str(n)] + E_ + [out]
    subprocess.check_call(cmd); files.append(out)
# fin logo
nlogo = round(END * FPS) - cuts[-1]
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-ss', '4.6', '-i', U + '64e128a8-copy_BF987F93-A288-4648-B6F3-B4547255FFDF.mov',
                       '-vf', 'scale=1080:-2,pad=1080:1920:0:(oh-ih)/2-120:black,setsar=1,fps=30', '-frames:v', str(nlogo)] + E_ + [Q + 'shlogo.mp4'])
files.append(Q + 'shlogo.mp4'); cuts.append(cuts[-1] + nlogo)
open(Q + 'lst.txt', 'w').write(''.join(f'file {f}\n' for f in files))
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', Q + 'lst.txt', '-c', 'copy', Q + 'bg.mp4'])

# ---------- audio : voix seule resserree ----------
fc = ''; ins = ''
for i, (a, b) in enumerate(KEEP):
    fc += f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-0.03:.3f}:d=0.03[s{i}];"
    ins += f"[s{i}]"
    if i < len(KEEP) - 1:
        fc += f"aevalsrc=0:d={GAP}:s=48000:c=stereo[g{i}];"; ins += f"[g{i}]"
fc += f"{ins}concat=n={ins.count('[')}:v=0:a=1,aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=70,equalizer=f=3000:t=q:w=1:g=2,acompressor=threshold=-22dB:ratio=3:attack=5:release=100,loudnorm=I=-14:TP=-1.5[o]"
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', RAW, '-filter_complex', fc.replace('[0:a]atrim', '[0:a]aresample=48000,atrim'), '-map', '[o]', Q + 'voice.wav'])

words_m = [[remap(a), remap(b), w] for a, b, w in words]
json.dump({'cuts': cuts, 'words': words_m, 'remap': {str(c[0]): remap(c[0]) for c in cues}, 'end': END, 'voice_end': VOICE_END},
          open(Q + 'timeline.json', 'w'), ensure_ascii=False)
print('cuts', cuts, 'end', END)
