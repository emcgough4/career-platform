"""Launch 1 content: the new introduction, new projects, and where work sits on the home page.

Usage: DATABASE_URL=... python -m app.content.launch_1

Safe to run again: projects are matched by title, and the new ones are updated in place.
"""

import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Education, Profile, Project, ProjectHighlight, Skill

MEDIA = "/static/media/work/"

HEADLINE = "I notice what people are talking about, then find a fresh way to show it."
INTRODUCTION = (
    "I'm Ellie, and I love making things, whether that's a video, a brand idea or something crocheted. "
    "I've built a life I love at LMU, and I'm ready to push beyond it: to bring everything I've learned into the real world and keep learning and growing. "
    "I graduate in May 2027 and I'm looking for work in creative marketing and visual storytelling."
)

# Existing project title -> (home section, order)
PLACEMENT = {
    "Fallapalooza × Charlie & Lola": ("I catch what everyone's talking about", 10),
    "Stop Sign Patrol": ("I start with a simple question", 30),
    "XDR Radiology Demo Short": ("I help brands show what they do", 60),
    "XDR Radiology Press Kit": ("I help brands show what they do", 70),
    "Is Imaging Fatigue Affecting Your Practice?": (None, 76),
}

# Loyolan shorthand that video people read as After Effects.
CREDIT_FIELDS = ("short_description", "long_description", "challenge", "approach", "process", "outcome")
NEW_SKILLS = ("Adobe After Effects", "Adobe Premiere", "Google Forms", "Prolific")
OLD_GPA, GPA = "GPA 3.84", "GPA 3.89"

CATEGORY_NAMES = {"video": "Video", "web design": "Web design", "content & strategy": "Content & strategy"}

