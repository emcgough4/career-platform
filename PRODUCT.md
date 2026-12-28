# Product

<!-- impeccable:product-schema 1 -->

> Written 2026-10-06 without an interview round: the owner asked for the critique fixes to run end to end. Facts marked *(inferred)* come from the repository, the database content and the critique answers, and should be confirmed.

## Platform

web

## Users

- **Recruiters and hiring managers** for creative jobs: creative marketing and visual storytelling, with video as the strongest proof (owner, 2026-12-27). They arrive from LinkedIn, an application or an email signature, often on a phone, and decide in under a minute whether the candidate is worth a conversation.
- **The owner, Eleanor McGough**, who maintains content through SQL and content scripts rather than an admin UI.

## Product Purpose

A personal career site for Eleanor McGough, a Marketing and Information Systems & Business Analytics student at Loyola Marymount University (graduating May 2027). Success is a recruiter understanding who she is and what she makes, then reaching out by email or LinkedIn.

## Positioning

Ellie notices what people are talking about, then finds a fresh way to show it. The proof is short-form video, survey and trend research, and consumer psychology work. The site should be evidence of that eye, not only a description of it.

## Operating Context

- FastAPI + Jinja templates, SQLAlchemy models, SQLite as the source of truth (`data/career_platform.db`, never committed).
- Deployed on an Azure VM; `DATABASE_URL` comes from `.env`. Ops checks grep the rendered HTML for the fallback string "Showing the latest saved profile snapshot" and expect a count of 0.
- When the database is unavailable, pages render `data/public_profile_snapshot.json`, a deliberately placeholder snapshot that tests depend on.
- Pages: About (`/`, `/about`), Resume, Portfolio + project detail, Contact.

## Capabilities and Constraints

- No contact form or server-side mail; contact is mailto and LinkedIn.
- Content is data-driven; templates must not hard-code biography facts.
- Project records support cover images, tags, case-study sections, before/after highlights, an order and a home section.
- Undecided: whether to publish a downloadable PDF resume; whether to add a headshot (`photo_url`).

## Brand Commitments

- Tone requested by the owner: creative first, but aesthetic and polished. Not chaotic.
- 2026-10-07, after the first redesign was judged "not a clean work and is messy": the owner chose the **Bold creative** direction, where her work leads (large photo and video stills, big confident type, colour from her content rather than UI decoration), and asked that it be "engaging and interactive and really stand out for a creative marketing role".
- 2026-10-07: the owner found near-black "too dark" and chose a deep **plum** ground from five rendered options (plum, teal, oxblood, forest, indigo).
- 2026-10-07: the owner asked to use https://josie-pivaral-portfolio.my.canva.site/work as design inspiration and to section the portfolio by topic. She chose "Plum + cream" and the "Polished middle" level: elegant serif section titles ("video."), a topic index, phone frames and cream callout notes, with no clip-art stickers or tilted collage.
- 2026-10-22: the owner found the dark plum "too much" and asked for a **cream background with very dark brown text**. Plum is retired; the fonts, layout and Polished-middle level stay.
- 2026-12-27: the owner approved a hand-drawn **sketchbook** look they made with Claude, because they like "the hand drawn and creative movement aspect". It replaces the fonts, colours and Polished-middle level above, and allows a third font for the numbers beside projects only.
- 2026-12-27: the owner set the home page sections: videos, Stellar Snacks, XDR Radiology, and class work.
- Specific complaints to never repeat: too many fonts and sizes; repeated content (the same email, links or roles shown twice on one page).

## Evidence on Hand

- Real profile, 2 experiences, 2 LMU degrees (GPA 3.89, Dean's List, Ignatius Grant, Xavier Award), 12 skills in 3 categories.
- **Owner-supplied work (2026-10-07):** 13 portfolio projects in `scripts/add_portfolio_projects.sql`, sourced from her 2026 portfolio PDF, her Instagram/YouTube/XDR links and her headshot. Likes and views are as shown on Instagram or in her PDF on that date, for reels she shot and edited on The Loyolan account (`@laloyolan`).
- **Not for the portfolio (owner's instruction):** other XDR Radiology work, social media analytics and competitor research. These may still be mentioned on the resume.
- **Absent, must not be fabricated:** testimonials, availability dates, response-time promises, and metrics for pieces that have none recorded.

## Product Principles

1. Show the work before describing it; when work is missing, say so plainly rather than promise it.
2. A recruiter's 30-second skim must surface name, school, graduation date, current roles and how to reach her.
3. Every fact on the page comes from the database; the design adapts to what exists.
4. Polished enough to read as professional, specific enough to read as her.

## Accessibility & Inclusion

WCAG 2.2 AA: contrast, visible focus, keyboard navigation, 44px touch targets, reduced-motion support *(inferred standard)*.
