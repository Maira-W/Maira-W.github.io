"""Make the pictures shown when a link is shared (1200x630): assets/og.png for the home page and assets/og/<project>.png for each case study.
They copy the page's own look: the dark profile page with its ringed avatar and project cards, and for each case study the dashboard in a
browser frame beside one big key result. Run by hand when a name, title, picture or key result changes:
    python -P tools/make_og.py
Needs Pillow and the Segoe UI fonts that come with Windows; the pictures are committed, so nobody else has to run this."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build  # noqa: E402
import content as C  # noqa: E402

W, H = 1200, 630
FONTS = Path(r"C:\Windows\Fonts")
BG, HEADER, CARD, TILE, LINE, RING = "#313131", "#252525", "#444444", "#2d2d2d", "#5e5e5e", "#d9d9d9"
ACCENT, ON_ACCENT, TEXT, MUTED, GREEN, CHIP = "#6aaaf2", "#0b1623", "#ffffff", "#cccccc", "#4fd68a", "#5c5c5c"
ACCENT_TEXT = "#a6cffb"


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


def initials() -> str:
    return build.initials(C.SITE["name"])


def canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    """The page's top bar: the name on the left and the address on the right."""
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 84), fill=HEADER)
    d.line((0, 84, W, 84), fill=LINE, width=2)
    d.rounded_rectangle((48, 25, 92, 69), radius=12, fill=ACCENT)
    d.text((70, 47), initials()[:1], font=font("segoeuib.ttf", 28), fill=ON_ACCENT, anchor="mm")
    d.text((108, 47), C.SITE["name"], font=font("segoeuib.ttf", 28), fill=TEXT, anchor="lm")
    d.text((W - 48, 47), C.SITE["url"].replace("https://", "").rstrip("/"), font=font("segoeuib.ttf", 24), fill=MUTED, anchor="rm")
    return img, d


def paste_round(img: Image.Image, tile: Image.Image, xy: tuple[int, int]) -> None:
    img.paste(tile, xy, tile)


