"""Draws the site's pictures from the game's jewels (TileView.swift in the app): the ring as an SVG, one gold jewel as
the icon, and the PNGs, which Google Chrome renders.

    uv run --no-project tools/draw.py
"""

import math
import random
import subprocess
import tempfile
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
METALS = {
    "gold": ((0.62, 0.36, 0.02), (1, 0.93, 0.55)),
    "platinum": ((0.33, 0.43, 0.6), (0.95, 0.98, 1)),
}


def shade(metal, at):
    at = min(1, max(0, at))
    return "#" + "".join(f"{round(255 * (a + (b - a) * at)):02x}" for a, b in zip(*METALS[metal]))


def corners(x, y, radius, turned):
    angles = [(i + turned) * math.pi / 6 for i in range(12)]
    return [(x + radius * math.sin(a), y - radius * math.cos(a)) for a in angles]


def polygon(points, look):
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in points)}" {look}/>'


def jewel(metal, x, y, radius):
    outer, inner = corners(x, y, radius, 0.5), corners(x, y, radius * 0.7, 1)
    parts = []
    for i in range(12):
        j = (i + 1) % 12
        for facet, base in (((outer[i], outer[j], inner[i]), 0.38), ((inner[i], inner[j], outer[j]), 0.56)):
            dx, dy = sum(p[0] for p in facet) / 3 - x, sum(p[1] for p in facet) / 3 - y
            light = (-0.5 * dx - 0.87 * dy) / max(1, math.hypot(dx, dy))
            colour = shade(metal, base + 0.42 * light)
            parts.append(polygon(facet, f'fill="{colour}" stroke="#fff" stroke-opacity=".18" stroke-width=".5"'))
    parts.append(polygon(inner, f'fill="url(#{metal})" stroke="#fff" stroke-opacity=".55"'))
    return "".join(parts)


def tops():
    return "".join(
        f'<linearGradient id="{m}" x1=".2" y1=".05" x2=".8" y2=".95">'
        f'<stop stop-color="{shade(m, 1)}"/><stop offset=".5" stop-color="{shade(m, 0.72)}"/>'
        f'<stop offset="1" stop-color="{shade(m, 0.86)}"/></linearGradient>'
        for m in METALS
    )


def ring(x, y, size):
    """One gold jewel and six platinum ones around it, `size` across."""
    radius, away = size * 0.158, size * 0.34
    around = [(x + away * math.sin(i * math.pi / 3), y - away * math.cos(i * math.pi / 3)) for i in range(6)]
    return jewel("gold", x, y, radius) + "".join(jewel("platinum", *place, radius) for place in around)


def svg(width, height, body, defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">'
        f"<defs>{tops()}{defs}</defs>{body}</svg>\n"
    )


def sky(width, height, stars):
    place = random.Random(7)
    dots = "".join(
        f'<circle cx="{place.uniform(0, width):.0f}" cy="{place.uniform(0, height):.0f}" '
        f'r="{place.uniform(0.6, 2):.1f}" fill="#fff" fill-opacity="{place.uniform(0.25, 0.8):.2f}"/>'
        for _ in range(stars)
    )
    return f'<rect width="{width}" height="{height}" fill="url(#sky)"/>{dots}'


SKY = (
    '<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#050817"/><stop offset="1" stop-color="#0d0f29"/>'
    "</linearGradient>"
)


def png(name, width, height, picture):
    with tempfile.TemporaryDirectory() as folder:
        page = Path(folder) / "page.html"
        page.write_text(f"<!doctype html><style>body{{margin:0}}svg{{display:block}}</style>{picture}")
        subprocess.run(
            [CHROME, "--headless", f"--user-data-dir={folder}/profile", "--hide-scrollbars",
             "--force-device-scale-factor=1", f"--window-size={width},{height}",
             f"--screenshot={SITE / name}", page.as_uri()],
            check=True, capture_output=True, timeout=60,
        )


(SITE / "jewels.svg").write_text(svg(480, 480, ring(240, 240, 480)))
(SITE / "icon.svg").write_text(svg(64, 64, jewel("gold", 32, 32, 31)))
png("preview.png", 1200, 630, svg(1200, 630, sky(1200, 630, 130) + ring(600, 315, 560), SKY))
png("apple-touch-icon.png", 180, 180, svg(180, 180, sky(180, 180, 0) + jewel("gold", 90, 90, 68), SKY))
