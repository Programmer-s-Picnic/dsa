# Learn With Champak — Programming & DSA

Video-first student portal: [dsa.learnwithchampak.live](https://dsa.learnwithchampak.live/).

## Courses
Python, Java, SQL, C, C++ and Data Structures & Algorithms. Existing Python, Java, SQL, AKTU PPS and selected DSA visualizers are available as class materials. C++ is a new curriculum track, awaiting video production.

## Publishing
- `data/courses.json`: curricula and retained class resources.
- `data/lessons.json`: video-linked lessons (YouTube IDs supplied by the teacher).
- `data/sorting-series.json`: sorting series playlist, visualizer routes and complexity reference.
- `data/projects.json`: project milestones and shared resource links.
- `data/site.json`: permanent Zoom, WhatsApp and YouTube links.
- Run `python scripts/build_portal.py` to regenerate pages and the sitemap.
- Run `python scripts/validate_portal.py` to check the generated navigation.
- Never publish a fake video ID. Materials awaiting video upload are explicitly labelled.

Question banks, source programs, thumbnails and programming assignments for the flagship shopping cart live in the `json-images` repository. Classroom2 files are intentionally not exposed through student-facing lesson pages.

## Legacy content
The full previous site is preserved in the branch `archive/pre-video-first-cleanup-2026-12-25`. Unrelated frameworks, experimental projects, games, duplicate navigation and unused tools were removed from the active main tree; archived materials and prior Git history remain available. Existing Python/Java/SQL landing pages are preserved at their respective `class-material.html` URLs. The original internal lesson paths in retained course directories continue to work. The 404 page links to the archive.

The public site continues on the existing custom domain; do not change CNAME or domain verification files.