NEW_PROJECTS = [
    {
        "title": "How Patient Anxiety Influences Dental Imaging",
        "short_description": "A blog post for XDR Radiology on helping nervous patients feel at ease.",
        "long_description": (
            "Dental teams focus on getting a clear image. Patients focus on how it feels. This post looks at imaging "
            "from the patient's side and shares small changes that can make the visit more comfortable."
        ),
        "approach": "Researched and written by me as a marketing intern at XDR Radiology.",
        "category": "Content & strategy", "home_section": None, "sort_order": 72, "year": 2026,
        "cover_image_url": MEDIA + "xdr-anxiety-blog.jpg",
        "project_url": "https://xdrradiology.com/why-ergonomics-matters-in-dental-imaging/",
        "highlights": [],
    },
    {
        "title": "Why Ergonomics Matters in Dental Imaging",
        "short_description": "A blog post for XDR Radiology on the physical strain of dental imaging.",
        "long_description": (
            "Taking dental images means awkward positions and repeated movements. This post explains how that strain "
            "builds up over time, and why dental teams shouldn't wait for pain before doing something about it."
        ),
        "approach": "Researched and written by me as a marketing intern at XDR Radiology.",
        "category": "Content & strategy", "home_section": None, "sort_order": 74, "year": 2026,
        "cover_image_url": MEDIA + "xdr-ergonomics-blog.jpg",
        "project_url": "https://xdrradiology.com/ergonomics-matter/",
        "highlights": [],
    },
    {
        "title": "LMU Wrapped",
        "short_description": "I surveyed LMU students and turned their answers into a campus-wide Wrapped.",
        "long_description": (
            "Spotify Wrapped dropped and the whole campus was talking about it. We'd done interviews before and I "
            "didn't want to repeat them, so I polled students to get a collective view of what LMU was listening to."
        ),
        "approach": "Surveyed, designed and edited by me as Audience Engagement producer for The Loyolan.",
        "metrics": "Survey emailed to 2,000 students",
        "category": "Video", "home_section": "I catch what everyone's talking about", "sort_order": 20, "year": 2026,
        "cover_image_url": MEDIA + "lmu-wrapped.jpg",
        "project_url": "https://www.instagram.com/reel/DgvtXnhSYVL/",
        "highlights": [
            {"title": "The research",
             "body": "I emailed the survey to 2,000 LMU students across class years and majors, then shared it "
                     "through our DM channel and Instagram story."},
            {"title": "The video",
             "body": "LMU's top artists, albums and genres, plus the song that best describes students' year. It's "
                     "told completely in graphics, which gave me a chance to learn and play around with that style "
                     "in After Effects."},
        ],
    },
    {
        "title": "Head to Head",
        "short_description": "An opinion series I created where two Loyolan staffers debate a range of topics.",
        "long_description": (
            "In this episode, Jack and Amyli go head to head on the firing of DC Studios CEO James Gunn and what it "
            "means for the studio's future. It got 19 comments. Our videos usually get one or two, so this one "
            "started a conversation."
        ),
        "approach": (
            "Series created, shot and edited by me as Audience Engagement producer. Information compiled by Jack "
            "Leary (graphic designer) and Amyli Trimble (asst. Audience Engagement producer)."
        ),
        "metrics": "19 comments",
        "category": "Video", "home_section": "I start with a simple question", "sort_order": 40, "year": 2026,
        "cover_image_url": MEDIA + "head-to-head.jpg",
        "project_url": "https://www.instagram.com/reel/Df59S5_Bvol/",
        "highlights": [],
    },
    {
        "title": "Stellar Snacks",
        "short_description": "Small changes, backed by research, that could nudge more people to pick up a pretzel bag.",
        "long_description": (
            "For a class project, my team looked for small changes that could have a large impact on how people see, "
            "choose and buy Stellar Snacks. These are recommendations backed by published research. They haven't been "
            "tested with or used by Stellar, and this isn't work for the company."
        ),
        "approach": (
            "Five-person class project. My ideas: the flavor gallery, product pairings, easy-to-divide pricing and "
            "the pretzel count. I also designed the slides to match Stellar's brand. Concepts and art direction by "
            "me, mockups made with Gemini."
        ),
        "category": "Brand & consumer psychology", "home_section": "I look at why people choose",
        "sort_order": 50, "year": 2026,
        "cover_image_url": MEDIA + "stellar-deck/01.webp",
        "slides_path": MEDIA + "stellar-deck",
        "highlights": [
            {"title": "Fill the gallery",
             "body": "Each flavor's artwork fills a frame in your own gallery, with a reward for trying all six. "
                     "People want to finish a set they've started.",
             "before_image_url": MEDIA + "stellar-gallery-before.jpg",
             "before_alt": "Stellar's account page, which only says no orders have been placed",
             "after_image_url": MEDIA + "stellar-gallery-after.jpg",
             "after_alt": "Mockup of a Your Gallery page with six gold frames, one filled with the Maui Monk artwork, "
                          "and a progress bar reading 1 of 6"},
            {"title": "Better in pairs",
             "body": "Stellar sits beside charcuterie and dips, in stores and in Instagram posts. A pairing helps "
                     "shoppers picture the occasion.",
             "before_image_url": MEDIA + "stellar-pairs-before.jpg",
             "before_alt": "Store display with Stellar pretzels in the middle of canned soda",
             "after_image_url": MEDIA + "stellar-pairs-after.jpg",
             "after_alt": "Mockup of the same display with Stellar pretzels between cheeses, meats and dips"},
            {"title": "Easy-to-divide price",
             "body": "A $24.99 case becomes $24.00, shown as 6 bags at $4.00 each. Simple math moves attention to "
                     "the price per bag.",
             "before_image_url": MEDIA + "stellar-price-before.jpg",
             "before_alt": "Product page listing two flavors at $24.99 per case",
             "after_image_url": MEDIA + "stellar-price-after.jpg",
             "after_alt": "Mockup of the same page at $24.00 per case, with 6 bags per case at $4.00 per bag"},
            {"title": "Make every pretzel count",
             "body": "The bag says about how many pretzels are inside. Pieces are easier to picture than ounces."},
            {"title": "An idea I'd try next",
             "body": "Photograph each flavor with its ingredients, such as garlic and herbs behind the "
                     "garlic-and-herb bag, so people can imagine the taste."},
        ],
    },
    {
        "title": "Can a Font Help People Cut Back?",
        "short_description": "An experiment on whether backward-leaning text helps people do less of a habit.",
        "long_description": (
            "Plenty of campaigns ask people to do less: less scrolling, less drinking, less spending. Earlier "
            "research found that text leaning forward can help messages that push people to act. My team asked the "
            "opposite question. If the words say cut back, does it help when the letters lean back too?"
        ),
        "approach": "Four-person class project. I created the survey and ran it on Prolific.",
        "metrics": "264 responses analyzed",
        "category": "Brand & consumer psychology", "home_section": "I look at why people choose",
        "sort_order": 55, "year": 2026,
        "cover_image_url": MEDIA + "font-study-deck/13.webp",
        "slides_path": MEDIA + "font-study-deck",
        "highlights": [
            {"title": "The survey",
             "body": "Each person named a habit they wanted to reduce, then saw one of four messages: \"cut back\" or "
                     "\"start fresh\" wording, in upright or backward-leaning text. They rated how likely they were to "
                     "cut back, how likely they were to stop completely, and how motivated they felt. We collected "
                     "289 responses and analyzed 264, after removing duplicates and entries that didn't pass our "
                     "checks."},
            {"title": "What we found",
             "body": "On its own, \"cut back\" wording didn't beat \"start fresh\" wording. In backward-leaning text, it "
                     "scored higher on two of our three measures: stopping completely and motivation. It made no clear "
                     "difference on our main one, cutting back. Only 42% of people correctly identified the slant, so "
                     "this is an early sign that needs another test."},
            {"title": "What we'd do next",
             "body": "Test a stronger slant first, give everyone the same habit to reduce, and track what people "
                     "actually do afterward."},
        ],
    },
    {
        "title": "Caption agent",
        "short_description": "A class project: an agent that writes captions for a hypothetical news station.",
        "long_description": (
            "I created this agent for a hypothetical news station. I've written captions for journalistic videos, so "
            "I know how tedious it is to change the style for every platform. Every day at noon, the agent writes and "
            "checks captions for six platforms. It also answers questions about past posts."
        ),
        "approach": (
            "This is a class project based on a public ABC7 job posting, not work for ABC7. The daily captions use "
            "one saved story. I made the decisions, and a coding agent wrote the code."
        ),
        "category": "Things I've built", "home_section": "I learn by building", "sort_order": 80, "year": 2026,
        "cover_image_url": MEDIA + "caption-agent.jpg",
        "highlights": [
            {"title": "My favorite part: it pushes back",
             "body": "Ask it to change the style guide without data, and it says no. If simply telling the agent to "
                     "change it worked, anyone (including me) could make personal changes that would hurt the content."},
            {"title": "One story on Instagram",
             "body": "A massive fin whale has died after washing up on a Santa Cruz beach.\n\n"
                     "The Marine Mammal Center said the whale was found severely emaciated and showing signs of "
                     "long-term illness. It died Thursday morning.\n\n"
                     "Link in bio for more.\n\n"
                     "#SantaCruz #WhaleStrand #MarineMammals #California #Ocean"},
            {"title": "The same story on Twitter",
             "body": "A fin whale washed up on a Santa Cruz beach and died Thursday morning, the Marine Mammal Center "
                     "said. https://abc7news.com/post/agencies-responding-massive-whale-washed-santa-cruz-beach/20036445/"},
            {"title": "How I checked it",
             "body": "I ran it on test questions with known answers. When it got one wrong, I moved the exact math out "
                     "of the AI and into code."},
        ],
    },
    {
        "title": "This website",
        "short_description": "The site you're on, which I designed and run with the help of AI coding tools.",
        "long_description": (
            "I started this site with no experience building one from scratch. It taught me how many separate pieces "
            "have to work together, and how to find where a problem is by looking at what's happening."
        ),
        "category": "Things I've built", "home_section": "I learn by building", "sort_order": 90, "year": 2026,
        "cover_image_url": MEDIA + "this-website.jpg",
        "highlights": [
            {"title": "The look",
             "body": "Hand-drawn, with a paper plane that leads you through the work. I wanted the site to move, "
                     "because movement is what I make."},
            {"title": "How it runs",
             "body": "My projects live in a database, and the site runs on Amazon's cloud. I moved it there myself, "
                     "with an AI coding agent helping me build and check each step."},
        ],
    },
]


