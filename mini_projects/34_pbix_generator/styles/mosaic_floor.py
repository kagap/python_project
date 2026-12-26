"""A Roman mosaic floor: every page is laid from some 36,000 small stones, with a wave border, one big figure on each page (dolphin, amphora, ship, sun, a hole in the floor) and seven medallions in the right border for the pages.
The picture is first painted flat, then each stone takes the colour under its middle. The coast of the map: Natural Earth, public domain, a square for each quarter of a degree."""
import base64
import math
import random
import zlib

import numpy as np
from PIL import Image, ImageDraw

from pbiart_scenes import H, S, W, box, fit, font, oval, write

CREAM, PALE, OCHRE, TERRA, BLACK, SEA, DEEP, SAND = "#EFE4CB", "#F6EEDC", "#D29A3A", "#B0432A", "#2A2522", "#6FA3B0", "#255C73", "#DCC79E"
MED = [(1210, 60 + i * 100) for i in range(7)]
STYLE = dict(tab_boxes=[[x - 40, y - 14, 80, 28] for x, y in MED], tab_size=14, body=[56, 128, 1076, 548], font="Georgia", NAVY=BLACK, TEAL=DEEP, ACCENT=TERRA, INK=BLACK, MUTED="#4A413A", BG=CREAM, CARD=PALE, EDGE=CREAM,
             nav_text=BLACK, nav_active_text="#FFFFFF", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#F3EAD6", "#E2AE57", "#C4563A"), heat_text="ink", donut_bottom=True, series=[DEEP, TERRA, OCHRE, BLACK, "#7C8C4A", "#8C5A3C", "#6FA3B0", "#A9762B"])
T = 5                                       # size of a stone
MAP = (30, 30, 1116, 660, -25, 62, 20, 60)  # x, y, w, h of the map and its degrees
LAND = 'c-pm?zi!_)5XX<9Qw3;RdCU+%MwcuFVxUWb8j&+~?Hklv)&L#Sp^X@{fR_O70~Bz8zCa(KfSIAln4xP?%kYp+jnWQb5Jgu~Bqd5e{`(CfVE<(4WB!iE)A4%;uoxw(A)r9taLHW@_ZjfMh4B$I2vro`13Tj-)Gd%GEXP%Sw}Wfbw}fFca|>_<Fati9cR4_6fodS0j4(~WpUWSLeW6?j-z4Cp5$+1LKKLREU#Z&BjJ6op_bLj1Tr>4iGdjYoj=|Szb0PPll^fs0;7=NJeOJOq&_?0Hz=TWBwX}<xv1hI;-XK4uB04iP!}#$)E{&%`l&Gyx|HCSL;t8T9d?xgMcNIbkhPu-*YuY4C@9FF2mvfe$`5um2_^^DQ0e`8YSX%SqF@uCR2$mW?xL~^}nBwW#7<SD^4E*nj3v=y`3U;7;nudG5-FKk5jKhdK<+$JFtHE!u3lGv=<IIR>xo}Zqc+6&8spPH@#0<DX`R*|&vfx_5zj-pJ50;^i((XD7#(`wRWXwdpHvxEHWv&3sGDD2Xh33KINhOM0Sk5f!Tv(cLfw^#Txkt0%DsVP<;eFTw9s?vFKEf^F@3w*K_XN|om=71Y1x&Yr$u@8xCkJ4<4eWiVj<<l#LCa4v;K8igtS7dE7cw^(1-S{Ya~FTm=|s|Iz>Id<4DNxAqpjkR8Cwv2VdnA7{KEv-@BYv_mS7M*voIYM;jEB7@YAo+2xF>KRA&wJz^t<Bm2#q;aVr47L{?h$O0)>;Y$o1-A0eM$;~`<cb7Kdg>8Jx2qwy=7NvmN2joD)@5{O#@IKkXYZ{2R8wkHd-(X|0<s{~;RzU@4!J)2S)Z^4cfU(|V2j@!M2OAFsrM|h(n!q_+1=v`(FDeVrZG`3#A7>0=r-#J6D6>N(txG8O5g?>~D4RhG{%q*RKL(ZaC$W+ZVUbbGC=`Ud;%qLON8KJ&_m7=<?&T;L#XX;L+t*bX+6%7xiQ+o+t_H$b8VK)fZSm3bt?VS6D)jL?&(77XxetnGp!1wNZUTwOLX}D;g;_t5X=)nWS4W?kiWg&EZ0n-h5fP-;n(n^Q8nNO_XYJ_i$Fvyoqz^MxtE2(BeXMdD6Qt_U<Fxh}{XDarp-aR$C6<oQ0aJc=JRbjX=yRFMBnN=8O!Jk$PZaqIt%q)!g^0RoeTV%sjxC;~>n43!l|GhZN87z13nGJnL6x=Of4y)QqU6T&+S5<(M`-_vVEmkF-@`X;YYJ3H%TKO?l54L7!xV>}C8xlIZxp^xsOjMkN;5}ny3qcJsKWOKCr>ph|OgfXJG)&bFeF(wocxc?2RqLP*&O8UgEFnYiBzju6u@veR%yE$RM&T1eGyqQ#`BMg5dltBsoSW8(G+a0-GYLB{(PL#S^C?cBn37=C<-*eHM)>rY5AId4#^8DlcM-T*!@?steXv#mQl_k{R3EH3`J3Q5X23Xx=Ie0Xy||m`Z!F=<ZQ#}TcN>^B>z0LQSZ~<2V6^<PFf8Che?jwddCp_BWP4#@M~gCG{wBz4V+VKO4+!%Yng3bX(V{ztfmX$v^TjElZ9WWCcfBdYY%9ZG&RCe*R8ps5TZf5-?5X3h(i5jC812G=zB`%VP#DcM$Nkd6Bo%I^MHw%3?Pfgzc$S2DHKo4^4p#m)D1HXQl5lI_KXpwOhdcA+FDN)%O%(nX?o}@+)g=%UT=P&_Jj2w&O`Ghm*aB|&Y(B)AFx)tKIFdAst&Rdq!WFI#({O`j*bXk&CvT*`!b)7NFaq;(eN0E%P3;C8=?QfkX1oVjBw?qm+9en0z-`iXg05pD(oYj)v!5J>rx+b_;CcneY@Wg{3oi4`=oj$+2cZ_B'


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def curve(pts, closed=True, n=10):
    """A smooth line through the points (Catmull-Rom)."""
    p, out = list(pts), []
    m = len(p)
    for i in range(m if closed else m - 1):
        a, b, c, d = (p[(i + k) % m] if closed else p[min(max(i + k, 0), m - 1)] for k in (-1, 0, 1, 2))
        for j in range(n):
            t = j / n
            out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return out if closed else out + [p[-1]]


class Cartoon:
    """The flat picture under the stones, one pixel for one unit of the page."""

    def __init__(self, ground):
        self.im = Image.new("RGB", (W, H), ground)
        self.d = ImageDraw.Draw(self.im)

    def shape(self, pts, fill, at=(0, 0), k=1.0, line=BLACK, width=5, smooth=True, flip=False):
        q = [(at[0] + (-x if flip else x) * k, at[1] + y * k) for x, y in (curve(pts) if smooth else pts)]
        self.d.polygon(q, fill=fill)
        if line:
            self.d.line(q + [q[0], q[1]], fill=line, width=width, joint="curve")

    def line(self, pts, fill, width, at=(0, 0), k=1.0, smooth=True):
        self.d.line([(at[0] + x * k, at[1] + y * k) for x, y in (curve(pts, False) if smooth else pts)], fill=fill, width=width, joint="curve")

    def disc(self, x, y, r, fill):
        self.d.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def border(c):
    d = c.d
    d.rectangle((0, 0, W, H), outline=BLACK, width=5)
    d.rectangle((5, 5, W - 6, H - 6), outline=TERRA, width=5)
    d.rectangle((10, 10, W - 11, H - 11), outline=PALE, width=10)
    d.rectangle((20, 20, 1150, H - 21), outline=BLACK, width=5)
    d.rectangle((1151, 10, W - 11, H - 11), fill=OCHRE, outline=BLACK, width=5)
    for y in range(20, H - 20, 20):         # small triangles at both sides of the medallions
        for x, s in ((1156, 1), (W - 17, -1)):
            d.polygon([(x, y), (x, y + 20), (x + 11 * s, y + 10)], fill=TERRA)


def lay(im, c, seed, calm):
    """The stones: a small crooked square in the colour of the flat picture under its middle; quiet stones where `calm` boxes hold charts."""
    rnd, px, d = random.Random(seed), c.im.load(), ImageDraw.Draw(im)
    d.rectangle((0, 0, W * S, H * S), fill="#A99A80")
    for j in range(H // T):
        for i in range(W // T):
            x, y = i * T, j * T
            base = px[min(x + T // 2, W - 1), min(y + T // 2, H - 1)]
            quiet = any(a <= x < a + w and b <= y < b + h for a, b, w, h in calm)
            v = rnd.uniform(-4, 4) if quiet else rnd.uniform(-15, 13)
            col = tuple(max(0, min(255, round(q + v + rnd.uniform(-2, 2)))) for q in base)
            if quiet:
                d.rectangle((x * S, y * S, (x + T) * S, (y + T) * S), fill=tuple(round(q * .94) for q in col))
            g = lambda: rnd.uniform(.1, .75 if quiet else 1.0)
            d.polygon([((x + g()) * S, (y + g()) * S), ((x + T - g()) * S, (y + g()) * S), ((x + T - g()) * S, (y + T - g()) * S), ((x + g()) * S, (y + T - g()) * S)], fill=col)


def carved(d, x, y, text, size, fill=TERRA, width=1000, anchor="lm", name="CASTELAR.TTF"):
    f = fit(d, text, name, size, width)
    write(d, x + .9, y + 1.1, text, f, "#FFFFFF", anchor)
    write(d, x - .7, y - .8, text, f, "#3A1A10", anchor)
    write(d, x, y, text, f, fill, anchor)


def slab(d, x, y, w, h):
    """A marble plate let into the floor."""
    box(d, x - 3, y - 3, w + 6, h + 6, BLACK)
    box(d, x, y, w, h, "#F7F1E3")
    box(d, x + 5, y + 5, w - 10, h - 10, None, outline="#C9B78F", line=1)


def dolphin(c, x, y, k, flip=False):
    a = dict(at=(x, y), k=k, flip=flip)
    c.shape([(-92, 96), (-128, 84), (-150, 100), (-124, 106), (-118, 122), (-132, 150), (-100, 138), (-82, 112)], TERRA, **a)                  # the tail
    c.shape([(-20, -78), (-16, -122), (14, -138), (6, -110), (30, -78)], TERRA, **a)                                                         # the fin of the back
    c.shape([(-92, 104), (-88, 40), (-60, -30), (-10, -78), (50, -84), (92, -58), (108, -28), (142, -8), (150, 8), (118, 12), (84, 14), (40, 10), (0, 20), (-40, 56), (-74, 112)], DEEP, **a)
    c.shape([(-76, 100), (-62, 56), (-30, 16), (10, -4), (56, -10), (100, -2), (120, 8), (84, 14), (40, 10), (0, 20), (-40, 56)], PALE, line=None, **a)
    c.shape([(10, 6), (4, 46), (24, 62), (30, 34), (44, 8)], TERRA, **a)
    s = -1 if flip else 1
    c.disc(x + s * 80 * k, y - 34 * k, 9 * k, PALE)
    c.disc(x + s * 80 * k, y - 34 * k, 5 * k, BLACK)


def waves(c, x0, x1, y, col, n=40):
    for x in range(x0, x1, n):
        c.line([(x, y), (x + n * .3, y - 8), (x + n * .55, y), (x + n * .8, y + 4), (x + n, y)], col, 5)


def amphora(c, cx, top, k):
    prof = [(34, 0), (40, 10), (30, 20), (26, 40), (27, 92), (44, 118), (86, 148), (112, 200), (112, 262), (92, 338), (60, 410), (30, 466), (22, 496), (30, 516), (24, 530)]
    p = curve(prof, False)
    full = [(cx + x * k, top + y * k) for x, y in p] + [(cx - x * k, top + y * k) for x, y in reversed(p)]
    for s in (-1, 1):
        c.line([(s * 30, 26), (s * 70, 18), (s * 96, 50), (s * 92, 104), (s * 74, 140)], BLACK, round(26 * k), (cx, top), k)
        c.line([(s * 30, 26), (s * 70, 18), (s * 96, 50), (s * 92, 104), (s * 74, 140)], TERRA, round(14 * k), (cx, top), k)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon(full, fill=255)
    skin = Cartoon(TERRA)
    X = lambda v: cx + v * k
    Y = lambda v: top + v * k
    skin.d.rectangle((X(-130), Y(0), X(130), Y(20)), fill=BLACK)
    for a, b, col in ((104, 112, BLACK), (166, 176, BLACK), (270, 280, BLACK), (288, 296, BLACK), (400, 540, BLACK), (176, 270, OCHRE)):
        skin.d.rectangle((X(-130), Y(a), X(130), Y(b)), fill=col)
    for i in range(-5, 6):                  # tongues on the shoulder and rays at the foot
        skin.d.ellipse((X(i * 20 - 6), Y(120), X(i * 20 + 6), Y(160)), fill=BLACK)
        skin.d.polygon([(X(i * 22 - 11), Y(400)), (X(i * 22 + 11), Y(400)), (X(i * 22), Y(316))], fill=BLACK)
    im2 = Cartoon(OCHRE)
    dolphin(im2, X(0), Y(222), .52 * k)
    skin.im.paste(im2.im.crop((round(X(-112)), round(Y(178)), round(X(112)), round(Y(268)))), (round(X(-112)), round(Y(178))))
    c.im.paste(skin.im, (0, 0), mask)
    c.d.line(full + full[:2], fill=BLACK, width=6, joint="curve")


def ship(c, x, y, k):
    a = dict(at=(x, y), k=k)
    c.line([(150, 0), (150, -250)], BLACK, round(10 * k), (x, y), k, False)
    c.line([(40, -226), (262, -226)], BLACK, round(9 * k), (x, y), k, False)
    c.shape([(46, -220), (256, -220), (272, -140), (262, -62), (150, -40), (38, -62), (28, -140)], PALE, **a)
    for i in range(1, 5):
        c.line([(46 + i * 42 - 6, -218), (36 + i * 45, -140), (46 + i * 42, -52)], TERRA, round(10 * k), (x, y), k)
    c.disc(x + 150 * k, y - 138 * k, 34 * k, BLACK)
    c.disc(x + 150 * k, y - 138 * k, 27 * k, OCHRE)
    for i in range(8):
        w = i * math.pi / 4
        c.d.line((x + 150 * k, y - 138 * k, x + (150 + 25 * math.cos(w)) * k, y + (-138 + 25 * math.sin(w)) * k), fill=TERRA, width=5)
    for i in range(9):                      # the oars
        c.line([(50 + i * 26, 14), (26 + i * 26, 86)], "#8C5A3C", round(6 * k), (x, y), k, False)
    c.shape([(-46, -74), (-26, -96), (-34, -60), (-14, -18), (40, -4), (150, 0), (262, -6), (300, -20), (330, -12), (356, 6), (318, 16), (290, 44), (230, 58), (60, 58), (4, 40), (-30, -6)], TERRA, **a)
    c.line([(-16, 4), (60, 22), (150, 26), (240, 22), (296, 8)], OCHRE, round(10 * k), (x, y), k)
    c.disc(x + 296 * k, y - 2 * k, 9 * k, PALE)
    c.disc(x + 298 * k, y - 2 * k, 5 * k, BLACK)


def sun(c, x, y, r):
    for i in range(24):
        w, l = i * math.pi / 12, r * (2.1 if i % 2 else 1.72)
        u = math.pi / 26
        c.shape([(x + r * math.cos(w - u * 1.6), y + r * math.sin(w - u * 1.6)), (x + l * math.cos(w), y + l * math.sin(w)), (x + r * math.cos(w + u * 1.6), y + r * math.sin(w + u * 1.6))], OCHRE if i % 2 else TERRA, smooth=False, width=5)
    c.disc(x, y, r + 5, BLACK)
    c.disc(x, y, r, OCHRE)
    c.disc(x, y, r * .86, "#EBC169")
    for s in (-1, 1):
        c.line([(x + s * r * .16, y - r * .3), (x + s * r * .36, y - r * .4), (x + s * r * .56, y - r * .28)], BLACK, 6)
        c.shape([(x + s * r * .18, y - r * .12), (x + s * r * .36, y - r * .22), (x + s * r * .54, y - r * .12), (x + s * r * .36, y - r * .04)], PALE, width=5)
        c.disc(x + s * r * .36, y - r * .12, r * .08, BLACK)
        c.disc(x + s * r * .5, y + r * .24, r * .12, "#DD8E55")
    c.line([(x + r * .02, y - r * .2), (x - r * .1, y + r * .18), (x + r * .08, y + r * .2)], BLACK, 5)
    c.shape([(x - r * .28, y + r * .44), (x - r * .1, y + r * .38), (x, y + r * .42), (x + r * .1, y + r * .38), (x + r * .28, y + r * .44), (x, y + r * .56)], TERRA, width=4)


def coast(c):
    raw = np.unpackbits(np.frombuffer(zlib.decompress(base64.b85decode(LAND)), "u1"))[:168 * 360].reshape(168, 360)
    x0, y0, w, h, a, b, lo, hi = MAP
    px = c.im.load()
    for j in range(25, 695):
        for i in range(25, 1150):
            lon, lat = a + (i // T * T + 2.5 - x0) / w * (b - a), hi - (j // T * T + 2.5 - y0) / h * (hi - lo)
            u, v = int((lon + 26) * 4), int((61 - lat) * 4)
            if 0 <= u < 360 and 0 <= v < 168 and raw[v, u]:
                px[i, j] = (239, 228, 203)


def meander(c, x0, x1, y, col, s=5):
    """A Greek key, drawn on the grid of the stones."""
    for x in range(x0, x1 - 7 * s, 8 * s):
        for a, b, w, h in ((0, 6, 8, 1), (0, 0, 1, 6), (0, 0, 6, 1), (6, 0, 1, 5), (3, 4, 4, 1), (3, 2, 1, 3)):
            c.d.rectangle((x + a * s, y + b * s, x + (a + w) * s - 1, y + (b + h) * s - 1), fill=col)


def scene(im, d, st, keys, active, title, data):
    c = Cartoon(SEA if active == "map" else CREAM)
    calm = [dict(kinds=(355, 25, 795, 670), ages=(25, 60, 1125, 635), lands=(25, 25, 1125, 670), lost=(650, 25, 500, 670)).get(active, (25, 60, 1125, 635))] if active != "map" else []
    calm += [(x - 40, y - 40, 80, 80) for x, y in MED]
    if active == "map":
        coast(c)
        dolphin(c, 156, 200, .8)
        waves(c, 30, 190, 330, DEEP)
        waves(c, 50, 170, 60, PALE)
        waves(c, 45, 190, 350, PALE)
    elif active == "kinds":
        c.d.rectangle((25, 25, 350, 694), fill=SEA)
        c.d.rectangle((350, 25, 354, 694), fill=BLACK)
        amphora(c, 188, 72, 1.12)
        meander(c, 30, 350, 30, PALE)
        meander(c, 30, 350, 655, PALE)
    elif active == "ages":
        ship(c, 84, 505, .98)
        meander(c, 30, 1150, 30, OCHRE)
    elif active == "lands":
        sun(c, 190, 250, 92)
    elif active == "lost":
        rnd = random.Random(4)
        for x in range(25, 1150, 40):       # a chequered floor that breaks off
            for y in range(25, 695, 40):
                c.d.polygon([(x + 20, y), (x + 40, y + 20), (x + 20, y + 40), (x, y + 20)], fill=TERRA if (x // 40 + y // 40) % 2 else DEEP)
        hole = [(330 + 350 * math.cos(w) * rnd.uniform(.88, 1.02), 330 + 285 * math.sin(w) * rnd.uniform(.88, 1.03)) for w in (i * math.pi / 13 for i in range(26))]
        c.d.polygon([(max(q[0], 40), q[1]) for q in curve(hole)], fill="#8E7F68")
        c.d.rectangle((650, 25, 1150, 694), fill=CREAM)
        c.d.rectangle((645, 25, 649, 694), fill=BLACK)
    else:
        meander(c, 30, 1150, 30, OCHRE)
    border(c)
    for (x, y), k in zip(MED, keys):
        c.disc(x, y, 48, BLACK)
        c.disc(x, y, 43, PALE if k != active else TERRA)
        c.disc(x, y, 38, BLACK if k != active else OCHRE)
        c.disc(x, y, 35, PALE if k != active else TERRA)
    lay(im, c, 7 + len(active), calm)
    if active == "map":
        slab(d, 46, 508, 420, 174)
        carved(d, 64, 541, "THE ANCIENT WORLD", 32, width=386)
        for i, (t, col) in enumerate((("before 330 BC", BLACK), ("330 to 30 BC", OCHRE), ("30 BC to AD 300", TERRA), ("after AD 300", "#1E6F93"))):
            x, y = 66 + i % 2 * 190, 641 + i // 2 * 22
            box(d, x, y - 6, 12, 12, col)
            write(d, x + 20, y, t, font("georgiab.ttf", 12.5), BLACK)
    elif active == "kinds":
        carved(d, 384, 76, "SIXTY SETTLEMENTS", 66, width=740)
        carved(d, 384, 130, "FOR EACH AMPHITHEATRE", 50, BLACK, 740)
    elif active == "ages":
        carved(d, 60, 112, "ROME DOUBLES THE MAP", 58, width=1060)
        x0, y0, w, h = next(q[:4] for q in st["pages"]["ages"]["free"] if q[4]["kind"] == "areaChart")
        for yr, t in ((-1000, "1000 BC"), (-750, "750 BC"), (-550, "550 BC"), (-330, "330 BC"), (-30, "30 BC"), (300, "AD 300"), (640, "AD 640")):
            x = x0 + AX[0] + (yr + 1000) / 1700 * (w - AX[1])
            box(d, x - 1, y0 + h, 2, 8, BLACK)
            write(d, x, y0 + h + 17, t, font("georgiab.ttf", 13), BLACK, "lm" if yr == -1000 else "mm")
    elif active == "lands":
        carved(d, 46, 480, "WHO HOLDS", 40, width=300)
        carved(d, 46, 520, "THE RUINS", 40, BLACK, 300)
    elif active == "lost":
        rnd = random.Random(9)
        for _ in range(70):                 # loose stones in the hole
            w, r = rnd.uniform(0, 6.3), rnd.uniform(.72, .95)
            x, y, s = 330 + 290 * r * math.cos(w), 330 + 245 * r * math.sin(w), rnd.uniform(4, 7)
            a = rnd.uniform(0, 1.5)
            d.polygon([((x + s * math.cos(a + q * math.pi / 2)) * S, (y + s * math.sin(a + q * math.pi / 2)) * S) for q in range(4)], fill=rnd.choice((TERRA, DEEP, OCHRE, CREAM)))
        carved(d, 676, 72, "NAMED IN A TEXT,", 38, width=450)
        carved(d, 676, 114, "MISSING ON THE MAP", 38, BLACK, 450)
    else:
        carved(d, 56, 98, "THE LIST OF PLACES" if active == "details" else "ABOUT THIS FLOOR", 42, width=900)


AX = (8, 16)                                # the margins of a chart without axes
