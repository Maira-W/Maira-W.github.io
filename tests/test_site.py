"""Checks on the portfolio pages (the home page and one case study per project) and on every claim they make about the projects."""
import csv
import hashlib
import json
import re
import struct
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build  # noqa: E402
import cases as K  # noqa: E402
import content as C  # noqa: E402

PAGES = {"home": ROOT / "index.html", **{p["id"]: ROOT / "projects" / p["id"] / "index.html" for p in C.PROJECTS}}
CASE_IDS = [p["id"] for p in C.PROJECTS]
AI_WORDS = re.compile("clau" + "de|anthro" + "pic", re.I)


def text_of(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class Scan(HTMLParser):
    """Collects what the structure tests need from a page."""

    def __init__(self):
        super().__init__()
        self.headings, self.imgs, self.links, self.ids, self.scripts, self.resources = [], [], [], set(), [], []
        self._link = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if tag in ("h1", "h2", "h3", "h4"):
            self.headings.append(int(tag[1]))
        if tag == "img":
            self.imgs.append(a)
            self.resources.append(a.get("src", ""))
            if self._link is not None:                      # a link that holds a picture is named by the picture's text alternative
                self._link["text"] += " " + a.get("alt", "")
        if tag == "script" and a.get("src"):
            self.scripts.append(a["src"])
            self.resources.append(a["src"])
        if tag == "link" and a.get("rel") == "stylesheet":
            self.resources.append(a.get("href", ""))
        if tag == "a":
            self._link = {"href": a.get("href", ""), "label": a.get("aria-label", ""), "text": ""}
            self.links.append(self._link)

    def handle_endtag(self, tag):
        if tag == "a":
            self._link = None

    def handle_data(self, data):
        if self._link is not None:
            self._link["text"] += data


def scan(path: Path) -> Scan:
    s = Scan()
    s.feed(text_of(path))
    return s


def chart_data(page_id: str) -> dict:
    m = re.search(r'<script type="application/json" id="chart-data">(.*?)</script>', text_of(PAGES[page_id]), re.S)
    return json.loads(m.group(1).replace("<\\/", "</"))


def csv_rows(page_id: str, name: str) -> list[dict]:
    return build.read_csv(page_id, name)


# ---------------------------------------------------------------------------------------------------------------------------------
# The claims and the sources
# ---------------------------------------------------------------------------------------------------------------------------------
def test_every_claim_is_backed_by_the_projects_own_readme():
    sources = build.load_sources()
    assert len(sources) == len(C.PROJECTS)
    assert build.failed_checks(sources) == []


def test_the_saved_copies_are_the_ones_the_manifest_names():
    manifest = json.loads(text_of(ROOT / "sources" / "MANIFEST.json"))
    for p in C.PROJECTS:
        saved = hashlib.sha256((ROOT / "sources" / f"{p['repo']}.README.md").read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        assert saved == manifest["projects"][p["repo"]]["readme_sha256"], p["repo"]
        assert re.fullmatch(r"[0-9a-f]{40}", manifest["projects"][p["repo"]]["commit"])
        for name in K.CASES[p["id"]]["chart"]["files"]:
            raw = (ROOT / "sources" / "data" / p["repo"] / name).read_bytes().replace(b"\r\n", b"\n")
            assert hashlib.sha256(raw).hexdigest() == manifest["data"][p["id"]][name], f"{p['repo']}/{name}"
        for f in K.CASES[p["id"]]["figures"]:
            assert (ROOT / "assets" / "img" / p["id"] / (Path(f).stem + ".webp")).exists(), f


def test_every_page_is_exactly_what_the_build_produces():
    mf = build.prepare()
    assert build.render_home(mf["covers"]) == text_of(PAGES["home"])
    for i, p in enumerate(C.PROJECTS):
        assert build.render_case(i, mf) == text_of(PAGES[p["id"]]), p["id"]


# ---------------------------------------------------------------------------------------------------------------------------------
# Structure of every page
# ---------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("page_id", list(PAGES))
def test_page_structure(page_id):
    path = PAGES[page_id]
    s = scan(path)
    assert s.headings.count(1) == 1
    assert all(b - a <= 1 for a, b in zip(s.headings, s.headings[1:])), "a heading level is skipped"
    for img in s.imgs:
        assert img.get("alt") and img.get("width") and img.get("height"), img
        assert (path.parent / img["src"]).exists(), img["src"]
    for link in s.links:
        assert link["href"], link
        assert link["text"].strip() or link["label"], f"a link with no name: {link}"
        href = link["href"]
        if href.startswith("#"):
            assert href == "#" or href[1:] in s.ids, href
        elif href.startswith("http"):
            assert href.startswith("https://"), href
        elif not href.startswith("mailto:"):
            target, _, anchor = href.partition("#")
            dest = (path.parent / target)
            dest = dest / "index.html" if dest.is_dir() or target.endswith("/") or target == "" else dest
            if target == "":
                dest = path
            assert dest.exists(), href
            if anchor and dest.suffix == ".html":
                assert anchor in scan(dest).ids, href
    own = {"site.js"} | ({"charts.js"} if page_id != "home" else set())
    assert {Path(x).name for x in s.scripts} == own, "the page loads only its own scripts"
    assert not [r for r in s.resources if r.startswith(("http://", "https://", "//"))], "no outside resources or trackers"


@pytest.mark.parametrize("page_id", list(PAGES))
def test_nothing_private_or_out_of_place_is_on_a_page(page_id):
    page = text_of(PAGES[page_id])
    assert not AI_WORDS.search(page)
    assert not re.search(r"(?<![\d.,])(?:\+92|0)[ -]?3\d{2}[ -]?\d{7}(?!\d)", page), "a mobile phone number is on the page"       # none at all, whoever it belongs to
    assert set(re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", page)) <= {C.SITE["email"]}
    assert not re.search(r"lorem|todo|fixme|placeholder", page, re.I)


def test_repository_files_hold_nothing_out_of_place():
    for path in [ROOT / "README.md", ROOT / "content.py", ROOT / "cases.py", ROOT / "build.py", *sorted((ROOT / "assets" / "js").glob("*.js")), *sorted((ROOT / "assets" / "css").glob("*.css"))]:
        assert not AI_WORDS.search(text_of(path)), path.name
    for path in (ROOT / "sources").glob("*.md"):
        assert not AI_WORDS.search(text_of(path)), path.name


# ---------------------------------------------------------------------------------------------------------------------------------
# Case-study pages: sections taken from the READMEs, interactive charts, tables
# ---------------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("page_id", CASE_IDS)
def test_readme_sections_are_taken_whole_and_clean(page_id):
    page = text_of(PAGES[page_id])
    body = re.sub(r"<script.*?</script>", "", page, flags=re.S)
    body = re.sub(r"<pre.*?</pre>", "", body, flags=re.S)
    assert "**" not in body and "`" not in body and "](" not in body, "markdown left in the page"
    assert "&lt;a " not in body and "&lt;br" not in body and "&lt;sub" not in body, "raw HTML from a README shows as text"
    found = re.search(r'<section class="band wrap" id="found".*?</section>', page, re.S).group(0)
    assert found.count("<li>") + found.count("<p>") >= 3, "the findings section is nearly empty"
    limits = re.search(r'<section class="band wrap" id="limits".*?</section>', page, re.S).group(0)
    assert limits.count("<li>") >= 3
    reproduce = re.search(r'<section class="band wrap" id="reproduce".*?</section>', page, re.S).group(0)
    assert "python -m" in reproduce
    for href in re.findall(r'<div class="readme">.*?</div>', page, re.S):
        assert 'href="docs/' not in href and 'href="data/' not in href, "a README link was not made absolute"


@pytest.mark.parametrize("page_id", CASE_IDS)
def test_each_chart_has_a_table_of_its_numbers(page_id):
    page = text_of(PAGES[page_id])
    d = chart_data(page_id)
    details = re.search(r'<details class="numbers">(.*?)</details>', page, re.S).group(1)
    rows = details.count("<tr>") - details.count("<thead><tr>")
    expected = {"scatter": len(d.get("points", [])), "bars": len(d.get("rows", [])), "sectors": len(d.get("rows", [])),
                "credit": len(d.get("scenarios", [])), "funnel": len(d.get("steps", [])) + len(d.get("exp", []))}[d["kind"]]
    assert rows == expected, f"{rows} table rows for {expected} data rows"
    assert 'data-chart="' + d["kind"] + '"' in page


def test_chart_of_project_1_matches_the_results_table_and_the_readme():
    d = chart_data("financial-inclusion")
    src = csv_rows("financial-inclusion", "cross_country.csv")
    assert len(d["points"]) == len(src) == 138
    pak = next(p for p in d["points"] if p["c"] == "PAK")
    assert pak["acc"] == round(float(next(r for r in src if r["country"] == "PAK")["account"]), 1)
    assert pak["rk"] == 6 and round(pak["exp"] - pak["acc"]) == 25         # README: 6th lowest of 138, 25 points below its income
    assert set(d["peers"]) == {r["country"] for r in src if r["region"].strip() == "South Asia"}
    readme = build.norm(build.readme_text("pakistan-financial-inclusion"))
    assert "ranks 6th lowest of 138 economies" in readme and f"Only {round(pak['acc'])}% of Pakistani adults" in readme


def test_chart_of_project_2_matches_the_results_table_and_the_readme():
    d = chart_data("remittance-corridors")
    src = csv_rows("remittance-corridors", "corridor_summary.csv")
    assert [r["n"] for r in d["rows"]] == [r["corridor"] for r in src]
    top4 = sorted(d["rows"], key=lambda r: -r["share"])[:4]
    assert [r["n"] for r in top4] == ["Saudi Arabia", "UAE", "UK", "USA"]
    assert round(sum(r["share"] for r in top4)) == 69                       # README: four corridors carry 69%
    assert "Four corridors carry 69% of it" in build.readme_text("pakistan-remittance-corridors")


def test_chart_of_project_3_matches_the_results_table_and_the_readme():
    d = chart_data("psx-sectors")
    assert len(d["rows"]) == 22 and all(len(r["ranks"]) == 22 and abs(sum(r["ranks"]) - 1) < 0.02 for r in d["rows"])
    fert = next(r for r in d["rows"] if r["n"] == "Fertilizer")
    src = next(r for r in csv_rows("psx-sectors", "sector_rank_distribution.csv") if r["sector"] == "Fertilizer")
    assert fert["ranks"][0] == round(float(src["rank_1"]), 4)
    assert f"Fertilizer finishes first in only {round(fert['ranks'][0] * 100)}% of the resampled histories" in build.readme_text("psx-sector-risk-return")
    assert f"The market's Sharpe ratio was {d['market']:.2f}" in build.readme_text("psx-sector-risk-return")


def test_chart_of_project_4_matches_the_results_table_and_the_readme():
    d = chart_data("credit-scorecard")
    peak = next(s for s in d["scenarios"] if s["date"] == "2023-06-27")
    readme = build.norm(build.readme_text("credit-risk-scorecard"))
    assert f"at the 22% peak of 27 June 2023 it is {peak['pd'] * 100:.1f}% and {peak['share'] * 100:.0f}%" in readme
    sc = d["marks"]["Scorecard"]
    assert f"earns NT${sc['profit']:.0f} per account a month" in readme and f"approves {sc['share'] * 100:.0f}% of them" in readme
    assert f"under **{sc['cutoff'] * 100:.1f}%**" in readme
    assert all(0 <= p[0] <= 1 for line in d["lines"].values() for p in line) and len(d["scenarios"]) == 6


def test_chart_of_project_5_matches_the_results_table_and_the_readme():
    d = chart_data("wallet-funnel")
    readme = build.norm(build.readme_text("mobile-wallet-funnel"))
    women, men = d["women"][-1], d["men"][-1]
    assert f"({women * 100:.1f}% against {men * 100:.1f}%)" in readme                       # Women made a first transaction 0.82 times as often as men (33.0% against 40.4%)
    assert f"{d['steps'][0]['users']:,} installs" in readme and f"{d['steps'][-1]['share'] * 100:.1f}% made a first transaction" in readme
    main = next(r for r in d["exp"] if r["role"] == "primary")
    assert f"+{main['diff']:.1f} percentage points (95% CI +{main['lo']:.1f} to +{main['hi']:.1f}" in readme


def test_the_skills_matrix_is_built_from_the_cases():
    page = text_of(PAGES["home"])
    assert page.count('<tr data-row="') == len(K.MATRIX)
    for row in K.MATRIX:
        for pid in row["cells"]:
            assert pid in CASE_IDS
    assert page.count('class="skill-filter"') == len(K.MATRIX)
    for p in C.PROJECTS:
        card = re.search(rf'<article class="project" id="{p["id"]}" data-rows="([^"]*)"', page).group(1).split()
        assert len(card) == sum(1 for r in K.MATRIX if p["id"] in r["cells"])


# ---------------------------------------------------------------------------------------------------------------------------------
# Files, sizes, accessibility
# ---------------------------------------------------------------------------------------------------------------------------------
def test_files_stay_small():
    for path in PAGES.values():
        assert path.stat().st_size < 120_000, path
    for path in (ROOT / "assets" / "img").rglob("*.webp"):
        assert path.stat().st_size < 160_000, path.name
    for path in (ROOT / "assets" / "css").glob("*.css"):
        assert path.stat().st_size < 40_000, path.name
    for path in (ROOT / "assets" / "js").glob("*.js"):
        assert path.stat().st_size < 40_000, path.name


def test_colours_meet_the_accessibility_contrast_standard():
    run = subprocess.run([sys.executable, str(ROOT / "tools" / "check_contrast.py")], capture_output=True, text=True)
    assert run.returncode == 0, run.stdout


def test_share_images_have_the_size_social_sites_expect():
    for path in [ROOT / "assets" / "og.png"] + [ROOT / "assets" / "og" / f"{i}.png" for i in CASE_IDS]:
        head = path.read_bytes()[:24]
        assert head[:8] == b"\x89PNG\r\n\x1a\n", path.name
        assert struct.unpack(">II", head[16:24]) == (1200, 630), path.name


def test_sitemap_and_robots_name_every_page():
    sitemap = text_of(ROOT / "sitemap.xml")
    assert C.SITE["url"] in sitemap
    for i in CASE_IDS:
        assert f"{C.SITE['url']}projects/{i}/" in sitemap
    assert f"Sitemap: {C.SITE['url']}sitemap.xml" in text_of(ROOT / "robots.txt")


def test_the_summary_pdf_is_one_page_and_holds_nothing_private():
    pdf_path = ROOT / "assets" / build.PDF_NAME
    assert pdf_path.exists() and pdf_path.stat().st_size < 300_000
    pdfium = pytest.importorskip("pypdfium2")
    pdf = pdfium.PdfDocument(str(pdf_path))
    assert len(pdf) == 1
    text = pdf[0].get_textpage().get_text_range()
    assert C.SITE["name"] in text and C.SITE["email"] in text
    assert not AI_WORDS.search(text) and not re.search(r"\+?\d[\d \-]{8,}\d", text)
    for p in C.PROJECTS:
        assert p["title"] in text
