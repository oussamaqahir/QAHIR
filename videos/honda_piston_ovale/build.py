import subprocess, json
exec(open('/tmp/claude-0/s/068533681997/scratchpad/ct/helpers.py').read())
HD = D + 'honda/'
U = '/root/.claude/uploads/9dcf852d-f8a0-598c-9038-8425617bc837/'
SEG = json.load(open(HD + 'segs.json'))
PH = json.load(open(HD + 'phrases.json'))
EQF = "eq=brightness=0.04:contrast=1.08:saturation=1.25:gamma=1.08"
E_ = "-an -c:v libx264 -preset veryfast -crf 15 -pix_fmt yuv420p".split()
files = []
for sid, a, b in SEG:
    n = b - a; out = HD + f'seg_{sid}.mp4'
    if sid == 'rushA':
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', '12', '-i', U + '203a5f88-player_export.mp4', '-vf',
               f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,{EQF},setsar=1,fps=30", '-frames:v', str(n)] + E_ + [out]
    elif sid == 'rushB':
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', '38', '-i', U + 'fa426be2-player_export.mp4', '-vf',
               f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,{EQF},setsar=1,fps=30", '-frames:v', str(n)] + E_ + [out]
    elif sid == 'logo':
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', '4.6', '-i', U + '64e128a8-copy_BF987F93-A288-4648-B6F3-B4547255FFDF.mov', '-vf',
               'scale=1080:-2,pad=1080:1920:0:(oh-ih)/2-120:black,setsar=1,fps=30', '-frames:v', str(n)] + E_ + [out]
    else:
        cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', HD + f'fr_{sid}/f%04d.jpg', '-vf', 'setsar=1', '-frames:v', str(n)] + E_ + [out]
    subprocess.check_call(cmd); files.append(out)
open(HD + 'lst.txt', 'w').write(''.join(f'file {f}\n' for f in files))
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', HD + 'lst.txt', '-c', 'copy', HD + 'bg.mp4'])

CUTS = [s[1] for s in SEG] + [SEG[-1][2]]; TOTAL = CUTS[-1]
T = lambda i: CUTS[i] / FPS
p = lambda i: PH[i]['t0']
E = []
def add(t0, t1, img, cx, cy, anim='pop'):
    E.append((t0, t1, img, cx, cy, anim))
TOP = 330
add(0, T(1), text_img([("HONDA BUILT AN", anton(110), WHITE), ("OVAL PISTON", anton(170), YEL)]), 540, 380, 'none')
add(T(1), T(2), text_img([("NORMAL PISTON", anton(110), WHITE), ("4 VALVES", anton(150), YEL)]), 540, 360)
add(T(2), p(4), text_img([("OVAL PISTON", anton(110), WHITE), ("8 VALVES", anton(150), YEL)]), 540, 360)
add(p(4), T(3), text_img([("8 VALVES", anton(110), YEL), ("+ 2 CON-RODS", anton(130), WHITE)]), 540, 360)
add(T(3), p(6) + 1.8, text_img([("4 CYLINDERS", anton(130), WHITE)]), 540, 340)
add(p(6) + 1.8, T(4), text_img([("4 CYLINDERS", anton(110), WHITE), ("= V8 ?", anton(170), YEL)]), 540, 360)
add(p(9), T(5), sticker("FAILED", 200, RED, -8), 540, 900)
add(T(5), T(6), text_img([("1992", anton(260), YEL)]), 540, 400)
add(T(6), T(7), card([("HONDA", mont(70, 'Black'), BLACK), ("NR750", mont(140, 'Black'), RED)]), 540, 800)
add(T(7), p(14), sticker("~300 BUILT", 120, BLACK, -4), 540, 760)
add(p(14), T(8), sticker("$60,000", 150, RED, -5), 540, 760)
add(p(14), T(8), text_img([("~300 BUILT", anton(90), WHITE)]), 540, 520, 'none')
add(T(8), T(9), text_img([("GENIUS", anton(170), YEL), ("OR MADNESS?", anton(130), WHITE)]), 540, 400)
add(T(9), T(10), sticker("FOLLOW FOR MORE", 90, RED, 0), 540, 1420)

# sous-titres anglais par phrase
SUBS = [(0, 0, "Honda built an oval piston!"), (1, 2, "A normal piston has 4 valves."), (3, 4, "This one has 8, with 2 con-rods."),
        (5, 6, "The goal: make a 4-cylinder breathe like a V8,"), (7, 7, "to win in Grand Prix racing."), (8, 9, "On track... it failed."),
        (10, 11, "But in 1992, Honda put it on the road:"), (12, 12, "the NR750."), (13, 14, "About 300 built, at $60,000."),
        (15, 16, "Genius or madness? Tell me in the comments!")]
SUBF = mont(50, 'Black')
def sub_img(txt):
    words = txt.split(); lines = []; cur = ''
    for w in words:
        if SUBF.getlength((cur + ' ' + w).strip()) > 900: lines.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    lines.append(cur)
    im = Image.new('RGBA', (1000, 75 * len(lines) + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        w = SUBF.getlength(l); d.text(((1000 - w) / 2, 10 + i * 75), l, font=SUBF, fill=WHITE, stroke_width=7, stroke_fill=BLACK)
    return im
SUBI = [(PH[a]['t0'], (PH[b + 1]['t0'] if b + 1 < len(PH) else PH[b]['t1'] + 0.2), sub_img(t)) for a, b, t in SUBS]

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
FAIL = [s[0] for s in SEG].index('fail')
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', HD + 'bg.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-i', HD + 'voice.wav', '-filter_complex', '[1:a]apad[a]', '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium',
                        '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', f'{TOTAL / 30:.3f}', '-movflags', '+faststart',
                        HD + 'honda_piston_ovale.mp4'], stdin=subprocess.PIPE)
fsz = W * H * 3
for n in range(TOTAL):
    raw = dec.stdout.read(fsz)
    if len(raw) < fsz: break
    t = n / 30
    fr = Image.frombytes('RGB', (W, H), raw)
    sh = max(i for i in range(len(CUTS) - 1) if CUTS[i] <= n); kf = n - CUTS[sh]
    if sh == FAIL:
        g = min(1, kf / 12); gray = fr.convert('L').convert('RGB'); fr = Image.blend(fr, gray, g * 0.85)
    if sh > 0 and kf < 6:
        z = 1.12 - 0.12 * (kf / 6); cw, ch = int(W / z), int(H / z)
        fr = fr.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BILINEAR)
    fr = fr.convert('RGBA')
    if sh > 0 and kf < 2: fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, 70 if kf == 0 else 30)))
    for idx, (t0, t1, img, cx, cy, anim) in enumerate(E):
        if t0 <= t < t1:
            im = scaled(idx, img, scale_for(t, t0, anim)); fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
    for (s0, s1, im) in SUBI:
        if s0 <= t < s1: fr.alpha_composite(im, ((W - im.width) // 2, 1420)); break
    if sh < len(CUTS) - 2:
        fr.alpha_composite(LOGO, (30, 140))
        d = ImageDraw.Draw(fr); d.rectangle((0, 0, W, 12), fill=(0, 0, 0, 255)); d.rectangle((0, 0, int(W * (n + 1) / TOTAL), 12), fill=YEL)
    enc.stdin.write(fr.convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); dec.wait()
print('ok', n + 1)
