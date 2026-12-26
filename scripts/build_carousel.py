#!/usr/bin/env python3
"""
Generate a 6-slide Persian Instagram carousel for MEHPASH30 (1080x1350, 4:5).

Design: full-bleed authentic field photography across the entire slide,
with a soft dark scrim + translucent frosted-glass panel so the Persian
headline, bullet list, branding and CTA sit ON TOP of the photo while the
photo remains visible everywhere (including through the panel).
"""
import os
import math
import re
import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageEnhance, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUTS = os.path.join(ROOT, 'inputs')
FONTS = os.path.join(ROOT, 'fonts')
OUT = os.path.join(ROOT, 'outputs')
READY = os.path.join(OUT, 'instagram_ready')
os.makedirs(READY, exist_ok=True)

W, H = 1080, 1350   # Instagram 4:5 portrait

FONT_FILES = {
    'black': 'Vazirmatn-Black.ttf',
    'extrabold': 'Vazirmatn-ExtraBold.ttf',
    'bold': 'Vazirmatn-Bold.ttf',
    'semibold': 'Vazirmatn-SemiBold.ttf',
    'medium': 'Vazirmatn-Medium.ttf',
    'regular': 'Vazirmatn-Regular.ttf',
}
_font_cache = {}
def font(weight, size):
    key = (weight, int(size))
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(os.path.join(FONTS, FONT_FILES[weight]), int(size))
    return _font_cache[key]

# High-contrast palette for text over photography
INK = (255, 255, 255)
MUTED = (226, 236, 228)
GREEN = (20, 104, 48)           # solid CTA pill
GREEN_BRIGHT = (138, 234, 112)  # lime solution highlight
LIME = (176, 242, 110)
ORANGE = (255, 162, 58)         # amber warning / saving highlight
ORANGE_DARK = (255, 185, 100)
WHITE = (255, 255, 255)

def shape(s):
    return get_display(arabic_reshaper.reshape(s))

def tokenize_dark(line):
    """Split a Persian line into (word, color, weight) tuples.
    Markup: {phrase|color_key|weight}; phrases may contain spaces.
    """
    tokens = []
    for raw in re.findall(r'\{[^{}]*\}|\S+', line):
        if raw.startswith('{') and raw.endswith('}'):
            parts = raw[1:-1].split('|')
            phrase = parts[0].strip()
            col = {'green': GREEN_BRIGHT, 'darkgreen': GREEN, 'orange': ORANGE,
                   'lime': LIME, 'ink': INK, 'muted': MUTED, 'white': WHITE}.get(
                       parts[1] if len(parts) > 1 else 'ink', INK)
            wt = parts[2] if len(parts) > 2 else 'black'
        else:
            phrase, col, wt = raw, INK, 'black'
        for w in phrase.split(' '):
            if w:
                tokens.append((w, col, wt))
    return tokens

def visual_tokens(line):
    """Return display tokens in visual LEFT-to-RIGHT order with per-word styling."""
    logical = tokenize_dark(line)
    words = [t[0] for t in logical]
    vis = shape(' '.join(words)).split(' ')
    if len(vis) == len(logical):
        reversed_logical = list(reversed(logical))
        if all(shape(rl[0]) == v for rl, v in zip(reversed_logical, vis)):
            return [(v, rl[1], rl[2]) for v, rl in zip(vis, reversed_logical)]
    lookup = {shape(w): (c, wt) for w, c, wt in logical}
    return [(v, *lookup.get(v, (INK, 'black'))) for v in vis]

def measure_line(vtoks, size, base_weight='black', space_factor=0.30):
    total = 0.0
    for v, c, wt in vtoks:
        total += font(wt or base_weight, size).getlength(v)
    return total + space_factor * size * max(0, len(vtoks) - 1)

def draw_rich_line(draw, line, x, y, size, align='right', max_width=None,
                   base_weight='black', min_size=22, space_factor=0.30):
    """Draw a Persian line with per-word colors/weights; auto-fit to max_width."""
    vtoks = visual_tokens(line)
    if max_width:
        while size > min_size and measure_line(vtoks, size, base_weight, space_factor) > max_width:
            size -= 1
    width = measure_line(vtoks, size, base_weight, space_factor)
    cx = x - width / 2 if align == 'center' else (x - width if align == 'right' else x)
    space = space_factor * size
    for v, c, wt in vtoks:
        f = font(wt or base_weight, size)
        draw_shadow_text(draw, (cx, y), v, f, c)
        cx += f.getlength(v) + space
    return {'size': size, 'width': width, 'height': size * 1.35}

