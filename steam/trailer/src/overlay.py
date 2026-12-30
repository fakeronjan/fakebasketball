# Overlay renderer: crop a 3840x2160 capture to its content (no zoom), box the rows that matter, add a caption.
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageFilter
CW, CH, PADX, PADY = 24, 46, 16, 16          # terminal cell and padding in capture pixels (DSF 2)
GOLD = (232, 197, 109); BG = (20, 20, 20)
F = lambda s: ImageFont.truetype('cm700.woff', s)

def crop_box(im, maxrow=None):
    if maxrow is not None: im = im.crop((0, 0, im.width, PADY + (maxrow + 1) * CH)).resize(im.size) if False else im
    d = ImageChops.difference(im, Image.new('RGB', im.size, BG)).convert('L').point(lambda v: 255 if v > 40 else 0)
    if maxrow is not None:
        d = d.crop((0, 0, d.width, PADY + (maxrow + 1) * CH)); 
    x0, y0, x1, y1 = d.getbbox(); pad = 70
    x0 = max(0, x0 - pad); y0 = max(0, y0 - pad); x1 += pad; y1 += pad
    w = max(x1 - x0, (y1 - y0) * 16 / 9, 2000); h = w * 9 / 16
    if x0 + w > 3840: x0 = 3840 - w
    top = max(0, min(y0, 2160 - h))
    return (x0, top, w, h)

def render(src, hl, caption, style, out, sub=None, maxrow=None):
    im = Image.open(src).convert('RGB')
    x0, y0, w, h = crop_box(im, maxrow); s = 1920 / w
    base = im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((1920, 1080), Image.LANCZOS)
    boxes = [((PADX + c0 * CW - 14 - x0) * s, (PADY + r0 * CH - 8 - y0) * s, (PADX + c1 * CW + 14 - x0) * s, (PADY + (r1 + 1) * CH + 8 - y0) * s) for r0, r1, c0, c1 in hl]
    if style in ('B',):   # spotlight: dim everything else
        dim = Image.blend(base, Image.new('RGB', base.size, (0, 0, 0)), 0.72)
        for b in boxes: dim.paste(base.crop(tuple(map(int, b))), (int(b[0]), int(b[1])))
        base = dim
    d = ImageDraw.Draw(base)
    for b in boxes: d.rounded_rectangle(b, radius=10, outline=GOLD, width=5)
    f = F(64); tw = d.textlength(caption, font=f)
    if style == 'A':      # caption band along the bottom
        d.rectangle((0, 1080 - 150, 1920, 1080), fill=(10, 10, 10))
        d.rectangle((0, 1080 - 150, 1920, 1080 - 146), fill=GOLD)
        d.text((80, 1080 - 112), caption, font=f, fill=(245, 245, 245))
    elif style == 'B':    # big caption, top or bottom (away from the boxes), right-aligned on a dark backing
        hs = 68
        while d.textlength(caption, font=F(hs)) > 1700: hs -= 2
        ss = 38
        while sub and d.textlength(sub, font=F(ss)) > 1700: ss -= 2
        fh, fs = F(hs), F(ss)
        bw = max(d.textlength(caption, font=fh), d.textlength(sub or '', font=fs)) + 80
        bh = hs + (ss + 30 if sub else 0) + 70
        mid = sum((b[1] + b[3]) / 2 for b in boxes) / len(boxes)
        top = 40 if mid > 540 else 1080 - 40 - bh
        ov = Image.new('RGBA', base.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.rounded_rectangle((1920 - 40 - bw, top, 1880, top + bh), radius=14, fill=(8, 8, 8, 225))
        base.paste(Image.alpha_composite(base.convert('RGBA'), ov).convert('RGB')); d = ImageDraw.Draw(base)
        d.text((1880 - 40 - d.textlength(caption, font=fh), top + 30), caption, font=fh, fill=(245, 245, 245))
        if sub: d.text((1880 - 40 - d.textlength(sub, font=fs), top + 30 + hs + 22), sub, font=fs, fill=GOLD)
    elif style == 'C':    # callout label with a leader line from the box
        b = boxes[0]; lx, ly = min(1920 - tw - 120, b[2] + 120), max(60, b[1] - 40)
        d.rounded_rectangle((lx - 28, ly - 18, lx + tw + 28, ly + 92), radius=10, fill=GOLD)
        d.text((lx, ly), caption, font=f, fill=(20, 20, 20))
        d.line((b[2], (b[1] + b[3]) / 2, lx - 28, ly + 37), fill=GOLD, width=5)
    base.save(out)
