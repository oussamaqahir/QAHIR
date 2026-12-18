import subprocess, json
exec(open('/tmp/claude-0/s/068533681997/scratchpad/ct/helpers.py').read())
HD = D + 'honda/'
IMG = '/tmp/claude-0/-home-user-QAHIR/9dcf852d-f8a0-598c-9038-8425617bc837/images/'
U = '/root/.claude/uploads/9dcf852d-f8a0-598c-9038-8425617bc837/'
SEG = json.load(open(HD + 'segs4.json'))
PH = json.load(open(HD + 'phrases4.json'))
E_ = "-an -c:v libx264 -preset veryfast -crf 15 -pix_fmt yuv420p".split()

def still(path, mode, focus=(0.5, 0.5)):
    """compose une image 2160x3840 : 'full' = plein cadre recadre, 'fit' = photo centree sur fond flou"""
    im = Image.open(path).convert('RGB'); W2, H2 = 2160, 3840
    from PIL import ImageEnhance
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.15)).enhance(1.06)
    if mode == 'full':
        s = max(W2 / im.width, H2 / im.height); r = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        x = int((r.width - W2) * focus[0]); y = int((r.height - H2) * focus[1]); return r.crop((x, y, x + W2, y + H2))
    s = max(W2 / im.width, H2 / im.height); bg = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    bg = bg.crop(((bg.width - W2) // 2, (bg.height - H2) // 2, (bg.width - W2) // 2 + W2, (bg.height - H2) // 2 + H2))
    bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(60))).enhance(0.55)
    fh = 2300; s2 = fh / im.height; fw = int(im.width * s2)
    fg = im.resize((fw, fh), Image.LANCZOS)
    if fw > W2: x = int((fw - W2) * focus[0]); fg = fg.crop((x, 0, x + W2, fh))
    bg.paste(fg, ((W2 - fg.width) // 2, (H2 - fh) // 2)); return bg
PHOTOS = {'ph1b': (IMG + '1.webp', 'fit', (0.5, 0.5), 1.15, 1.0), 'ph3q': (IMG + '3.webp', 'full', (0.5, 0.4), 1.15, 1.0), 'ph3h': (IMG + '3.webp', 'full', (0.5, 0.45), 1.0, 1.12), 'ph5': (IMG + '5.png', 'fit', (0.5, 0.5), 1.12, 1.0),
          'ph7': (IMG + '7.webp', 'fit', (0.35, 0.5), 1.0, 1.15), 'ph1': (IMG + '1.webp', 'fit', (0.5, 0.5), 1.0, 1.12),
          'ph2': (IMG + '2.webp', 'fit', (0.5, 0.5), 1.0, 1.15), 'ph3': (IMG + '3.webp', 'full', (0.5, 0.3), 1.25, 1.1),
          'ph3b': (IMG + '3.webp', 'full', (0.5, 0.55), 1.0, 1.15)}
files = []
for sid, a, b in SEG:
    n = b - a; out = HD + f's3_{sid}.mp4'
    if sid in PHOTOS:
        pth, mode, foc, z0, z1 = PHOTOS[sid]; still(pth, mode, foc).save(HD + f'st_{sid}.jpg', quality=93)
        vf = (f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,setsar=1")
        cmd = ['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', HD + f'st_{sid}.jpg', '-vf', vf, '-frames:v', str(n)] + E_ + [out]
    elif sid in ('round4', 'oval8', 'merge', 'four'):
        src = HD + (f'f4_{sid}' if sid == 'four' else f'f2_{sid}') + '/f%04d.jpg'
        cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', src, '-vf', 'tpad=stop_mode=clone:stop=5,setsar=1', '-frames:v', str(n)] + E_ + [out]
    elif sid == 'bars':
        cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=0x07080c:s=1080x1920:r=30', '-frames:v', str(n)] + E_ + [out]
    else:  # logo
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', '4.6', '-i', U + '64e128a8-copy_BF987F93-A288-4648-B6F3-B4547255FFDF.mov', '-vf',
               'scale=1080:-2,pad=1080:1920:0:(oh-ih)/2-120:black,setsar=1,fps=30', '-frames:v', str(n)] + E_ + [out]
    subprocess.check_call(cmd); files.append(out)
open(HD + 'lst4.txt', 'w').write(''.join(f'file {f}\n' for f in files))
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', HD + 'lst4.txt', '-c', 'copy', HD + 'bg4.mp4'])

CUTS = [s[1] for s in SEG] + [SEG[-1][2]]; TOTAL = CUTS[-1]; IDS = [s[0] for s in SEG]
T = lambda sid: CUTS[IDS.index(sid)] / 30
TE = lambda sid: CUTS[IDS.index(sid) + 1] / 30
p = lambda i: PH[i]['t0']
E = []
def add(t0, t1, img, cx, cy, anim='pop'): E.append((t0, t1, img, cx, cy, anim))
# accroche frame 0
add(0, p(1), text_img([("WAIT...", anton(200), YEL)]), 540, 360, 'none')
add(p(1), TE('ph2'), text_img([("A BIKE WITH AS MANY", anton(100), WHITE), ("VALVES AS A V8 CAR?", anton(118), YEL)]), 540, 330)
add(T('four'), p(3), text_img([("32 VALVES", anton(190), YEL)]), 540, 360)
add(p(3), TE('four'), text_img([("32 VALVES", anton(120), YEL), ("ONLY 4 PISTONS", anton(130), WHITE)]), 540, 360)
add(T('ph1'), TE('ph1'), card([("HONDA", mont(64, 'Black'), BLACK), ("NR750", mont(130, 'Black'), RED)]), 540, 290)
add(T('ph5'), TE('ph5'), text_img([("THE ONLY BIKE", anton(110), WHITE), ("WITH OVAL PISTONS", anton(118), YEL)]), 540, 300)
add(T('ph7'), TE('ph7'), text_img([("1979", anton(170), YEL), ("GRAND PRIX", anton(110), WHITE)]), 540, 300)
add(T('round4'), p(12), text_img([("THE FIX:", anton(100), WHITE), ("MORE VALVES", anton(150), YEL)]), 540, 360)
add(p(12), TE('round4'), text_img([("ROUND PISTON", anton(110), WHITE), ("4 VALVES", anton(150), YEL)]), 540, 360)
add(T('oval8'), p(16), text_img([("OVAL PISTON", anton(110), WHITE), ("8 VALVES", anton(150), YEL)]), 540, 360)
add(p(16), TE('oval8'), text_img([("8 VALVES", anton(110), YEL), ("+ 2 CON-RODS", anton(130), WHITE)]), 540, 360)
add(T('merge'), TE('merge'), text_img([("4 CYLINDERS", anton(110), WHITE), ("= V8", anton(170), YEL)]), 540, 360)
add(T('ph1b'), p(20), text_img([("1992", anton(220), YEL)]), 540, 280)
add(p(20), TE('ph1b'), card([("ON THE ROAD", mont(60, 'Black'), BLACK), ("NR750", mont(130, 'Black'), RED)]), 540, 290)
add(T('ph3'), TE('ph3'), sticker("~300 BUILT", 120, BLACK, -4), 540, 290)
add(T('ph3b'), TE('ph3b'), sticker("~$60,000", 140, RED, -5), 540, 300)
add(T('ph3q'), p(25), text_img([("HAVE YOU EVER", anton(120), WHITE), ("SEEN ONE?", anton(170), YEL)]), 540, 330)
add(p(25), TE('ph3q'), sticker("COMMENT BELOW", 110, RED, -4), 540, 330)
add(T('logo'), TE('logo'), sticker("FOLLOW FOR MORE", 90, RED, 0), 540, 1420)

# barres 2T / 4T (dessinees image par image)
def bars_overlay(k, n):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((540, 330), "2-STROKE vs 4-STROKE", font=anton(96), fill=WHITE, anchor='mm', stroke_width=6, stroke_fill=BLACK)
    g = min(1, k / (0.5 * n)); f = mont(56, 'Black')
    for i, (lab, full, col) in enumerate([("2-STROKE 500", 1.0, (60, 160, 255, 255)), ("4-STROKE 500", 0.62, (255, 140, 30, 255))]):
        y = 720 + i * 320
        d.text((90, y), lab, font=f, fill=WHITE)
        d.rounded_rectangle((90, y + 90, 990, y + 190), 26, fill=(40, 42, 50, 255))
        d.rounded_rectangle((90, y + 90, 90 + int(900 * full * g), y + 190), 26, fill=col)
    if k > 0.6 * n:
        d.text((540, 1330), "NOT ENOUGH POWER", font=anton(110), fill=(255, 60, 60, 255), anchor='mm', stroke_width=6, stroke_fill=BLACK)
    return im

SUBS = [(0, 1, "Wait... did you know there's a bike with as many valves as a V8 car?"), (2, 3, "32 valves, with only 4 pistons!"),
        (4, 4, "It's the Honda NR750."), (5, 5, "The only production bike with oval pistons."),
        (6, 7, "In 1979, Honda wants to win Grand Prix with a 4-stroke."), (8, 9, "Against 2-strokes, it lacks power."),
        (10, 11, "The fix: more valves."), (12, 13, "A round piston has 4 valves."),
        (14, 16, "Honda stretches it into an oval: 8 valves, 2 con-rods."), (17, 17, "A 4-cylinder that breathes like a V8!"),
        (18, 20, "In 1992, Honda puts it on the road: the NR750."), (21, 22, "About 300 built, sold for around $60,000 back then."),
        (23, 24, "Have you ever seen one in real life?"), (25, 25, "Tell me in the comments!")]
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
SUBI = [(PH[a]['t0'], (PH[b + 1]['t0'] if b + 1 < len(PH) else PH[b]['t1'] + 0.25), sub_img(t)) for a, b, t in SUBS]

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
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', HD + 'bg4.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-i', HD + 'voice4.wav', '-filter_complex', '[1:a]apad[a]', '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium',
                        '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', f'{TOTAL / 30:.3f}', '-movflags', '+faststart',
                        HD + 'honda_piston_ovale_v3.mp4'], stdin=subprocess.PIPE)