def round_rect(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

# ---------------------------------------------------------------------------
# Full-bleed photo background + scrim + frosted panel
# ---------------------------------------------------------------------------

def cover_photo(filename, focus=(0.5, 0.5), enhance=(1.08, 1.06, 0.94)):
    im = ImageOps.exif_transpose(Image.open(os.path.join(INPUTS, filename))).convert('RGB')
    sat, con, bri = enhance
    im = ImageEnhance.Color(im).enhance(sat)
    im = ImageEnhance.Contrast(im).enhance(con)
    im = ImageEnhance.Brightness(im).enhance(bri)
    iw, ih = im.size
    scale = max(W / iw, H / ih)
    nw, nh = int(math.ceil(iw * scale)), int(math.ceil(ih * scale))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    if scale > 1.3:
        im = im.filter(ImageFilter.UnsharpMask(radius=1.1, percent=85, threshold=3))
    left = int((nw - W) * focus[0])
    top = int((nh - H) * focus[1])
    return im.crop((left, top, left + W, top + H))

def apply_scrim(canvas):
    """Subtle vertical dark-green scrim so white text is legible while photo stays vivid."""
    scrim = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sp = scrim.load()
    stops = [
        (0.00, (8, 24, 14, 196)),
        (0.18, (8, 24, 14, 150)),
        (0.48, (8, 24, 14, 96)),
        (0.72, (8, 24, 14, 48)),
        (0.88, (8, 24, 14, 78)),
        (1.00, (8, 24, 14, 152)),
    ]
    for y in range(H):
        t = y / (H - 1)
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                u = (t - p0) / max(1e-6, p1 - p0)
                col = tuple(int(c0[k] + (c1[k] - c0[k]) * u) for k in range(4))
                break
        else:
            col = stops[-1][1]
        for x in range(W):
            sp[x, y] = col
    return Image.alpha_composite(canvas, scrim)

def frosted_panel(canvas, box, tint=(10, 30, 18, 58), blur=11, radius=30):
    """Translucent backdrop-blurred glass card: photo remains clearly visible through it."""
    x0, y0, x1, y1 = box
    pad = blur * 2
    rx0, ry0 = max(0, x0 - pad), max(0, y0 - pad)
    rx1, ry1 = min(W, x1 + pad), min(H, y1 + pad)
    region = canvas.crop((rx0, ry0, rx1, ry1)).convert('RGBA')
    blurred = region.filter(ImageFilter.GaussianBlur(blur))
    # tint overlay
    tint_img = Image.new('RGBA', blurred.size, tint)
    blurred = Image.alpha_composite(blurred, tint_img)
    # rounded mask for the panel area inside the region
    mask = Image.new('L', blurred.size, 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle((x0 - rx0, y0 - ry0, x1 - rx0, y1 - ry0), radius=radius, fill=255)
    blurred.putalpha(mask)
    canvas.alpha_composite(blurred, (rx0, ry0))
    # fine luminous border
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle(box, radius=radius, outline=(255, 255, 255, 70), width=2)
    return canvas


def draw_shadow_text(d, pos, text, fnt, fill):
    d.text((pos[0] + 1, pos[1] + 2), text, font=fnt, fill=(0, 0, 0, 115))
    d.text(pos, text, font=fnt, fill=fill)

def draw_logo(canvas, size=132, x=None, y=46):
    logo = Image.open(os.path.join(INPUTS, '1798134837734.png')).convert('RGBA')
    logo = logo.crop(logo.getbbox()).resize((size, size), Image.Resampling.LANCZOS)
    if x is None:
        x = W - 54 - size
    # subtle white halo + drop shadow so the circular logo stands out on any photo
    halo = Image.new('RGBA', (size + 32, size + 32), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse((12, 12, size + 20, size + 20), fill=(0, 0, 0, 125))
    halo = halo.filter(ImageFilter.GaussianBlur(9))
    canvas.alpha_composite(halo, (x - 16, y - 12))
    canvas.alpha_composite(logo, (x, y))
    return x, y, size

def draw_brand_bar(canvas):
    d = ImageDraw.Draw(canvas)
    lx, ly, ls = draw_logo(canvas, size=132, y=46)
    right_edge = lx - 22
    draw_rich_line(d, '{مهپاش|white|black} {۳۰|lime|black}',
                   right_edge, 58, 50, align='right', max_width=360)
    draw_rich_line(d, 'سمپاشی هوایی هوشمند',
                   right_edge, 120, 23, align='right', base_weight='semibold')
    pill_text = '۰۹۱۸۹۳۷۷۰۱۱  ·  ۰۹۳۸۷۳۹۳۵۵۰'
    pf = font('bold', 18)
    tw = pf.getlength(shape(pill_text))
    pw, ph = tw + 34, 34
    px, py = right_edge - pw, 160
    round_rect(d, (px, py, px + pw, py + ph), 17, GREEN, outline=(138, 234, 112, 150), width=1)
    d.text((px + 17, py + 5), shape(pill_text), font=pf, fill=WHITE)

    # frosted promise badge top-left
    bx, by, bw, bh = 52, 60, 248, 74
    round_rect(d, (bx, by, bx + bw, by + bh), 18, (12, 32, 20, 118),
               outline=(255, 255, 255, 78), width=2)
    d.ellipse((bx + bw - 42, by + 16, bx + bw - 12, by + 46), fill=GREEN_BRIGHT)
    d.line([(bx + bw - 35, by + 31), (bx + bw - 30, by + 36), (bx + bw - 20, by + 25)],
           fill=(14, 48, 24), width=3, joint='curve')
    draw_rich_line(d, 'پوشش یکنواخت', bx + bw - 54, by + 11, 20,
                   align='right', max_width=bw - 66, base_weight='bold')
    draw_rich_line(d, 'بدون آسیب به گیاه', bx + bw - 54, by + 39, 17,
                   align='right', max_width=bw - 66, base_weight='medium')

def draw_eyebrow(d, text, y):
    f = font('bold', 25)
    s = shape(text)
    w = f.getlength(s)
    x = (W - w) / 2
    round_rect(d, (x - 52, y + 12, x - 18, y + 17), 3, ORANGE)
    round_rect(d, (x + w + 18, y + 12, x + w + 52, y + 17), 3, ORANGE)
    d.text((x, y), s, font=f, fill=ORANGE_DARK)

def draw_divider(d, y, x_right=W - 100, x_left=100):
    round_rect(d, (x_left, y, x_right, y + 3), 2, ORANGE)

def draw_bullets(d, lines, start_y, x_right=W - 100, x_left=100,
                 size=31, gap=15, line_gap=6, bullet_color=ORANGE):
    """Correct RTL bullet list: display tokens (visual LTR) drawn left-to-right,
    right-aligned against the dash marker."""
    y = start_y
    marker = '–'
    mf = font('black', size + 6)
    avail = x_right - x_left - 52
    sp = 0.30 * size
    for raw in lines:
        vtoks = visual_tokens(raw)
        wrapped = []
        cur, cur_w = [], 0
        for tok in reversed(vtoks):          # logical RTL order for wrapping
            tw = font(tok[2] or 'bold', size).getlength(tok[0])
            if cur and cur_w + sp + tw > avail:
                wrapped.append(list(reversed(cur)))
                cur, cur_w = [tok], tw
            else:
                cur_w += (sp if cur else 0) + tw
                cur.append(tok)
        if cur:
            wrapped.append(list(reversed(cur)))
        for idx, wtoks in enumerate(wrapped):
            if idx == 0:
                d.text((x_right - mf.getlength(marker), y - 4), marker, font=mf, fill=bullet_color)
            widths = [font(t[2] if t[2] and t[2] != 'black' else 'bold', size).getlength(t[0])
                      for t in wtoks]
            total_w = sum(widths) + sp * max(0, len(wtoks) - 1)
            cursor = (x_right - 46) - total_w
            for (v, c, wt), tw in zip(wtoks, widths):
                draw_shadow_text(d, (cursor, y), v, font(wt if wt and wt != 'black' else 'bold', size), c)
                cursor += tw + sp
            y += size + line_gap
        y += gap
    return y

def base_canvas(filename, focus=(0.5, 0.5), enhance=(1.08, 1.06, 0.94)):
    photo = cover_photo(filename, focus, enhance)
    canvas = photo.convert('RGBA')
    canvas = apply_scrim(canvas)
    draw_brand_bar(canvas)
    return canvas

def add_footer(d, slide_num):
    tag = 'مهپاش۳۰  ·  سمپاشی هوایی دقیق'
    f = font('bold', 19)
    d.text((52, H - 54), shape(tag), font=f, fill=(255, 255, 255, 235))
    label = f'{slide_num} / ۶'
    f = font('extrabold', 22)
    s = shape(label)
    tw = f.getlength(s)
    bw, bh = tw + 36, 42
    bx, by = W - 52 - bw, H - 62
    round_rect(d, (bx, by, bx + bw, by + bh), 21, ORANGE)
    d.text((bx + 18, by + 7), s, font=f, fill=WHITE)

def save_slide(canvas, n):
    rgb = canvas.convert('RGB')
    rgb.save(os.path.join(OUT, f'slide_{n}.png'), optimize=True)
    rgb.save(os.path.join(READY, f'mehpash30_slide_{n}.jpg'), quality=95, subsampling=0, optimize=True)

# ---------------------------------------------------------------------------
# 6 slides — same verified Persian copy, full-bleed photo treatment
# ---------------------------------------------------------------------------

def slide_1():
    c = base_canvas('photo_10_2026-12-24_10-19-22.jpg', focus=(0.5, 0.0),
                    enhance=(1.08, 1.05, 0.90))
    frosted_panel(c, (64, 224, 1016, 516))
    d = ImageDraw.Draw(c)
    draw_eyebrow(d, 'سمپاشی هوایی دقیق', y=242)
    draw_rich_line(d, 'چطور سمپاشی کنیم', W / 2, 284, 72, align='center', max_width=880)
    draw_rich_line(d, '{نه جا بماند،|green|black} {نه بسوزد؟|orange|black}',
                   W / 2, 374, 70, align='center', max_width=880)
    draw_rich_line(d, 'پوشش یکنواخت با پهپاد؛ بدون دوباره‌پاشی و بدون آسیب به گیاه',
                   W / 2, 466, 24, align='center', max_width=840, base_weight='semibold')
    add_footer(d, 1)
    save_slide(c, 1)

def slide_2():
    c = base_canvas('photo_13_2026-12-24_10-19-22.jpg', focus=(0.5, 0.48),
                    enhance=(1.08, 1.08, 0.92))
    frosted_panel(c, (64, 246, 1016, 700))
    d = ImageDraw.Draw(c)
    draw_eyebrow(d, 'مشکل سمپاشی معمولی', y=272)
    draw_rich_line(d, 'چرا گاهی {محصول خراب می‌شود؟|orange|black}',
                   W / 2, 322, 60, align='center', max_width=880)
    draw_divider(d, 414)
    draw_bullets(d, [
        '{پاشش بیش‌ازحد|orange|black}: سوختگی برگ و آسیب به گیاه',
        '{جاافتادگی ردیف‌ها|green|black}: باقی ماندن آفت و دوباره‌پاشی',
        'تردد تراکتور: {لهیدگی تا ۲۰٪|orange|black} از محصول',
    ], start_y=446, size=31, gap=20)
    add_footer(d, 2)
    save_slide(c, 2)

def slide_3():
    c = base_canvas('photo_4_2026-12-24_10-19-22.jpg', focus=(0.5, 0.5),
                    enhance=(1.10, 1.12, 0.92))
    frosted_panel(c, (64, 606, 1016, 1084))
    d = ImageDraw.Draw(c)
    draw_eyebrow(d, 'راه‌حل پهپاد مهپاش۳۰', y=630)
    draw_rich_line(d, 'پهپاد چطور جلوی', W / 2, 676, 56, align='center', max_width=880)
    draw_rich_line(d, '{دوباره‌پاشی|green|black} را می‌گیرد؟',
                   W / 2, 742, 56, align='center', max_width=880)
    draw_divider(d, 828)
    draw_bullets(d, [
        'نقشه‌برداری و {مسیر خودکار|green|black} با GPS',
        'فاصله ثابت نازل‌ها: {پوشش یکنواخت|orange|black} بدون همپوشانی',
        '{ذخیره نقطه توقف|green|black}: ادامه دقیق کار پس از پر کردن مخزن',
        'هماهنگی {دبی پاشش|orange|black} با سرعت، مخصوصاً در لبه‌های زمین',
    ], start_y=856, size=28, gap=13, line_gap=5)
    add_footer(d, 3)
    save_slide(c, 3)

def slide_4():
    c = base_canvas('photo_8_2026-12-24_10-19-22.jpg', focus=(0.5, 0.48),
                    enhance=(1.06, 1.05, 0.90))
    frosted_panel(c, (64, 232, 1016, 728))
    d = ImageDraw.Draw(c)
    draw_eyebrow(d, 'فواید سمپاشی هوایی', y=258)
    draw_rich_line(d, '{سم کمتر|orange|black}، {محصول سالم‌تر|green|black}',
                   W / 2, 312, 66, align='center', max_width=880)
    draw_divider(d, 412)
    draw_bullets(d, [
        'کاهش {۳۰ تا ۴۰٪|orange|black} مصرف سم بدون افت اثربخشی',
        'تا {۹۰٪ صرفه‌جویی|green|black} در آب؛ حدود ۱۰ لیتر در هر هکتار',
        'قطرات ریز (ULV) و جریان ملخ‌ها: پوشش حتی {زیر برگ|orange|black}',
        'بدون ورود دستگاه به مزرعه: {بدون لهیدگی|green|black} و خاک سالم‌تر',
    ], start_y=444, size=29, gap=13, line_gap=5)
    add_footer(d, 4)
    save_slide(c, 4)

def slide_5():
    c = base_canvas('photo_9_2026-12-24_10-19-22.jpg', focus=(0.5, 0.66),
                    enhance=(1.08, 1.08, 0.92))
    frosted_panel(c, (64, 232, 1016, 720))
    d = ImageDraw.Draw(c)
    draw_eyebrow(d, 'پیش از پرواز', y=258)
    draw_rich_line(d, '{نکته طلایی سمپاشی:|orange|black}',
                   W / 2, 308, 66, align='center', max_width=880)
    draw_divider(d, 406)
    draw_rich_line(d, 'دستگاه دقیق، زمان و تنظیم درست هم می‌خواهد:',
                   W / 2, 432, 29, align='center', max_width=840, base_weight='semibold')
    draw_bullets(d, [
        '{زمان|orange|black}: ۵ تا ۷ صبح یا ۱۸ تا ۲۰ عصر، باد ملایم و بدون شبنم',
        '{تنظیم|green|black}: کالیبراسیون نازل‌ها و دبی متناسب با ارتفاع و سرعت',
        '{سم مناسب|orange|black}: سازگار با ریزپاشی (ULV) و با دوز توصیه‌شده',
    ], start_y=496, size=28, gap=14, line_gap=5)
    add_footer(d, 5)
    save_slide(c, 5)

def slide_6():
    c = base_canvas('photo_3_2026-12-24_10-19-22.jpg', focus=(0.5, 0.5),
                    enhance=(1.08, 1.06, 0.90))
    frosted_panel(c, (64, 236, 1016, 686))
    d = ImageDraw.Draw(c)
    draw_eyebrow(d, 'مهپاش۳۰ · خدمات سمپاشی پهپادی', y=262)
    draw_rich_line(d, 'مزرعه {سالم|green|black}،', W / 2, 314, 76, align='center', max_width=880)
    draw_rich_line(d, 'برداشت {مطمئن|orange|black}', W / 2, 410, 76, align='center', max_width=880)
    cta = 'برای نقشه‌برداری و رزرو سمپاشی تماس بگیرید'
    cf = font('bold', 24)
    s = shape(cta)
    pw = cf.getlength(s) + 64
    px, py = (W - pw) / 2, 528
    round_rect(d, (px, py, px + pw, py + 54), 27, GREEN, outline=(138, 234, 112, 180), width=2)
    d.text((px + 32, py + 12), s, font=cf, fill=WHITE)
    draw_rich_line(d, '۰۹۱۸۹۳۷۷۰۱۱  |  ۰۹۳۸۷۳۹۳۵۵۰',
                   W / 2, 602, 32, align='center', max_width=880, base_weight='extrabold')
    add_footer(d, 6)
    save_slide(c, 6)

def make_overview():
    slides = [Image.open(os.path.join(OUT, f'slide_{i}.png')).convert('RGB') for i in range(1, 7)]
    tw, th = 330, 412
    pad, gap, head = 34, 26, 92
    ow = pad * 2 + tw * 3 + gap * 2
    oh = head + pad + th * 2 + gap + pad
    sheet = Image.new('RGB', (ow, oh), (20, 30, 24))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 24), shape('مهپاش۳۰  ·  کاروسل سمپاشی هوایی دقیق'),
           font=font('bold', 30), fill=(255, 255, 255))
    for i, s in enumerate(slides):
        thumb = s.resize((tw, th), Image.Resampling.LANCZOS)
        x = pad + (i % 3) * (tw + gap)
        y = head + (i // 3) * (th + gap)
        sheet.paste(thumb, (x, y))
    sheet.save(os.path.join(OUT, 'preview_carousel.png'), optimize=True)

if __name__ == '__main__':
    slide_1(); slide_2(); slide_3(); slide_4(); slide_5(); slide_6()
    make_overview()
    print('Done: 6 full-bleed slides (1080x1350) + overview in', OUT)
