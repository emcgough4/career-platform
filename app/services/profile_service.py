import json
from functools import lru_cache
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Education, Experience, Profile, Project, Skill
from app.services.fallback_service import load_latest_snapshot

REPO_ROOT = Path(__file__).resolve().parents[2]


def serialize_profile(profile: Profile | None) -> dict:
    if profile is None:
        return {"profile": {}, "experience": [], "education": [], "skills": [], "projects": []}
    return {
        "profile": {key: getattr(profile, key) for key in (
            "id", "full_name", "headline", "summary", "location", "availability",
            "email", "linkedin_url", "github_url", "portfolio_url", "photo_url",
            "introduction_text",
        )},
        "experience": [
            {key: getattr(item, key) for key in (
                "id", "company_name", "role_title", "start_date", "end_date",
                "is_current", "location", "description", "achievement_summary",
                "skills_used",
            )}
            for item in sorted(profile.experiences, key=lambda item: item.start_date, reverse=True)
        ],
        "education": [
            {key: getattr(item, key) for key in (
                "id", "institution_name", "degree", "field_of_study",
                "start_date", "end_date", "details",
            )}
            for item in profile.education
        ],
        "skills": [
            {key: getattr(item, key) for key in ("id", "name", "category", "proficiency_level", "sort_order")}
            for item in sorted(profile.skills, key=lambda item: item.sort_order)
        ],
        "projects": [
            {
                key: getattr(item, key)
                for key in (
                    "id", "title", "short_description", "long_description", "challenge",
                    "approach", "process", "outcome", "metrics", "status", "featured",
                    "published_at", "cover_image_url", "project_url", "repository_url", "year",
                    "category", "sort_order", "home_section", "slides_path",
                )
            }
            | {"tags": [tag.label for tag in item.tags]}
            | {"slides": load_slides(item.slides_path)}
            | {"highlights": [
                {key: getattr(highlight, key) for key in (
                    "title", "body", "before_image_url", "before_alt",
                    "after_image_url", "after_alt", "sort_order",
                )}
                for highlight in item.highlights
            ]}
            for item in sorted(profile.projects, key=lambda item: (item.sort_order, item.id))
            if item.status == "published"
        ],
    }


def get_public_profile_context(session: Session) -> dict:
    profile = session.scalar(
        select(Profile).options(
            selectinload(Profile.experiences),
            selectinload(Profile.education),
            selectinload(Profile.skills),
            selectinload(Profile.projects).selectinload(Project.tags),
            selectinload(Profile.projects).selectinload(Project.highlights),
        ).order_by(Profile.id)
    )
    return serialize_profile(profile)


@lru_cache
def load_slides(path: str | None) -> list[dict]:
    """The slides listed in a deck folder's slides.json, or none if the folder isn't there."""
    if not path:
        return []
    try:
        return json.loads((REPO_ROOT / path.strip("/") / "slides.json").read_text())
    except FileNotFoundError:
        return []


def home_sections(projects: list[dict]) -> list[tuple[str, list[dict]]]:
    """Group projects under their home page headings, keeping project order. Until any
    project has a heading, show the featured ones (or all of them) in one section."""
    sections: dict[str, list[dict]] = {}
    for project in projects:
        if project["home_section"]:
            sections.setdefault(project["home_section"], []).append(project)
    if not sections and projects:
        return [("Selected work", [p for p in projects if p["featured"]] or projects)]
    return list(sections.items())


def load_saved_profile() -> dict:
    """The saved profile for when the database can't be read. Projects stay empty so a
    failed query is never hidden behind saved content."""
    return {**load_latest_snapshot(), "projects": []}


def load_public_profile(session: Session | None) -> tuple[dict, bool]:
    if session is None:
        return load_saved_profile(), True
    try:
        return get_public_profile_context(session), False
    except Exception:
        return load_saved_profile(), True
