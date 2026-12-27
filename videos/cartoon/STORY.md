# ⛔ VOICEOVER EVERY TIME (owner: "каждый раз делай озвучку"): English narration, Kokoro am_liam, with subtitles — pass vo=[(shot, offset, text)] to engine.render. A video without voice is NOT allowed.

# ⛔ EVERY NEW STORY = NEW WORLD (owner, 2026-12-12, final word):
"part 1, part 2 можешь оставить, там можешь не менять локацию. Но ... новая история должна быть в новой
локации с новыми персонажами ... сделай самый интересный жанр. И когда part 1 закончится, заканчивай в
самом интересном моменте."
- Part 1 and Part 2 of ONE story may share location and characters.
- Each NEW story (each day): a NEW location, NEW characters (no camcorder girl again unless the owner asks),
  and the most gripping genre you can pull off. Never repeat the previous story's genre or setting.
- Part 1 ENDS AT THE MOST INTERESTING MOMENT: cut right before the answer/the reveal/the catch
  (mid-scream, the door half open, the timer at 0:01, the face about to turn). Hard cut to the end card.
- Genre rotation (pick the most exciting one not used recently; log which one you used):
  horror-mystery (used 12-09..12-12), sci-fi thriller (space station, alien signal), heist (museum,
  laser grid), survival (stuck in a lift / desert / ocean), time-loop thriller, detective whodunit,
  monster/kaiju, fantasy quest (cursed castle), zombie/outbreak, escape-room puzzle, haunted school,
  conspiracy (the neighbour is not human), adventure race against the clock.
- New locations: add them to engine.py (existing: room, hallway, kitchen, bedroom, bathroom, street).
  Ideas: space station corridor, museum hall with lasers, elevator, school classroom, forest road at night,
  desert highway, submarine, castle hall, subway car, rooftop, hospital ward, ship deck in a storm.
- New characters: girl()/person() take style=... (CAST in engine.py: boy_cap, scientist, grandma,
  athlete, princess, astronaut; or invent a new dict: skin, hair, top, apron, leg, shoe, hairstyle,
  cap, glasses). Add creatures/props as new functions. Give each hero a name and a goal.
