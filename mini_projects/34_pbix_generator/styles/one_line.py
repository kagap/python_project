"""Radical minimalism: a black page, one glowing line from edge to edge, one giant number, one sentence. The pages are small dots at the bottom; every page has one colour. An item may carry "glow" = points from 0 to 1, drawn as light behind the real line."""
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from pbiart_scenes import H, S, W, box, font, oval, tabs, write

COLOUR = dict(ice="#7FE3FF", now="#FF5A3C", breath="#7CFF9B", pace="#FFC93C", details="#8A8F98", about="#8A8F98")
STYLE = dict(tab_boxes=[[370 + i * 90, 682, 90, 26] for i in range(6)], tab_size=11, body=[110, 60, 1060, 580], font="Segoe UI", NAVY="#000000", TEAL="#7FE3FF", ACCENT="#FF5A3C", INK="#F2F4F7", MUTED="#8A8F98", BG="#000000", CARD="#000000", EDGE="#000000",
             nav_text="#9AA0AA", nav_active_text="#FFFFFF", radius=0, border=0, dark=True, title_card=False, top_slicers=False, callout="TEAL", flat=True,
             heat=("#000000", "#444444", "#FFFFFF"), heat_text="ink", donut_bottom=True, series=["#7FE3FF", "#FF5A3C", "#7CFF9B", "#FFC93C", "#F2F4F7", "#8A8F98", "#B79CFF", "#FF9AC1"])


def scene(im, d, st, keys, active, title, data):
    col = COLOUR.get(active, "#8A8F98")
    page = st.get("pages", {}).get(active, {}) if isinstance(st.get("pages"), dict) else {}
    for x, y, w, h, it in page.get("free", []):
        pts = it.get("glow")
        if not pts:
            continue
        lay = Image.new("RGB", (W, H), "#000000")
        q = [(x + a * w, y + h - b * h) for a, b in pts]
        g = ImageDraw.Draw(lay)
        g.line(q, fill=col, width=9, joint="curve")
        wide = lay.filter(ImageFilter.GaussianBlur(34)).point(lambda v: min(255, int(v * 1.5)))
        near = lay.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.55))
        im.paste(ImageChops.add(wide, near).resize(im.size, Image.BICUBIC))
    if active in ("details", "about"):
        box(d, 0, 40, W, 1, "#2A2D33")
    for (x, y, w, h), k in zip(tabs(st, len(keys)), keys):
        oval(d, x + w / 2, y - 5, 5 if k == active else 3, col if k == active else "#565B64")
