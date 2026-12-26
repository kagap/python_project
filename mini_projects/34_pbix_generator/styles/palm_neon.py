"""Los Angeles in 1980s airbrush: a hot sunset, palms and their shadows, chrome numbers and a line of neon. A long paper ticket curls through the pages and carries charts; the pages are the coin slots of one big parking meter."""
import math

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from pbiart_scenes import FONTS, H, S, W, font

INK, PAPER, PINK, TEAL, GOLD = "#33193F", "#FFF4E2", "#FF3D8B", "#1FC8C0", "#FFC23C"
SLOT = [(1150, 176 + 56 * i) for i in range(7)]
STYLE = dict(tab_boxes=[[x + 10, y - 13, 92, 28] for x, y in SLOT], tab_size=12, body=[44, 120, 1036, 560], font="Consolas", NAVY=INK, TEAL="#7A4B8E", ACCENT=PINK, INK=INK, MUTED="#55365F", BG="#FFF4E2", CARD=PAPER, EDGE="#E9CFB8",
             nav_text="#2A2338", nav_active_text="#C4004F", radius=0, border=0, dark=False, title_card=False, top_slicers=False, callout="ACCENT", flat=True,
             heat=("#FFF4E2", "#FFC58A", "#FF5C7A"), heat_text="ink", donut_bottom=True, series=[PINK, TEAL, GOLD, "#7A4B8E", "#FF7A3C", "#4DA8FF", "#8FD14F", "#B9B2D1"])
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], "float32")
hexa = lambda v: tuple(int(max(0, min(255, q))) for q in v)


