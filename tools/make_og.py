"""Make assets/og.png (1200x630), the picture shown when the link is shared. Run by hand when the name or tagline changes:
    python -P tools/make_og.py
Needs Pillow and the Segoe UI fonts that come with Windows; the picture is committed, so nobody else has to run this."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import content as C  # noqa: E402

W, H = 1200, 630
FONTS = Path(r"C:\Windows\Fonts")


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), size)


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, width: int) -> list[str]:
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and draw.textlength(trial, font=fnt) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


img = Image.new("RGB", (W, H), "#0a1017")
px = img.load()
for y in range(H):                                              # a soft vertical gradient, darker at the top
    t = y / H
    for x in range(W):
        s = 0.55 * (x / W) * t
        px[x, y] = (int(10 + 14 * s * 4), int(16 + 44 * s * 3), int(23 + 90 * s * 2.2))
d = ImageDraw.Draw(img)
d.rectangle((0, 0, 14, H), fill="#5aa2f0")
d.rounded_rectangle((70, 70, 130, 130), radius=16, fill="#5aa2f0")
d.text((100, 101), "M", font=font("segoeuib.ttf", 40), fill="#07121f", anchor="mm")
d.text((150, 100), f"{C.SITE['name']}  ·  {C.SITE['role']}", font=font("segoeuib.ttf", 34), fill="#e8eef6", anchor="lm")
y = 190
big = font("segoeuib.ttf", 66)
for line in wrap(d, C.SITE["tagline"], big, W - 160):
    d.text((70, y), line, font=big, fill="#ffffff")
    y += 82
d.text((70, H - 110), "Five open projects on Pakistan's finance  ·  live dashboards  ·  tested code", font=font("segoeui.ttf", 30), fill="#a3b4c6")
d.text((70, H - 62), C.SITE["url"].replace("https://", "").rstrip("/"), font=font("segoeuib.ttf", 30), fill="#7bb6f5")
out = ROOT / "assets" / "og.png"
img.save(out, optimize=True)
print(out, img.size, out.stat().st_size, "bytes")
