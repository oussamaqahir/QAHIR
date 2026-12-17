import subprocess, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
D = '/tmp/claude-0/s/068533681997/scratchpad/'
ANTON = D + 'fonts/Anton-Regular.ttf'
MONT = D + 'fonts/Montserrat'
YEL = (255, 212, 0, 255); WHITE = (255, 255, 255, 255); BLACK = (0, 0, 0, 255)
RED = (230, 30, 40, 255)

def anton(size):
    return ImageFont.truetype(ANTON, size)


def mont(size, w='ExtraBold'):
    f = ImageFont.truetype(MONT, size)
    try:
        f.set_variation_by_name(w)
    except Exception:
        pass
    return f


def text_img(lines, maxw=900, stroke=9, shadow=True):
    """lines: list of (text, font, color). Texte centre avec contour noir."""
    rendered = []
    for txt, font, col in lines:
        bb = font.getbbox(txt, stroke_width=stroke)
        w, h = bb[2] - bb[0], bb[3] - bb[1]
        im = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.text((10 - bb[0], 10 - bb[1]), txt, font=font, fill=col, stroke_width=stroke, stroke_fill=BLACK)
        if im.width > maxw:
            im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
        rendered.append(im)
    gap = 6
    tw = max(i.width for i in rendered); th = sum(i.height for i in rendered) + gap * (len(rendered) - 1)
    out = Image.new('RGBA', (tw + 30, th + 30), (0, 0, 0, 0))
    y = 15
    for i in rendered:
        out.alpha_composite(i, ((out.width - i.width) // 2, y)); y += i.height + gap
    if shadow:
        sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
        sh.putalpha(out.getchannel('A').filter(ImageFilter.GaussianBlur(10)).point(lambda a: a * 0.6))
        base = Image.new('RGBA', out.size, (0, 0, 0, 0)); base.alpha_composite(sh, (0, 6)); base.alpha_composite(out)
        out = base
    return out


def card(lines, bg=WHITE, pad=(48, 34), radius=34, maxw=960):
    """carte arrondie. lines: list of (text, font, color)"""
    imgs = []
    for txt, font, col in lines:
        bb = font.getbbox(txt)
        im = Image.new('RGBA', (bb[2] - bb[0] + 4, bb[3] - bb[1] + 4), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((2 - bb[0], 2 - bb[1]), txt, font=font, fill=col)
        if im.width > maxw - 2 * pad[0]:
            r = (maxw - 2 * pad[0]) / im.width
            im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
        imgs.append(im)
    gap = 16
    cw = max(i.width for i in imgs) + 2 * pad[0]
    ch = sum(i.height for i in imgs) + gap * (len(imgs) - 1) + 2 * pad[1]
    out = Image.new('RGBA', (cw + 40, ch + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 28, 20 + cw, 28 + ch), radius, fill=(0, 0, 0, 150))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    ImageDraw.Draw(out).rounded_rectangle((20, 20, 20 + cw, 20 + ch), radius, fill=bg)
    y = 20 + pad[1]
    for i in imgs:
        out.alpha_composite(i, (20 + (cw - i.width) // 2, y)); y += i.height + gap
    return out


def sticker(txt, size=120, bg=RED, angle=-6):
    f = anton(size)
    bb = f.getbbox(txt)
    w, h = bb[2] - bb[0] + 70, bb[3] - bb[1] + 50
    im = Image.new('RGBA', (w + 16, h + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, 8 + w, 8 + h), 22, fill=bg, outline=WHITE, width=7)
    d.text((8 + 35 - bb[0], 8 + 25 - bb[1]), txt, font=f, fill=WHITE)
    return im.rotate(angle, expand=True, resample=Image.BICUBIC)


def carte_grise():
    """extrait stylise de carte grise, case B mise en evidence"""
    w, h = 820, 330
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 30, 20 + w, 30 + h), 22, fill=(0, 0, 0, 160))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), 22, fill=(214, 236, 228, 255), outline=(120, 160, 150, 255), width=4)
    d.text((50, 40), "CERTIFICAT D'IMMATRICULATION", font=mont(30, 'Bold'), fill=(60, 90, 85, 255))
    fl = mont(34, 'SemiBold'); fv = mont(40, 'ExtraBold')
    d.text((50, 105), "A", font=fl, fill=(90, 110, 105, 255)); d.text((110, 100), "XX-XXX-XX", font=fv, fill=(70, 80, 80, 255))
    # case B
    d.rounded_rectangle((36, 168, 20 + w - 16, 250), 14, fill=(255, 236, 120, 255), outline=(230, 30, 40, 255), width=6)
    d.text((54, 185), "B", font=mont(44, 'Black'), fill=RED)
    d.text((120, 183), "20/06/2021", font=mont(48, 'Black'), fill=BLACK)
    d.text((440, 194), "1re immatriculation", font=mont(30, 'Bold'), fill=(60, 60, 60, 255))
    d.text((50, 275), "D.1  ...", font=fl, fill=(150, 170, 165, 255))
    return im


def logo_small(size):
    src = Image.open(D + 'rush/logo_frame.png').convert('RGBA').crop((592, 60, 1332, 800))
    src = src.resize((size, size), Image.LANCZOS)
    m = Image.new('L', (size, size), 0); ImageDraw.Draw(m).ellipse((0, 0, size - 1, size - 1), fill=255)
    out = Image.new('RGBA', (size + 8, size + 8), (0, 0, 0, 0))
    ImageDraw.Draw(out).ellipse((0, 0, size + 7, size + 7), fill=WHITE)
    src.putalpha(m); out.alpha_composite(src, (4, 4))
    return out


