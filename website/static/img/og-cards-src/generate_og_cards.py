#!/usr/bin/env python3
"""
Nexum Hosting — OG / social preview card generator (v2, contrast pass).

Regenerate ALL cards (one command):
    cd /a0/usr/projects/nexumbuilders/website/static/img/og-cards-src && /opt/venv/bin/python generate_og_cards.py

Edit copy / colors / sizes in BRAND + SPECS below (one-line changes).
Outputs RGB PNGs to ../og/ :
    og-default, og-agent, og-pricing            1200x630
    og-default-no, og-agent-no, og-pricing-no   1200x630 (Norwegian)
    social-square                               1080x1080
    plan-small/medium/large (=Small/Medium/Large), plan-professional (Custom)  1200x630
    og-default-square                         1080x1080 (Telegram/X square variant)

v2 changes (Telegram-thumbnail contrast round):
  - sublines: #6b7280 / inter-400  ->  #E5E7EB / inter-600
  - headlines: minimum 72px @ 1200x630, Space Grotesk 700
  - wordmark: 26 -> 32px, weight 700
  - radial background lift #0B0B14 (centre) -> #050508 (edges)
  - domain/tertiary text: #9CA3AF / inter-600
  - NEW plan cards: teal price hero, feature chips, ghosted UI screenshot
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

try:
    RESAMPLE = Image.Resampling.LANCZOS
    BICUBIC  = Image.Resampling.BICUBIC
except AttributeError:
    RESAMPLE = Image.LANCZOS
    BICUBIC  = Image.BICUBIC

ROOT  = os.path.dirname(os.path.abspath(__file__))
OUT   = os.path.abspath(os.path.join(ROOT, '..', 'og'))
FONTS = os.path.join(ROOT, 'fonts')
SHOT  = os.path.abspath(os.path.join(ROOT, '..', 'agent-ui-dark.png'))
S     = 2  # supersample factor
DASH  = '–'  # en dash if font supports it, else hyphen

def hx(h, a=255):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

# ---------------- brand tokens (verified against site source) ----------------
BG      = '#050508'
BG_LIFT = '#0B0B14'   # radial lift centre — cards 'lift' on dark platform UIs
TEAL    = '#14b8a6'
PINK    = '#db2777'
TEXT    = '#e0f0f0'   # headlines
LEAD    = '#E5E7EB'   # sublines / lead text (v2 contrast bump)
SUB2    = '#9CA3AF'   # tertiary: domain, "/mo"
GLASS   = (10, 10, 16, 178)            # rgba(10,10,16,0.7)
BORDER  = hx(TEAL, 60)
CUT     = 12                            # signature 12px corner cut

F_HEAD = 'space-grotesk-700-latin.ttf'
F_MED  = 'space-grotesk-500-latin.ttf'
F_BODY = 'inter-400-latin.ttf'
F_SEMI = 'inter-600-latin.ttf'

def font(name, px):
    return ImageFont.truetype(os.path.join(FONTS, name), int(px * S))

# ---------------- background lift ----------------
def lift_bg(W2, H2):
    grad = Image.radial_gradient('L').resize((W2, H2), RESAMPLE)  # 0 centre -> 255 edge
    c0, c1 = hx(BG_LIFT), hx(BG)
    chans = []
    for ch in range(3):
        lut = [c0[ch] + (c1[ch] - c0[ch]) * i // 255 for i in range(256)]
        chans.append(grad.point(lut))
    return Image.merge('RGB', chans)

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

def wordmark(d, x, y):
    fs = font(F_HEAD, 32)
    r = 7 * S
    cy = y + int(32 * S * 0.62)
    d.polygon([(x, cy - r), (x + r, cy), (x, cy + r), (x - r, cy)], fill=hx(TEAL))
    tx = x + 24 * S
    tracked(d, (tx, y), 'NEXUM', fs, hx(TEXT))
    w = sum(d.textlength(c, font=fs) + 5 * S for c in 'NEXUM') - 5 * S
    tracked(d, (tx + w + 14 * S, y), 'HOSTING', fs, hx(TEAL))

def headline(d, x, y, lines):
    for text, size in lines:
        d.text((x, y), text, font=font(F_HEAD, size), fill=hx(TEXT))
        y += size * 1.12 * S
    return y

def subline(d, x, y, segments, size=30):
    f = font(F_SEMI, size)
    for text, color in segments:
        d.text((x, y), text, font=f, fill=hx(color) if isinstance(color, str) else color)
        x += d.textlength(text, font=f)

def chips(d, x, y, labels, size=28):
    f = font(F_SEMI, size)
    h, cut, pad = 56 * S, 6 * S, 24 * S
    for lb in labels:
        tw = d.textlength(lb, font=f)
        w = pad + 16 * S + 10 * S + tw + pad
        pts = [(x, y), (x + w - cut, y), (x + w, y + cut), (x + w, y + h), (x, y + h)]
        d.polygon(pts, fill=GLASS)
        d.line(pts + [pts[0]], fill=hx(TEAL, 80), width=2 * S, joint='curve')
        cy = y + h // 2
        r = 5 * S
        d.polygon([(x + pad, cy - r), (x + pad + r, cy), (x + pad, cy + r), (x + pad - r, cy)],
                  fill=hx(TEAL))
        d.text((x + pad + 26 * S, cy), lb, font=f, fill=hx(TEXT), anchor='lm')
        x += w + 20 * S

def watermark(d, x, y, size, alpha=26):
    d.text((x * S, y * S), '>_', font=font(F_HEAD, size), fill=hx(TEAL, alpha))

def domain(d, x, y, size=22):
    d.text((x, y), 'nexumhosting.net', font=font(F_SEMI, size), fill=hx(SUB2))

def draw_badge(d, x_right, y, text, size=20):
    f = font(F_SEMI, size)
    tr = 3 * S
    tw = sum(d.textlength(c, font=f) for c in text) + tr * (len(text) - 1)
    pad, h, cut = 20 * S, 44 * S, 6 * S
    w = pad * 2 + tw
    x0 = x_right - w
    pts = [(x0, y), (x0 + w - cut, y), (x0 + w, y + cut), (x0 + w, y + h), (x0, y + h)]
    d.polygon(pts, fill=GLASS)
    d.line(pts + [pts[0]], fill=hx(TEAL, 120), width=2 * S, joint='curve')
    d.text((x0 + pad, y + h // 2), text, font=f, fill=hx(TEAL), anchor='lm')

def make_window(crop_frac, content_w, title):
    """Terminal-style glass window frame containing the product screenshot."""
    shot = Image.open(SHOT).convert('RGB')
    W0, H0 = shot.size
    fx0, fy0, fx1, fy1 = crop_frac
    crop = shot.crop((int(fx0 * W0), int(fy0 * H0), int(fx1 * W0), int(fy1 * H0)))
    crop = crop.quantize(256, method=Image.MEDIANCUT).convert('RGB')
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
    for i, c in enumerate([TEAL, hx(TEAL, 120), PINK]):
        cx = pad + 18 * S + i * 22 * S
        r = 5 * S
        col = hx(c) if isinstance(c, str) else c
        d.ellipse([cx - r, tb // 2 - r, cx + r, tb // 2 + r], fill=col)
    d.text((pad + 18 * S + 3 * 22 * S + 10 * S, tb // 2), title,
           font=font(F_MED, 15), fill=hx(SUB2), anchor='lm')
    win.paste(content, (pad, tb))
    return win.rotate(-4, expand=True, resample=BICUBIC)

def paste_window(img, win, center):
    alpha = win.getchannel('A').point(lambda a: int(a * 0.45))
    sh = Image.new('RGBA', win.size, (0, 0, 0, 0))
    sh.putalpha(alpha)
    sh = sh.filter(ImageFilter.GaussianBlur(9 * S))
    cx, cy = center[0] * S + 10 * S, center[1] * S + 18 * S
    base = img.convert('RGBA')
    base.alpha_composite(sh, (int(cx - sh.width / 2), int(cy - sh.height / 2)))
    base.alpha_composite(win, (int(center[0] * S - win.width / 2),
                               int(center[1] * S - win.height / 2)))
    return base.convert('RGB')

def ghost_shot(img, gd):
    """Discreet right-side screenshot ghost with left fade — under the text layer."""
    x0, y0, x1, y1 = [v * S for v in gd['box']]
    w, h = x1 - x0, y1 - y0
    shot = Image.open(SHOT).convert('RGB')
    W0, H0 = shot.size
    fx0, fy0, fx1, fy1 = gd['crop']
    crop = shot.crop((int(fx0 * W0), int(fy0 * H0), int(fx1 * W0), int(fy1 * H0)))
    sc = max(w / crop.width, h / crop.height)
    crop = crop.resize((round(crop.width * sc), round(crop.height * sc)), RESAMPLE)
    l = (crop.width - w) // 2
    t = (crop.height - h) // 2
    crop = crop.crop((l, t, l + w, t + h)).quantize(256, method=Image.MEDIANCUT).convert('RGB')
    a = gd.get('alpha', 36)
    mask = Image.new('L', (w, h), 0)
    md = ImageDraw.Draw(mask)
    fade = int(w * 0.55)
    for xx in range(w):
        md.line([(xx, 0), (xx, h)], fill=a if xx >= fade else int(a * xx / fade))
    img.paste(crop.convert('RGBA'), (x0, y0), mask)
    return img

# ---------------- card specs (edit copy here) ----------------
def SPECS():
    return [
        dict(name='og-default', size=(1200, 630), margin=60,
             lines=[('Your own AI agent,', 76), ('ready in minutes', 76)], hy=196,
             sub=[('Hosted Agent Zero on your own subdomain', LEAD)], sy=424,
             glow=[(950, 130, 470, 70), (160, 560, 360, 40)],
             wm=(870, 396, 170), domain_y=524),
        dict(name='og-agent', size=(1200, 630), margin=60,
             lines=[('Meet your Agent', 72)], hy=142,
             sub=[('Real Linux 24/7 · vector memory · multimodal', LEAD)], sy=234,
             glow=[(1000, 170, 420, 60)],
             window=dict(crop=(0.0, 0.0, 0.62, 0.62), w=570,
                         title='agent-zero — nxm.nu', center=(1050, 500)),
             domain_y=524),
        dict(name='og-pricing', size=(1200, 630), margin=60,
             lines=[('Pick a subscription', 72)], hy=168,
             sub=[('From $16/month · ', LEAD), ('30% early bird', PINK),
                  (' · month to month', LEAD)], sy=262,
             chips=['Small', 'Medium', 'Large'], chip_y=356,
             glow=[(930, 140, 440, 60)],
             wm=(890, 412, 160), domain_y=524),
        dict(name='social-square', size=(1080, 1080), margin=80,
             lines=[('Your own', 116), ('AI agent', 116)], hy=336,
             wordmark_y=128,
             glow=[(560, 300, 520, 80)],
             wm=(690, 712, 210), domain_y=902, domain_s=28),
        dict(name='og-default-square', size=(1080, 1080), margin=80,
             lines=[('Your own', 96), ('AI agent,', 96), ('ready in minutes', 96)], hy=300,
             sub=[('Hosted Agent Zero on your own subdomain', LEAD)], sy=664, sub_s=34,
             glow=[(560, 300, 520, 80), (160, 900, 320, 45)],
             wm=(740, 740, 190), domain_y=908, domain_s=26),
        dict(name='og-default-no', size=(1200, 630), margin=60,
             lines=[('Din egen AI-agent,', 76), ('klar på minutter', 76)], hy=196,
             sub=[('Hosted Agent Zero på ditt eget subdomene', LEAD)], sy=424,
             glow=[(950, 130, 470, 70), (160, 560, 360, 40)],
             wm=(870, 396, 170), domain_y=524),
        dict(name='og-agent-no', size=(1200, 630), margin=60,
             lines=[('Møt agenten din', 72)], hy=142,
             sub=[('Ekte Linux 24/7 · vektorminne · multimodal', LEAD)], sy=234,
             glow=[(1000, 170, 420, 60)],
             window=dict(crop=(0.0, 0.0, 0.62, 0.62), w=570,
                         title='agent-zero — nxm.nu', center=(1050, 500)),
             domain_y=524),
        dict(name='og-pricing-no', size=(1200, 630), margin=60,
             lines=[('Velg et abonnement', 72)], hy=168,
             sub=[('Fra $16/mnd · ', LEAD), ('30% early bird', PINK),
                  (' · måned for måned', LEAD)], sy=262,
             chips=['Small', 'Medium', 'Large'], chip_y=356,
             glow=[(930, 140, 440, 60)],
             wm=(890, 412, 160), domain_y=524),
        # ---- plan cards (data verified against plan-catalog/plan-catalog.toml) ----
        dict(kind='plan', name='plan-small', size=(1200, 630), margin=60,
             plan='Small', price='$16', per='/mo', hy=168, price_y=300, chip_y=462,
             chips=['1.6 CPU max', '3200M RAM', '$10 agent credit'],
             glow=[(1000, 140, 430, 60), (150, 560, 340, 40)],
             ghost=dict(crop=(0.25, 0.0, 0.95, 0.72), box=(620, 90, 1140, 556), alpha=36)),
        dict(kind='plan', name='plan-medium', size=(1200, 630), margin=60,
             plan='Medium', price='$21', per='/mo', hy=168, price_y=300, chip_y=462,
             chips=['2 CPU max', '3500M RAM', '$15 agent credit'],
             glow=[(1000, 140, 430, 60), (150, 560, 340, 40)],
             ghost=dict(crop=(0.25, 0.0, 0.95, 0.72), box=(620, 90, 1140, 556), alpha=36)),
        dict(kind='plan', name='plan-large', size=(1200, 630), margin=60,
             plan='Large', price='$32', per='/mo', hy=168, price_y=300, chip_y=462,
             chips=['2.5 CPU max', '4500M RAM', '$25 agent credit'],
             glow=[(1000, 140, 430, 60), (150, 560, 340, 40)],
             ghost=dict(crop=(0.25, 0.0, 0.95, 0.72), box=(620, 90, 1140, 556), alpha=36)),
        dict(kind='plan', name='plan-professional', size=(1200, 630), margin=60,
             plan='Professional', hsize=72, hy=150, price_y=280, psize=96,
             price_prefix='from', price='$70', per='/mo',
             note='$70' + DASH + '$300/mo based on needs', note_y=390,
             chips=['Same as Large + priority', 'Custom domain'], chip_y=436,
             chips2=['Private network option', '24' + DASH + '48 h setup ($20 fee)'], chips2_y=502,
             badge='CUSTOM',
             glow=[(1000, 140, 500, 85), (150, 560, 340, 45)],
             ghost=dict(crop=(0.25, 0.0, 0.95, 0.72), box=(620, 90, 1140, 556), alpha=36)),
    ]

def render(spec):
    W, H = spec['size']
    W2, H2 = W * S, H * S
    img = lift_bg(W2, H2).convert('RGBA')

    # layer 1: grid, glows, glass card
    ov = Image.new('RGBA', (W2, H2), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    dot_grid(d, W2, H2)
    for gx, gy, gr, ga in spec['glow']:
        glow(d, gx, gy, gr, ga)
    m = spec['margin']
    glass_card(d, m * S, m * S, (W - m) * S, (H - m) * S)
    img = Image.alpha_composite(img, ov)

    # layer 2: ghosted screenshot (under text)
    if spec.get('ghost'):
        img = ghost_shot(img, spec['ghost'])

    # layer 3: text
    ov = Image.new('RGBA', (W2, H2), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    xt = (m + 40) * S
    wordmark(d, xt, spec.get('wordmark_y', 100) * S)
    if spec.get('kind') == 'plan':
        headline(d, xt, spec['hy'] * S, [(spec['plan'], spec.get('hsize', 72))])
        fp = font(F_HEAD, spec.get('psize', 110))
        fper = font(F_SEMI, 38)
        asc, _ = fp.getmetrics()
        by = spec['price_y'] * S + asc
        px0 = xt
        if spec.get('price_prefix'):
            fpre = font(F_SEMI, 36)
            d.text((px0, by), spec['price_prefix'], font=fpre, fill=hx(SUB2), anchor='ls')
            px0 += d.textlength(spec['price_prefix'], font=fpre) + 18 * S
        d.text((px0, by), spec['price'], font=fp, fill=hx(TEAL), anchor='ls')
        pw = d.textlength(spec['price'], font=fp)
        d.text((px0 + pw + 14 * S, by), spec['per'], font=fper, fill=hx(SUB2), anchor='ls')
        if spec.get('note'):
            d.text((xt, spec['note_y'] * S), spec['note'], font=font(F_SEMI, 26), fill=hx(SUB2))
        chips(d, xt, spec['chip_y'] * S, spec['chips'])
        if spec.get('chips2'):
            chips(d, xt, spec['chips2_y'] * S, spec['chips2'])
        if spec.get('badge'):
            draw_badge(d, (W - m - 40) * S, 84 * S, spec['badge'])
    else:
        headline(d, xt, spec['hy'] * S, spec['lines'])
        if spec.get('sub'):
            subline(d, xt, spec['sy'] * S, spec['sub'], size=spec.get('sub_s', 30))
        if spec.get('chips'):
            chips(d, xt, spec['chip_y'] * S, spec['chips'])
        if spec.get('wm'):
            wx, wy, ws = spec['wm']
            watermark(d, wx, wy, ws)
        if spec.get('domain_y'):
            domain(d, xt, spec['domain_y'] * S, size=spec.get('domain_s', 22))
    img = Image.alpha_composite(img, ov)

    # layer 4: terminal window (agent cards)
    if spec.get('window'):
        wd = spec['window']
        win = make_window(wd['crop'], wd['w'], wd['title'])
        img = paste_window(img.convert('RGB'), win, wd['center']).convert('RGBA')

    img = img.convert('RGB').resize((W, H), RESAMPLE)
    out = os.path.join(OUT, spec['name'] + '.png')
    img.save(out, 'PNG', optimize=True)
    print(f'{spec["name"] + ".png":22s} {W}x{H} {img.mode} {os.path.getsize(out) / 1024:.0f} KB')

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    print('screenshot:', Image.open(SHOT).size)
    for sp in SPECS():
        render(sp)
    print('done ->', OUT)
