"""Take the picture of each project's interactive dashboard (its first tab) that the project cards and the top of each project page show.

    python -P tools/make_shots.py

Opens each project's dashboard/dashboard.html (from the projects folder on this PC, named in build.py) with headless Edge, which uses a
throw-away profile so nobody's browser is touched, in light colours at 1440 x 900. Saves assets/img/<project>.webp at 1280 x 800 and records
its size in sources/MANIFEST.json. The pictures are committed, so nobody else has to run this. Needs Microsoft Edge and Pillow."""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build  # noqa: E402
import content as C  # noqa: E402

EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
SCREEN = (1440, 900)
OUT_WIDTH = 1280


def capture(html: Path, png: Path) -> None:
    png.unlink(missing_ok=True)                                  # so that a stale file cannot be mistaken for the new one
    profile = tempfile.mkdtemp(prefix="edge_shots_")
    try:
        subprocess.run([str(EDGE), "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check", "--hide-scrollbars",
                        "--force-device-scale-factor=1", "--blink-settings=preferredColorScheme=1", f"--window-size={SCREEN[0]},{SCREEN[1]}",
                        "--virtual-time-budget=20000", f"--user-data-dir={profile}", f"--screenshot={png}", html.as_uri()],
                       check=True, capture_output=True, timeout=300)
        last = -1
        for _ in range(40):                                      # Edge returns before the file is complete: wait for it to stop growing
            size = png.stat().st_size if png.exists() else -1
            if size > 0 and size == last:
                break
            last = size
            time.sleep(1.5)
        else:
            raise RuntimeError(f"Edge did not write {png}")
    finally:
        time.sleep(1.5)
        shutil.rmtree(profile, ignore_errors=True)


def main() -> int:
    mf = build.manifest()
    work = Path(tempfile.mkdtemp(prefix="portfolio_shots_"))
    try:
        for p in C.PROJECTS:
            html = build.DESKTOP / p["repo"] / "dashboard" / "dashboard.html"
            png = work / f"{p['id']}.png"
            capture(html, png)
            im = Image.open(png).convert("RGB")
            assert im.size == SCREEN, (p["id"], im.size)
            im = im.resize((OUT_WIDTH, round(im.height * OUT_WIDTH / im.width)), Image.LANCZOS)
            dest = build.IMG / f"{p['id']}.webp"
            im.save(dest, "WEBP", quality=80, method=6)
            mf["covers"][p["id"]] = {"source": f"{p['repo']}/dashboard/dashboard.html, first tab, {SCREEN[0]}x{SCREEN[1]}, light colours",
                                     "width": im.width, "height": im.height,
                                     "source_sha256": hashlib.sha256(html.read_bytes().replace(b"\r\n", b"\n")).hexdigest()}
            print(f"{p['id']}: {im.size[0]}x{im.size[1]}, {dest.stat().st_size // 1024} KB")
    finally:
        shutil.rmtree(work, ignore_errors=True)
    (build.SRC / "MANIFEST.json").write_text(json.dumps(mf, indent=2) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
