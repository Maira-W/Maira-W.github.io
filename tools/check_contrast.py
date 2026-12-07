"""WCAG contrast of the page's text and background colour pairs, read from assets/css/style.css (needs AA: 4.5 for text, 3 for large text)."""
import re
import sys
from pathlib import Path

CSS = Path(__file__).resolve().parents[1] / "assets" / "css" / "style.css"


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
    css = CSS.read_text(encoding="utf-8")
    light = tokens(css[css.index(":root {"): css.index(':root[data-theme="dark"]')])
    dark = tokens(css[css.index(':root[data-theme="dark"]'): css.index("@media (prefers-color-scheme: dark)")])
    pairs = [("text", "bg"), ("text", "surface"), ("muted", "bg"), ("muted", "surface"), ("muted", "surface-2"), ("accent-text", "bg"),
             ("accent-text", "surface"), ("accent-text", "surface-2"), ("on-accent", "accent"), ("on-accent", "accent-strong"),
             ("warn-text", "warn-bg")]
    worst, failed = 99.0, 0
    for name, t in (("light", light), ("dark", dark)):
        for fg, bg in pairs:
            r = ratio(t[fg], t[bg])
            worst = min(worst, r)
            flag = "" if r >= 4.5 else "   <-- below 4.5"
            failed += r < 4.5
            print(f"{name:5s} {fg:12s} on {bg:10s} {r:5.2f}{flag}")
    print(f"lowest ratio {worst:.2f}; pairs below 4.5: {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
