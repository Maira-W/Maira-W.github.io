"""Make the pictures shown when a link is shared (1200x630): assets/og.png for the home page and assets/og/<project>.png for each case study.
Run by hand when a name, title or cover picture changes:
    python -P tools/make_og.py
Needs Pillow and the Segoe UI fonts that come with Windows; the pictures are committed, so nobody else has to run this."""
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


def background() -> Image.Image:
    img = Image.new("RGB", (W, H), "#0a1017")
    px = img.load()
    for y in range(H):                                              # a soft gradient, darker at the top left
        t = y / H
        for x in range(W):
            s = 0.55 * (x / W) * t
            px[x, y] = (int(10 + 14 * s * 4), int(16 + 44 * s * 3), int(23 + 90 * s * 2.2))
    return img


def header(d: ImageDraw.ImageDraw) -> None:
    d.rectangle((0, 0, 14, H), fill="#5aa2f0")
    d.rounded_rectangle((70, 70, 130, 130), radius=16, fill="#5aa2f0")
    d.text((100, 101), "M", font=font("segoeuib.ttf", 40), fill="#07121f", anchor="mm")
    d.text((150, 100), f"{C.SITE['name']}  ·  {C.SITE['role']}", font=font("segoeuib.ttf", 34), fill="#e8eef6", anchor="lm")


def home() -> None:
    img = background()
    d = ImageDraw.Draw(img)
    header(d)
    y, big = 190, font("segoeuib.ttf", 66)
    for line in wrap(d, C.SITE["tagline"], big, W - 160):
        d.text((70, y), line, font=big, fill="#ffffff")
        y += 82
    d.text((70, H - 110), "Five open projects on Pakistan's finance  ·  live dashboards  ·  tested code", font=font("segoeui.ttf", 30), fill="#a3b4c6")
    d.text((70, H - 62), C.SITE["url"].replace("https://", "").rstrip("/"), font=font("segoeuib.ttf", 30), fill="#7bb6f5")
    out = ROOT / "assets" / "og.png"
    img.save(out, optimize=True)
    print(out.name, img.size, out.stat().st_size // 1024, "KB")


def case(p: dict, n: int) -> None:
    img = background()
    d = ImageDraw.Draw(img)
    header(d)
    cover = Image.open(ROOT / "assets" / "img" / f"{p['id']}.webp").convert("RGB")           # the project's cover chart, in a white frame on the right
    box = (430, 380)
    cover.thumbnail((box[0] - 24, box[1] - 24))
    fx, fy = W - 70 - box[0], 150
    d.rounded_rectangle((fx, fy, fx + box[0], fy + box[1]), radius=18, fill="#ffffff")
    img.paste(cover, (fx + (box[0] - cover.width) // 2, fy + (box[1] - cover.height) // 2))
    d = ImageDraw.Draw(img)
    d.text((70, 168), f"CASE STUDY {n:02d}  ·  {p['topic'].upper()}", font=font("segoeuib.ttf", 24), fill="#7bb6f5")
    y, big = 214, font("segoeuib.ttf", 58)
    for line in wrap(d, p["title"], big, 640)[:3]:
        d.text((70, y), line, font=big, fill="#ffffff")
        y += 70
    y += 8
    small = font("segoeui.ttf", 30)
    for line in wrap(d, p["subtitle"], small, 640)[:3]:
        d.text((70, y), line, font=small, fill="#a3b4c6")
        y += 40
    d.text((70, H - 62), C.SITE["url"].replace("https://", "") + f"projects/{p['id']}/", font=font("segoeuib.ttf", 26), fill="#7bb6f5")
    out = ROOT / "assets" / "og" / f"{p['id']}.png"
    out.parent.mkdir(exist_ok=True)
    img.save(out, optimize=True)
    print(out.name, img.size, out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    home()
    for i, project in enumerate(C.PROJECTS, start=1):
        case(project, i)
