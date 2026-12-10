# Cartoon series — story bible (owner's series, Part 1 by the owner)

Owner (2026-12-10): "сделай каждый день по 2 таких видео и выкладывай в ютуб и инстаграм"
-> two episodes a day, published to YouTube Shorts and Instagram Reels **without asking**
(this series only). Everything else still needs approval (videos/AUTOPILOT.md rule #1).

Reference: owner's Part 1, https://youtube.com/shorts/9WyYy79TY-Y (53 s, flat 2D, night).

## Look (keep consistent)
- Flat vector shapes, no outlines on bodies, muted moonlit palette (engine.P).
- The girl: pale round face, dark bob with fringe, dot eyes, black top, grey apron, stick legs,
  white shoes, always carries a camcorder. Wordless: emotions through eyes (dot / wide), mouth
  (line / o / frown), trembling, blinking.
- The house: she has just moved in (moving boxes). Living room: striped wallpaper, barred window
  with the moon, purple sofa, rug, door on the right.
- The Tall One: a thin black silhouette with two white dot eyes. Rule of the series: it can only be
  seen through the camera (viewfinder shots: green tint, REC, timer). Each time she looks through
  the lens it is closer.
- 9:16, 30 fps, 40-50 s. Open on a 2-second hook, small "PART N" title card, end on a cliffhanger
  and "TO BE CONTINUED... / Part N+1 tomorrow". No dialogue, no voice: sound design only.

## Episodes
| Part | Title | Status |
|---|---|---|
| 1 | (owner's own) | published by owner |
| 2 | It's only on the camera — figure in the doorway, closer each look; knock; door opens; it stands behind her | published 2026-12-10 |
| 3 | Don't turn around — she sees it behind her on the camera screen, runs to the kitchen, locks the door; the camera keeps recording in the living room | planned |
| 4 | The footage — she rewatches the tape: the figure walks up to the lens and looks straight at it | planned |
| 5 | Lights out — power cut; she uses the camera's night mode to cross the hallway | planned |
| 6 | The boxes — a box she never packed; inside: an old camcorder exactly like hers | planned |
| 7 | Old tape — the old camera shows the previous owner, filming the same room, the same figure | planned |
| 8 | The rule — she tapes over the lens; knocking stops; silence... then a knock from inside the wardrobe | planned |
| 9 | Upstairs — footsteps on the ceiling; there is no upstairs | planned |
| 10 | Mirror — the figure is in the mirror without the camera for the first time | planned |
| 11 | Battery 1% — chased through the house while the battery dies | planned |
| 12 | Daylight — morning; everything normal; the last frame of the tape shows her sleeping and it standing over her | planned |
Continue in the same spirit after 12 (keep the rules; escalate slowly; one new idea per part).

## Making an episode
- `cd videos/cartoon`, copy the latest `epNN.py` to the next number, write new shots with the
  engine helpers (room, girl, figure, darkness, cone, viewfinder, cam, text) and a sound() cue list.
- `python3 epNN.py --preview` (stills preview_XX.png every second) -> look -> fix -> `python3 epNN.py`.
- New rooms/props go into engine.py so later parts can reuse them.
- Post: copy to docs/media/cartoon-epNN.mp4 (+ cover jpg), push, publish IG Reel + YouTube Short
  (title "Part N 👀 <title> #animation #cartoon #shorts", NOT made for kids), log in videos/published.json,
  mark the row above as published.
