"""WCAG contrast of the page's colour pairs, read from assets/css/style.css and case.css:
text against its background needs 4.5 (AA), and the chart colours against the card they are drawn on need 3 (non-text contrast).
    python -P tools/check_contrast.py"""
import re
import sys
from pathlib import Path

CSS = Path(__file__).resolve().parents[1] / "assets" / "css"


def tokens(block: str) -> dict[str, str]:
    return dict(re.findall(r"--([a-z0-9-]+):\s*(#[0-9a-fA-F]{6})", block))


def luminance(hex_colour: str) -> float:
    r, g, b = (int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5))
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b)]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def ratio(a: str, b: str) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def main() -> int:
    style = (CSS / "style.css").read_text(encoding="utf-8")
    case = (CSS / "case.css").read_text(encoding="utf-8")
    light = tokens(style[style.index(":root {"): style.index(':root[data-theme="dark"]')])
    dark = tokens(style[style.index(':root[data-theme="dark"]'): style.index("@media (prefers-color-scheme: dark)")])
    light.update(tokens(case[case.index(":root {"): case.index(':root[data-theme="dark"]')]))
    dark.update(tokens(case[case.index(':root[data-theme="dark"]'): case.index("@media (prefers-color-scheme: dark)")]))
    text_pairs = [("text", "bg"), ("text", "surface"), ("muted", "bg"), ("muted", "surface"), ("muted", "surface-2"), ("accent-text", "bg"),
                  ("accent-text", "surface"), ("accent-text", "surface-2"), ("on-accent", "accent"), ("on-accent", "accent-strong"),
                  ("warn-text", "warn-bg")]
    graphic_pairs = [(s, bg) for s in ("s1", "s2", "s3", "s4") for bg in ("surface", "surface-2")]
    worst_text, worst_graphic, failed = 99.0, 99.0, 0
    for name, t in (("light", light), ("dark", dark)):
        for fg, bg in text_pairs:
            r = ratio(t[fg], t[bg])
            worst_text = min(worst_text, r)
            failed += r < 4.5
            print(f"{name:5s} text    {fg:12s} on {bg:10s} {r:5.2f}{'' if r >= 4.5 else '   <-- below 4.5'}")
        for fg, bg in graphic_pairs:
            r = ratio(t[fg], t[bg])
            worst_graphic = min(worst_graphic, r)
            failed += r < 3.0
            print(f"{name:5s} graphic {fg:12s} on {bg:10s} {r:5.2f}{'' if r >= 3.0 else '   <-- below 3'}")
    print(f"lowest text ratio {worst_text:.2f}, lowest chart-colour ratio {worst_graphic:.2f}; pairs failing: {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
