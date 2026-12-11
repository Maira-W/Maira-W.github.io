"""Print the one-page summary (build.render_summary) to assets/Maira_Waheed_Afzal_Portfolio_Summary.pdf with headless Edge (a throw-away profile,
so the user's browser is not touched), then check that it is one page. Run by hand when the content changes:
    python -P tools/make_pdf.py
Needs Microsoft Edge (it comes with Windows). The PDF is committed, so nobody else has to run this. Add --preview to also write a picture of it."""
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build  # noqa: E402

EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
OUT = ROOT / "assets" / build.PDF_NAME


def main() -> int:
    build.prepare()
    work = Path(tempfile.mkdtemp(prefix="portfolio_pdf_"))
    page = work / "summary.html"
    page.write_text(build.render_summary(), encoding="utf-8", newline="\n")
    OUT.unlink(missing_ok=True)                              # so that a stale file cannot be mistaken for the new one
    profile = tempfile.mkdtemp(prefix="edge_profile_")
    try:
        subprocess.run([str(EDGE), "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check", "--no-pdf-header-footer",
                        f"--user-data-dir={profile}", f"--print-to-pdf={OUT}", page.as_uri()], check=True, capture_output=True, timeout=180)
        last = -1
        for _ in range(45):                                  # Edge returns before the file is complete: wait for it to stop growing
            size = OUT.stat().st_size if OUT.exists() else -1
            if size > 0 and size == last:
                break
            last = size
            time.sleep(2)
        else:
            raise RuntimeError(f"Edge did not write {OUT}")
    finally:
        time.sleep(2)
        shutil.rmtree(profile, ignore_errors=True)
        shutil.rmtree(work, ignore_errors=True)
    import pypdfium2 as pdfium

    pdf = pdfium.PdfDocument(str(OUT))
    print(f"{OUT.name}: {len(pdf)} page(s), {OUT.stat().st_size // 1024} KB")
    if "--preview" in sys.argv:
        png = Path(tempfile.gettempdir()) / "portfolio_summary_preview.png"
        pdf[0].render(scale=1.4).to_pil().save(png)
        print("preview:", png)
    return 0 if len(pdf) == 1 else 1


if __name__ == "__main__":
    sys.exit(main())
