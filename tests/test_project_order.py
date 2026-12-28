import os
import subprocess
import sys
from pathlib import Path

import pytest
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import Session

from app.db import Base
from app.models import Profile, Project, ProjectHighlight
from app.services.profile_service import get_public_profile_context, home_sections

REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def session():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(Profile(id=1, full_name="Test Person", headline="h", summary="s"))
        session.flush()
        yield session
    engine.dispose()


def add_project(session, id, **fields):
    session.add(Project(id=id, profile_id=1, title=f"p{id}", short_description="s", long_description="l", **fields))
    session.flush()


def test_projects_follow_sort_order_then_id(session):
    for id, order in ((1, 20), (2, 10), (3, 10)):
        add_project(session, id, sort_order=order)
    assert [p["id"] for p in get_public_profile_context(session)["projects"]] == [2, 3, 1]


def test_projects_without_an_order_come_last(session):
    add_project(session, 1)
    add_project(session, 2, sort_order=90)
    assert [p["id"] for p in get_public_profile_context(session)["projects"]] == [2, 1]


def test_highlights_are_serialized_in_order(session):
    add_project(session, 1, highlights=[
        ProjectHighlight(title="second", body="b", sort_order=2),
        ProjectHighlight(title="first", body="a", sort_order=1, after_image_url="/x.jpg", after_alt="X"),
    ])
    session.commit()
    session.expire_all()
    highlights = get_public_profile_context(session)["projects"][0]["highlights"]
    assert highlights == [
        {"title": "first", "body": "a", "before_image_url": None, "before_alt": None,
         "after_image_url": "/x.jpg", "after_alt": "X", "sort_order": 1},
        {"title": "second", "body": "b", "before_image_url": None, "before_alt": None,
         "after_image_url": None, "after_alt": None, "sort_order": 2},
    ]


def test_home_sections_group_in_project_order():
    projects = [{"title": "a", "home_section": "Videos"}, {"title": "b", "home_section": "XDR Radiology"},
                {"title": "c", "home_section": "Videos"}, {"title": "d", "home_section": None}]
    assert [(name, [p["title"] for p in items]) for name, items in home_sections(projects)] == [
        ("Videos", ["a", "c"]), ("XDR Radiology", ["b"])]


def test_home_sections_fall_back_to_featured_then_everything():
    a = {"title": "a", "home_section": None, "featured": True}
    b = {"title": "b", "home_section": None, "featured": False}
    assert home_sections([a, b]) == [("Selected work", [a])]
    assert home_sections([b]) == [("Selected work", [b])]
    assert home_sections([]) == []


def test_migration_upgrades_downgrades_and_keeps_existing_projects(tmp_path):
    url = f"sqlite:///{tmp_path / 'migrate.db'}"

    def alembic(*args):
        result = subprocess.run([sys.executable, "-m", "alembic", *args], cwd=REPO_ROOT,
                                env={**os.environ, "DATABASE_URL": url}, capture_output=True, text=True)
        assert result.returncode == 0, result.stderr

    alembic("upgrade", "0002_project_category")
    engine = create_engine(url)
    with engine.begin() as connection:
        connection.exec_driver_sql("INSERT INTO profiles (id, full_name, headline, summary) VALUES (1, 'n', 'h', 's')")
        connection.exec_driver_sql(
            "INSERT INTO projects (id, profile_id, title, short_description, long_description, status, featured) "
            "VALUES (1, 1, 't', 's', 'l', 'published', 0)")
    alembic("upgrade", "head")
    assert "project_highlights" in inspect(engine).get_table_names()
    with engine.connect() as connection:
        assert connection.exec_driver_sql("SELECT sort_order, home_section FROM projects").one() == (1000, None)
    alembic("downgrade", "0002_project_category")
    assert "project_highlights" not in inspect(engine).get_table_names()
    assert "sort_order" not in [column["name"] for column in inspect(engine).get_columns("projects")]
    with engine.connect() as connection:
        assert connection.exec_driver_sql("SELECT title FROM projects").scalar_one() == "t"
    engine.dispose()
