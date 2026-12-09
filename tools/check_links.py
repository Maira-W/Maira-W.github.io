"""Open every external link on every page (home and the five case studies) and report any that does not answer with a normal page
(needs the internet):
    python -P tools/check_links.py
The portfolio's own pages are checked too, so run it after a change has been published. The mailto link is not fetched."""
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
pages = [ROOT / "index.html"] + sorted((ROOT / "projects").glob("*/index.html"))
links: dict[str, int] = {}
for page in pages:
    for url in re.findall(r'href="(https?://[^"#]+)', page.read_text(encoding="utf-8")):
        links[url] = links.get(url, 0) + 1
bad = 0
for url in sorted(links):
    req = urllib.request.Request(url, headers={"User-Agent": "portfolio-link-check/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            status = r.status
    except urllib.error.HTTPError as e:
        status = e.code
    except Exception as e:                                   # noqa: BLE001 - report any network failure
        status = type(e).__name__
    ok = status == 200
    bad += not ok
    print(f"{'ok ' if ok else 'BAD'} {status}  {url}")
print(f"{len(links) - bad} of {len(links)} links on {len(pages)} pages answered 200")
sys.exit(1 if bad else 0)
