# Sketchbook redesign and new projects: design

Date: 2026-12-27. Status: approved by Ellie on 2026-12-27. Nothing is built yet.

Style reference: [the preview page](assets/2026-12-27-sketchbook-style-preview.html). It holds the approved look as two added pieces, labelled `sketch.css` and `sketch.js`, on top of the current site.

## Why

Ellie graduates from LMU in May 2027 and wants to start applying now for creative jobs: video production first, brand second. The current site introduces a "Marketing & Information Systems student" and is missing recent work. The new one should show a creative person before anyone clicks.

The idea that ties the work together: **Ellie notices what people are talking about, then finds a fresh way to show it.**

## Goals

- A hiring manager sees what Ellie makes, the kind of work they want, their school and their graduation date in about 30 seconds.
- The site feels like Ellie: hand-drawn, with creative movement. These are the two things to protect.
- LMU Wrapped, Head to Head, Stellar Snacks, the caption agent and this website are live as projects in the first launch.

**Not in this work:** a new address, a contact form, an admin page, or changes to resume facts.

**This fails if** it is messy, uses too many fonts, repeats itself, makes the resume harder to read, or claims something that isn't true.

## Approaches

1. **Two launches (Ellie's choice).** The look, introduction and new projects go first, and extras follow. Ellie first chose this with the tech projects in the second launch, then asked for the class work on the home page, so those moved into the first.
2. **Everything at once.** More complete on day one, but the best work waits for the least urgent.
3. **Projects first, look later.** Quickest for LMU Wrapped, but the new pages would be fitted to two designs, and the site wouldn't show Ellie's creativity yet.

## Launch 1

### The look

| Part | Decision |
|---|---|
| Color | Cream paper `#f8f1e2`, navy ink `#24345a`, brown text `#4a3323`, tan captions `#76583f` |
| Fonts | Viaoda Libre for titles, Archivo for reading, Reenie Beanie for the numbers beside projects only. Bodoni Moda is removed. |
| Home movement | "Ellie" writes itself, and a paper plane follows one dotted trail through all four work sections on scroll |
| Home projects | Scattered, tilted by about one degree, in pen-drawn frames |
| Work, project and Contact pages | Same colors, fonts and pen underlines, plus small drawn touches |
| Resume | Same colors and fonts, but no movement or scattering. It still prints cleanly. |

- With reduced motion on, visitors see the finished drawings without animation. Without JavaScript, all content still works.
- The scattered layout applies **only to the home page**. As written, the preview's CSS would also scatter any Work page topic with more than four projects and hide its arrows. "Video" will have nine, so this has to be fixed.

### Home page

```
~Ellie~ · · · ✈                 [ photo in drawn frame ]
Eleanor McGough
Headline
Introduction
(Email me)   See the work

Videos
  [Charlie & Lola]      [LMU Wrapped]
  [Stop Sign Patrol]
  A series I created:   [Head to Head]

Brand & consumer psychology
  [Stellar Snacks: the gallery, large]

XDR Radiology
  [Demo short]          [Press kit]

Things I've built
  [Caption agent]       [This website]

All work by topic
About: current roles, degree, full resume
```

The four sections and what's in them are Ellie's. The order inside each and the section titles are proposals. Every other project stays on the Work page, including What's Up Wednesdays and Beyond the Newsroom. Stop Sign Patrol is on the home page because it is the most-watched video (17.6K views).

**Headline:** I notice what people are talking about, then find a fresh way to show it.

**Introduction:** I'm Ellie, a video producer at The Loyolan, LMU's student newspaper. I've built a life I love in college, and I'm ready to push beyond it: to bring everything I've learned into the real world and keep getting better. I graduate in May 2027 and I'm looking for work in video production and brand.

The official title, Audience Engagement Producer, stays in About and on the resume. The headline no longer repeats at the top of the resume.

### Project: LMU Wrapped

- Topic: video. Year: 2026. Link: https://www.instagram.com/reel/DgvtXnhSYVL/
- **Summary:** I surveyed LMU students and turned their answers into a campus-wide Wrapped.
- **The idea:** Spotify Wrapped dropped and the whole campus was talking about it. We'd done interviews before and I didn't want to repeat them, so I polled students to get a collective view of what LMU was listening to.
- **The research:** I emailed the survey to 2,000 LMU students across class years and majors, then shared it through our DM channel and Instagram story.
- **The video:** LMU's top artists, albums and genres, plus the song that best describes students' year. It's told completely in graphics, which gave me a chance to learn and play around with that style in After Effects.
- 2,000 is how many students were **emailed**. Never write that 2,000 answered.
- The number beside it is "Survey emailed to 2,000 students". It had 53 likes on Instagram on 2026-12-27, which undersells it, so likes are left off. The response count is added if Ellie supplies it.
- Cover: the reel's own cover from Instagram, a music player with The Loyolan's logo.

### Project: Head to Head

- Topic: video. Year: 2026. Link: https://www.instagram.com/reel/Df59S5_Bvol/
- **Summary:** An opinion series I created where two Loyolan staffers debate the news.
- **This episode:** Jack and Amyli go head to head on the firing of DC Studios CEO James Gunn and what it means for the studio's future.
- **Credit:** Series created, shot and edited by me as AE producer. Information compiled by Jack Leary (graphic designer) and Amyli Trimble (asst. AE producer).
- It had 96 likes on 2026-12-27. Likes are left off for now.
- Cover: the reel's own cover from Instagram.

### Projects: XDR Radiology

The existing demo short and press kit, with their current wording. The imaging-fatigue blog stays on the Work page. Ellie has said other XDR work, analytics and competitor research are not for the portfolio, so nothing else is added without their say.

### Project: Caption agent

- New topic: things I've built. Year: 2026.
- **Summary:** An agent that writes captions, so I can focus on the content.
- **Why:** I've written captions for journalistic videos, and it's tedious, because the style has to change for every platform.
- **What it does:** Every day at noon it writes and checks captions for six platforms. It also answers questions about past posts.
- **My favorite part:** It pushes back. Ask it to change the style guide without data, and it says no.
- **How I checked it:** I ran it on test questions with known answers. When it got one wrong, I moved the exact math out of the AI and into code.
- **Shown:** one story captioned for two platforms, taken from the agent's real output.
- The page says this is a class project based on a public ABC7 posting, not work for ABC7; that the daily captions use one saved story; and that I made the decisions while a coding agent wrote the code.

### Project: This website

- Topic: things I've built. Year: 2026.
- **Summary:** The site you're on, which I designed and run with the help of AI coding tools.
- **What it covers:** the hand-drawn look and why it's Ellie's, keeping the content in a database, and moving the site to Amazon's cloud. The words come from the README and are reviewed by Ellie.

### Project: Stellar Snacks

- New topic: brand & consumer psychology. Year: 2026.
- **Summary:** Small changes, backed by research, that could nudge more people to pick up a pretzel bag.
- **Credit:** Five-person class project. My ideas: the flavor gallery, product pairings, easy-to-divide pricing and the pretzel count. I also designed the slides to match Stellar's brand. Concepts and art direction by me, mockups made with Gemini.

| Idea | What changes | Why it works | Visual |
|---|---|---|---|
| Fill the gallery (lead) | Each flavor's artwork fills a frame, with a reward for trying all six | People want to finish a set they've started | Before and after |
| Better in pairs | Stellar sits beside charcuterie and dips, in stores and on Instagram | A pairing helps shoppers picture the occasion | Before and after |
| Easy-to-divide price | A $24.99 case becomes $24.00: 6 bags, $4.00 each | Simple math moves attention to the price per bag | Before and after |
| Make every pretzel count | The bag says about how many pretzels are inside | Pieces are easier to picture than ounces | Text only |

- **An idea I'd try next:** photograph each flavor with its ingredients, such as garlic and herbs behind the garlic-and-herb bag, so people can imagine the taste.
- Call these recommendations. Nothing was tested with or used by Stellar, and the page says it is a class project, not work for the company.
- Any study result is credited to its study and never presented as Stellar's.
- The pretzel count has no image because the before and after bags in the report look the same, and the report gives two different counts (120 and 365).
- No teammate names and no link to the full report unless the teammates agree.

### What has to change underneath

- **Several images per project.** A project holds one image today, and Stellar Snacks needs before-and-after pairs with captions and descriptions.
- **A set project order.** The database has none, and the home page now needs to know which section each project belongs to and in what order.
- Both need a small database update. Project facts stay in the database, not in templates.
- The saved copy shown during a database outage gets the new headline and introduction.
- `DESIGN.md` and `PRODUCT.md` are updated to match, since they describe the old look and rule out a third font.

## Launch 2

- **Charlie & Lola.** A fuller trend-to-video story, keeping the cartoonists' credits.
- **Garlic-and-herb mockup** for Stellar Snacks.
- More Head to Head episodes, if Ellie wants them shown.

Each needs Ellie's review of the words before it goes live.

## Before Launch 1 goes live

1. Existing tests pass, with new ones for image pairs, project order and the home-only layout.
2. Every page is checked at phone and desktop sizes, by keyboard, with reduced motion, and the resume in print. Text contrast meets WCAG 2.2 AA.
3. Ellie sees the finished site on their own computer and approves it.
4. The live database is backed up, then the update and content are applied and the site is deployed.
5. The live pages are checked. The previous version stays ready to restore.

## Needed from Ellie

| Item | Holds up Launch 1? |
|---|---|
| Wrapped response count | No |
| Teammates' approval to be named | No, they stay unnamed |
| Which explanation of the agent's failed noon question is right: time zones or the comparison | No, the page wording is true either way |

## Left to the builder

How image pairs and order are stored, how the style is merged into the site's files, the small drawn touches on inner pages, and exact spacing. The new fonts are served from the site itself with their licenses.
