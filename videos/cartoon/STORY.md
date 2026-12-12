# ⛔ VOICEOVER EVERY TIME (owner: "каждый раз делай озвучку"): English narration, Kokoro am_liam, with subtitles — pass vo=[(shot, offset, text)] to engine.render. A video without voice is NOT allowed.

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
- 9:16, 30 fps, 40-50 s. Open on a 2-second hook, small title card ("<story title> · PART 1" / "PART 2").
  Part 1 ends on a cliffhanger + "TO BE CONTINUED... / Part 2 tonight"; Part 2 ends "THE END" +

## Schedule (owner, 2026-12-10): every day one new story in TWO parts
"Делай каждый день ролики с таким стилем и выкладывай без моего разрешения ... 2 части каждый раз:
1 часть утром, вторую часть вечером."
- Morning run (04:37 UTC = 09:37 Tashkent): invent a NEW story for the day, write its outline for
  both parts in the log below, make and publish **Part 1** (ends on a cliffhanger, "Part 2 tonight").
- Evening run (14:37 UTC = 19:37 Tashkent): make and publish **Part 2** from that outline: payoff
  plus a final twist, ends with "THE END" and a small "new story tomorrow".
- Same heroine (the girl with the camcorder), same flat style and house; a new mystery every day.
  Keep the series rules (the thing is only visible through the camera) or bend them on purpose.
- Story ideas pool (use, remix, or invent): the unpacked box with an old camcorder; footsteps upstairs
  with no upstairs; the mirror that shows it without the camera; battery 1%; the tape that shows her
  sleeping; the neighbour who waves from an empty house; the phone that rings from inside the wall;
  the cat that stares at a corner; the doll that moves between frames; the elevator to floor 13;
  the drawing that changes every night; the voice message from herself.

## Log
| Day | Part | Title / outline | Status |
|---|---|---|---|
| 12-09 | 1 | (owner's own Part 1) | published by owner |
| 12-10 | 2 (morning) | It's only on the camera: figure in the doorway, closer each look; knock; door opens; it stands behind her | published |
| 12-10 | 3 (evening, finale of the owner's story) | Don't turn around: she sees it behind her on the camera screen, runs, hides; she films the room in a mirror and understands it only exists in the camera; she drops the camera, the screen cracks... THE END, but the cracked screen still shows REC and the eyes | published |
| 12-11 | 1 (morning) | THE DOLL Part 1 (ep04.py): she finds a doll in the last moving box, sits it on the sofa, leaves the camera recording all night; playback: frame by frame the doll walks towards the camera; she looks up, the sofa is empty; on screen the doll turns its head and smiles. | published (IG Dgy5Ta1RvFF, YT xIrlG6YdLUQ) |
| 12-11 | 2 (evening) | THE DOLL Part 2 (ep05.py): she searches with the torch; the doll is back on the sofa, perfectly still; through the camera its button eyes follow her. She tapes it inside a box and puts the box outside the door. Night, camera recording. Morning playback: the box opens... and it is HER, sleepwalking, who carries the doll back to the sofa and sits it down. Final: she stares at her own hands; on the sofa the doll's stitched smile grows / it winks. THE END · new story tomorrow. | published |
| 12-12 | 1 (morning) | 1% Part 1 (ep06.py): 3:12 a.m. power cut; camera night vision is the only light; battery 3%: a long-limbed crawler in the corner; 2%: crawling closer; 1%: at the lens; screen goes black, "NO POWER"... something breathes next to her ear (two eyes open in the black). | published |
| 12-12 | 2 (evening) | 1% Part 2 (ep07.py, plan): total darkness; she gropes to the boxes, finds the charger, plugs in — no power. A lightning flash: the room is empty. The power comes back, lights on, everything normal; she laughs, sets the camera to charge on the box. Its screen turns on by itself: REC — and on the screen the crawler is clinging to her back. THE END · new story tomorrow. | planned |

## Making an episode
- `cd videos/cartoon`, copy the latest `epNN.py` to the next number, write new shots with the
  engine helpers (room, girl, figure, darkness, cone, viewfinder, cam, text) and a sound() cue list.
- `python3 epNN.py --preview` (stills preview_XX.png every second) -> look -> fix -> `python3 epNN.py`.
- New rooms/props go into engine.py so later parts can reuse them.
- Post: copy to docs/media/cartoon-epNN.mp4 (+ cover jpg), push, publish IG Reel + YouTube Short
  (title "<Story title> · Part 1/2 👀 #animation #cartoon #shorts", NOT made for kids), log in videos/published.json,
  mark the row above as published.
- 2026-12-10 evening: Part 3 «Don't turn around» — finale published, voiced. IG https://www.instagram.com/reel/DgxZLpBTyQv/ · YT https://www.youtube.com/shorts/6RHsbfqEJfg. Owner's story is finished; from 2026-12-11 morning: a NEW two-part story every day.
