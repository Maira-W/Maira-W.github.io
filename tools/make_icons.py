"""Make assets/apple-touch-icon.png (180x180): the white "M" on the page's blue, as the tab icon shows it, for the home screen of an iPhone
or iPad (which rounds the corners itself, so the picture is a plain square). Run by hand when the name changes:
    python -P tools/make_icons.py
Needs Pillow and the Segoe UI fonts that come with Windows; the picture is committed, so nobody else has to run this."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import content as C  # noqa: E402

SIZE = 180
BLUE, WHITE = "#1f63b8", "#ffffff"
FONT = Path(r"C:\Windows\Fonts") / "segoeuib.ttf"


def main() -> None:
    scale = 4                                                  # drawn large and shrunk, so that the edges are smooth
    img = Image.new("RGB", (SIZE * scale, SIZE * scale), BLUE)
    ImageDraw.Draw(img).text((SIZE * scale / 2, SIZE * scale / 2 + 6 * scale), C.SITE["name"][0], font=ImageFont.truetype(str(FONT), 118 * scale),
                             fill=WHITE, anchor="mm")
    out = ROOT / "assets" / "apple-touch-icon.png"
    img.resize((SIZE, SIZE), Image.LANCZOS).save(out, optimize=True)
    print(out.name, (SIZE, SIZE), out.stat().st_size // 1024 or 1, "KB")


if __name__ == "__main__":
    main()