fsz = W * H * 3
for n in range(TOTAL):
    raw = dec.stdout.read(fsz)
    if len(raw) < fsz: break
    t = n / 30
    fr = Image.frombytes('RGB', (W, H), raw)
    sh = max(i for i in range(len(CUTS) - 1) if CUTS[i] <= n); kf = n - CUTS[sh]
    if sh > 0 and kf < 6:
        z = 1.12 - 0.12 * (kf / 6); cw, ch = int(W / z), int(H / z)
        fr = fr.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BILINEAR)
    fr = fr.convert('RGBA')
    if sh > 0 and kf < 2: fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, 70 if kf == 0 else 30)))
    if IDS[sh] == 'bars': fr.alpha_composite(bars_overlay(kf, CUTS[sh + 1] - CUTS[sh]))
    for idx, (t0, t1, img, cx, cy, anim) in enumerate(E):
        if t0 <= t < t1:
            im = scaled(idx, img, scale_for(t, t0, anim)); fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
    for (s0, s1, im) in SUBI:
        if s0 <= t < s1: fr.alpha_composite(im, ((W - im.width) // 2, 1440)); break
    if sh < len(CUTS) - 2:
        fr.alpha_composite(LOGO, (30, 140))
        d = ImageDraw.Draw(fr); d.rectangle((0, 0, W, 12), fill=(0, 0, 0, 255)); d.rectangle((0, 0, int(W * (n + 1) / TOTAL), 12), fill=YEL)
    enc.stdin.write(fr.convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); dec.wait()
print('ok', n + 1)
