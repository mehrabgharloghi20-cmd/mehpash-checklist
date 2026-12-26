#!/usr/bin/env python3
"""Two 1080x1920 (9:16) Instagram Stories for MEHPASH30:
alfalfa weed control (volunteer wheat) by drone spraying.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_carousel as B
from PIL import Image, ImageDraw

B.W, B.H = 1080, 1920
W, H = B.W, B.H
OUT = B.OUT
READY = B.READY
B.font = B.font

def story_base(filename, focus=(0.5, 0.5), enhance=(1.08, 1.06, 0.94)):
    return B.base_canvas(filename, focus, enhance)

def story_footer(canvas, note):
    d = ImageDraw.Draw(canvas)
    f = B.font('medium', 22)
    txt = B.shape(note)
    tw = f.getlength(txt)
    pw = min(W - 96, tw + 56)
    px = (W - pw) / 2
    B.round_rect(d, (px, 1628, px + pw, 1684), 28, (10, 28, 18, 110),
                 outline=(255, 255, 255, 62), width=1)
    d.text(((W - tw) / 2, 1643), txt, font=f, fill=(236, 244, 238, 235))
    tag = 'مهپاش۳۰  ·  سمپاشی هوایی دقیق'
    tf = B.font('semibold', 20)
    d.text(((W - tf.getlength(B.shape(tag))) / 2, H - 64), B.shape(tag),
           font=tf, fill=(255, 255, 255, 220))

def save(canvas, n):
    rgb = canvas.convert('RGB')
    rgb.save(os.path.join(OUT, f'story_{n}.png'), optimize=True)
    rgb.save(os.path.join(READY, f'mehpash30_story_{n}.jpg'),
             quality=95, subsampling=0, optimize=True)

def story_1():
    # Close-up: alfalfa with uniformly yellowed, dead volunteer wheat weeds
    c = story_base('IMG_20260317_175738.jpg', focus=(0.5, 0.5),
                   enhance=(1.06, 1.04, 0.94))
    B.frosted_panel(c, (64, 300, 1016, 1020))
    d = ImageDraw.Draw(c)
    B.draw_eyebrow(d, 'بررسی میدانی · علف‌کشی مزرعهٔ یونجه', y=330)
    B.draw_rich_line(d, 'تأثیر و نتیجهٔ {علف‌کشی|green|black}',
                     W / 2, 392, 64, align='center', max_width=880)
    B.draw_rich_line(d, 'در مزرعهٔ یونجه {با پهپاد|orange|black}',
                     W / 2, 482, 60, align='center', max_width=880)
    B.draw_divider(d, 582)
    B.draw_bullets(d, [
        'گندم‌های {خودرو (هرز)|orange|black} یکدست زرد و خشک شدند',
        '{پوشش سبز یونجه|green|black} حفظ شد و آسیب سطحی دیده نشد',
        'نبود لکه‌های سوختگی و جاافتادگی در سطح پاشش',
    ], start_y=620, size=28, gap=18, line_gap=6)
    story_footer(c, 'پاشش یکنواخت: فاصلهٔ ثابت نازل‌ها، دبی تنظیم‌شده، ارتفاع کنترل‌شده')
    save(c, 1)

def story_2():
    # Wide field shot: drone clearly visible above the panel near the horizon
    c = story_base('IMG_20260317_180239.jpg', focus=(0.5, 0.5),
                   enhance=(1.06, 1.04, 0.94))
    B.frosted_panel(c, (64, 620, 1016, 1310))
    d = ImageDraw.Draw(c)
    B.draw_eyebrow(d, 'عملیات میدانی · پهپاد محلول‌پاش', y=650)
    B.draw_rich_line(d, 'اجرای {یکنواخت|green|black} علف‌کشی',
                     W / 2, 712, 64, align='center', max_width=880)
    B.draw_rich_line(d, 'با پهپاد در مزرعهٔ {یونجه|orange|black}',
                     W / 2, 802, 60, align='center', max_width=880)
    B.draw_divider(d, 902)
    B.draw_bullets(d, [
        'مسیر پرواز {ازپیش‌تعیین‌شده|green|black} با GPS؛ بدون همپوشانی یا جاافتادگی',
        'تنظیم ارتفاع و دبی پاشش متناسب با شرایط مزرعه',
        '{بدون تماس دستگاه با گیاه|orange|black}: جلوگیری از لهیدگی و فشردگی خاک',
    ], start_y=940, size=28, gap=18, line_gap=6)
    story_footer(c, 'دقت مسیر و تکرارپذیری پوشش، مبنای عملکرد پهپاد در محلول‌پاشی است')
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
    print('Done: 2 stories (1080x1920) + preview in', OUT)
