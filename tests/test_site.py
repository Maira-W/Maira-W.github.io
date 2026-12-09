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
        assert img.get("width") and img.get("height"), img
        assert img.get("alt") or {"avatar", "deco"} & set(img.get("class", "").split()), f"a picture with no text alternative: {img}"   # only a photo beside the name, or a thumbnail inside a link that has its own text, may have an empty one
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
        card = re.search(rf'<a class="pcard" id="{p["id"]}" href="[^"]*" data-rows="([^"]*)"', page).group(1).split()
        assert len(card) == sum(1 for r in K.MATRIX if p["id"] in r["cells"])


# ---------------------------------------------------------------------------------------------------------------------------------
# The profile layout: tabs, cards with the dashboard's picture, tools, the image grid
# ---------------------------------------------------------------------------------------------------------------------------------
def test_the_home_page_is_a_profile_with_three_tabs_and_one_card_per_project():
    page = text_of(PAGES["home"])
    tabs = re.findall(r'<button class="tab" role="tab" type="button" id="tab-(\w+)" aria-controls="(\w+)" aria-selected="(true|false)"', page)
    assert [t[0] for t in tabs] == ["projects", "skills", "info"] and all(a == b for a, b, _ in tabs)
    assert [t[2] for t in tabs] == ["true", "false", "false"]
    for key in ("projects", "skills", "info"):
        assert re.search(rf'<section class="tabpanel[^"]*" id="{key}" role="tabpanel" aria-labelledby="tab-{key}"', page), key
    assert 'class="tabpanel is-on" id="projects"' in page
    cards = re.findall(r'<a class="pcard" id="([\w-]+)" href="projects/([\w-]+)/"', page)
    assert [c[0] for c in cards] == [c[1] for c in cards] == CASE_IDS
    assert page.count('data-share="' + C.SITE["url"] + '"') == 1
    assert C.SITE["org"] in page and C.SITE["about_tools"] in page


def test_each_card_shows_the_real_dashboard_at_a_fixed_size():
    image = pytest.importorskip("PIL.Image")
    manifest = json.loads(text_of(ROOT / "sources" / "MANIFEST.json"))
    for p in C.PROJECTS:
        cv = manifest["covers"][p["id"]]
        assert re.fullmatch(r"[0-9a-f]{64}", cv["source_sha256"]) and "dashboard/dashboard.html" in cv["source"], p["id"]
        assert (cv["width"], cv["height"]) == (1280, 800)
        with image.open(ROOT / "assets" / "img" / f"{p['id']}.webp") as im:
            assert im.size == (cv["width"], cv["height"]), p["id"]
        assert f'src="assets/img/{p["id"]}.webp" width="{cv["width"]}" height="{cv["height"]}"' in text_of(PAGES["home"])
        assert f'src="../../assets/img/{p["id"]}.webp" width="{cv["width"]}" height="{cv["height"]}"' in text_of(PAGES[p["id"]])


def test_every_tool_shown_on_a_project_is_proved_by_its_readme():
    sources = build.load_sources()
    claims = {c[0] for c in build.collect_checks()}
    for p in C.PROJECTS:
        keys = [t["key"] for t in p["tools"]]
        assert keys[0] == "python" and len(set(keys)) == len(keys) and set(keys) <= set(build.TOOL_LABELS), p["id"]
        page = text_of(PAGES[p["id"]])
        assert page.count('<li class="tool">') == len(keys)
        assert 'aria-label="Tools used in this project"' in page and ">Tools used in this project<" in page
        for t in p["tools"]:
            assert f"<span>{build.TOOL_LABELS[t['key']]}</span>" in page
            for proof in t["proof"]:
                assert f"{p['id']}: tool {t['key']}" in claims, (p["id"], t["key"], proof)
    assert build.failed_checks(sources) == []


def test_the_image_grid_lists_every_figure_and_report_page_and_each_opens_large():
    for p in C.PROJECTS:
        page = text_of(PAGES[p["id"]])
        grid = re.search(r'<ul class="shots">(.*?)</ul>', page, re.S).group(1)
        case = K.CASES[p["id"]]
        assert grid.count("<li>") == len(case["figures"]) + len(case["powerbi"]) == grid.count("data-lightbox"), p["id"]
        assert grid.count("<figcaption>") == grid.count("<li>")
        for href in re.findall(r'<a href="([^"]+)" data-lightbox>', grid):
            assert (PAGES[p["id"]].parent / href).exists(), href
    assert "id=\"images\"" in text_of(PAGES[CASE_IDS[0]]) and ">Additional project images<" in text_of(PAGES[CASE_IDS[0]])


def test_the_pages_borrow_the_layout_but_nobody_elses_name_or_badge():
    for page_id in PAGES:
        assert not re.search(r"maven|all.?star", text_of(PAGES[page_id]), re.I), page_id


