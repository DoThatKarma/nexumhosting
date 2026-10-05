#!/usr/bin/env python3
"""
Nexum Hosting — OG / social preview card generator.
Regenerate all cards:  /opt/venv/bin/python generate_og_cards.py
Tweak copy/colors/sizes in SPECS / BRAND below (one-line changes).
Outputs 1200x630 (+ 1080x1080 square) RGB PNGs to ../og/
"""
import os
from PIL import Image, ImageDraw, ImageFont

try:
    RESAMPLE = Image.Resampling.LANCZOS
    BICUBIC  = Image.Resampling.BICUBIC
except AttributeError:
    RESAMPLE = Image.LANCZOS
    BICUBIC  = Image.BICUBIC

ROOT   = os.path.dirname(os.path.abspath(__file__))
OUT    = os.path.abspath(os.path.join(ROOT, "..", "og"))
FONTS  = os.path.join(ROOT, "fonts")
SHOT   = os.path.abspath(os.path.join(ROOT, "..", "agent-ui-dark.png"))
S      = 2  # supersample factor

# ---------------- brand tokens (verified against site source) ----------------
def hx(h, a=255):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

BG     = '#050508'
TEAL   = '#14b8a6'
PINK   = '#db2777'
TEXT   = '#e0f0f0'
SUB    = '#6b7280'
GLASS  = (10, 10, 16, 178)            # rgba(10,10,16,0.7)
BORDER = hx(TEAL, 60)
CUT    = 12                            # corner cut px (design units)

F_HEAD = 'space-grotesk-700-latin.ttf'
F_MED  = 'space-grotesk-500-latin.ttf'
F_BODY = 'inter-400-latin.ttf'
F_SEMI = 'inter-600-latin.ttf'

def font(name, px):
    return ImageFont.truetype(os.path.join(FONTS, name), int(px * S))

# ---------------- drawing helpers ----------------
def dot_grid(d, W, H, gap=42, r=1.6, alpha=38):
    col = hx(TEAL, alpha)
    g, rr = gap * S, r * S
    y = 20 * S
    while y < H:
        x = 20 * S
        while x < W:
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col)
            x += g
        y += g

def glow(d, cx, cy, R, max_a, steps=90):
    cx, cy, R = cx * S, cy * S, R * S
    for i in range(steps):
        t = i / steps
        rad = R * (1 - t)
        a = int(max_a * (1 - t) ** 2)
        if a <= 0:
            continue
        d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=hx(TEAL, a))

def glass_card(d, x0, y0, x1, y1, cut=CUT):
    pts = [(x0, y0), (x1 - cut * S, y0), (x1, y0 + cut * S), (x1, y1), (x0, y1)]
    d.polygon(pts, fill=GLASS)
    d.line(pts + [pts[0]], fill=BORDER, width=2 * S, joint='curve')

def tracked(d, xy, text, f, fill, tracking=5):
    x, y = xy
    tr = tracking * S
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + tr

def wordmark(d, x, y, scale=1.0):
    fs = font(F_HEAD, 26 * scale)
    r = 7 * S * scale
    cy = y + 26 * scale * S * 0.62
    d.polygon([(x, cy - r), (x + r, cy), (x, cy + r), (x - r, cy)], fill=hx(TEAL))
    tx = x + 22 * S * scale
    tracked(d, (tx, y), 'NEXUM', fs, hx(TEXT))
    w = sum(d.textlength(c, font=fs) + 5 * S for c in 'NEXUM') - 5 * S
    tracked(d, (tx + w + 14 * S, y), 'HOSTING', fs, hx(TEAL))

def headline(d, x, y, lines):
    for text, size in lines:
        d.text((x, y), text, font=font(F_HEAD, size), fill=hx(TEXT))
        y += size * 1.12 * S
    return y

def subline(d, x, y, segments, size=30):
    f = font(F_BODY, size)
    for text, color in segments:
        d.text((x, y), text, font=f, fill=hx(color) if isinstance(color, str) else color)
        x += d.textlength(text, font=f)

