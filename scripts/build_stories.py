#!/usr/bin/env python3
"""Two photo-first, annotated 1080x1920 Instagram Stories for MEHPASH30.

Story 1: news-style field report with pointer callouts marking the drying
         volunteer-wheat weeds and the healthy alfalfa in the close-up.
Story 2: technical annotations anchored to the drone, the uniformly yellowed
         weed zone and the healthy green alfalfa in the wide field shot.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_carousel as B
from PIL import Image, ImageDraw

B.W, B.H = 1080, 1920
W, H = B.W, B.H
OUT, READY = B.OUT, B.READY

def edge_point(box, target):
    """Point on the box border closest to the target (for a clean leader line)."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    tx, ty = target
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    # intersect ray from center toward target with box border
    scale = min(
        abs((x1 - cx) / dx) if dx else 1e9,
        abs((x0 - cx) / dx) if dx else 1e9,
        abs((y1 - cy) / dy) if dy else 1e9,
        abs((y0 - cy) / dy) if dy else 1e9,
    )
    return cx + dx * scale, cy + dy * scale

def callout(canvas, target, box, title, sub, accent=B.ORANGE):
    """Leader line + dot marker + frosted glass label anchored to a photo detail."""
    d = ImageDraw.Draw(canvas)
    ex, ey = edge_point(box, target)
    d.line([(ex, ey), target], fill=accent + (235,), width=3)
    tx, ty = target
    d.ellipse((tx - 15, ty - 15, tx + 15, ty + 15), outline=accent + (240,), width=3)
    d.ellipse((tx - 5, ty - 5, tx + 5, ty + 5), fill=accent + (255,))
    B.frosted_panel(canvas, box, tint=(10, 28, 18, 152), blur=7, radius=18)
    d = ImageDraw.Draw(canvas)
    bw = box[2] - box[0]
    B.draw_rich_line(d, title, box[2] - 18, box[1] + 9, 24,
                     align='right', max_width=bw - 36, base_weight='bold')
    B.draw_rich_line(d, sub, box[2] - 18, box[1] + 47, 18,
                     align='right', max_width=bw - 36, base_weight='medium')

def news_header(canvas, tag, date, headline):
    B.frosted_panel(canvas, (52, 218, 1028, 344), tint=(10, 28, 18, 132), blur=10, radius=22)
    d = ImageDraw.Draw(canvas)
    # editorial tag + date chip side by side at the top-right
    tf = B.font('bold', 19)
    ts = B.shape(tag)
    tw = tf.getlength(ts)
    tag_right = 1004
    tag_left = tag_right - tw - 28
    B.round_rect(d, (int(tag_left), 232, int(tag_right), 266), 14, B.GREEN)
    d.text((tag_right - tw - 14, 237), ts, font=tf, fill=B.WHITE)

    df = B.font('bold', 18)
    ds = B.shape(date)
    dw = df.getlength(ds)
    date_right = tag_left - 10
    date_left = date_right - dw - 26
    B.frosted_panel(canvas, (int(date_left), 232, int(date_right), 266),
                    tint=(255, 255, 255, 26), blur=4, radius=14)
    d = ImageDraw.Draw(canvas)
    d.text((date_right - dw - 13, 237), ds, font=df, fill=B.WHITE)

    B.draw_rich_line(d, headline, 1028 - 24, 278, 41,
                     align='right', max_width=940, base_weight='extrabold')

def bottom_note(canvas, text):
    d = ImageDraw.Draw(canvas)
    f = B.font('medium', 20)
    s = B.shape(text)
    sw = f.getlength(s)
    B.round_rect(d, ((W - sw) / 2 - 24, 1802, (W + sw) / 2 + 24, 1852), 24,
                 (10, 28, 18, 118), outline=(255, 255, 255, 60), width=1)
    d.text(((W - sw) / 2, 1812), s, font=f, fill=(238, 245, 239, 235))