class Brush:
    def __init__(self, im, seed):
        self.im, self.r = im, np.random.default_rng(seed)

    def sky(self, stops, y0=0, y1=H):
        """Soft bands of colour from top to bottom: stops = [(0 to 1, colour)]."""
        n = int((y1 - y0) * S); t = np.linspace(0, 1, n)
        c = np.stack([np.interp(t, [q[0] for q in stops], [rgb(q[1])[k] for q in stops]) for k in range(3)], 1)
        self.im.paste(Image.fromarray(np.repeat(c[:, None], 8, 1).astype("uint8")).resize((W * S, n)), (0, int(y0 * S)))

    def mask(self, draw, blur=0):
        """draw(d) paints in white on black in page units times S."""
        q = 1 if blur < 4 else 4                                               # soft things are made small and enlarged
        m = Image.new("L", (W * S // q, H * S // q), 0); draw(ImageDraw.Draw(m), S / q)
        if blur:
            m = m.filter(ImageFilter.GaussianBlur(blur * S / q))
        return m.resize((W * S, H * S), Image.BILINEAR) if q > 1 else m

    def put(self, colour, m, alpha=1.0):
        self.im.paste(Image.new("RGB", self.im.size, colour), (0, 0), m.point(lambda v: int(v * alpha)) if alpha < 1 else m)

    def poly(self, pts, colour, alpha=1.0, blur=0):
        self.put(colour, self.mask(lambda d, k: d.polygon([(x * k, y * k) for x, y in pts], fill=255), blur), alpha)

    def oval(self, cx, cy, r, colour, alpha=1.0, blur=0, ry=None):
        self.put(colour, self.mask(lambda d, k: d.ellipse(((cx - r) * k, (cy - (ry or r)) * k, (cx + r) * k, (cy + (ry or r)) * k), fill=255), blur), alpha)

    def grain(self, amount=9):
        n = self.r.normal(0, amount, (H * S // 2, W * S // 2)).astype("float32")
        n = np.asarray(Image.fromarray(n).resize((W * S, H * S), Image.BILINEAR))
        self.im.paste(Image.fromarray(np.clip(np.asarray(self.im, "float32") + n[..., None], 0, 255).astype("uint8")))

    def sun(self, cx, cy, r, foot, top="#FFF27A", low="#FF2E7E"):
        self.oval(cx, cy, r * 1.25, "#FFD36A", .5, 40)
        y = np.linspace(0, 1, 2 * r * S)[:, None]
        ball = Image.fromarray((rgb(top) * (1 - y) + rgb(low) * y).astype("uint8")[:, None].repeat(8, 1)).resize((2 * r * S, 2 * r * S))
        m = Image.new("L", ball.size, 0); d = ImageDraw.Draw(m); d.ellipse((0, 0, m.width - 1, m.height - 1), fill=255)
        for i in range(8):                                                     # the slits get wider towards the horizon
            a = cy - r + r * (.98 + i * .135); d.rectangle((0, (a - cy + r) * S, m.width, (a - cy + r + 2 + i * 1.7) * S), fill=0)
        d.rectangle((0, (foot - cy + r) * S, m.width, m.height), fill=0)
        self.im.paste(ball, (int((cx - r) * S), int((cy - r) * S)), m)

    def palm(self, x, y, h, lean=.1, colour="#2A0F3E", alpha=1.0, blur=0, size=1.0, seed=1):
        """A fan palm of Los Angeles: a tall thin trunk and feathered leaves."""
        r = np.random.default_rng(seed)
        def draw(d, k):
            n = 40; P = lambda t: (x + lean * h * t * t, y - h * t)
            for i in range(n):
                (a, b), (c, e) = P(i / n), P((i + 1) / n); w = (h * .017 * (1.25 - .55 * i / n)) * (1 + .18 * (i % 2)); d.polygon([((a - w) * k, b * k), ((a + w) * k, b * k), ((c + w) * k, e * k), ((c - w) * k, e * k)], fill=255)
            cx, cy = P(1); L = h * .34 * size
            for a in np.linspace(-200, 20, 13):
                a = math.radians(a + r.uniform(-6, 6)); l = L * r.uniform(.85, 1.1); pts = []
                for j in range(15):
                    t = j / 14; pts.append((cx + l * t * math.cos(a), cy + l * t * math.sin(a) + l * .75 * t * t))
                d.line([(p * k, q * k) for p, q in pts], fill=255, width=max(1, int(L * .02 * k)))
                for j in range(1, 14):
                    (p, q), (p2, q2) = pts[j], pts[j + 1]; u = math.atan2(q2 - q, p2 - p); m = L * .3 * math.sin(math.pi * (j / 14) ** .7) + 2
                    for s in (-.75, .75):
                        d.polygon([(p * k, q * k), (p2 * k, q2 * k), ((p + m * math.cos(u + s)) * k, (q + m * math.sin(u + s) + m * .25) * k)], fill=255)
        self.put(colour, self.mask(draw, blur), alpha)

    def chrome(self, x, y, text, size, width=None, names="impact.ttf", shear=.16, stretch=1.0, glow="#FF2E7E", horizon=.56):
        """Letters of polished chrome with the desert in them; x, y = the left upper corner. Returns the width."""
        while True:
            f = font(names, size); l, t, r_, b = f.getbbox(text); w, h = r_ - l, b - t
            if not width or (w * stretch + shear * h) / S <= width:
                break
            size -= 2
        pad = 20 * S; m = Image.new("L", (w + 2 * pad, h + 2 * pad), 0); ImageDraw.Draw(m).text((pad - l, pad - t), text, font=f, fill=255)
        n = int((m.width * stretch) + shear * m.height)
        m = m.transform((n, m.height), Image.AFFINE, (1 / stretch, shear / stretch, -shear * m.height / stretch * .5 - 0, 0, 1, 0), Image.BICUBIC)
        yy = (np.arange(m.height) - pad) / h
        stops = [(-.2, "#1C3A8F"), (0, "#2F6BD6"), (.3, "#BFE6FF"), (horizon - .06, "#FFFFFF"), (horizon, "#FFFFFF"), (horizon + .015, "#4A1740"), (.72, "#B8386A"), (.86, "#FF9A4D"), (1, "#FFF3C4"), (1.2, "#FFF3C4")]
        wave = .03 * np.sin(np.arange(m.width) / m.width * 11)[None, :]
        t2 = yy[:, None] + wave
        fill = np.stack([np.interp(t2, [q[0] for q in stops], [rgb(q[1])[k] for q in stops]) for k in range(3)], 2)
        face = Image.fromarray(fill.astype("uint8"))
        fat = m.filter(ImageFilter.MaxFilter(2 * (S * 2) + 1)); fat = fat.filter(ImageFilter.GaussianBlur(S * .5))
        pos = (int(x * S - pad), int(y * S - pad))
        halo = Image.new("L", self.im.size, 0); halo.paste(fat, pos); self.put(glow, ImageChops.lighter(halo.resize((W, H)).filter(ImageFilter.GaussianBlur(13)).resize(self.im.size), halo.point(lambda v: 0)), .75)
        dark = Image.new("L", self.im.size, 0); dark.paste(fat, (pos[0] + 5 * S, pos[1] + 6 * S)); self.put("#2A0B3A", dark.filter(ImageFilter.GaussianBlur(S * 1.2)), .75)
        edge = Image.fromarray(np.linspace(255, 90, m.height).astype("uint8")[:, None].repeat(m.width, 1))
        self.im.paste(Image.merge("RGB", (edge, edge, edge.point(lambda v: min(255, int(v * 1.12))))), pos, fat)
        thin = m.filter(ImageFilter.MinFilter(3)); self.im.paste(face, pos, thin)
        return n / S - 2 * pad / S

    def spark(self, x, y, r):
        for a, l in ((0, r), (90, r), (45, r * .4), (135, r * .4)):
            u, v = math.cos(math.radians(a)), math.sin(math.radians(a)); q = r * .035 + .6
            self.poly([(x - u * l, y - v * l), (x - v * q, y + u * q), (x + u * l, y + v * l), (x + v * q, y - u * q)], "#FFFFFF")
        self.oval(x, y, r * .22, "#FFFFFF", .9, 4)

    def neon(self, x, y, text, size, colour=PINK, names="MAGNETOB.TTF", anchor="ls", width=None):
        while width and font(names, size).getlength(text) / S > width:
            size -= 1
        f = font(names, size)
        m = self.mask(lambda d, k: d.text((x * S, y * S), text, font=f, fill=255, anchor=anchor))
        small = m.resize((W, H)); self.put(colour, small.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(255, v * 2)).resize(self.im.size), .75)
        self.put(colour, m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(S * .6)))
        self.put("#FFFFFF", m.filter(ImageFilter.MinFilter(3)), .93)

    def write(self, x, y, text, size, colour=INK, names="consola.ttf", anchor="lm"):
        ImageDraw.Draw(self.im).text((x * S, y * S), text, font=font(names, size), fill=colour, anchor=anchor)

    # the ticket
    def shade(self, pts, blur=10, dx=10, dy=12, alpha=.45):
        self.poly([(x + dx, y + dy) for x, y in pts], "#1B0628", alpha, blur)

    def ribbon(self, path, v, colour=PAPER):
        """A curling strip of paper: path = its left edge as points, v = the way across. It is lighter or darker by how it lies."""
        p = np.array(path, float); t = np.linspace(0, len(p) - 1, 240); out = []
        for s in t:                                                            # a smooth line through the points
            i = min(int(s), len(p) - 2); u = s - i; a, b, c, e = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
            out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - e) * u * u + (3 * b - a - 3 * c + e) * u ** 3))
        out = np.array(out); v = np.array(v, float)
        self.shade([tuple(q) for q in out] + [tuple(q + v) for q in out[::-1]], 9)
        d = ImageDraw.Draw(self.im); n = v / np.linalg.norm(v)
        for a, b in zip(out, out[1:]):
            g = (b - a) / (np.linalg.norm(b - a) or 1); side = g[0] * n[1] - g[1] * n[0]
            f = .82 + .18 * abs(side); base = rgb(colour) if side <= 0 else rgb("#F2B9A0")
            q = [a, b + g * .6, b + g * .6 + v, a + v]; d.polygon([tuple(z * S) for z in q], fill=hexa(base * f + rgb("#8A3A6E") * (1 - f) * .55))
        for z in (0, 1):
            d.line([tuple((q + v * z) * S) for q in out], fill="#D9A58E", width=S)

    def sheet(self, x, y, w, h, top="roll", foot="tear"):
        """A flat piece of the ticket that holds a chart; the ends are rolled or torn off."""
        zig = lambda yy, s: [(x + i * w / 40, yy + (s * 5 if i % 2 else 0)) for i in range(41)]
        a = zig(y, -1) if top == "tear" else [(x, y), (x + w, y)]; b = zig(y + h, 1) if foot == "tear" else [(x, y + h), (x + w, y + h)]
        pts = a + b[::-1]; self.shade(pts, 12, 12, 14); self.poly(pts, PAPER)
        for q in (x + 4, x + w - 7):
            self.poly([(q, y + 4), (q + 3, y + 4), (q + 3, y + h - 4), (q, y + h - 4)], "#FFC9B0", .8)
        for end, yy in ((top, y), (foot, y + h)):
            if end == "roll":
                R = 17; n = R * 2 * S; t = np.linspace(-1, 1, n); f = np.sqrt(np.clip(1 - t * t, 0, 1)) * .5 + .5 * np.clip(1 - (t + .35) ** 2, 0, 1)
                c = rgb("#C98BA0") + (rgb("#FFFBF0") - rgb("#C98BA0")) * f[:, None]
                self.shade([(x - 6, yy - R), (x + w + 6, yy - R), (x + w + 6, yy + R), (x - 6, yy + R)], 7, 5, 9)
                self.im.paste(Image.fromarray(c.astype("uint8")[:, None].repeat(8, 1)).resize((int((w + 12) * S), n)), (int((x - 6) * S), int((yy - R) * S)))
                for r, z in ((R, "#B97A93"), (R * .72, "#FFF1DC"), (R * .45, "#B97A93"), (R * .22, "#5B2A55")):
                    ImageDraw.Draw(self.im).ellipse(((x + w + 6 - r * .5) * S, (yy - r) * S, (x + w + 6 + r * .5) * S, (yy + r) * S), fill=z)

    def bars(self, x, y, w, h):
        d = ImageDraw.Draw(self.im); q = x
        while q < x + w:
            a = self.r.choice([1, 1, 2, 3]); d.rectangle((q * S, y * S, (q + a) * S - 1, (y + h) * S), fill=INK); q += a + self.r.choice([1, 1.5, 2.5])

    def meter(self, keys, active):
        k = keys.index(active); cx = 1194; L, R = cx - 70, cx + 70
        body = lambda g: (lambda d, z: (d.rounded_rectangle(((L - g) * z, (92 - g) * z, (R + g) * z, (588 + g) * z), 26 * z, fill=255), d.ellipse(((L - g) * z, (18 - g) * z, (R + g) * z, (166 + g) * z), fill=255), d.polygon([((cx - 40) * z, 580 * z), ((cx + 40) * z, 580 * z), ((cx + 22) * z, 626 * z), ((cx - 22) * z, 626 * z)], fill=255), d.rectangle(((cx - 17) * z, 620 * z, (cx + 17) * z, 720 * z), fill=255)))
        self.put("#16041F", self.mask(lambda d, z: d.rounded_rectangle(((L - 2) * z, 40 * z, (R + 18) * z, 726 * z), 40 * z, fill=255), 14), .6)
        def metal(stops, x0, x1):
            t = np.linspace(0, 1, W * S); u = (np.arange(W * S) / S - x0) / (x1 - x0)
            c = np.stack([np.interp(u, [q[0] for q in stops], [rgb(q[1])[j] for q in stops]) for j in range(3)], 1).astype("uint8")
            return Image.fromarray(c[None]).resize((W * S, H * S), Image.NEAREST)
        self.im.paste(metal([(0, "#5B4A78"), (.12, "#F4F1FF"), (.3, "#A7A3C4"), (.55, "#E9E4F5"), (.8, "#8E7FAE"), (.93, "#FFD9C2"), (1, "#6B3F70")], L - 5, R + 5), (0, 0), self.mask(body(5)))
        self.im.paste(metal([(0, "#CFCBE2"), (.5, "#F6F3FC"), (1, "#C3B9D8")], L, R), (0, 0), self.mask(body(-4)))
        self.oval(cx, 88, 55, "#3A2A55"); self.oval(cx, 88, 50, "#FFF7E3")                       # the clock window
        d = ImageDraw.Draw(self.im); d.pieslice(((cx - 50) * S, 38 * S, (cx + 50) * S, 138 * S), 180, 214, fill="#FF3B5C")
        for i in range(13):
            a = math.radians(180 + 15 * i); d.line([((cx + 46 * math.cos(a)) * S, (88 + 46 * math.sin(a)) * S), ((cx + (36 if i % 3 == 0 else 41) * math.cos(a)) * S, (88 + (36 if i % 3 == 0 else 41) * math.sin(a)) * S)], fill=INK, width=S)
        a = math.radians(352 - 26 * k); d.line([(cx * S, 88 * S), ((cx + 40 * math.cos(a)) * S, (88 + 40 * math.sin(a)) * S)], fill="#E0104E", width=int(2.4 * S)); self.oval(cx, 88, 4, INK)
        self.write(cx, 112, "TIME LEFT", 8.5, INK, "consolab.ttf", "mm")
        self.poly([(cx - 40, 48), (cx - 8, 40), (cx - 26, 130), (cx - 46, 108)], "#FFFFFF", .35, 1)
        for i, (x, y) in enumerate(SLOT):
            d = ImageDraw.Draw(self.im); on = i == k
            d.rounded_rectangle(((L + 5) * S, (y - 23) * S, (R - 5) * S, (y + 25) * S), 8 * S, fill="#FFE9B0" if on else "#E4DFF0", outline="#8E7FAE", width=S)
            d.rounded_rectangle(((x - 9) * S, (y - 18) * S, (x + 3) * S, (y + 20) * S), 4 * S, fill="#8F86A8"); d.rounded_rectangle(((x - 5) * S, (y - 15) * S, (x) * S, (y + 17) * S), 2 * S, fill="#1A0E26")
            if on:
                m = self.mask(lambda q, z: q.ellipse(((x - 24) * z, (y - 20) * z, (x + 18) * z, (y + 22) * z), fill=255)); ImageDraw.Draw(m).rectangle(((x - 2) * S, 0, W * S, H * S), fill=0)
                self.put("#8A5200", ImageChops.offset(m, -S, S)); self.put(GOLD, m); self.oval(x - 12, y - 3, 5, "#FFF6C9", .8, 1.5)


