from pathlib import Path
import re

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app as fastapi_app
from app.models import Profile, Project, ProjectHighlight


@pytest.fixture
def site(database):
    """A client plus an add() that puts projects in its database."""
    with Session(database.engine) as session:
        session.add(Profile(id=1, full_name="Test Person", headline="Test headline", summary="Test summary",
                            introduction_text="Test introduction"))
        session.commit()

    def add(id, title, **fields):
        with Session(database.engine) as session:
            session.add(Project(id=id, profile_id=1, title=title, short_description="s", long_description="l", **fields))
            session.commit()

    client = TestClient(fastapi_app)
    client.add = add
    return client


def test_home_shows_sections_in_order(site):
    site.add(1, "Press kit", home_section="XDR Radiology", sort_order=20)
    site.add(2, "Big reel", home_section="Videos", sort_order=10)
    site.add(3, "Work-only project", sort_order=30)
    html = site.get("/about").text
    headings = re.findall(r"<h2[^>]*>([^<]+)</h2>", html)
    assert headings[:2] == ["Videos", "XDR Radiology"]
    assert html.index("Big reel") < html.index("Press kit")
    assert "Work-only project" not in html
    assert "data-reel" not in html
    assert html.count("All work by topic") == 1


def test_home_still_shows_work_before_content_is_loaded(client):
    html = client.get("/about").text
    assert "Selected work" in html and "Brand refresh" in html


def test_introduction_shows_on_home_and_not_resume(site):
    assert "Test introduction" in site.get("/about").text
    assert "Test introduction" not in site.get("/resume").text


def test_headline_is_not_repeated_on_resume(client):
    assert "Test headline" in client.get("/about").text
    assert "Test headline" not in client.get("/resume").text


def test_highlight_without_images_shows_text_only(site):
    site.add(1, "Snacks", highlights=[ProjectHighlight(title="Pretzel count", body="About 365")])
    html = site.get("/projects/1").text
    assert "Pretzel count" in html and "About 365" in html
    assert "<figure" not in html


def test_highlight_with_one_image_shows_one_figure(site):
    site.add(1, "Snacks", highlights=[
        ProjectHighlight(title="Gallery", body="b", after_image_url="/after.jpg", after_alt="After alt")])
    html = site.get("/projects/1").text
    assert html.count("<figure") == 1
    assert 'src="/after.jpg"' in html and 'alt="After alt"' in html
    assert "Before</figcaption>" not in html


def test_cover_already_in_a_highlight_is_not_shown_twice(site):
    site.add(1, "Snacks", cover_image_url="/after.jpg", highlights=[
        ProjectHighlight(title="Gallery", body="b", after_image_url="/after.jpg", after_alt="After alt")])
    assert site.get("/projects/1").text.count('src="/after.jpg"') == 1


def test_topic_anchor_has_no_apostrophe(site):
    site.add(1, "Agent", category="Things I've built")
    site.add(2, "Reel", category="Video")
    html = site.get("/portfolio").text
    assert 'id="topic-things-ive-built"' in html
    assert 'href="#topic-things-ive-built"' in html


def test_section_titles_have_no_trailing_period(site):
    site.add(1, "Reel", category="Video")
    for route in ("/about", "/portfolio", "/resume"):
        for title in re.findall(r"<h[12][^>]*display[^>]*>([^<]+)</h[12]>", site.get(route).text):
            assert not title.endswith("."), title


def test_credits_are_called_my_role_and_follow_the_story(site):
    site.add(1, "Reel", approach="Shot and edited by me.", highlights=[ProjectHighlight(title="The research", body="b")])
    html = site.get("/projects/1").text
    assert "Approach" not in html
    assert html.index("The research") < html.index("My role") < html.index("Shot and edited by me.")


def test_a_single_piece_topic_does_not_fill_the_whole_row(site):
    site.add(1, "Snacks", category="Brand & consumer psychology")
    assert "--cols: 2" in site.get("/portfolio").text


def test_saved_resume_starts_with_name_and_contact_details(client, database):
    with Session(database.engine) as session:
        profile = session.get(Profile, 1)
        profile.email, profile.linkedin_url = "Test@Example.com", "https://www.linkedin.com/in/test/"
        session.commit()
    html = client.get("/resume").text
    block = html[html.index('class="print-contact"'):html.index("Experience</h2>")]
    assert "Test Person" in block
    assert "test@example.com" in block
    assert "linkedin.com/in/test" in block


def test_wide_home_pictures_load_before_scrolling(site):
    # Their height isn't known until they load, so loading them mid-scroll shifts the page and the plane's trail.
    site.add(1, "Wide", home_section="Brand", cover_image_url="/static/media/work/wide.jpg")
    site.add(2, "Reel", home_section="Videos", cover_image_url="/static/media/work/reel.jpg",
             project_url="https://www.instagram.com/reel/abc/")
    html = site.get("/about").text
    wide, reel = (re.search(rf'<img[^>]*{name}\.jpg[^>]*>', html)[0] for name in ("wide", "reel"))
    assert "lazy" not in wide and "lazy" in reel


def test_home_sections_open_with_their_blurb(site):
    site.add(1, "Agent", home_section="I learn by building", sort_order=10)
    site.add(2, "Other", home_section="No blurb yet", sort_order=20)
    html = site.get("/about").text
    assert html.count('class="home-blurb"') == 1
    assert html.index("I learn by building</h2>") < html.index('class="home-blurb"') < html.index("No blurb yet</h2>")


def test_about_is_about_the_person_not_a_job_list(site):
    html = site.get("/about").text
    about = html[html.index('class="wrap about"'):]
    assert "A little about me" in about
    for detail in ("watercolor", "crochet", "film photography", "the loyolan", "xdr radiology", "two degrees"):
        assert detail in about.lower()
    assert "gift" not in about.lower()
    assert "Since " not in about
    assert 'href="/resume"' in about


def test_email_button_opens_the_contact_page():
    # A mailto link does nothing on a computer with no email app set up.
    page = (Path(__file__).resolve().parents[1] / "templates/about.html").read_text()
    assert '<a class="button button--primary" href="/contact">Email me</a>' in page
    assert "mailto:" not in page
