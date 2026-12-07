"""Open every external link on the page and report any that does not answer with a normal page (needs the internet):
    python -P tools/check_links.py
The mailto link and links to the portfolio's own, not yet published, repository are listed but not fetched."""
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
page = (ROOT / "index.html").read_text(encoding="utf-8")
links = sorted(set(re.findall(r'href="(https?://[^"]+)"', page)) - {"https://maira-w.github.io/"})
own = [u for u in links if u.endswith("Maira-W.github.io")]
bad = 0
for url in links:
    if url in own:
        print(f"skipped (this portfolio's own repository)  {url}")
        continue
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
print(f"{len(links) - len(own) - bad} of {len(links) - len(own)} links answered 200")
sys.exit(1 if bad else 0)
