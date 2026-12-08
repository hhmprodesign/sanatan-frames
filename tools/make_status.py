"""Generates the status images for sanatan-frames.

Run:  python3 tools/make_status.py <mantras repo> <output dir> [ids...]
Writes <out>/status/<category>/<id>.jpg and <out>/frames.json.
With ids, only those designs are drawn (for quick previews).

Backgrounds are in tools/backgrounds/ (AI-made, no text, no deity). Deity
images come from the mantras app (assets/images/*.webp). All text is drawn
here, so the Hindi is always spelled right. Needs Pillow built with raqm
(for Devanagari shaping).
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = sys.argv[1] if len(sys.argv) > 1 else '/home/user/mantras'
OUT = sys.argv[2] if len(sys.argv) > 2 else './out'
ONLY = set(sys.argv[3:])
BASE_URL = 'https://raw.githubusercontent.com/hhmprodesign/sanatan-frames/main/'

W, H = 1080, 1920
# Fonts and deity images: copies in tools/assets (so the daily job needs
# only this repo), else the mantras app repo.
ASSETS = os.path.join(HERE, 'assets')
if os.path.isdir(os.path.join(ASSETS, 'fonts')):
    FONTS = os.path.join(ASSETS, 'fonts')
    IMAGES = os.path.join(ASSETS, 'deities')
else:
    FONTS = os.path.join(REPO, 'fonts')
    IMAGES = os.path.join(REPO, 'assets/images')
BACKGROUNDS = os.path.join(HERE, 'backgrounds')

GOLD = (246, 200, 107)
GOLD_LIGHT = (255, 232, 176)
CREAM = (255, 248, 234)
MAROON = (90, 5, 9)
STROKE = (70, 8, 4)


def font(name, size):
    path = {
        'tiro': 'TiroDevanagariHindi-Regular.ttf',
        'mukta': 'Mukta-SemiBold.ttf',
        'muktab': 'Mukta-Bold.ttf',
    }[name]
    return ImageFont.truetype(os.path.join(FONTS, path), size,
                              layout_engine=ImageFont.Layout.RAQM)


def fit(name, s, max_w, start, low=34):
    size = start
    while size > low and font(name, size).getlength(s) > max_w:
        size -= 2
    return font(name, size)


def background(name):
    im = Image.open(os.path.join(BACKGROUNDS, name + '.webp')).convert('RGB')
    im = im.resize((W, H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    return im.convert('RGBA')


def shade(img, y0, y1, a0, a1, color=(30, 4, 0)):
    """A vertical dark gradient so text reads on bright skies."""
    layer = Image.new('RGBA', (1, H), (0, 0, 0, 0))
    for y in range(max(0, y0), min(H, y1)):
        t = (y - y0) / max(1, (y1 - y0))
        layer.putpixel((0, y), color + (int(a0 + (a1 - a0) * t),))
    img.alpha_composite(layer.resize((W, H)))


def glow(img, cx, cy, r, color, strength=170):
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse((cx - r, cy - r, cx + r, cy + r),
                                  fill=color + (strength,))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(r * 0.45)))


def text(img, xy, s, f, fill=GOLD_LIGHT, anchor='mm', stroke=3,
         shadow=True):
    if shadow:
        layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).text((xy[0] + 3, xy[1] + 6), s, font=f,
                                   fill=(20, 0, 0, 190), anchor=anchor,
                                   stroke_width=stroke + 2,
                                   stroke_fill=(20, 0, 0, 190))
        img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(img).text(xy, s, font=f, fill=fill + (255,), anchor=anchor,
                             stroke_width=stroke, stroke_fill=STROKE + (255,))


def deity(img, name, cx, bottom, max_w, max_h, halo=True):
    im = Image.open(os.path.join(IMAGES, name)).convert('RGBA')
    k = min(max_w / im.width, max_h / im.height)
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    x, y = cx - im.width // 2, bottom - im.height
    if halo:
        glow(img, cx, y + im.height * 0.42, int(max(im.width, im.height) * 0.55),
             (255, 236, 180), 150)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    blk = Image.new('RGBA', im.size, (40, 10, 0, 255))
    blk.putalpha(im.split()[3].point(lambda v: v * 0.55))
    sh.paste(blk, (x + 6, y + 18), blk)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    img.alpha_composite(im, (x, y))
    return y


def panel(img, box, radius=36, alpha=185):
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle(box, radius, fill=MAROON + (alpha,),
                        outline=GOLD + (255,), width=4)
    x0, y0, x1, y1 = box
    d.rounded_rectangle((x0 + 12, y0 + 12, x1 - 12, y1 - 12), radius - 10,
                        outline=GOLD + (120,), width=2)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0 + 6, y0 + 14, x1 + 6, y1 + 14),
                                         radius, fill=(0, 0, 0, 110))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    img.alpha_composite(layer)


def ribbon(img, cy, s, f):
    w = int(f.getlength(s)) + 110
    x0, x1, h = (W - w) // 2, (W + w) // 2, 96
    d = ImageDraw.Draw(img)
    dark = (60, 2, 4, 255)
    d.polygon([(x0 - 44, cy - h // 2), (x0 - 4, cy), (x0 - 44, cy + h // 2),
               (x0 + 10, cy + h // 2), (x0 + 10, cy - h // 2)], fill=dark)
    d.polygon([(x1 + 44, cy - h // 2), (x1 + 4, cy), (x1 + 44, cy + h // 2),
               (x1 - 10, cy + h // 2), (x1 - 10, cy - h // 2)], fill=dark)
    d.rounded_rectangle((x0, cy - h // 2, x1, cy + h // 2), 16,
                        fill=(128, 14, 16, 255), outline=GOLD + (255,), width=3)
    text(img, (W // 2, cy + 2), s, f, fill=GOLD_LIGHT, stroke=0, shadow=False)


def divider(img, cy, half=200):
    d = ImageDraw.Draw(img)
    c = W // 2
    d.line([(c - half, cy), (c - 26, cy)], fill=GOLD + (230,), width=3)
    d.line([(c + 26, cy), (c + half, cy)], fill=GOLD + (230,), width=3)
    d.polygon([(c, cy - 12), (c + 12, cy), (c, cy + 12), (c - 12, cy)],
              fill=GOLD + (255,))


def photo_ring(img, cx, cy, r):
    """The ring where the app puts the user's photo. Without a photo it
    shows a faint Om, so a share without a photo still looks finished."""
    glow(img, cx, cy, r + 40, (255, 226, 160), 150)
    d = ImageDraw.Draw(img)
    d.ellipse((cx - r - 20, cy - r - 20, cx + r + 20, cy + r + 20),
              outline=GOLD + (170,), width=3)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(110, 16, 10, 235),
              outline=GOLD + (255,), width=10)
    om = font('tiro', int(r * 1.25))
    d.text((cx, cy + r * 0.12), 'ॐ', font=om, fill=GOLD + (120,), anchor='mm')
    # Small dots around the ring, like a mala.
    import math
    for i in range(36):
        a = 2 * math.pi * i / 36
        x, y = cx + (r + 34) * math.cos(a), cy + (r + 34) * math.sin(a)
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=GOLD + (230,))
    return {'x': round(cx / W, 4), 'y': round(cy / H, 4),
            'size': round(2 * r / W, 4), 'shape': 'circle'}


def lines_block(img, lines, f, cy, lh, fill=CREAM, stroke=2, cx=W // 2):
    y = cy - (len(lines) - 1) * lh / 2
    for ln in lines:
        text(img, (cx, int(y)), ln, f, fill=fill, stroke=stroke)
        y += lh


def fit_all(name, parts, max_w, start, low=40):
    """One font size at which every part fits on its own line."""
    size = start
    while size > low and any(font(name, size).getlength(p) > max_w
                             for p in parts):
        size -= 2
    return font(name, size)


def wrap(s, f, max_w):
    words, out, cur = s.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if f.getlength(t) <= max_w or not cur:
            cur = t
        else:
            out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


# ---------------------------------------------------------------- templates

def wish(d):
    """Big greeting on top, deity in the middle, photo ring, mantra."""
    img = background(d['bg'])
    shade(img, 0, 560, 150, 0)
    shade(img, 1380, H, 0, 150)
    f = fit('tiro', d['title'], W - 160, 150)
    text(img, (W // 2, 175), d['title'], f, stroke=4)
    if d.get('sub'):
        fs = fit('muktab', d['sub'], W - 140, 60)
        text(img, (W // 2, 300), d['sub'], fs, fill=CREAM, stroke=3)
    cx = d.get('cx', W // 2)
    if d.get('deity'):
        deity(img, d['deity'], cx, 1330, d.get('dw', 820), d.get('dh', 900))
    elif d.get('panel'):
        size = d.get('panel_size', 64)
        while True:
            f2 = font('tiro', size)
            lines = []
            for part in d['panel']:
                lines += wrap(part, f2, W - 260)
            if len(lines) <= 5 or size <= 56:
                break
            size -= 4
        lh = int(size * 1.5)
        h = len(lines) * lh + 120
        panel(img, (90, 820 - h // 2, W - 90, 820 + h // 2))
        lines_block(img, lines, f2, 820, lh)
    slot = photo_ring(img, d.get('ring_x', W // 2), 1545, 165)
    ribbon(img, 1812, d['mantra'], fit('tiro', d['mantra'], W - 300, 62))
    return img, slot


def shloka(d):
    """Day title, smaller deity, a shloka or chaupai in a panel, photo."""
    img = background(d['bg'])
    shade(img, 0, 420, 150, 0)
    shade(img, 1450, H, 0, 140)
    f = fit('tiro', d['title'], W - 200, 118)
    text(img, (W // 2, 150), d['title'], f, stroke=4)
    # 'side': keep the left of the background clear (e.g. the shivling on
    # the Kailash background) by putting everything on the right.
    x0, x1 = (380, W - 30) if d.get('side') == 'right' else (70, W - 70)
    mid = (x0 + x1) // 2
    deity(img, d['deity'], d.get('cx', mid), 900,
          d.get('dw', min(640, x1 - x0)), d.get('dh', 640))
    tw = x1 - x0 - 70
    fl = fit_all('tiro', d['lines'], tw, 58)
    lines = []
    for part in d['lines']:
        lines += wrap(part, fl, tw)
    lh = int(fl.size * 1.48)
    block = len(lines) * lh
    extra = 70 if d.get('source') else 0
    y0 = 935
    panel(img, (x0, y0, x1, y0 + block + 90 + extra))
    lines_block(img, lines, fl, y0 + 39 + block / 2, lh, fill=CREAM, cx=mid)
    if d.get('source'):
        text(img, (mid, y0 + 45 + block + 34), d['source'],
             font('mukta', 40), fill=GOLD, stroke=0, shadow=False)
    bottom = y0 + block + 90 + extra
    cy = max(bottom + 60 + 150, 1590)
    cy = min(cy, 1700)
    slot = photo_ring(img, d.get('ring_x', mid), cy, 150)
    return img, slot


def gita(d):
    """Kurukshetra background, shloka, Hindi meaning, source, photo."""
    img = background(d['bg'])
    shade(img, 0, 1150, 120, 40)
    shade(img, 1150, H, 40, 150)
    text(img, (W // 2, 150), d.get('head', 'श्रीमद्भगवद्गीता'),
         font('tiro', 92), stroke=4)
    divider(img, 240)
    fl = fit_all('tiro', d['shloka'], W - 200, 60)
    sl = []
    for part in d['shloka']:
        sl += wrap(part, fl, W - 200)
    fm = font('mukta', 46)
    ml = wrap(d['meaning'], fm, W - 250)
    while len(ml) > 4 and fm.size > 36:
        fm = font('mukta', fm.size - 2)
        ml = wrap(d['meaning'], fm, W - 250)
    lh, mh = 92, 68
    h = len(sl) * lh + 60 + len(ml) * mh + 150
    y0 = 300
    panel(img, (70, y0, W - 70, y0 + h), alpha=195)
    y = y0 + 70
    for ln in sl:
        text(img, (W // 2, y), ln, fl, fill=GOLD_LIGHT, stroke=2)
        y += lh
    divider(img, y - 10, 140)
    y += 50
    for ln in ml:
        text(img, (W // 2, y), ln, fm, fill=CREAM, stroke=2)
        y += mh
    text(img, (W // 2, y + 10), d['source'], font('mukta', 40), fill=GOLD,
         stroke=0, shadow=False)
    cy = max(y0 + h + 230, 1440)
    slot = photo_ring(img, W // 2, cy, 165)
    text(img, (W // 2, min(cy + 285, 1840)), d.get('foot', 'जय श्री कृष्ण'),
         font('tiro', 64), stroke=3)
    return img, slot


TEMPLATES = {'wish': wish, 'shloka': shloka, 'gita': gita}

# ---------------------------------------------------------------- content
# weekday: Monday = 1 ... Sunday = 7, like Dart's DateTime.weekday.

# The Kailash background has a trishul and shivling on the left: keep Shiv ji
# and the photo ring on the right so they don't cover them.
KAILASH = dict(cx=790, dw=540, dh=620, ring_x=800)

CHALISA_1 = ['संकट कटै मिटै सब पीरा।', 'जो सुमिरै हनुमत बलबीरा॥']
CHALISA_2 = ['जय हनुमान ज्ञान गुन सागर।', 'जय कपीस तिहुँ लोक उजागर॥']

DAYS = [
    ('somvar', 'Monday', 'सोमवार', 1, [
        dict(t='wish', bg='kailash_shivling', deity='shiva_ji.webp',
             title='शुभ सोमवार', sub='भोलेनाथ की कृपा आप पर सदा बनी रहे',
             mantra='ॐ नमः शिवाय', **KAILASH),
        dict(t='shloka', bg='kailash_shivling', deity='shiva_ji.webp',
             title='हर हर महादेव', side='right', dh=560, cx=790, ring_x=800,
             lines=['ॐ त्र्यम्बकं यजामहे सुगन्धिं पुष्टिवर्धनम्।',
                    'उर्वारुकमिव बन्धनान्मृत्योर्मुक्षीय माऽमृतात्॥'],
             source='महामृत्युंजय मंत्र'),
        dict(t='wish', bg='ghat_sunrise_2', deity='shiva_ji.webp',
             title='सुप्रभात', sub='शुभ सोमवार · आपका दिन मंगलमय हो',
             mantra='हर हर महादेव', cx=430, dw=700),
    ]),
    ('mangalvar', 'Tuesday', 'मंगलवार', 2, [
        dict(t='wish', bg='gada_sunrise_1', deity='hanuman_ji.webp',
             title='शुभ मंगलवार', sub='बजरंगबली आपके सभी संकट दूर करें',
             mantra='जय श्री हनुमान', cx=470),
        dict(t='shloka', bg='gada_sunrise_2', deity='hanuman_ji.webp',
             title='जय बजरंगबली', lines=CHALISA_1, source='हनुमान चालीसा'),
        dict(t='wish', bg='ghat_sunrise_1', deity='hanuman_ji.webp',
             title='सुप्रभात', sub='शुभ मंगलवार · जय श्री राम',
             mantra='जय बजरंगबली', cx=560, dw=720),
    ]),
    ('budhvar', 'Wednesday', 'बुधवार', 3, [
        dict(t='wish', bg='ganesh_modak', deity='ganesh_ji.webp',
             title='शुभ बुधवार', sub='विघ्नहर्ता गणेश जी सब कार्य सफल करें',
             mantra='ॐ गं गणपतये नमः', dw=780, dh=820),
        dict(t='shloka', bg='ganesh_modak', deity='ganesh_ji.webp',
             title='गणपति बप्पा मोरया',
             lines=['वक्रतुण्ड महाकाय सूर्यकोटि समप्रभ।',
                    'निर्विघ्नं कुरु मे देव सर्वकार्येषु सर्वदा॥'],
             source='श्री गणेश मंत्र'),
        dict(t='wish', bg='ghat_sunrise_3', deity='ganesh_ji.webp',
             title='सुप्रभात', sub='शुभ बुधवार · आपका दिन शुभ हो',
             mantra='गणपति बप्पा मोरया', cx=430, dw=700, dh=780),
    ]),
    ('guruvar', 'Thursday', 'गुरुवार', 4, [
        dict(t='wish', bg='kalash_yellow', deity='vishnuji.webp',
             title='शुभ गुरुवार', sub='श्री हरि की कृपा आप पर बनी रहे',
             mantra='ॐ नमो भगवते वासुदेवाय', cx=580, dw=860),
        dict(t='shloka', bg='kalash_yellow', deity='vishnuji.webp',
             title='ॐ नमो नारायणाय', cx=580, dw=700,
             lines=['मंगलम् भगवान विष्णुः मंगलम् गरुड़ध्वजः।',
                    'मंगलम् पुण्डरीकाक्षः मंगलाय तनो हरिः॥'],
             source='श्री विष्णु मंत्र'),
        dict(t='wish', bg='ghat_sunrise_3', deity='ram_ji.webp',
             title='शुभ गुरुवार', sub='सुप्रभात · प्रभु श्री राम सदा सहाय हों',
             mantra='जय श्री राम', cx=430, dh=920),
    ]),
    ('shukravar', 'Friday', 'शुक्रवार', 5, [
        dict(t='wish', bg='lotus_lakshmi_1', deity='laxmi_ji.webp',
             title='शुभ शुक्रवार', sub='माँ लक्ष्मी आपके घर सुख-समृद्धि लाएँ',
             mantra='ॐ श्रीं महालक्ष्म्यै नमः', dw=800),
        dict(t='shloka', bg='lotus_lakshmi_2', deity='laxmi_ji.webp',
             title='जय माँ लक्ष्मी',
             lines=['या देवी सर्वभूतेषु लक्ष्मीरूपेण संस्थिता।',
                    'नमस्तस्यै नमस्तस्यै नमस्तस्यै नमो नमः॥'],
             source='देवी स्तुति'),
        dict(t='wish', bg='lotus_lakshmi_2', deity='durga_mata_ji.webp',
             title='जय माता दी', sub='माँ दुर्गा आपकी हर मनोकामना पूरी करें',
             mantra='शुभ शुक्रवार', dh=880),
    ]),
    ('shanivar', 'Saturday', 'शनिवार', 6, [
        dict(t='wish', bg='night_diya', deity='shani_dev_ji.webp',
             title='शुभ शनिवार', sub='शनिदेव आपके सभी कष्ट दूर करें',
             mantra='ॐ शं शनैश्चराय नमः', cx=600, dw=780),
        dict(t='shloka', bg='night_diya', deity='shani_dev_ji.webp',
             title='जय शनिदेव', cx=600,
             lines=['नीलांजनसमाभासं रविपुत्रं यमाग्रजम्।',
                    'छायामार्तण्डसम्भूतं तं नमामि शनैश्चरम्॥'],
             source='शनि मंत्र'),
        dict(t='wish', bg='gada_sunrise_2', deity='hanuman_ji.webp',
             title='शुभ शनिवार', sub='हनुमान जी की कृपा सदा बनी रहे',
             mantra='जय बजरंगबली', cx=470),
        dict(t='shloka', bg='gada_sunrise_1', deity='hanuman_ji.webp',
             title='शुभ शनिवार', lines=CHALISA_2, source='हनुमान चालीसा'),
    ]),
    ('ravivar', 'Sunday', 'रविवार', 7, [
        dict(t='wish', bg='krishna_river_1', deity='radha_krishna_ji.webp',
             title='शुभ रविवार', sub='श्री कृष्ण की कृपा से दिन मंगलमय हो',
             mantra='राधे राधे', cx=440, dh=960),
        dict(t='shloka', bg='krishna_river_2', deity='radha_krishna_ji.webp',
             title='राधे राधे', cx=470, dh=700,
             lines=['हरे कृष्ण हरे कृष्ण कृष्ण कृष्ण हरे हरे।',
                    'हरे राम हरे राम राम राम हरे हरे॥'],
             source='महामंत्र'),
        dict(t='wish', bg='krishna_river_2', deity='radha_krishna_ji.webp',
             title='सुप्रभात', sub='शुभ रविवार · जय श्री कृष्ण',
             mantra='हरे कृष्ण', cx=460, dh=960),
    ]),
]

GITA = [
    (['कर्मण्येवाधिकारस्ते मा फलेषु कदाचन।',
      'मा कर्मफलहेतुर्भूर्मा ते सङ्गोऽस्त्वकर्मणि॥'],
     'तुम्हारा अधिकार केवल कर्म करने में है, उसके फल में कभी नहीं।',
     'अध्याय 2, श्लोक 47'),
    (['यदा यदा हि धर्मस्य ग्लानिर्भवति भारत।',
      'अभ्युत्थानमधर्मस्य तदात्मानं सृजाम्यहम्॥'],
     'जब-जब धर्म की हानि और अधर्म की वृद्धि होती है, '
     'तब-तब मैं स्वयं प्रकट होता हूँ।',
     'अध्याय 4, श्लोक 7'),
    (['उद्धरेदात्मनात्मानं नात्मानमवसादयेत्।',
      'आत्मैव ह्यात्मनो बन्धुरात्मैव रिपुरात्मनः॥'],
     'मनुष्य स्वयं अपना उद्धार करे, स्वयं को गिरने न दे। '
     'मनुष्य स्वयं ही अपना मित्र है और स्वयं ही अपना शत्रु।',
     'अध्याय 6, श्लोक 5'),
    (['मात्रास्पर्शास्तु कौन्तेय शीतोष्णसुखदुःखदाः।',
      'आगमापायिनोऽनित्यास्तांस्तितिक्षस्व भारत॥'],
     'सुख-दुःख, सर्दी-गर्मी आते-जाते रहते हैं, ये स्थायी नहीं हैं। '
     'इन्हें धैर्य से सहन करो।',
     'अध्याय 2, श्लोक 14'),
    (['अनन्याश्चिन्तयन्तो मां ये जनाः पर्युपासते।',
      'तेषां नित्याभियुक्तानां योगक्षेमं वहाम्यहम्॥'],
     'जो भक्त अनन्य भाव से मेरा स्मरण करते हैं, '
     'उनका योगक्षेम मैं स्वयं वहन करता हूँ।',
     'अध्याय 9, श्लोक 22'),
    (['सर्वधर्मान्परित्यज्य मामेकं शरणं व्रज।',
      'अहं त्वा सर्वपापेभ्यो मोक्षयिष्यामि मा शुचः॥'],
     'सब कुछ छोड़कर केवल मेरी शरण में आ जाओ। '
     'मैं तुम्हें सब पापों से मुक्त कर दूँगा, चिंता मत करो।',
     'अध्याय 18, श्लोक 66'),
]

NIGHT = [
    dict(t='wish', bg='night_diya', deity='radha_krishna_ji.webp',
         title='शुभ रात्रि', sub='प्रभु आपको सुख और शांति की नींद दें',
         mantra='राधे राधे', cx=600, dh=900),
    dict(t='wish', bg='kailash_shivling', deity='shiva_ji.webp',
         title='शुभ रात्रि', sub='महादेव आपकी रक्षा करें',
         mantra='ॐ नमः शिवाय', **KAILASH),
]

SUB = 'की हार्दिक शुभकामनाएँ'
FESTIVALS = [
    # category id, en, hi, festival names in the calendar, designs
    ('makar_sankranti', 'Makar Sankranti', 'मकर संक्रांति',
     ['Makar Sankranti', 'Makara Sankranti', 'मकर संक्रांति', 'Pongal',
      'Lohri'],
     [dict(t='wish', bg='ghat_sunrise_2', title='मकर संक्रांति', sub=SUB,
           panel=['तिल गुड़ खाओ,', 'मीठा-मीठा बोलो।',
                  'सूर्यदेव आपके जीवन में नई रोशनी लाएँ।'],
           mantra='ॐ सूर्याय नमः')]),
    ('vasant_panchami', 'Vasant Panchami', 'वसंत पंचमी',
     ['Vasant Panchami', 'Basant Panchami', 'वसंत पंचमी', 'बसंत पंचमी'],
     [dict(t='wish', bg='kalash_yellow', deity='saraswati_ji.webp',
           title='वसंत पंचमी', sub=SUB, mantra='ॐ ऐं सरस्वत्यै नमः',
           cx=580, dw=820)]),
    ('mahashivratri', 'Maha Shivratri', 'महाशिवरात्रि',
     ['Maha Shivaratri', 'Mahashivratri', 'महाशिवरात्रि', 'महा शिवरात्रि'],
     [dict(t='wish', bg='kailash_shivling', deity='shiva_ji.webp',
           title='महाशिवरात्रि', sub=SUB, mantra='हर हर महादेव',
           **KAILASH)]),
    ('holi', 'Holi', 'होली', ['Holi', 'होली', 'Holika Dahan', 'होलिका दहन'],
     [dict(t='wish', bg='diya_rangoli_2', deity='radha_krishna_ji.webp',
           title='हैप्पी होली', sub='रंगों के त्योहार की शुभकामनाएँ',
           mantra='राधे राधे', dh=920)]),
    ('navratri', 'Navratri', 'नवरात्रि',
     ['Navratri', 'नवरात्रि', 'Ghatasthapana', 'घटस्थापना'],
     [dict(t='wish', bg='diya_rangoli_1', deity='durga_mata_ji.webp',
           title='शुभ नवरात्रि', sub='माँ दुर्गा आपकी रक्षा करें',
           mantra='जय माता दी', dh=900)]),
    ('ram_navami', 'Ram Navami', 'राम नवमी',
     ['Rama Navami', 'Ram Navami', 'राम नवमी'],
     [dict(t='wish', bg='ghat_sunrise_1', deity='ram_ji.webp',
           title='राम नवमी', sub=SUB, mantra='जय श्री राम', cx=560,
           dh=920)]),
    ('hanuman_jayanti', 'Hanuman Jayanti', 'हनुमान जयंती',
     ['Hanuman Jayanti', 'हनुमान जयंती'],
     [dict(t='wish', bg='gada_sunrise_1', deity='hanuman_ji.webp',
           title='हनुमान जयंती', sub=SUB, mantra='जय बजरंगबली', cx=470)]),
    ('janmashtami', 'Janmashtami', 'जन्माष्टमी',
     ['Janmashtami', 'जन्माष्टमी', 'Krishna Janmashtami'],
     [dict(t='wish', bg='krishna_river_1', deity='radha_krishna_ji.webp',
           title='जन्माष्टमी', sub=SUB, mantra='नंद के आनंद भयो', cx=440,
           dh=960)]),
    ('ganesh_chaturthi', 'Ganesh Chaturthi', 'गणेश चतुर्थी',
     ['Ganesh Chaturthi', 'गणेश चतुर्थी', 'Vinayaka Chaturthi'],
     [dict(t='wish', bg='ganesh_modak', deity='ganesh_ji.webp',
           title='गणेश चतुर्थी', sub=SUB, mantra='गणपति बप्पा मोरया',
           dw=780, dh=820)]),
    ('diwali', 'Diwali', 'दीपावली',
     ['Diwali', 'दीपावली', 'Lakshmi Puja', 'लक्ष्मी पूजा', 'Deepavali'],
     [dict(t='wish', bg='diya_rangoli_2', deity='laxmi_ji.webp',
           title='शुभ दीपावली', sub='माँ लक्ष्मी की कृपा बनी रहे',
           mantra='ॐ श्रीं महालक्ष्म्यै नमः', dw=800),
      dict(t='wish', bg='diya_rangoli_1', deity='ganesh_ji.webp',
           title='शुभ दीपावली', sub='सुख, समृद्धि और खुशियों का पर्व',
           mantra='शुभ लाभ', dw=760, dh=800)]),
]


def main():
    cats = []
    drawn = []

    def save(cat, fid, d, tags):
        item = {'id': fid,
                'imageUrl': BASE_URL + 'status/%s/%s.jpg' % (cat, fid),
                'tags': tags}
        if ONLY and fid not in ONLY:
            return item
        img, slot = TEMPLATES[d['t']](d)
        folder = os.path.join(OUT, 'status', cat)
        os.makedirs(folder, exist_ok=True)
        img.convert('RGB').save(os.path.join(folder, fid + '.jpg'),
                                quality=80, optimize=True, progressive=True)
        drawn.append(os.path.join(folder, fid + '.jpg'))
        if slot:
            item['photo'] = slot
        return item

    def tags_of(d):
        return [t for t in (d.get('title'), d.get('mantra'), d.get('sub'))
                if t]

    for cid, en, hi, wd, designs in DAYS:
        frames = []
        for j, d in enumerate(designs):
            it = save(cid, '%s_%d' % (cid, j + 1), d,
                      [en.lower(), hi, 'photo', 'फोटो'] + tags_of(d))
            it['weekday'] = wd
            frames.append(it)
        cats.append({'id': cid, 'titleEnglish': en, 'titleHindi': hi,
                     'frames': frames})

    frames = []
    for j, (sl, meaning, src) in enumerate(GITA):
        d = dict(t='gita', bg='kurukshetra_gita', shloka=sl, meaning=meaning,
                 source=src)
        frames.append(save('gita', 'gita_%d' % (j + 1), d,
                           ['gita', 'geeta', 'गीता', 'quote', 'सुविचार', src]))
    cats.append({'id': 'gita', 'titleEnglish': 'Gita',
                 'titleHindi': 'गीता ज्ञान', 'frames': frames})

    frames = []
    for j, d in enumerate(NIGHT):
        frames.append(save('shubh_ratri', 'shubh_ratri_%d' % (j + 1), d,
                           ['good night', 'shubh ratri', 'शुभ रात्रि']))
    cats.append({'id': 'shubh_ratri', 'titleEnglish': 'Good Night',
                 'titleHindi': 'शुभ रात्रि', 'frames': frames})

    for cid, en, hi, fest, designs in FESTIVALS:
        frames = []
        for j, d in enumerate(designs):
            frames.append(save(cid, '%s_%d' % (cid, j + 1), d,
                               [en.lower(), hi] + tags_of(d)))
        cats.append({'id': cid, 'titleEnglish': en, 'titleHindi': hi,
                     'festivals': fest, 'frames': frames})

    if not ONLY:
        with open(os.path.join(OUT, 'frames.json'), 'w') as f:
            json.dump({'categories': cats}, f, ensure_ascii=False, indent=2)
            f.write('\n')
    print(len(drawn), 'images')


if __name__ == '__main__':
    main()
