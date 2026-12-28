from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from app.content.launch_1 import HEADLINE, INTRODUCTION, NEW_PROJECTS, apply
from app.content.home_story import BLURBS
from app.db import Base
from app.main import app as fastapi_app
from app.models import Education, Profile, Project, ProjectHighlight, Skill
from app.services.fallback_service import load_latest_snapshot
from app.services.profile_service import get_public_profile_context, home_sections

ROOT = Path(__file__).resolve().parents[1]
EXISTING = {
    "Stop Sign Patrol": "video", "Fallapalooza × Charlie & Lola": "video", "What's Up Wednesdays": "video",
    "Beyond the Newsroom": "video", "XDR Radiology Demo Short": "video", "Wellness Wednesday XXL": "video",
    "The Student Private Investigator": "video", "Is Imaging Fatigue Affecting Your Practice?": "content & strategy",
    "XDR Radiology Press Kit": "content & strategy", "Loyolan Social Strategy": "content & strategy",
    "Dollars + Sense": "web design", "DRM Engineering Website Redesign": "web design",
    "Spider Creations Web Management": "web design",
}


def seed(session):
    session.add(Profile(id=1, full_name="Test Person", headline="Test headline", summary="Test summary"))
    session.flush()
    for id, (title, category) in enumerate(EXISTING.items(), 1):
        session.add(Project(id=id, profile_id=1, title=title, short_description="s", long_description="l",
                            category=category, year=2025))
    session.commit()


@pytest.fixture
def session():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        seed(session)
        yield session
    engine.dispose()


def new_copy(session):
    """All the words in the projects the launch adds, plus the profile."""
    parts = [HEADLINE, INTRODUCTION]
    for project in session.scalars(select(Project).where(Project.title.not_in(EXISTING))):
        parts += [project.title, project.short_description, project.long_description, project.approach or "",
                  project.metrics or ""]
        parts += [f"{h.title} {h.body}" for h in project.highlights]
    return "\n".join(parts)


def test_apply_creates_the_new_projects_and_is_repeatable(session):
    assert apply(session)["created"] == 8
    highlights = session.scalar(select(func.count()).select_from(ProjectHighlight))
    assert apply(session)["created"] == 0
    assert session.scalar(select(func.count()).select_from(Project)) == 21
    assert session.scalar(select(func.count()).select_from(ProjectHighlight)) == highlights


def test_home_order_matches_the_design(session):
    apply(session)
    session.commit()
    session.expire_all()
    context = get_public_profile_context(session)
    assert [(name, [p["title"] for p in items]) for name, items in home_sections(context["projects"])] == [
        ("I catch what everyone's talking about", ["Fallapalooza × Charlie & Lola", "LMU Wrapped"]),
        ("I start with a simple question", ["Stop Sign Patrol", "Head to Head"]),
        ("I look at why people choose", ["Stellar Snacks", "Can a Font Help People Cut Back?"]),
        ("I help brands show what they do", ["XDR Radiology Demo Short", "XDR Radiology Press Kit"]),
        ("I learn by building", ["Caption agent", "This website"]),
    ]
    assert {p["category"] for p in context["projects"]} == {
        "Video", "Web design", "Content & strategy", "Brand & consumer psychology", "Things I've built"}


def test_profile_gets_the_new_introduction_and_keeps_its_summary(session):
    apply(session)
    profile = session.scalar(select(Profile))
    assert (profile.headline, profile.introduction_text) == (HEADLINE, INTRODUCTION)
    assert profile.summary == "Test summary"


def test_missing_live_title_stops_before_any_write(session):
    session.scalar(select(Project).where(Project.title == "Stop Sign Patrol")).title = "Renamed"
    session.commit()
    with pytest.raises(ValueError, match="Stop Sign Patrol"):
        apply(session)
    assert not session.new and not session.dirty
    assert session.scalar(select(Profile)).headline == "Test headline"
    assert session.scalar(select(func.count()).select_from(Project)) == 13


def test_claims_stay_accurate(session):
    apply(session)
    copy = new_copy(session)
    assert "emailed the survey to 2,000 LMU students" in copy
    assert "haven't been tested with or used by Stellar" in copy
    assert "mockups made with Gemini" in copy
    assert "not work for ABC7" in copy
    assert "Five-person class project" in copy  # teammates are counted, not named
    for banned in ("2,000 students answered", "79%"):
        assert banned not in copy


def test_wrapped_credit_matches_an_all_graphics_video(session):
    apply(session)
    wrapped = session.scalar(select(Project).where(Project.title == "LMU Wrapped"))
    assert "completely in graphics" in new_copy(session)
    assert "shot" not in wrapped.approach.lower()


def test_every_image_exists_and_has_alt_text(session):
    apply(session)
    paths = [p.cover_image_url for p in session.scalars(select(Project).where(Project.title.not_in(EXISTING)))]
    for h in session.scalars(select(ProjectHighlight)):
        for url, alt in ((h.before_image_url, h.before_alt), (h.after_image_url, h.after_alt)):
            if url:
                paths.append(url)
                assert alt, url
    assert len(paths) == 14
    for path in paths:
        file = ROOT / path.lstrip("/")
        assert file.is_file(), path
        assert file.stat().st_size <= 300_000, path