def test_the_about_text_only_names_tools_that_the_projects_really_use():
    used = {lib for p in C.PROJECTS for lib in p["libs"]}
    for lib in ("pandas", "statsmodels", "scikit-learn"):
        assert lib in C.SITE["about_tools"] and lib in used, lib
    assert "Power BI" in C.SITE["about_tools"] and any(t["key"] == "powerbi" for p in C.PROJECTS for t in p["tools"])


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
        for k in p["kpis"]:
            assert k["value"] in text, (p["id"], k["value"])               # the key results on the page are on the printed summary too


# ---------------------------------------------------------------------------------------------------------------------------------
# The polish: key results, section bar, browser frames, 404 page, app icon, copy button, accent colours, motion
# ---------------------------------------------------------------------------------------------------------------------------------
def css_block(css: str, header: str) -> str:
    """What is inside the braces that follow `header` (an at-rule such as a media query), with nested braces matched."""
    start = css.index("{", css.index(header))
    depth = 0
    for i in range(start, len(css)):
        depth += {"{": 1, "}": -1}.get(css[i], 0)
        if depth == 0:
            return css[start + 1:i]
    raise AssertionError(f"no closing brace for {header}")


def test_each_project_shows_three_key_results_on_its_card_and_on_its_page():
    home = text_of(PAGES["home"])
    pair = r'<strong class="kpi-v">(.*?)</strong> <span class="kpi-l">(.*?)</span>'
    for p in C.PROJECTS:
        assert len(p["kpis"]) == 3, p["id"]
        card = re.search(rf'<ul class="kpis" id="{p["id"]}-key" aria-label="Key results">(.*?)</ul>', home, re.S).group(1)
        band = re.search(r'<ul class="kpi-grid">(.*?)</ul>', text_of(PAGES[p["id"]]), re.S).group(1)
        for shown in (card, band):
            assert re.findall(pair, shown) == [(build.esc(k["value"]), build.esc(k["label"])) for k in p["kpis"]], p["id"]
        assert f'<a href="https://github.com/{build.GITHUB_USER}/{p["repo"]}#readme">' in text_of(PAGES[p["id"]])       # "quoted from the project's own README" links to it


def test_a_key_result_that_the_readme_does_not_back_stops_the_build(monkeypatch):
    sources = build.load_sources()
    assert build.failed_checks(sources) == []
    kpi = C.PROJECTS[0]["kpis"][0]
    monkeypatch.setitem(kpi, "value", "27.9%")                                  # a number that no line of the README says
    assert any("key result 0" in line and "27.9" in line for line in build.failed_checks(sources))
    monkeypatch.setitem(kpi, "value", "27%")
    monkeypatch.setitem(kpi, "proof", ["Only 27% of nothing at all"])           # a quotation that the README does not hold
    assert any("key result 0" in line and "not found" in line for line in build.failed_checks(sources))


def test_every_project_page_has_a_section_bar_that_follows_the_page_and_the_home_page_has_none():
    home = text_of(PAGES["home"])
    assert 'class="secbar"' not in home and 'class="progress"' not in home
    for p in C.PROJECTS:
        path = PAGES[p["id"]]
        page = text_of(path)
        assert page.count('<nav class="secbar"') == 1 and page.count('<div class="progress" aria-hidden="true">') == 1, p["id"]
        bar = re.search(r'<nav class="secbar" aria-label="On this page">(.*?)</nav>', page, re.S).group(1)
        targets = re.findall(r'<a href="#([\w-]+)">', bar)
        assert len(targets) >= 6 and len(set(targets)) == len(targets), p["id"]
        assert set(targets) <= scan(path).ids, p["id"]
        positions = [page.index(f'id="{t}"') for t in targets]
        assert positions == sorted(positions), f"{p['id']}: the bar lists the sections in another order than the page"


def test_each_dashboard_picture_sits_in_a_browser_frame_that_screen_readers_skip():
    home = text_of(PAGES["home"])
    assert home.count('<div class="frame">') == len(C.PROJECTS)
    for p in C.PROJECTS:
        page = text_of(PAGES[p["id"]])
        address = build.project_links(p)["dashboard"].removeprefix("https://").rstrip("/")
        assert build.address_of(p) == address
        assert page.count('<div class="frame">') == 1, p["id"]
        assert f"<span>{address}</span>" in home and f"<span>{address}</span>" in page
    for page_id, path in PAGES.items():
        page = text_of(path)
        assert page.count('<div class="frame-bar" aria-hidden="true">') == page.count('<div class="frame">'), page_id


def test_the_pager_links_each_project_to_its_neighbours_and_shows_their_pictures():
    for i, p in enumerate(C.PROJECTS):
        pager = re.search(r'<section class="band wrap pager" aria-label="More projects">(.*?)</section>', text_of(PAGES[p["id"]]), re.S).group(1)
        expected = ([("prev", C.PROJECTS[i - 1]["id"])] if i > 0 else []) + ([("next", C.PROJECTS[i + 1]["id"])] if i < len(C.PROJECTS) - 1 else [])
        assert re.findall(r'<a class="pager-card (prev|next)" href="\.\./\.\./projects/([\w-]+)/"', pager) == expected, p["id"]
        for _, neighbour in expected:
            assert f'src="../../assets/img/{neighbour}.webp"' in pager, (p["id"], neighbour)