def apply(session: Session) -> dict[str, int]:
    """Write the launch content without committing. Raises before any write if a project
    it expects to find is missing."""
    profile = session.scalar(select(Profile).order_by(Profile.id))
    if profile is None:
        raise ValueError("no profile in this database; nothing was changed")
    projects = {project.title: project for project in session.scalars(select(Project))}
    missing = sorted(PLACEMENT.keys() - projects.keys())
    if missing:
        raise ValueError(f"missing projects, nothing was changed: {', '.join(missing)}")

    counts = {"created": 0, "updated": 0}
    profile.headline = HEADLINE
    profile.introduction_text = INTRODUCTION
    for project in projects.values():
        project.category = CATEGORY_NAMES.get(project.category, project.category)
        for field in CREDIT_FIELDS:
            if text := getattr(project, field):
                setattr(project, field, re.sub(r"\bAE\b", "Audience Engagement", text))
    skills = session.scalars(select(Skill)).all()
    last = max((skill.sort_order for skill in skills), default=0)
    for name in NEW_SKILLS:
        if name not in [skill.name for skill in skills]:
            last += 1
            session.add(Skill(profile_id=profile.id, name=name, category="Tools", sort_order=last))
    for item in session.scalars(select(Education).where(Education.details.contains(OLD_GPA))):
        item.details = item.details.replace(OLD_GPA, GPA)
    for title, (section, order) in PLACEMENT.items():
        projects[title].home_section = section
        projects[title].sort_order = order
        counts["updated"] += 1
    for item in NEW_PROJECTS:
        fields = {key: value for key, value in item.items() if key != "highlights"}
        project = projects.get(item["title"])
        if project is None:
            project = Project(profile_id=profile.id)
            session.add(project)
            counts["created"] += 1
        else:
            counts["updated"] += 1
        for key, value in fields.items():
            setattr(project, key, value)
        project.highlights = [
            ProjectHighlight(**highlight, sort_order=order) for order, highlight in enumerate(item["highlights"], 1)
        ]
    session.flush()
    return counts


if __name__ == "__main__":
    from app.db import SessionLocal

    with SessionLocal() as live:
        result = apply(live)
        live.commit()
    print(" ".join(f"{name} {count}" for name, count in result.items()))
