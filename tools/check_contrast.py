"""WCAG contrast of the page's colour pairs, read from assets/css/style.css and case.css (and the project colours from content.py):
text against its background needs 4.5 (AA), and the chart colours, icons and indicators against what they sit on need 3 (non-text contrast).
The dark colours are the page's default (:root), the light ones are in :root[data-theme="light"].
    python -P tools/check_contrast.py"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSS = ROOT / "assets" / "css"


def block(css: str, selector: str) -> str:
    """The text between the braces of the first rule that starts with this selector."""
    start = css.index(selector)
    opening = css.index("{", start)
    return css[opening: css.index("}", opening)]


def tokens(css: str, selector: str) -> dict[str, str]:
    return dict(re.findall(r"--([a-z0-9-]+):\s*(#[0-9a-fA-F]{6})", block(css, selector)))


def luminance(hex_colour: str) -> float:
    r, g, b = (int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5))
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b)]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def ratio(a: str, b: str) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def over(top: str, alpha: float, below: str) -> str:
    """The colour that results from `top` at this opacity laid over `below`."""
    mix = [round(alpha * int(top[i:i + 2], 16) + (1 - alpha) * int(below[i:i + 2], 16)) for i in (1, 3, 5)]
    return "#" + "".join(f"{c:02x}" for c in mix)


# the pairs that really occur: text on the page, the header, cards, hover and selected states, buttons, notes, tiles, the hero and the chart panel
TEXT_PAIRS = [("text", "bg"), ("text", "header"), ("text", "surface"), ("text", "surface-2"), ("text", "panel"), ("text", "panel-hi"),
              ("muted", "bg"), ("muted", "header"), ("muted", "surface"), ("muted", "surface-2"), ("muted", "panel"), ("muted", "panel-hi"),
              ("accent-text", "bg"), ("accent-text", "surface"), ("accent-text", "surface-2"), ("accent-text", "panel"),
              ("accent-strong", "bg"), ("accent-strong", "surface"),
              ("text", "tile"), ("muted", "tile"), ("accent-text", "tile"),                       # the key-result tiles, also under a hovered card
              ("text", "card-tint"), ("muted", "card-tint"),                                      # the top of the profile card
              ("text", "hero-tint"), ("muted", "hero-tint"), ("accent-text", "hero-tint"),        # the hero and the contact panel
              ("on-accent", "accent"), ("on-accent", "accent-strong"), ("warn-text", "warn-bg"),
              ("bg", "text"), ("header", "text")]                                   # the chart tooltip and the pill button on hover
GRAPHIC_PAIRS = ([(s, bg) for s in ("s1", "s2", "s3", "s4") for bg in ("panel", "panel-hi")]
                 + [("accent", "bg"), ("accent", "surface"), ("ok", "surface"), ("ok", "hero-tint")])    # focus ring, selected tab, copied tick, shield icon


def main() -> int:
    style = (CSS / "style.css").read_text(encoding="utf-8")
    case = (CSS / "case.css").read_text(encoding="utf-8")
    dark = {**tokens(style, ":root {"), **tokens(case, ":root {")}
    light = {**dark, **tokens(style, ':root[data-theme="light"] {'), **tokens(case, ':root[data-theme="light"] {')}
    worst_text, worst_graphic, failed = 99.0, 99.0, 0
    for name, t in (("dark", dark), ("light", light)):
        for fg, bg in TEXT_PAIRS:
            r = ratio(t[fg], t[bg])
            worst_text = min(worst_text, r)
            failed += r < 4.5
            print(f"{name:5s} text    {fg:13s} on {bg:10s} {r:5.2f}{'' if r >= 4.5 else '   <-- below 4.5'}")
        for fg, bg in GRAPHIC_PAIRS:
            r = ratio(t[fg], t[bg])
            worst_graphic = min(worst_graphic, r)
            failed += r < 3.0
            print(f"{name:5s} graphic {fg:13s} on {bg:10s} {r:5.2f}{'' if r >= 3.0 else '   <-- below 3'}")

    # the frosted top bar lets whatever scrolls under it show through: check its text against the worst cases, white and black behind it
    share = int(re.search(r"--glass:\s*color-mix\(in srgb,\s*var\(--header\)\s*(\d+)%", style).group(1)) / 100
    for name, t in (("dark", dark), ("light", light)):
        for behind in ("#ffffff", "#000000"):
            glass = over(t["header"], share, behind)
            r = ratio(t["text"], glass)
            worst_text = min(worst_text, r)
            failed += r < 4.5
            print(f"{name:5s} text    text          on glass over {behind} ({glass}) {r:5.2f}{'' if r >= 4.5 else '   <-- below 4.5'}")

    # the number badges and the like: dark ink on each project's decorative colour
    content = (ROOT / "content.py").read_text(encoding="utf-8")
    for colour in re.findall(r'"accent":\s*"(#[0-9a-fA-F]{6})"', content):
        r = ratio(dark["ink"], colour)
        worst_text = min(worst_text, r)
        failed += r < 4.5
        print(f"both  text    ink           on {colour}  {r:5.2f}{'' if r >= 4.5 else '   <-- below 4.5'}")
    print(f"lowest text ratio {worst_text:.2f}, lowest chart-colour ratio {worst_graphic:.2f}; pairs failing: {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
