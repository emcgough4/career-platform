import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text()


def test_scatter_never_restyles_the_work_page_reel():
    css = read("static/css/sketch.css")
    assert ".scatter" in css
    assert not re.search(r"\.reel(?![\w-])", css)
    assert ".reel-controls" not in css


def test_bodoni_is_gone():
    assert "Bodoni" not in read("static/css/styles.css") + read("static/css/sketch.css")
    assert not list((ROOT / "static/fonts").glob("*odoni*"))


def test_fonts_are_self_hosted_with_licenses():
    css = read("static/css/styles.css") + read("static/css/sketch.css")
    assert "data:font" not in css
    urls = set(re.findall(r"url\([\"']?(/static/fonts/[^\"')]+)", css))
    assert {"/static/fonts/viaoda-libre.woff2", "/static/fonts/reenie-beanie.woff2"} <= urls
    for url in urls:
        assert (ROOT / url.lstrip("/")).read_bytes()[:4] == b"wOF2", url
    for name in ("archivo", "viaoda-libre", "reenie-beanie"):
        assert "SIL Open Font License" in read(f"static/fonts/OFL-{name}.txt")


def test_sketch_files_load_after_the_base_files(client):
    html = client.get("/about").text
    assert html.index("styles.css") < html.index("sketch.css")
    assert html.index("site.js") < html.index("sketch.js")
    assert '<meta name="theme-color" content="#f8f1e2">' in html


def test_sketch_files_are_served(client):
    assert client.get("/static/css/sketch.css").status_code == 200
    assert client.get("/static/js/sketch.js").status_code == 200


def test_scatter_is_a_grid_of_its_own():
    # .reel gets display: grid from styles.css; .scatter is a separate class and must set it itself.
    rule = re.search(r"^\.scatter \{(.*?)\}", read("static/css/sketch.css"), re.S | re.M)[1]
    assert "display: grid" in rule and "grid-template-columns" in rule


def test_numbers_beside_projects_wrap_instead_of_being_cut_off():
    rule = re.search(r"^\.note:not\(\.note--inline\) \{(.*?)\}", read("static/css/sketch.css"), re.S | re.M)[1]
    assert "white-space: normal" in rule and "overflow: visible" in rule
    inline = re.search(r"^\.note--inline \{(.*?)\}", read("static/css/sketch.css"), re.S | re.M)[1]
    assert "white-space: normal" in inline


def test_header_shrinks_on_the_narrowest_phones():
    # At full size the name and three links are 367px wide, which pushed 320 and 360px phones sideways.
    phone = read("static/css/sketch.css").split("@media (max-width: 480px)")[1].split("\n}")[0]
    assert ".brand" in phone and "font-size" in phone


def test_alternating_home_layout_is_for_wide_screens_only():
    # It outranks the phone layout, and once shrank half the sections to thumbnails on phones.
    css = read("static/css/sketch.css")
    before = css[:css.index(".home-section:nth-of-type(even)")]
    assert before.rstrip().endswith("@media (min-width: 761px) {")


def test_plane_trail_passes_behind_the_words_on_home_cards():
    # On phones the dots run down the left edge, straight through the first letters of a card's text.
    css = read("static/css/sketch.css")
    rule = re.search(r"^\.scatter :is\(\.card-title, \.card-meta, \.note\) \{(.*?)\}", css, re.S | re.M)
    assert rule and "background: var(--cream)" in rule[1]