def save(canvas, n):
    rgb = canvas.convert('RGB')
    rgb.save(os.path.join(OUT, f'story_{n}.png'), optimize=True)
    rgb.save(os.path.join(READY, f'mehpash30_story_{n}.jpg'),
             quality=95, subsampling=0, optimize=True)

def story_1():
    # Close-up: alfalfa + drying volunteer wheat. News-style, minimal text.
    c = B.base_canvas('IMG_20260317_175738.jpg', focus=(0.5, 0.5),
                      enhance=(1.05, 1.04, 0.96))
    news_header(c, 'گزارش میدانی', 'دی ماه ۱۴۰۵', 'تأثیر و نتیجهٔ عملکرد سمپاشی با پهپاد')

    # Mark drying / yellowed wheat weeds
    callout(c, (430, 705), (560, 560, 1016, 666),
            '{گندم خودرو|orange|black} در حال خشک شدن',
            'زردی تدریجی علف هرز پس از پاشش', B.ORANGE)
    callout(c, (650, 1295), (64, 1170, 508, 1276),
            '{علف هرز|orange|black} یکدست زرد و خشک‌شده',
            'پوشش یکنواخت محلول روی گندم‌های هرز', B.ORANGE)

    # Mark healthy alfalfa
    callout(c, (220, 1580), (330, 1580, 800, 1686),
            '{یونجه|green|black} سالم و سبز',
            'بدون آسیب سطحی یا سوختگی برگ', B.GREEN_BRIGHT)

    bottom_note(c, 'مزرعهٔ یونجه · کنترل گندم خودرو با پهپاد')
    save(c, 1)

def story_2():
    # Wide field: drone visible near horizon; technical callouts on photo zones.
    c = B.base_canvas('IMG_20260317_180239.jpg', focus=(0.5, 0.5),
                      enhance=(1.05, 1.04, 0.96))
    news_header(c, 'گزارش فنی', 'دی ماه ۱۴۰۵', 'اجرای یکنواخت محلول‌پاشی با پهپاد در یونجه')

    # Drone + flight path
    callout(c, (410, 452), (470, 478, 1016, 586),
            '{پهپاد محلول‌پاش|green|black} در مسیر پرواز',
            'مسیر ازپیش‌تعیین‌شده با GPS و ارتفاع کنترل‌شده', B.GREEN_BRIGHT)

    # Uniformly yellowed weed band
    callout(c, (860, 790), (64, 640, 520, 748),
            '{زردی یکدست|orange|black} علف‌های هرز',
            'دبی تنظیم‌شده، بدون جاافتادگی یا دوباره‌پاشی', B.ORANGE)

    # Healthy green alfalfa in foreground
    callout(c, (260, 1420), (400, 1320, 1016, 1428),
            '{پوشش سبز یونجه|green|black} حفظ شد',
            'بدون تماس دستگاه با گیاه؛ بدون لهیدگی و فشردگی خاک', B.GREEN_BRIGHT)

    bottom_note(c, 'دقت مسیر و تکرارپذیری پوشش، مبنای عملکرد پهپاد است')
    save(c, 2)

def make_preview():
    s1 = Image.open(os.path.join(OUT, 'story_1.png')).convert('RGB').resize((360, 640), Image.Resampling.LANCZOS)
    s2 = Image.open(os.path.join(OUT, 'story_2.png')).convert('RGB').resize((360, 640), Image.Resampling.LANCZOS)
    sheet = Image.new('RGB', (360 * 2 + 90, 640 + 140), (20, 30, 24))
    d = ImageDraw.Draw(sheet)
    d.text((30, 26), B.shape('مهپاش۳۰  ·  استوری علف‌کشی یونجه با پهپاد'),
           font=B.font('bold', 28), fill=(255, 255, 255))
    sheet.paste(s1, (30, 100))
    sheet.paste(s2, (420, 100))
    sheet.save(os.path.join(OUT, 'preview_stories.png'), optimize=True)

if __name__ == '__main__':
    story_1(); story_2(); make_preview()
    print('Done: 2 annotated stories (1080x1920) + preview in', OUT)
