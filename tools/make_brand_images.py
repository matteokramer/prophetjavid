#!/usr/bin/env python3
"""Draws the small brand images the site needs: the browser-tab icon and the picture shown
when someone shares a link to the site. Only needed again if the name, colours or photo change.

Needs Pillow, and the three font files (TTF) from https://github.com/google/fonts (ofl/instrumentserif,
ofl/courierprime, ofl/reeniebeanie) in the folder given as the first argument.

Run:  python3 tools/make_brand_images.py /path/to/ttf-folder
"""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SITE = pathlib.Path(__file__).resolve().parent.parent
TTF = pathlib.Path(sys.argv[1])
LINEN, INK, TEXT, MUTED, PAPER = "#F3F0E9", "#1B2F6B", "#191C24", "#6A6861", "#FFFFFF"
font = lambda name, size: ImageFont.truetype(str(TTF / name), size)


def seal(size, pad_ratio=0.0):
    """The PJ seal: italic initials in a blue oval, on linen."""
    s = size * 4                                     # draw big, shrink for clean edges
    im = Image.new("RGB", (s, s), LINEN)
    d = ImageDraw.Draw(im)
    pad = int(s * (0.06 + pad_ratio))
    box = (pad, int(s * 0.20), s - pad, int(s * 0.80))
    d.ellipse(box, outline=INK, width=max(2, int(s * 0.035)))
    f = font("InstrumentSerif-Italic.ttf", int(s * 0.46))
    l, t, r, b = d.textbbox((0, 0), "PJ", font=f)
    d.text(((s - (r - l)) / 2 - l, (s - (b - t)) / 2 - t - s * 0.015), "PJ", font=f, fill=INK)
    return im.resize((size, size), Image.LANCZOS)


seal(180, 0.04).save(SITE / "apple-touch-icon.png")
seal(64).save(SITE / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
(SITE / "favicon.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
    '<rect width="64" height="64" rx="10" fill="#F3F0E9"/>'
    '<ellipse cx="32" cy="32" rx="27" ry="19" fill="none" stroke="#1B2F6B" stroke-width="2.4"/>'
    '<text x="31" y="41.5" text-anchor="middle" font-family="Georgia, \'Times New Roman\', serif" '
    'font-style="italic" font-size="27" fill="#1B2F6B">PJ</text></svg>\n', encoding="utf-8")

# ---- the link-preview picture, 1200 x 630 ----
W, H = 1200, 630
og = Image.new("RGB", (W, H), LINEN)
d = ImageDraw.Draw(og)
d.text((60, 70), "Prophet Javid", font=font("InstrumentSerif-Regular.ttf", 150), fill=TEXT)
hand = Image.new("RGBA", (420, 120), (0, 0, 0, 0))
ImageDraw.Draw(hand).text((10, 10), "& brother.", font=font("ReenieBeanie.ttf", 84), fill=INK)
hand = hand.rotate(4, resample=Image.BICUBIC, expand=True)
og.paste(hand, (455, 218), hand)
x = 64
for word, face in (("The leaves ", "InstrumentSerif-Regular.ttf"), ("have been read.", "InstrumentSerif-Italic.ttf")):
    f = font(face, 62)
    d.text((x, 372), word, font=f, fill=TEXT)
    x += d.textlength(word, font=f)
small = font("CourierPrime-Regular.ttf", 24)
d.text((66, 486), "CHINESE TEA, CHOSEN BY ONE BROTHER,", font=small, fill=MUTED)
d.text((66, 520), "POSTED BY THE OTHER.   PROPHETJAVID.COM", font=small, fill=MUTED)

photo = Image.open(SITE / "img" / "shou-mei-card.jpg").convert("RGB")
pw = 330
photo = photo.resize((pw, int(pw * photo.height / photo.width)), Image.LANCZOS)
frame = Image.new("RGBA", (photo.width + 24, photo.height + 24), PAPER)
frame.paste(photo, (12, 12))
frame = frame.rotate(-4, resample=Image.BICUBIC, expand=True)
shadow = Image.new("RGBA", og.size, (0, 0, 0, 0))
pos = (W - frame.width - 44, (H - frame.height) // 2)
blob = Image.new("RGBA", frame.size, (15, 27, 61, 0))
blob.putalpha(frame.split()[3].point(lambda a: int(a * 0.35)))
shadow.paste(blob, (pos[0] + 10, pos[1] + 18), blob)
shadow = shadow.filter(ImageFilter.GaussianBlur(14))
og = Image.alpha_composite(og.convert("RGBA"), shadow)
og.paste(frame, pos, frame)
og.convert("RGB").save(SITE / "img" / "og.jpg", quality=86, optimize=True)
print("wrote favicon.ico, favicon.svg, apple-touch-icon.png, img/og.jpg")
