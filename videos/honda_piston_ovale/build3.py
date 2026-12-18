import subprocess, json
exec(open('/tmp/claude-0/s/068533681997/scratchpad/ct/helpers.py').read())
HD = D + 'honda/'
IMG = '/tmp/claude-0/-home-user-QAHIR/9dcf852d-f8a0-598c-9038-8425617bc837/images/'
U = '/root/.claude/uploads/9dcf852d-f8a0-598c-9038-8425617bc837/'
SEG = json.load(open(HD + 'segs3.json'))
PH = json.load(open(HD + 'phrases3.json'))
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
PHOTOS = {'ph3h': (IMG + '3.webp', 'full', (0.5, 0.45), 1.0, 1.12), 'ph5': (IMG + '5.png', 'fit', (0.5, 0.5), 1.12, 1.0),
          'ph7': (IMG + '7.webp', 'fit', (0.35, 0.5), 1.0, 1.15), 'ph1': (IMG + '1.webp', 'fit', (0.5, 0.5), 1.0, 1.12),
          'ph2': (IMG + '2.webp', 'fit', (0.5, 0.5), 1.15, 1.0), 'ph3': (IMG + '3.webp', 'full', (0.5, 0.3), 1.25, 1.1),
          'ph3b': (IMG + '3.webp', 'full', (0.5, 0.55), 1.0, 1.15)}
files = []
for sid, a, b in SEG:
    n = b - a; out = HD + f's3_{sid}.mp4'
    if sid in PHOTOS:
        pth, mode, foc, z0, z1 = PHOTOS[sid]; still(pth, mode, foc).save(HD + f'st_{sid}.jpg', quality=93)
        vf = (f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,setsar=1")
        cmd = ['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', HD + f'st_{sid}.jpg', '-vf', vf, '-frames:v', str(n)] + E_ + [out]
    elif sid in ('round4', 'oval8', 'merge'):
        cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', HD + f'f2_{sid}/f%04d.jpg', '-vf', 'setsar=1', '-frames:v', str(n)] + E_ + [out]
    elif sid == 'bars':
        cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=0x07080c:s=1080x1920:r=30', '-frames:v', str(n)] + E_ + [out]
    else:  # logo
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', '4.6', '-i', U + '64e128a8-copy_BF987F93-A288-4648-B6F3-B4547255FFDF.mov', '-vf',
               'scale=1080:-2,pad=1080:1920:0:(oh-ih)/2-120:black,setsar=1,fps=30', '-frames:v', str(n)] + E_ + [out]
    subprocess.check_call(cmd); files.append(out)
open(HD + 'lst3.txt', 'w').write(''.join(f'file {f}\n' for f in files))
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', HD + 'lst3.txt', '-c', 'copy', HD + 'bg3.mp4'])

CUTS = [s[1] for s in SEG] + [SEG[-1][2]]; TOTAL = CUTS[-1]; IDS = [s[0] for s in SEG]
T = lambda sid: CUTS[IDS.index(sid)] / 30
TE = lambda sid: CUTS[IDS.index(sid) + 1] / 30
p = lambda i: PH[i]['t0']
E = []
def add(t0, t1, img, cx, cy, anim='pop'): E.append((t0, t1, img, cx, cy, anim))
# accroche frame 0
add(0, TE('ph5'), text_img([("THE ONLY BIKE", anton(120), WHITE), ("WITH OVAL PISTONS", anton(118), YEL)]), 540, 330, 'none')
add(T('ph7'), TE('ph7'), text_img([("1979", anton(170), YEL), ("GRAND PRIX", anton(110), WHITE)]), 540, 300)
add(T('round4'), p(7), text_img([("THE FIX:", anton(100), WHITE), ("MORE VALVES", anton(150), YEL)]), 540, 360)
add(p(7), TE('round4'), text_img([("ROUND PISTON", anton(110), WHITE), ("4 VALVES", anton(150), YEL)]), 540, 360)
add(T('oval8'), p(11), text_img([("OVAL PISTON", anton(110), WHITE), ("8 VALVES", anton(150), YEL)]), 540, 360)
add(p(11), TE('oval8'), text_img([("8 VALVES", anton(110), YEL), ("+ 2 CON-RODS", anton(130), WHITE)]), 540, 360)
add(T('merge'), TE('merge'), text_img([("4 CYLINDERS", anton(110), WHITE), ("= V8", anton(170), YEL)]), 540, 360)
add(T('ph1'), p(15), text_img([("1992", anton(220), YEL)]), 540, 280)
add(p(15), TE('ph2'), card([("HONDA", mont(64, 'Black'), BLACK), ("NR750", mont(130, 'Black'), RED)]), 540, 290)
add(T('ph3'), TE('ph3'), sticker("~300 BUILT", 120, BLACK, -4), 540, 290)
add(T('ph3b'), p(18), text_img([("WOULD YOU BUY IT", anton(110), WHITE), ("FOR $60,000?", anton(150), YEL)]), 540, 330)
add(p(18), TE('ph3b'), sticker("COMMENT BELOW", 110, RED, -4), 540, 330)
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

SUBS = [(0, 0, "The only production bike in the world with oval pistons!"), (1, 2, "In 1979, Honda wants to win Grand Prix with a 4-stroke."),
        (3, 4, "Against 2-strokes, it lacks power."), (5, 6, "The fix: more valves."), (7, 8, "A round piston has 4 valves."),
        (9, 11, "Honda stretches it into an oval: 8 valves, 2 con-rods."), (12, 12, "A 4-cylinder that breathes like a V8!"),
        (13, 15, "In 1992, Honda puts it on the road: the NR750."), (16, 16, "About 300 built."),
        (17, 17, "Would you have paid $60,000 for it?"), (18, 18, "Tell me in the comments!")]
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
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', HD + 'bg3.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                        '-i', HD + 'voice3.wav', '-filter_complex', '[1:a]apad[a]', '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium',
                        '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', f'{TOTAL / 30:.3f}', '-movflags', '+faststart',
                        HD + 'honda_piston_ovale_v2.mp4'], stdin=subprocess.PIPE)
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