def test_the_tool_chips_in_the_hero_are_the_listed_tools():
    chips = re.search(r'<ul class="chips hero-tools" aria-label="Tools I use">(.*?)</ul>', text_of(PAGES["home"]), re.S).group(1)
    assert re.findall(r"<li>(.*?)</li>", chips) == [build.esc(t) for t in C.SITE["card_tools"]]


def test_the_404_page_is_built_by_the_build_and_leads_a_lost_visitor_to_real_pages():
    path = ROOT / "404.html"
    page = text_of(path)
    assert page == build.render_404()
    assert '<meta name="robots" content="noindex">' in page and page.count("<h1>") == 1 and not AI_WORDS.search(page)
    s = scan(path)
    assert {Path(x).name for x in s.scripts} == {"site.js"}
    assert not [r for r in s.resources if r.startswith(("http://", "https://", "//"))], "no outside resources"
    assert {"/", *(f"/projects/{i}/" for i in CASE_IDS)} <= {link["href"] for link in s.links}
    for link in s.links:                                         # shown at any address, so every link and file is given from the root
        href = link["href"]
        assert link["text"].strip() or link["label"], link
        if href.startswith("#"):                                 # a jump inside the page, such as the skip link
            assert href[1:] in s.ids, href
            continue
        assert href.startswith(("/", "https://")), href
        if href.startswith("/"):
            where, _, anchor = href.partition("#")
            target = ROOT / where.lstrip("/")
            target = target / "index.html" if where.endswith("/") else target
            assert target.exists(), href
            assert not anchor or anchor in scan(target).ids, href
    for resource in s.resources:
        assert resource.startswith("/") and (ROOT / resource.lstrip("/")).exists(), resource
    assert "404" not in text_of(ROOT / "sitemap.xml"), "a missing-page screen does not belong in the sitemap"


def test_the_app_icon_is_a_180_pixel_png_and_every_page_names_it():
    icon = ROOT / "assets" / "apple-touch-icon.png"
    head = icon.read_bytes()[:24]
    assert head[:8] == b"\x89PNG\r\n\x1a\n" and struct.unpack(">II", head[16:24]) == (180, 180)
    for page_id, path in {**PAGES, "404": ROOT / "404.html"}.items():
        href = re.search(r'<link rel="apple-touch-icon" href="([^"]+)">', text_of(path)).group(1)
        target = ROOT / href.lstrip("/") if href.startswith("/") else path.parent / href
        assert target.resolve() == icon.resolve(), page_id


def test_the_copy_button_copies_the_email_that_the_link_beside_it_shows():
    page = text_of(PAGES["home"])
    assert page.count("data-copy=") == 1
    assert f'data-copy="{C.SITE["email"]}"' in page and f'href="mailto:{C.SITE["email"]}"' in page
    assert 'aria-label="Copy the email address"' in page


def test_each_project_has_its_own_accent_colour_and_text_never_uses_it():
    colours = [p["accent"] for p in C.PROJECTS]
    assert all(re.fullmatch(r"#[0-9a-f]{6}", c) for c in colours) and len(set(colours)) == len(colours)
    home = text_of(PAGES["home"])
    for p in C.PROJECTS:
        assert re.search(rf'<a class="pcard" id="{p["id"]}"[^>]*style="--pc:{p["accent"]};', home), p["id"]
        assert f'<main id="main" style="--pc:{p["accent"]}">' in text_of(PAGES[p["id"]]), p["id"]
    for path in (ROOT / "assets" / "css").glob("*.css"):          # the colours are for stripes, badges and glows: some are too pale for text on a white page
        assert not re.search(r"(?<![-\w])color\s*:[^;{}]*var\(--pc", text_of(path)), path.name


def test_motion_only_runs_for_people_who_have_not_asked_for_less():
    css = text_of(ROOT / "assets" / "css" / "style.css") + text_of(ROOT / "assets" / "css" / "case.css")
    moving = css_block(css, "@media (prefers-reduced-motion: no-preference)")
    reduced = css_block(css, "@media (prefers-reduced-motion: reduce)")
    rest = css.replace(moving, "").replace(reduced, "")
    assert "@keyframes" in moving and "animation:" in moving
    assert "@keyframes" not in rest and not re.search(r"animation\s*:\s*(?=\S)(?!none)", rest), "an animation that is not behind the motion query"
    assert "@view-transition" not in css, "the cross-page transition logs an error in the console of some browsers"
    assert "scroll-behavior: auto" in reduced and "animation: none" in reduced and "transition: none" in reduced
    assert "prefers-reduced-motion: reduce" in text_of(ROOT / "assets" / "js" / "site.js")