def test_outage_page_shows_the_new_introduction(client, database):
    snapshot = load_latest_snapshot()["profile"]
    assert snapshot["headline"] == HEADLINE
    assert snapshot["introduction_text"] == INTRODUCTION
    database.down = True
    response = client.get("/about")
    assert response.status_code == 503
    assert HEADLINE in response.text


def test_new_project_pages_render(database):
    with Session(database.engine) as session:
        seed(session)
        apply(session)
        session.commit()
        ids = list(session.scalars(select(Project.id)))
    client = TestClient(fastapi_app)
    for id in ids:
        assert client.get(f"/projects/{id}").status_code == 200


def test_credits_spell_out_audience_engagement(session):
    # Video people read "AE" as After Effects.
    patrol = session.scalar(select(Project).where(Project.title == "Stop Sign Patrol"))
    patrol.approach = "By me as AE producer, with two AE interns."
    patrol.short_description = "The AE team tries it."
    session.commit()
    apply(session)
    assert patrol.approach == "By me as Audience Engagement producer, with two Audience Engagement interns."
    assert patrol.short_description == "The Audience Engagement team tries it."
    assert " AE " not in new_copy(session)


def test_adobe_tools_are_added_to_the_resume_once(session):
    session.add(Skill(profile_id=1, name="Canva", category="Tools", sort_order=12))
    session.commit()
    apply(session)
    apply(session)
    tools = session.scalars(select(Skill.name).where(Skill.category == "Tools").order_by(Skill.sort_order)).all()
    assert tools == ["Canva", "Adobe After Effects", "Adobe Premiere", "Google Forms", "Prolific"]
    assert {"Adobe After Effects", "Adobe Premiere", "Google Forms", "Prolific"} <= {s["name"] for s in load_latest_snapshot()["skills"]}


def test_every_home_heading_has_a_blurb(session):
    apply(session)
    headings = [name for name, _ in home_sections(get_public_profile_context(session)["projects"])]
    assert headings == list(BLURBS)


def test_gpa_is_current_everywhere(session):
    session.add(Education(profile_id=1, institution_name="LMU", degree="BBA", details="Cumulative GPA 3.84. Dean's List."))
    session.commit()
    apply(session)
    assert session.scalar(select(Education.details)) == "Cumulative GPA 3.89. Dean's List."
    details = " ".join(item["details"] or "" for item in load_latest_snapshot()["education"])
    assert "3.89" in details and "3.84" not in details


def test_every_xdr_blog_post_is_on_the_work_page_together(session):
    apply(session)
    session.commit()
    session.expire_all()
    projects = get_public_profile_context(session)["projects"]
    strategy = [p["title"] for p in projects if p["category"] == "Content & strategy"]
    assert strategy == [
        "XDR Radiology Press Kit", "How Patient Anxiety Influences Dental Imaging",
        "Why Ergonomics Matters in Dental Imaging", "Is Imaging Fatigue Affecting Your Practice?",
        "Loyolan Social Strategy"]
    posts = {p["title"]: p for p in projects}
    assert posts["Why Ergonomics Matters in Dental Imaging"]["project_url"] == "https://xdrradiology.com/ergonomics-matter/"
    # XDR published the anxiety post at an address that names ergonomics.
    assert posts["How Patient Anxiety Influences Dental Imaging"]["project_url"] == (
        "https://xdrradiology.com/why-ergonomics-matters-in-dental-imaging/")


def test_font_study_reports_its_results_honestly(session):
    apply(session)
    study = session.scalar(select(Project).where(Project.title == "Can a Font Help People Cut Back?"))
    copy = " ".join([study.long_description, study.approach, *(h.body for h in study.highlights)])
    assert "ran it on Prolific" in copy
    assert "289 responses" in copy and "264" in copy
    assert "didn't beat" in copy and "two of our three measures" in copy and "42%" in copy
    assert " proved" not in copy


def test_introduction_is_about_the_person_not_a_job_title():
    assert "I love making things" in INTRODUCTION and "at LMU" in INTRODUCTION
    assert "video producer" not in INTRODUCTION
    assert "into the real world and keep learning and growing." in INTRODUCTION


def test_head_to_head_shows_the_conversation_it_started():
    series = next(p for p in NEW_PROJECTS if p["title"] == "Head to Head")
    assert series["metrics"] == "19 comments"
    assert "usually get one or two" in series["long_description"]


def test_caption_agent_is_described_as_a_project_for_a_hypothetical_station():
    agent = next(p for p in NEW_PROJECTS if p["title"] == "Caption agent")
    assert "hypothetical news station" in agent["short_description"]
    assert "hypothetical news station" in agent["long_description"]
    copy = agent["short_description"] + agent["long_description"]
    assert "so I can focus" not in copy and "does it for me" not in copy
