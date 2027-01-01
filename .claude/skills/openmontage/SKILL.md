---
name: openmontage
description: Make a new video in the style of a reference (a Reel, Short, TikTok, YouTube link or local file) on the user's own topic - OpenMontage analyses its hook, pacing, scenes and editing, then produces an original video. Also its full production pipelines (explainer, documentary montage, trailer, animation). Use for "сделай ролик как этот", "в таком же стиле", "разбери этот рилс", "make a video like this", "use this reel as a reference", or when OpenMontage is named.
---

# OpenMontage

OpenMontage (https://github.com/calesthio/OpenMontage, AGPL-3.0) is a whole project, not a single skill, so it lives
outside this repository in `~/tools/OpenMontage`. Do not copy its code into this repository.

1. If `~/tools/OpenMontage/.venv` is missing, run `bash tools/setup_video_skills.sh openmontage` from the repository
   root. It clones the pinned, checked version and installs it.
2. Work from `~/tools/OpenMontage`, with its `.venv/bin/python`. Read `AGENT_GUIDE.md` there for how its pipelines work.
   For a reference video, read `skills/meta/video-reference-analyst.md` next.
3. If the reference link cannot be downloaded here (Instagram is often blocked), ask the user for the video file or use
   a connected tool that can watch the link.
4. Take the structure from a reference (hook, pace, cut rhythm, caption style). Do not reuse its footage, voice, music
   or text.
5. The rules in this repository's `CLAUDE.md` (captions, safe zones, music, loudness, hook, length) win over
   OpenMontage's defaults. Paid providers: state the price and get a yes first.
6. Copy the finished video out of `~/tools/OpenMontage`: the container is temporary.