def chips(d, x, y, labels, size=26):
    f = font(F_SEMI, size)
    h, cut, pad = 56 * S, 6 * S, 24 * S
    for lb in labels:
        tw = d.textlength(lb, font=f)
        w = pad + 16 * S + 10 * S + tw + pad
        pts = [(x, y), (x + w - cut, y), (x + w, y + cut), (x + w, y + h), (x, y + h)]
        d.polygon(pts, fill=GLASS)
        d.line(pts + [pts[0]], fill=hx(TEAL, 70), width=2 * S, joint='curve')
        cy = y + h // 2
        r = 5 * S
        d.polygon([(x + pad, cy - r), (x + pad + r, cy), (x + pad, cy + r), (x + pad - r, cy)],
                  fill=hx(TEAL))
        d.text((x + pad + 26 * S, cy), lb, font=f, fill=hx(TEXT), anchor='lm')
        x += w + 20 * S

def watermark(d, x, y, size, alpha=26):
    d.text((x * S, y * S), '>_', font=font(F_HEAD, size), fill=hx(TEAL, alpha))

def domain(d, x, y, size=22):
    d.text((x, y), 'nexumhosting.net', font=font(F_SEMI, size), fill=hx(SUB))

def make_window(crop_frac, content_w, title):
    """Terminal-style glass window frame containing the product screenshot."""
    shot = Image.open(SHOT).convert('RGB')
    W0, H0 = shot.size
    fx0, fy0, fx1, fy1 = crop_frac
    crop = shot.crop((int(fx0 * W0), int(fy0 * H0), int(fx1 * W0), int(fy1 * H0)))
    crop = crop.quantize(256, method=Image.MEDIANCUT).convert('RGB')  # keep PNG small
    cw = int(content_w * S)
    ch = round(crop.height * cw / crop.width)
    content = crop.resize((cw, ch), RESAMPLE)

    pad = 3 * S
    tb = 46 * S
    win = Image.new('RGBA', (cw + 2 * pad, tb + ch + pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(win)
    cut = CUT * S
    w, h = win.size
    pts = [(0, 0), (w - cut, 0), (w, cut), (w, h), (0, h)]
    d.polygon(pts, fill=GLASS)
    d.line(pts + [pts[0]], fill=hx(TEAL, 90), width=2 * S, joint='curve')
    # titlebar dots — teal, dim teal, pink (sparing highlight)
    for i, c in enumerate([TEAL, hx(TEAL, 120)[0:3], PINK]):
        cx = pad + 18 * S + i * 22 * S
        r = 5 * S
        col = hx(c) if isinstance(c, str) else (c[0], c[1], c[2], 255)
        d.ellipse([cx - r, tb // 2 - r, cx + r, tb // 2 + r], fill=col)
    d.text((pad + 18 * S + 3 * 22 * S + 10 * S, tb // 2), title,
           font=font(F_MED, 15), fill=hx(SUB), anchor='lm')
    win.paste(content, (pad, tb))
    return win.rotate(-4, expand=True, resample=BICUBIC)

def paste_window(img, win, center):
    # soft shadow
    alpha = win.getchannel('A').point(lambda a: int(a * 0.45))
    sh = Image.new('RGBA', win.size, (0, 0, 0, 0))
    sh.putalpha(alpha)
    from PIL import ImageFilter
    sh = sh.filter(ImageFilter.GaussianBlur(9 * S))
    cx, cy = center[0] * S + 10 * S, center[1] * S + 18 * S
    base = img.convert('RGBA')
    base.alpha_composite(sh, (int(cx - sh.width / 2), int(cy - sh.height / 2)))
    base.alpha_composite(win, (int(center[0] * S - win.width / 2),
                               int(center[1] * S - win.height / 2)))
    return base.convert('RGB')

# ---------------- card specs (edit copy here) ----------------
def SPECS():
    return [
        dict(name='og-default', size=(1200, 630), margin=60,
             lines=[('Your own AI agent,', 76), ('ready in minutes', 76)], hy=196,
             sub=[('Hosted Agent Zero on your own subdomain', SUB)], sy=424,
             glow=[(950, 130, 470, 70), (160, 560, 360, 40)],
             wm=(870, 396, 170), domain_y=524),
        dict(name='og-agent', size=(1200, 630), margin=60,
             lines=[('Meet your Agent', 64)], hy=142,
             sub=[('Real Linux 24/7 · vector memory · multimodal', SUB)], sy=224,
             glow=[(1000, 170, 420, 60)],
             window=dict(crop=(0.0, 0.0, 0.62, 0.62), w=570,
                         title='agent-zero — nxm.nu', center=(1050, 500)),
             domain_y=524),
        dict(name='og-pricing', size=(1200, 630), margin=60,
             lines=[('Pick a subscription', 64)], hy=168,
             sub=[('From $16/month · ', SUB), ('30% early bird', PINK),
                  (' · month to month', SUB)], sy=262,
             chips=['Small', 'Medium', 'Large'], chip_y=356,
             glow=[(930, 140, 440, 60)],
             wm=(890, 412, 160), domain_y=524),
        dict(name='social-square', size=(1080, 1080), margin=80,
             lines=[('Your own', 116), ('AI agent', 116)], hy=336,
             sub=None, wordmark_y=128,
             glow=[(560, 300, 520, 80)],
             wm=(690, 712, 210), domain_y=902, domain_s=28),
        dict(name='og-default-no', size=(1200, 630), margin=60,
             lines=[('Din egen AI-agent,', 76), ('klar på minutter', 76)], hy=196,
             sub=[('Hosted Agent Zero på ditt eget subdomene', SUB)], sy=424,
             glow=[(950, 130, 470, 70), (160, 560, 360, 40)],
             wm=(870, 396, 170), domain_y=524),
        dict(name='og-agent-no', size=(1200, 630), margin=60,
             lines=[('Møt agenten din', 64)], hy=142,
             sub=[('Ekte Linux 24/7 · vektorminne · multimodal', SUB)], sy=224,
             glow=[(1000, 170, 420, 60)],
             window=dict(crop=(0.0, 0.0, 0.62, 0.62), w=570,
                         title='agent-zero — nxm.nu', center=(1050, 500)),
             domain_y=524),
        dict(name='og-pricing-no', size=(1200, 630), margin=60,
             lines=[('Velg et abonnement', 64)], hy=168,
             sub=[('Fra $16/mnd · ', SUB), ('30% early bird', PINK),
                  (' · måned for måned', SUB)], sy=262,
             chips=['Small', 'Medium', 'Large'], chip_y=356,
             glow=[(930, 140, 440, 60)],
             wm=(890, 412, 160), domain_y=524),
    ]

def render(spec):
    W, H = spec['size']
    W2, H2 = W * S, H * S
    img = Image.new('RGB', (W2, H2), hx(BG))
    ov = Image.new('RGBA', (W2, H2), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    dot_grid(d, W2, H2)
    for gx, gy, gr, ga in spec['glow']:
        glow(d, gx, gy, gr, ga)

    m = spec['margin']
    glass_card(d, m * S, m * S, (W - m) * S, (H - m) * S)

    wy = spec.get('wordmark_y', 100)
    wordmark(d, (m + 40) * S, wy * S)

    y_end = headline(d, (m + 40) * S, spec['hy'] * S, spec['lines'])
    if spec.get('sub'):
        subline(d, (m + 40) * S, spec['sy'] * S, spec['sub'])
    if spec.get('chips'):
        chips(d, (m + 40) * S, spec['chip_y'] * S, spec['chips'])
    if spec.get('wm'):
        wx, wyy, ws = spec['wm']
        watermark(d, wx, wyy, ws)
    if spec.get('domain_y'):
        domain(d, (m + 40) * S, spec['domain_y'] * S,
               size=spec.get('domain_s', 22))

    img = Image.alpha_composite(img.convert('RGBA'), ov)
    if spec.get('window'):
        wd = spec['window']
        win = make_window(wd['crop'], wd['w'], wd['title'])
        img = paste_window(img.convert('RGB'), win, wd['center']).convert('RGBA')

    img = img.convert('RGB').resize((W, H), RESAMPLE)
    out = os.path.join(OUT, spec['name'] + '.png')
    img.save(out, 'PNG', optimize=True)
    kb = os.path.getsize(out) / 1024
    print(f'{spec["name"]}.png  {W}x{H}  mode={img.mode}  {kb:.0f} KB')

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    print('screenshot:', Image.open(SHOT).size)
    for sp in SPECS():
        render(sp)
    print('done ->', OUT)