def avatar(img: Image.Image, cx: int, cy: int, r: int, size: int, ring: int, rainbow: bool = True) -> None:
    """The initials in a circle, ringed in the five project colours (drawn four times as large and shrunk, so the edges are smooth)."""
    k = 4
    box = (r + ring) * 2 * k
    layer = Image.new("RGBA", (box, box), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    outer = (0, 0, box - 1, box - 1)
    if rainbow:
        colours = [p["accent"] for p in C.PROJECTS]
        for i, colour in enumerate(colours):
            ld.arc(outer, start=-90 + 360 / len(colours) * i - 1, end=-90 + 360 / len(colours) * (i + 1) + 1, fill=colour, width=ring * k)
    else:
        ld.ellipse(outer, outline=RING, width=ring * k)
    gap = ring * k + (3 * k if rainbow else 0)
    ld.ellipse((gap, gap, box - 1 - gap, box - 1 - gap), fill=ACCENT)
    ld.text((box / 2, box / 2 - k), initials(), font=font("segoeuib.ttf", size * k), fill=ON_ACCENT, anchor="mm")
    layer = layer.resize((box // k, box // k), Image.LANCZOS)
    img.paste(layer, (cx - box // k // 2, cy - box // k // 2), layer)


def frame_of(pid: str, width: int, address: str) -> Image.Image:
    """The project's dashboard picture inside a browser-style frame: three dots and an address bar over the picture, rounded corners."""
    bar = 30
    shot = Image.open(ROOT / "assets" / "img" / f"{pid}.webp").convert("RGB")
    shot = shot.resize((width, round(width * shot.height / shot.width)), Image.LANCZOS)
    k = 2
    tile = Image.new("RGBA", (width * k, (bar + shot.height) * k), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    td.rectangle((0, 0, width * k, bar * k), fill=HEADER)
    for i in range(3):
        cx = (16 + 15 * i) * k
        td.ellipse((cx - 5 * k, (bar // 2 - 5) * k, cx + 5 * k, (bar // 2 + 5) * k), fill="#6b6b6b")
    td.rounded_rectangle((70 * k, 7 * k, (width - 14) * k, (bar - 7) * k), radius=8 * k, fill="#3a3a3a")
    td.text((84 * k, bar // 2 * k), address, font=font("segoeui.ttf", 13 * k), fill=MUTED, anchor="lm")
    tile.paste(shot.resize((width * k, shot.height * k), Image.LANCZOS), (0, bar * k))
    mask = Image.new("L", tile.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, tile.width - 1, tile.height - 1), radius=14 * k, fill=255)
    tile.putalpha(mask)
    return tile.resize((width, bar + shot.height), Image.LANCZOS)


def shot(pid: str, size: tuple[int, int], radius: int) -> Image.Image:
    """The project's dashboard picture, shrunk and given rounded corners."""
    tile = Image.open(ROOT / "assets" / "img" / f"{pid}.webp").convert("RGB").resize(size, Image.LANCZOS)
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    tile.putalpha(mask)
    return tile


def fit(d: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, width: int) -> str:
    while d.textlength(text, font=fnt) > width and len(text) > 1:
        text = text[:-2].rstrip() + "…"
    return text


def save(img: Image.Image, out: Path) -> None:
    out.parent.mkdir(exist_ok=True)
    img.save(out, optimize=True)
    print(out.name, img.size, out.stat().st_size // 1024, "KB")


def home() -> None:
    img, d = canvas()
    s = C.SITE
    d.rounded_rectangle((48, 112, 408, 592), radius=26, fill=CARD)                         # the profile card
    avatar(img, 228, 200, 62, 48, 5)
    d = ImageDraw.Draw(img)
    d.text((228, 296), s["name"], font=font("segoeuib.ttf", 36), fill=TEXT, anchor="mm")
    d.text((228, 334), s["role"], font=font("segoeui.ttf", 24), fill=MUTED, anchor="mm")
    f20, y = font("segoeui.ttf", 20), 380
    for line in wrap(d, s["org"], f20, 300):
        d.text((228, y), line, font=f20, fill=MUTED, anchor="mm")
        y += 28
    y += 18
    d.rounded_rectangle((70, y - 8, 386, y + 28 * len(wrap(d, s["open_to"], f20, 262)) + 4), radius=24, fill="#3d5a4b")      # the "open to" pill
    d.ellipse((88, y + 7, 99, y + 18), fill=GREEN)
    for line in wrap(d, s["open_to"], f20, 262):
        d.text((112, y), line, font=f20, fill=TEXT, anchor="lt")
        y += 28
    f25, f18 = font("segoeuib.ttf", 25), font("segoeui.ttf", 18)                             # the five project cards, as in the list on the page
    for i, p in enumerate(C.PROJECTS):
        top = 112 + i * 98
        d.rounded_rectangle((440, top, 1152, top + 86), radius=16, fill=CARD)
        d.rounded_rectangle((440, top, 1152, top + 4), radius=2, fill=p["accent"])           # the project's colour along the top edge
        img.paste(shot(p["id"], (115, 72), 8), (454, top + 9), shot(p["id"], (115, 72), 8))
        d.text((588, top + 16), fit(d, p["title"], f25, 546), font=f25, fill=TEXT, anchor="lt")
        d.text((588, top + 54), fit(d, f"{i + 1:02d}  ·  {p['topic']}", f18, 546), font=f18, fill=p["accent"], anchor="lt")
    save(img, ROOT / "assets" / "og.png")


def case(p: dict, n: int) -> None:
    img, d = canvas()
    d.rounded_rectangle((60, 124, 60 + 44, 124 + 30), radius=8, fill=p["accent"])           # the number badge, in the project's colour
    d.text((82, 139), f"{n:02d}", font=font("segoeuib.ttf", 20), fill=ON_ACCENT, anchor="mm")
    d.text((118, 139), p["topic"].upper(), font=font("segoeuib.ttf", 22), fill=ACCENT, anchor="lm")
    y, big = 178, font("segoeuib.ttf", 52)
    for line in wrap(d, p["title"], big, 540)[:3]:
        d.text((60, y), line, font=big, fill=TEXT)
        y += 62
    y += 4
    small = font("segoeui.ttf", 26)
    for line in wrap(d, p["subtitle"], small, 540)[:2]:
        d.text((60, y), line, font=small, fill=MUTED)
        y += 36
    kpi = p["kpis"][0]                                                                        # one big key result, the first of the three on the page
    top = max(y + 16, 442)
    d.rounded_rectangle((60, top, 600, top + 144), radius=16, fill=CARD)
    d.rounded_rectangle((60, top, 66, top + 144), radius=3, fill=p["accent"])
    d.text((90, top + 12), kpi["value"], font=font("segoeuib.ttf", 50), fill=ACCENT_TEXT)
    f22, ly = font("segoeui.ttf", 22), top + 76
    for line in wrap(d, kpi["label"], f22, 490)[:2]:
        d.text((90, ly), line, font=f22, fill=MUTED)
        ly += 28
    tile = frame_of(p["id"], 508, build.address_of(p))                                         # the dashboard, in a browser frame
    img.paste(tile, (640, 122), tile)
    d.text((642, 122 + tile.height + 16), p["shot"]["caption"], font=font("segoeui.ttf", 20), fill=MUTED)
    avatar(img, 668, 556, 22, 18, 3, rainbow=False)
    d = ImageDraw.Draw(img)
    d.text((704, 556), f"{C.SITE['name']}  ·  {C.SITE['role']}", font=font("segoeuib.ttf", 22), fill=TEXT, anchor="lm")
    save(img, ROOT / "assets" / "og" / f"{p['id']}.png")


if __name__ == "__main__":
    build.prepare()
    home()
    for i, project in enumerate(C.PROJECTS, start=1):
        case(project, i)
