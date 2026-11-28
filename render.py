#!/usr/bin/env python3
"""Render the 28 Nov 2026 news front page (1024x1024 PNG) — build-time only.

Uses PIL, which is NOT part of the submitted program: the repo ships the
finished entry.png plus a stdlib-only main.py that copies + verifies it.
Run:  python3 render.py   (writes entry.png next to this file)
"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(HERE, "stories.json")))

W, H = 1024, 1024
PAPER = (251, 247, 239)
INK = (17, 17, 17)
NAVY = (14, 42, 71)
NAVY2 = (24, 62, 102)
RED = (192, 57, 43)
GRAY = (100, 100, 100)
LINE = (180, 175, 165)
BAND = (237, 230, 214)
SKY = (220, 233, 242)
LAND = (239, 231, 211)
LANDLINE = (143, 163, 181)

FD = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FDB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def F(sz, bold=False):
    return ImageFont.truetype(FDB if bold else FD, sz)

def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def trunc(d, text, font, maxw, suffix="…"):
    if d.textlength(text, font=font) <= maxw:
        return text
    while text and d.textlength(text + suffix, font=font) > maxw:
        text = text[:-1]
    return text + suffix

# ---- simplified continent polygons (lon, lat) ----
N_AMERICA = [(-168,66),(-150,70),(-135,69),(-125,71),(-115,73),(-105,73),(-95,80),(-85,76),(-80,73),(-75,72),(-68,62),(-60,55),(-55,52),(-60,47),(-65,44),(-70,42),(-74,39),(-76,35),(-80,32),(-81,26),(-84,24),(-87,21),(-90,15),(-92,15),(-95,18),(-100,20),(-105,22),(-110,24),(-114,29),(-120,34),(-124,40),(-124,48),(-130,55),(-140,60),(-150,61),(-158,58),(-165,60),(-168,66)]
S_AMERICA = [(-80,10),(-77,8),(-75,11),(-72,12),(-68,11),(-62,9),(-55,6),(-51,4),(-50,0),(-44,-3),(-38,-5),(-35,-8),(-38,-15),(-40,-22),(-48,-27),(-52,-32),(-57,-38),(-62,-41),(-65,-45),(-68,-50),(-70,-54),(-73,-53),(-74,-48),(-73,-40),(-72,-30),(-71,-20),(-75,-15),(-79,-8),(-81,-3),(-80,3),(-80,10)]
EUROPE = [(-10,36),(-9,38),(-9,43),(-4,44),(-2,47),(-1,49),(2,51),(4,53),(7,55),(8,57),(10,59),(13,58),(18,56),(21,55),(24,59),(26,60),(28,61),(30,62),(32,66),(35,68),(40,68),(44,68),(48,69),(52,68),(55,69),(58,69),(62,69),(66,69),(68,67),(65,64),(60,60),(55,55),(50,52),(46,50),(44,46),(42,44),(40,42),(36,40),(33,38),(30,36),(28,36),(27,38),(24,36),(22,37),(19,40),(16,38),(14,40),(12,44),(10,44),(7,44),(4,43),(2,42),(0,39),(-2,37),(-6,36),(-9,37),(-10,36)]
AFRICA = [(-6,35),(-2,35),(2,37),(6,37),(10,37),(11,34),(15,32),(20,32),(25,32),(30,31),(32,31),(34,28),(36,24),(37,20),(39,16),(41,12),(43,11),(47,11),(51,11),(50,7),(46,3),(43,0),(41,-4),(39,-8),(38,-12),(36,-16),(35,-20),(33,-25),(31,-28),(28,-32),(25,-34),(20,-35),(17,-32),(15,-28),(13,-22),(12,-17),(13,-12),(12,-8),(13,-4),(11,0),(9,4),(6,5),(2,6),(-3,5),(-8,5),(-12,8),(-15,11),(-17,15),(-17,20),(-16,25),(-14,28),(-10,31),(-6,35)]
ASIA = [(28,36),(30,36),(32,38),(34,40),(36,42),(38,44),(40,45),(43,47),(46,49),(50,50),(54,53),(57,56),(60,60),(63,64),(66,67),(69,70),(72,72),(76,73),(82,74),(88,75),(95,76),(102,77),(108,77),(115,76),(122,75),(128,74),(135,72),(142,72),(148,71),(155,70),(160,68),(162,64),(160,60),(158,55),(155,51),(150,46),(145,43),(142,40),(140,38),(137,35),(133,34),(130,33),(128,35),(126,38),(123,39),(121,36),(119,32),(116,28),(112,22),(110,19),(108,14),(106,10),(104,8),(101,6),(99,7),(97,10),(95,14),(93,17),(91,21),(89,22),(87,21),(84,18),(82,16),(80,12),(78,8),(76,9),(74,14),(72,20),(70,23),(67,25),(64,25),(61,25),(58,26),(55,27),(52,28),(50,30),(48,30),(45,29),(43,30),(40,31),(37,33),(34,36),(31,36),(28,36)]
AUSTRALIA = [(113,-22),(114,-28),(115,-33),(118,-35),(122,-34),(126,-32),(129,-32),(132,-32),(135,-35),(137,-35),(139,-37),(142,-38),(146,-39),(149,-37),(151,-35),(153,-32),(153,-28),(151,-24),(148,-20),(145,-16),(143,-12),(141,-13),(138,-15),(136,-12),(134,-12),(132,-11),(130,-13),(127,-14),(124,-16),(121,-19),(117,-20),(114,-22),(113,-22)]

def project(lon, lat, x0, y0, w, h):
    # crop latitude to -55..83 so continents use the band height
    lat = max(-55.0, min(83.0, lat))
    x = x0 + (lon + 180.0) / 360.0 * w
    y = y0 + (83.0 - lat) / 138.0 * h
    return (x, y)

# ---- flat icons (drawn in code, no photos) ----
def icon(d, kind, x, y, s, fg=(255, 255, 255), bg=None):
    if bg:
        d.rounded_rectangle([x, y, x + s, y + s], radius=s // 6, fill=bg)
    cx, cy = x + s / 2, y + s / 2
    u = s / 32.0
    if kind == "blast":
        pts = []
        for i in range(16):
            r = 13 * u if i % 2 == 0 else 6 * u
            a = math.pi * i / 8
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        d.polygon(pts, fill=(230, 126, 34))
        d.ellipse([cx - 4 * u, cy - 4 * u, cx + 4 * u, cy + 4 * u], fill=(251, 247, 239))
    elif kind == "drone":
        for dx, dy, r in [(-7, -6, 1), (7, -7, 1), (0, 6, 1)]:
            d.line([cx + (dx - 4) * u, cy + (dy - 3) * u, cx + (dx + 4) * u, cy + (dy + 3) * u], fill=fg, width=max(2, int(2 * u)))
            d.line([cx + (dx - 4) * u, cy + (dy + 3) * u, cx + (dx + 4) * u, cy + (dy - 3) * u], fill=fg, width=max(2, int(2 * u)))
            d.ellipse([cx + (dx - 2) * u, cy + (dy - 2) * u, cx + (dx + 2) * u, cy + (dy + 2) * u], fill=fg)
    elif kind == "ballot":
        d.rectangle([cx - 10 * u, cy - 2 * u, cx + 10 * u, cy + 10 * u], fill=fg)
        d.rectangle([cx - 5 * u, cy - 4 * u, cx + 5 * u, cy - 2 * u], fill=NAVY)
        d.line([cx - 6 * u, cy - 12 * u, cx + 2 * u, cy - 2 * u], fill=fg, width=max(2, int(3 * u)))
        d.line([cx + 2 * u, cy - 2 * u, cx + 8 * u, cy - 10 * u], fill=fg, width=max(2, int(3 * u)))
    elif kind == "ship":
        d.polygon([(cx - 12 * u, cy + 4 * u), (cx + 12 * u, cy + 4 * u), (cx + 9 * u, cy + 10 * u), (cx - 9 * u, cy + 10 * u)], fill=fg)
        d.rectangle([cx - 8 * u, cy - 6 * u, cx + 8 * u, cy + 4 * u], fill=fg)
        d.rectangle([cx - 2 * u, cy - 11 * u, cx + 2 * u, cy - 6 * u], fill=fg)
    elif kind == "medical":
        d.rectangle([cx - 3 * u, cy - 10 * u, cx + 3 * u, cy + 10 * u], fill=fg)
        d.rectangle([cx - 10 * u, cy - 3 * u, cx + 10 * u, cy + 3 * u], fill=fg)
    elif kind == "missile":
        d.polygon([(cx, cy - 12 * u), (cx + 4 * u, cy + 2 * u), (cx, cy + 8 * u), (cx - 4 * u, cy + 2 * u)], fill=fg)
        d.polygon([(cx - 4 * u, cy + 2 * u), (cx - 8 * u, cy + 9 * u), (cx - 3 * u, cy + 6 * u)], fill=fg)
        d.polygon([(cx + 4 * u, cy + 2 * u), (cx + 8 * u, cy + 9 * u), (cx + 3 * u, cy + 6 * u)], fill=fg)
    elif kind == "chart":
        for i, hh in enumerate([6, 11, 8, 14]):
            bx = cx + (i - 2) * 7 * u
            d.rectangle([bx, cy + 10 * u - hh * u, bx + 5 * u, cy + 10 * u], fill=fg)
    elif kind == "gavel":
        d.line([cx - 8 * u, cy + 8 * u, cx + 8 * u, cy - 8 * u], fill=fg, width=max(2, int(3 * u)))
        d.rectangle([cx - 11 * u, cy - 11 * u, cx - 3 * u, cy - 3 * u], fill=fg)
        d.line([cx - 10 * u, cy + 11 * u, cx + 10 * u, cy + 11 * u], fill=fg, width=max(2, int(2 * u)))
    elif kind == "market":
        d.line([cx - 11 * u, cy + 8 * u, cx - 3 * u, cy, cx + 2 * u, cy + 3 * u, cx + 11 * u, cy - 9 * u], fill=fg, width=max(2, int(3 * u)))
        d.polygon([(cx + 11 * u, cy - 9 * u), (cx + 4 * u, cy - 9 * u), (cx + 11 * u, cy - 2 * u)], fill=fg)
    elif kind == "oil":
        d.polygon([(cx - 8 * u, cy + 10 * u), (cx - 3 * u, cy - 10 * u), (cx + 3 * u, cy - 10 * u), (cx + 8 * u, cy + 10 * u)], fill=fg)
        d.line([cx - 8 * u, cy + 10 * u, cx + 8 * u, cy + 10 * u], fill=fg, width=max(2, int(2 * u)))

def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---------- masthead ----------
    d.rectangle([0, 0, W, 60], fill=NAVY)
    d.text((10, 8), "THE WORLD IN ONE PICTURE", font=F(26, True), fill=(255, 255, 255))
    d.text((10, 40), "SATURDAY 28 NOVEMBER 2026  ·  DAY 332 OF 2026", font=F(13, True), fill=(180, 200, 220))
    t = DATA["title"]
    tw = d.textlength(t, font=F(12, True))
    d.text((W - 10 - tw, 10), t, font=F(12, True), fill=(255, 255, 255))
    sub = "37 DATE-CHECKED STORIES · 7 REGIONS · 13 DRAWN"
    d.text((W - 10 - d.textlength(sub, font=F(11)), 40), sub, font=F(11), fill=(180, 200, 220))

    # ---------- the day in numbers ----------
    d.rectangle([0, 60, W, 98], fill=BAND)
    nums = DATA["numbers"]
    cw = W / len(nums)
    for i, (val, lab) in enumerate(nums):
        x = i * cw
        d.text((x + 12, 64), val, font=F(17, True), fill=NAVY)
        d.text((x + 12, 84), lab.upper(), font=F(9, True), fill=GRAY)
        if i:
            d.line([x, 66, x, 92], fill=LINE, width=1)

    # ---------- ranked by consequence ----------
    d.text((10, 101), "RANKED BY CONSEQUENCE", font=F(12, True), fill=RED)

    # ---------- 3 lead cards ----------
    leads = DATA["leads"]
    card_w, card_h, gap = 330, 260, 8
    y0 = 112
    icon_bg = {"blast": (176, 92, 40), "drone": (52, 73, 94), "ballot": (39, 100, 90)}
    for i, s in enumerate(leads):
        x = gap + i * (card_w + gap)
        d.rectangle([x, y0, x + card_w, y0 + card_h], fill=(255, 255, 255), outline=LINE, width=1)
        # illustration band: solid colour panel + big white glyph
        d.rounded_rectangle([x + 12, y0 + 8, x + card_w - 12, y0 + 100], radius=8, fill=icon_bg[s["icon"]])
        icon(d, s["icon"], x + card_w // 2 - 42, y0 + 12, 84, fg=(255, 255, 255), bg=None)
        # big number watermark top-right of the panel
        d.text((x + card_w - 44, y0 + 10), str(s["n"]), font=F(40, True), fill=(255, 255, 255))
        yy = y0 + 108
        d.text((x + 10, yy), s["region"] + "  ·  " + s["place"].upper(), font=F(10, True), fill=RED)
        yy += 16
        for ln in wrap(d, s["headline"], F(18, True), card_w - 20):
            d.text((x + 10, yy), ln, font=F(18, True), fill=INK)
            yy += 21
        yy += 2
        for ln in wrap(d, s["body"], F(11), card_w - 20):
            d.text((x + 10, yy), ln, font=F(11), fill=(40, 40, 40))
            yy += 14
        d.text((x + 10, y0 + card_h - 16), s["source"] + "  —  " + s["status"], font=F(9, True), fill=GRAY)

    # ---------- where it happened (map) ----------
    d.text((10, 376), "WHERE IT HAPPENED — 13 PLACES, NUMBERED", font=F(12, True), fill=RED)
    mx0, my0, mw, mh = 8, 390, W - 16, 126
    d.rectangle([mx0, my0, mx0 + mw, my0 + mh], fill=SKY)
    for poly in (N_AMERICA, S_AMERICA, EUROPE, AFRICA, ASIA, AUSTRALIA):
        pts = [project(lo, la, mx0, my0, mw, mh) for lo, la in poly]
        d.polygon(pts, fill=LAND, outline=LANDLINE)
    for s in leads + DATA["medium"]:
        px, py = project(s["lon"], s["lat"], mx0, my0, mw, mh)
        py = max(my0 + 10, min(my0 + mh - 10, py))
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED, outline=(255, 255, 255), width=1)
        num = str(s["n"])
        d.text((px - d.textlength(num, font=F(9, True)) / 2, py - 6), num, font=F(9, True), fill=(255, 255, 255))

    # ---------- stories by region ----------
    ry = 522
    d.text((10, ry), "STORIES BY REGION", font=F(12, True), fill=RED)
    total = sum(v for _, v in DATA["regions"])
    bx, bw = 180, W - 190
    cols = [(14, 42, 71), (192, 57, 43), (39, 100, 90), (176, 92, 40), (122, 90, 160), (90, 130, 60), (100, 100, 100)]
    xx = bx
    for (name, v), c in zip(DATA["regions"], cols):
        seg = bw * v / total
        d.rectangle([xx, ry + 2, xx + seg - 1, ry + 13], fill=c)
        xx += seg
    labels = "   ".join("%s %d" % (n, v) for n, v in DATA["regions"])
    d.text((10, ry + 17), labels, font=F(10), fill=GRAY)

    # ---------- the day in UTC ----------
    uy = 548
    d.text((10, uy), "THE DAY IN UTC", font=F(12, True), fill=RED)
    tx = 150
    for t, ev in DATA["utc_timeline"][:5]:
        s = "%s  %s" % (t, ev)
        d.text((tx, uy), s, font=F(10, True), fill=NAVY)
        tx += d.textlength(s, font=F(10, True)) + 22

    # ---------- medium grid ----------
    my = 566
    d.text((10, my), "MORE FROM THE DAY — RANKED", font=F(12, True), fill=RED)
    med = DATA["medium"]
    cell_w, cell_h = 500, 48
    icon_bg_m = {"ballot": (39, 100, 90), "ship": (52, 73, 94), "blast": (176, 92, 40),
                 "medical": (192, 57, 43), "missile": (90, 60, 120), "chart": (14, 42, 71),
                 "gavel": (100, 70, 40), "market": (39, 110, 60), "oil": (70, 70, 70)}
    for i, s in enumerate(med):
        col, row = i % 2, i // 2
        x = 8 + col * (cell_w + 8)
        y = my + 18 + row * cell_h
        d.rectangle([x, y, x + cell_w, y + cell_h - 4], fill=(255, 255, 255), outline=LINE, width=1)
        icon(d, s["icon"], x + 6, y + 6, 32, fg=(255, 255, 255), bg=icon_bg_m.get(s["icon"], NAVY))
        src = "%s — %s" % (s["source"], s["status"])
        src_w = d.textlength(src, font=F(8))
        d.text((x + 44, y + 3), "%d. %s" % (s["n"], trunc(d, s["headline"], F(13, True), cell_w - 52 - src_w - 10)),
               font=F(13, True), fill=INK)
        d.text((x + 44, y + 21), trunc(d, s["body"], F(10), cell_w - 52), font=F(10), fill=(60, 60, 60))
        d.text((x + cell_w - 8 - src_w, y + 3), src, font=F(8), fill=GRAY)

    # ---------- also list ----------
    ay = 824
    d.text((10, ay), "ALSO ON 28 NOVEMBER", font=F(12, True), fill=RED)
    also = DATA["also"]
    for i, (n, head, src) in enumerate(also):
        col, row = i % 2, i // 2
        x = 10 + col * 502
        y = ay + 18 + row * 11
        d.text((x, y), "%d." % n, font=F(10, True), fill=RED)
        d.text((x + 22, y), trunc(d, head, F(10), 502 - 22 - d.textlength(" — " + src, font=F(10)) - 4) + " — " + src,
               font=F(10), fill=INK)

    # ---------- footer: date check + how sure + left out ----------
    fy = 968
    d.line([8, fy, W - 8, fy], fill=LINE, width=1)
    d.text((10, fy + 5), "DATE CHECK: Every story on this page happened, or was first reported, on Saturday 28 November 2026.",
           font=F(11, True), fill=INK)
    d.text((10, fy + 19), "LEFT OUT AS OTHER DAYS' NEWS: " + DATA["left_out"], font=F(10), fill=GRAY)
    d.text((10, fy + 32), "HOW SURE:  CONFIRMED = 2+ major outlets  ·  OFFICIAL = on the record  ·  REPORTED = 1 outlet.",
           font=F(10), fill=GRAY)
    d.text((10, fy + 45), DATA["sources_line"] + "  ·  Drawn in code, 28 Nov 2026.",
           font=F(10), fill=GRAY)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    import hashlib
    b = open(out, "rb").read()
    print("entry.png: %d bytes, sha256 %s" % (len(b), hashlib.sha256(b).hexdigest()))
    print("size:", img.size)

if __name__ == "__main__":
    main()
