from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.content.launch_1 import NEW_PROJECTS
from app.main import app as fastapi_app
from app.models import Profile, Project
from app.services.profile_service import load_slides

ROOT = Path(__file__).resolve().parents[1]
DECK = "/static/media/work/stellar-deck"


@pytest.fixture
def page(database):
    def show(**fields):
        with Session(database.engine) as session:
            session.add(Profile(id=1, full_name="Test Person", headline="h", summary="s"))
            session.add(Project(id=1, profile_id=1, title="Deck", short_description="s", long_description="l", **fields))
            session.commit()
        return TestClient(fastapi_app).get("/projects/1").text
    return show


def test_project_page_shows_every_slide_in_order(page):
    html = page(slides_path=DECK, cover_image_url=f"{DECK}/01.webp")
    slides = load_slides(DECK)
    assert html.count('class="slide"') == len(slides) == 82
    assert html.index(slides[0]["src"]) < html.index(slides[-1]["src"])
    assert "data-reel-next" in html and "1 of 82" in html
    assert 'class="case-media' not in html  # the cover is already the first slide


def test_project_without_slides_has_no_viewer(page):
    assert "data-reel" not in page()


def test_missing_slides_leave_the_page_working(page):
    html = page(slides_path="/static/media/work/nowhere")
    assert "data-reel" not in html and "Overview" in html


def test_stellar_uses_the_whole_presentation():
    stellar = next(p for p in NEW_PROJECTS if p["title"] == "Stellar Snacks")
    assert stellar["slides_path"] == DECK
    assert stellar["cover_image_url"] == f"{DECK}/01.webp"
    for slide in load_slides(DECK):
        file = ROOT / slide["src"].lstrip("/")
        assert file.is_file() and file.stat().st_size <= 300_000
        assert slide["alt"]


def test_team_slide_is_second():
    # The teammates agreed to be shown.
    assert "meet the group" in load_slides(DECK)[1]["alt"].lower()


def test_head_to_head_is_not_only_about_news():
    series = next(p for p in NEW_PROJECTS if p["title"] == "Head to Head")
    assert "a range of topics" in series["short_description"]
    assert "news" not in series["short_description"]


def test_font_study_has_its_whole_presentation():
    study = next(p for p in NEW_PROJECTS if p["title"] == "Can a Font Help People Cut Back?")
    slides = load_slides(study["slides_path"])
    assert len(slides) == 25
    assert all((ROOT / s["src"].lstrip("/")).is_file() and s["alt"] for s in slides)
    # The whole team agreed to be named, as on the original first slide.
    assert "Nareh, Jeremy, Ellie, Gia" in slides[0]["alt"]
