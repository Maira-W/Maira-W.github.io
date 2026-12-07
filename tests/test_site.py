"""Checks on the portfolio page and on every claim it makes about the projects."""
import hashlib
import json
import re
import struct
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build  # noqa: E402
import content as C  # noqa: E402

PAGE = (ROOT / "index.html").read_text(encoding="utf-8")


class Scan(HTMLParser):
    """Collects what the structure tests need from the page."""

    def __init__(self):
        super().__init__()
        self.headings, self.imgs, self.links, self.ids = [], [], [], set()
        self._link = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if tag in ("h1", "h2", "h3", "h4"):
            self.headings.append(int(tag[1]))
        if tag == "img":
            self.imgs.append(a)
        if tag == "a":
            self._link = {"href": a.get("href", ""), "label": a.get("aria-label", ""), "text": ""}
            self.links.append(self._link)

    def handle_endtag(self, tag):
        if tag == "a":
            self._link = None

    def handle_data(self, data):
        if self._link is not None:
            self._link["text"] += data


def scan() -> Scan:
    s = Scan()
    s.feed(PAGE)
    return s


def test_every_claim_is_backed_by_the_projects_own_readme():
    sources = build.load_sources()
    assert len(sources) == len(C.PROJECTS)
    assert build.failed_checks(sources) == []


def test_the_saved_readmes_are_the_ones_the_manifest_names():
    manifest = json.loads((ROOT / "sources" / "MANIFEST.json").read_text(encoding="utf-8"))
    for p in C.PROJECTS:
        saved = hashlib.sha256((ROOT / "sources" / f"{p['repo']}.README.md").read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        assert saved == manifest["projects"][p["repo"]]["readme_sha256"], p["repo"]
        assert re.fullmatch(r"[0-9a-f]{40}", manifest["projects"][p["repo"]]["commit"])


def test_index_html_is_exactly_what_the_build_produces():
    assert build.render(build.prepare()) == PAGE


def test_page_structure():
    s = scan()
    assert s.headings.count(1) == 1
    assert all(b - a <= 1 for a, b in zip(s.headings, s.headings[1:])), "a heading level is skipped"
    assert len(s.imgs) == len(C.PROJECTS)
    for img in s.imgs:
        assert img.get("alt") and img.get("width") and img.get("height"), img
        assert (ROOT / img["src"]).exists(), img["src"]
    for link in s.links:
        assert link["href"], link
        assert (link["text"].strip() or link["label"]), f"a link with no name: {link}"
        if link["href"].startswith("#"):
            assert link["href"] == "#" or link["href"][1:] in s.ids, link
        elif link["href"].startswith("http"):
            assert link["href"].startswith("https://"), link
    assert re.findall(r'<script[^>]*\ssrc="([^"]+)"', PAGE) == ["assets/js/site.js"], "the page loads only its own script"
    assert not re.search(r'(href|src)="https?://(?!github\.com/Maira-W|maira-w\.github\.io)', PAGE), "no outside resources or trackers"


def test_each_project_has_findings_a_limit_and_working_links():
    for p in C.PROJECTS:
        assert len(p["findings"]) == 3 and p["limit"]["text"] and p["cover"]["alt"]
        for url in build.project_links(p).values():
            assert url in PAGE, url
        assert (ROOT / "assets" / "img" / f"{p['id']}.webp").exists()


def test_nothing_private_or_out_of_place_is_on_the_page():
    ai_words = re.compile("clau" + "de|anthro" + "pic", re.I)
    for path in (ROOT / "index.html", ROOT / "README.md", ROOT / "content.py", ROOT / "build.py"):
        assert not ai_words.search(path.read_text(encoding="utf-8")), path.name
    assert not re.search(r"(?<![\d.,])(?:\+92|0)[ -]?3\d{2}[ -]?\d{7}(?!\d)", PAGE), "a mobile phone number is on the page"       # none at all, whoever it belongs to
    assert set(re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", PAGE)) <= {C.SITE["email"]}
    assert not re.search(r"lorem|todo|fixme|placeholder", PAGE, re.I)


def test_files_stay_small():
    for path in (ROOT / "assets" / "img").glob("*.webp"):
        assert path.stat().st_size < 120_000, path.name
    assert (ROOT / "index.html").stat().st_size < 80_000
    assert (ROOT / "assets" / "css" / "style.css").stat().st_size < 40_000
    assert (ROOT / "assets" / "js" / "site.js").stat().st_size < 5_000


def test_colours_meet_the_accessibility_contrast_standard():
    run = subprocess.run([sys.executable, str(ROOT / "tools" / "check_contrast.py")], capture_output=True, text=True)
    assert run.returncode == 0, run.stdout


def test_share_image_has_the_size_social_sites_expect():
    head = (ROOT / "assets" / "og.png").read_bytes()[:24]
    assert head[:8] == b"\x89PNG\r\n\x1a\n"
    assert struct.unpack(">II", head[16:24]) == (1200, 630)


def test_sitemap_and_robots_name_the_site():
    assert C.SITE["url"] in (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    assert f"Sitemap: {C.SITE['url']}sitemap.xml" in (ROOT / "robots.txt").read_text(encoding="utf-8")
