---
name: Eleanor McGough
description: A hand-drawn sketchbook page in navy ink on cream paper, where a paper plane leads visitors through the work.
colors:
  paper: "#f8f1e2"
  paper-surface: "#eee3cd"
  ink: "#24345a"
  text: "#4a3323"
  caption: "#76583f"
typography:
  display: { fontFamily: "Viaoda Libre, Georgia, serif", fontWeight: 400 }
  body: { fontFamily: "Archivo, Arial Narrow, system-ui, sans-serif", fontSize: "1.0625rem", lineHeight: 1.6 }
  pen: { fontFamily: "Reenie Beanie, cursive", fontWeight: 400 }
---

# Design System: Eleanor McGough

Approved by the owner on 2026-12-27. It replaces "The Printed Programme" (espresso ink and Bodoni Moda). Why it looks this way: [the design doc](docs/superpowers/specs/2026-12-27-sketchbook-redesign-design.md).

## The idea

A sketchbook page. "Ellie" writes itself in pen, its last letter becomes a flight path, and a paper plane leads visitors through the work as they scroll. **Protect the hand-drawn feel and the creative movement first.** If something has to be simplified, simplify the scattered layout or the handwriting font.

## Files

- `static/css/styles.css`: base layout, spacing and page structure.
- `static/css/sketch.css`: loads second. Sets the colours, fonts, pen lines, frames and the home layout.
- `static/js/sketch.js`: draws "Ellie" and the plane's trail. Pages work without it.

## Rules

**Colour.** Navy ink for titles, links and drawings; brown for reading; tan for captions and the dotted trail. Other colours come from the work itself. All text is at least 4.5:1 on paper.

**Type.** Viaoda Libre for titles, Archivo for reading and buttons, Reenie Beanie **only** for the numbers beside projects and the hobby labels in About. No fourth font. Section titles are in sentence case with no period.

**Movement.** Every movement leads somewhere. The resume has none. Reduced motion shows the finished drawings. The plane drifts: it speeds up gently, turns gradually and never jumps, even after a fast scroll.

**Home.** The page tells a story: every heading is something Ellie does, never a job or a file type, and opens with a short blurb (`app/content/home_story.py`). About covers the person; jobs stay on the resume. Projects sit in those sections (`home_section`), scattered and tilted about one degree in pen-drawn frames. One trail crosses every section. `.scatter` is for home only.

**Work.** Topics with more than four pieces scroll sideways (`.reel`) with arrows. Smaller topics use a grid at least two columns wide.

**Project pages.** Story first, then ideas with before and after pictures, then "My role". A picture appears once per page. A project with a slide deck (`slides_path`) shows the whole deck first, one slide at a time.

**Resume.** Same colours and fonts, no movement or scattering, and prints as black text on white.

## Don't

- Add clip-art stickers, heavy tilts or overlapping collage.
- Show the same fact, link or picture twice on one page.
- Put a number beside a project unless it is recorded and accurate.
- Cut off text with an ellipsis.
- Bring back rejected looks: cobalt and chartreuse ("messy"), near-black ("too dark"), plum ("too much").