def scene(im, d, st, keys, active, title, data):
    b = Brush(im, 30 + keys.index(active))
    if active == "sunset":
        b.sky([(0, "#2B1055"), (.3, "#8A1F82"), (.62, "#FF3F7F"), (.85, "#FF8A3D"), (1, "#FFD45C")], 0, 470)
        b.sun(300, 372, 208, 470); b.sky([(0, "#7A1B6E"), (.25, "#421058"), (1, "#1A0730")], 470, H)
        for i in range(16):
            y = 474 + i * i * .95; w = 200 - i * 9 + 24 * (i % 3); b.poly([(300 - w, y), (300 + w, y), (300 + w * .9, y + 1 + i * .22), (300 - w * .9, y + 1 + i * .22)], "#FF6E8A", .55 - i * .026)
        for x, h, l, z in ((30, 205, .1, 3), (92, 150, -.08, 4), (560, 190, -.12, 5), (508, 130, .1, 6)):
            b.palm(x, 474, h, l, "#260A3A", size=.9, seed=z)
        b.poly([(0, 468), (W, 468), (W, 473), (0, 473)], "#260A3A")
        b.ribbon([(1300, 215), (1130, 232), (1010, 196), (900, 236), (760, 262)], (30, 46))
        b.sheet(598, 262, 482, 440, "roll", "tear"); b.write(620, 292, "WHY PEOPLE PAY", 15, INK, "consolab.ttf"); b.write(1058, 292, "2014 TO 2026", 11, INK, anchor="rm")
        b.grain(); b.chrome(36, 34, "26.2 MILLION", 176, 1050, stretch=1.12); b.spark(108, 44, 34); b.spark(1012, 176, 22)
        b.neon(44, 240, "parking tickets in Los Angeles", 44, "#FF1F7E", width=535)
    elif active == "sweep":
        b.sky([(0, "#FF9FB2"), (.55, "#FFC2A8"), (1, "#FFD9A6")])
        b.palm(980, 860, 900, -.55, "#B0407E", .34, 5, 1.0, 11); b.palm(-40, 800, 760, .42, "#B0407E", .30, 6, 1.1, 12)
        b.sky([(0, "#1FC8C0"), (.5, "#1193AE"), (1, "#0B5E8C")], 648, H)
        for i in range(60):
            x, y = b.r.uniform(-20, 1120), b.r.uniform(656, 716); w = b.r.uniform(18, 60); b.poly([(x, y), (x + w / 2, y - 2.2), (x + w, y), (x + w / 2, y + 1.6)], "#D9FFF8", .5)
        b.poly([(0, 640), (W, 640), (W, 649), (0, 649)], "#FFF4E2")
        b.ribbon([(1300, 40), (1160, 80), (1100, 24), (1020, 10), (900, -30)], (24, 60)); b.sheet(706, 26, 374, 214, "tear", "roll")
        b.grain(); b.chrome(40, 34, "8, 10, 12", 158, 610, stretch=1.15, glow="#FF7A3C"); b.spark(70, 40, 28)
    elif active == "money":
        b.sky([(0, "#12062B"), (.5, "#3A0F5C"), (.75, "#A3216F"), (1, "#FF5A6E")], 0, 420); b.sky([(0, "#1A0A33"), (1, "#0C0418")], 420, H)
        r = b.r; x = 0
        while x < 560:                                                         # downtown
            w, h = r.uniform(16, 38), r.uniform(20, 70) + (80 if 230 < x < 400 else 0); b.poly([(x, 420), (x, 420 - h), (x + w, 420 - h), (x + w, 420)], "#1A0A33")
            for _ in range(int(h / 9)):
                p, q = x + r.uniform(3, w - 5), 420 - r.uniform(6, h - 4); b.poly([(p, q), (p + 2, q), (p + 2, q + 3), (p, q + 3)], "#FFD98A")
            x += w + 1
        for i in range(9):                                                     # lights of the cars on the freeway
            c = ("#FF2E5E", "#FFB45C")[i % 2]; x0 = 250 + i * 6; x1 = -60 + i * 88; b.poly([(x0, 424), (x0 + 1.5, 424), (x1 + 13, 724), (x1, 724)], c, .8, 1); b.poly([(x0, 424), (x0 + 1, 424), (x1 + 26, 724), (x1 - 12, 724)], c, .3, 6)
        b.poly([(24, 452), (486, 452), (486, 706), (24, 706)], "#16082B", .82, 3)
        b.palm(20, 430, 300, .1, "#0C0418", seed=7, size=.95); b.palm(478, 430, 236, -.1, "#0C0418", seed=8)
        b.ribbon([(1300, 560), (1180, 610), (1100, 560), (1040, 640), (980, 690)], (26, 50)); b.sheet(516, 34, 566, 640, "roll", "tear")
        b.write(540, 68, "PRICE LIST", 17, INK, "consolab.ttf"); b.bars(846, 58, 210, 20)
        b.grain(); b.chrome(34, 52, "$293", 230, 440, stretch=1.1); b.spark(66, 60, 34); b.neon(42, 300, "in the bus lane", 40, "#37E0D8", width=430)
    elif active == "cars":
        b.sky([(0, "#13A6B8"), (.32, "#7FE0D0"), (.55, "#FFE3B0"), (1, "#FF9E8A")], 0, H); b.oval(200, 170, 120, "#FFF6D0", .8, 26)
        b.palm(710, 372, 330, .1, "#0E6F86", .8, seed=21); b.palm(40, 372, 300, -.05, "#0E6F86", .8, seed=22)
        b.poly([(0, 352), (W, 352), (W, 372), (0, 372)], "#E46A7C"); b.oval(380, 366, 330, "#5A1746", .55, 9, 11)
        X = lambda x, y: (60 + x, 356 - y)                                     # an invented wedge of the eighties
        b.poly([X(0, 26), X(8, 72), X(60, 82), X(200, 86), X(262, 128), X(404, 128), X(470, 86), X(626, 60), X(640, 40), X(636, 22), X(4, 20)], "#E8113F")
        b.poly([X(4, 46), X(638, 42), X(636, 22), X(4, 20)], "#8E0635"); b.poly([X(10, 72), X(200, 83), X(470, 83), X(622, 58), X(470, 74), X(200, 74)], "#FFB0A8", .9, 1.5)
        b.poly([X(216, 88), X(266, 122), X(332, 122), X(332, 88)], "#1C1236"); b.poly([X(340, 88), X(340, 122), X(400, 122), X(450, 88)], "#1C1236"); b.poly([X(236, 92), X(268, 118), X(290, 118), X(258, 92)], "#8FE8F0", .8, 1); b.poly([X(352, 92), X(384, 118), X(396, 118), X(372, 92)], "#8FE8F0", .7, 1)
        for i in range(5):
            b.poly([X(120 + i * 13, 62), X(126 + i * 13, 62), X(116 + i * 13, 48), X(110 + i * 13, 48)], "#4A0420")
        b.poly([X(2, 58), X(26, 60), X(26, 50), X(1, 48)], "#FFD23C"); b.poly([X(606, 56), X(630, 50), X(632, 43), X(606, 46)], "#FFF6D0")
        for x in (118, 520):
            b.oval(60 + x, 334, 37, "#2A0820"); b.oval(60 + x, 336, 32, "#120810"); b.oval(60 + x, 336, 19, "#E9E4F5"); b.oval(60 + x, 336, 14, "#8E7FAE")
            for a in range(5):
                b.oval(60 + x + 9 * math.cos(a * 1.257), 336 + 9 * math.sin(a * 1.257), 3, "#241634")
        b.ribbon([(1300, 330), (1180, 280), (1110, 350), (1030, 300), (960, 330)], (26, 52)); b.sheet(778, 30, 304, 662, "tear", "roll")
        b.grain(6); b.chrome(34, 26, "8 IN 10", 112, 400, stretch=1.12, glow="#FFFFFF"); b.spark(60, 32, 24); b.neon(40, 168, "have no colour", 48, "#D1004F", width=420)
    elif active == "streets":
        b.sky([(0, "#0D0420"), (.7, "#25093F"), (1, "#5A1458")])
        for i in range(24):                                                    # a neon grid on the ground
            x = -200 + i * 72; b.poly([(560 + (x - 560) * .55, 600), (561 + (x - 560) * .55, 600), (x + 2, 724), (x, 724)], "#FF3D8B", .28)
        for i in range(6):
            y = 600 + i * i * 4.6; b.poly([(0, y), (W, y), (W, y + 1), (0, y + 1)], "#FF3D8B", .28)
        b.poly([(470, 8), (1096, 8), (1096, 712), (470, 712)], "#0D0420", .8, 8)
        b.ribbon([(-60, 660), (60, 640), (160, 690), (270, 640), (400, 680), (500, 740)], (14, 44))
        b.grain(7); b.chrome(34, 34, "THE MAP", 104, 400, stretch=1.1); b.spark(60, 38, 24); b.neon(40, 172, "of the usual reason", 32, "#37E0D8", width=400)
    else:
        b.sky([(0, "#8A1F82"), (.5, "#FF3F7F"), (1, "#FFB05C")]); b.palm(1010, 900, 900, -.3, "#5A1458", .4, 5, seed=31)
        b.sheet(36, 100, 1052, 590, "roll", "tear"); b.grain(6); b.neon(44, 62, "Every row" if active == "details" else "The small print", 48, "#FFF27A", width=700)
    b.meter(keys, active)