- Plot: hook in 2 s, a clear question, a rule the audience learns, escalation every shot, Part 1 cliffhanger
  at the peak, Part 2 pays off AND twists.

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
| 12-12 | 2 (evening) | 1% Part 2 (ep07.py, MULTI-LOCATION): pitch black living room, she crawls out to the HALLWAY by touch; the fuse box: she flips it, the hallway bulb flickers on; through the window (STREET shot) every house on the street has light, only hers was dark: someone switched off HER power. KITCHEN: she plugs the camera in to charge on the counter, fridge hums; relief. The camera screen turns on by itself: REC, the battery 1%... and on the screen the crawler is clinging to her back. Twist ending in the BEDROOM: she wakes, morning, it was a dream... the charging camera on the nightstand shows a recording made at 3:12 she never made: her, asleep, and the crawler sitting on her bed. THE END · new story tomorrow. | published early (owner: "Делай") |
| 12-12b | 1 (published ~08:30 UTC on owner's "Делай") | HEARTBEAT 4 Part 1 (ep08.py). GENRE: sci-fi thriller. NEW world: space station (station_corridor, control_room, cargo_bay); NEW cast: Commander Ava, engineer Leo, doctor Mia (CAST ava/leo/mia). 3 crew, sensors count 4 heartbeats; map: the 4th in sealed Cargo Bay C; they open it: empty; the scanner still beeps — it points at Leo (cut at the peak). | published |
| 12-12b | 2 (evening 14:37) | HEARTBEAT 4 Part 2 (ep09.py, plan): Leo panics, Ava scans him: TWO heartbeats in his chest area. Mia (radio) calls them to the MED bay (new location: med bay with x-ray screen). The x-ray shows a small alien curled inside Leo's backpack — a scared, glowing stowaway that came up with a supply crate, its heart beating fast. Relief, laughter; they name it "Four". Final twist: back in control, the screen recounts: CREW 3 · HEARTBEATS 4... 5... 12... 40 — Cargo Bay C is full of eggs hatching. THE END · new story tomorrow (tomorrow: new genre, new world, new cast). | planned |

## Making an episode
- `cd videos/cartoon`, copy the latest `epNN.py` to the next number, write new shots with the
  engine helpers (room, girl, figure, darkness, cone, viewfinder, cam, text) and a sound() cue list.
- `python3 epNN.py --preview` (stills preview_XX.png every second) -> look -> fix -> `python3 epNN.py`.
- New rooms/props go into engine.py so later parts can reuse them.
- Post: copy to docs/media/cartoon-epNN.mp4 (+ cover jpg), push, publish IG Reel + YouTube Short
  (title "<Story title> · Part 1/2 👀 #animation #cartoon #shorts", NOT made for kids), log in videos/published.json,
  mark the row above as published.
- 2026-12-10 evening: Part 3 «Don't turn around» — finale published, voiced. IG https://www.instagram.com/reel/DgxZLpBTyQv/ · YT https://www.youtube.com/shorts/6RHsbfqEJfg. Owner's story is finished; from 2026-12-11 morning: a NEW two-part story every day.

- 12-12b Part 2 (ep09.py): HEARTBEAT 4 finale — PUBLISHED. IG https://www.instagram.com/reel/Dg2i9eZvzHM/ · YT https://www.youtube.com/shorts/1ffhTanDjnc (not-for-kids flag pending quota). New location: med bay. Next story (12-13): NEW genre/world/cast — not sci-fi, not horror.

- 12-13 "THE BLUE MOON" — genre: HEIST thriller. NEW world: city museum at night + hacker van. NEW cast: Rex (old
  safecracker, black cap), Zoe (hacker, purple hair, glasses).
  Part 1 (ep10.py): Zoe loops the cameras for 60 s; Rex crosses the laser floor, lifts the glass, takes the
  Blue Moon at 0:10... Zoe: "someone else is in the building" — a tall shadow with a flashlight right behind
  Rex at 0:01. CUT.
  Part 2 (ep11.py, tonight): the shadow is the museum's night guard, Mr. Hale — he's been stealing the real art
  for years and hanging fakes (new location: guard's secret storage room full of "originals"). He wants the
  diamond too. Zoe replays her camera loop: it recorded Hale, not Rex. Lasers/locks: Rex trips a laser on
  purpose, every door locks with Hale inside the storeroom. Police arrive. Twist 1: Rex and Zoe are
  insurance investigators hired to test the museum. Twist 2 (final): Rex opens his hand — the Blue Moon he
  took is a fake too... the case was empty before they arrived; a third thief is out there. Or: Zoe's laptop
  shows CAM 4 — someone in a white mask waving at the camera with the real diamond. THE END · new story tomorrow.

- 12-13 "THE BLUE MOON" Part 2 (ep11.py) — PUBLISHED with ENGINE v2 (fx2.py). The finale ran early (12:50 UTC) because
  the owner asked for higher-quality art/animation/FX/sound. Twists: night guard Hale's secret room of stolen originals;
  Rex & Zoe are hired security auditors; the diamond is fake; masked thief waves on CAM 4.
  ENGINE v2 (use for ALL new episodes): `from fx2 import *` — person2() shaded characters with lip-sync
  (talk=voice_level()), hall2/storeroom/street2/car sets, dust/sparks/ring/flash particles, make_post() bloom+grain+grade,
  foley/siren/shutter/music()/reverb sound; dialogue lines in character voices: VO=(shot, off, text, 'bm_george', speed).
  Render takes ~10 min; compress the result (ffmpeg -crf 25 -maxrate 5M) before hosting (grain makes raw output 280 MB).

- 12-14 "FLOOR 13" — genre: ELEVATOR SURVIVAL / urban-legend thriller. NEW world: office tower at night (floor-9 corridor +
  elevator + panel close-ups + ceiling hatch). NEW cast: Dani (pizza courier, long auburn hair, orange jacket), voice af_bella.
  Part 1 (ep12.py): last delivery on floor 9 (prank order), she rides down — display counts 8…2 then CLIMBS; phone with no
  signal gets "don't get out / don't look up"; display hits 12 → 13 (button that never existed, glows red); lights die, knocking
  from above; she looks up — ceiling hatch slides open, two white eyes appear. CUT. "TO BE CONTINUED… part 2 tonight".
  Part 2 (ep13.py, tonight): the elevator stops on 13, doors open on a dark floor full of people frozen in office poses; the
  thing from the hatch drops in — rule: it can only move when you look away (blink/flashlight). Dani uses the phone camera
  flash + the pizza box to block the doors, keeps eye contact until the cleaner's morning shift arrives. Twist: the pizza order
  was placed from the 13th floor — by someone who wanted to be rescued; the final shot: the elevator panel shows 13 again,
  and a new order arrives on her phone. THE END · new story tomorrow.

- 12-14 "FLOOR 13" Part 1 (ep12.py) — PUBLISHED (engine v2). IG https://www.instagram.com/reel/Dg7BzSwiIYF/ · YT https://www.youtube.com/shorts/sOoUSFokE5Q (not-for-kids verified). Part 2 tonight = ep13.py (see outline above).

- 12-14 "FLOOR 13" Part 2 (ep13.py) — PUBLISHED (engine v2). IG https://www.instagram.com/reel/Dg7tSpxtvwL/ · YT https://www.youtube.com/shorts/oiV7wSjhIUg (not-for-kids flag pending: quota exceeded; send_later 12-15 08:12 UTC). New sets added to fx2.py: office13(), lobby(), CLEANER2. Story finished; from 12-15 morning: NEW story, new genre (used: horror-mystery, sci-fi, heist, elevator thriller), new world, new cast.
