# REFLECTION — credits

- Character: "Realistic woman walking (animated)" by **jungle_jim** — Sketchfab, licensed CC BY 4.0
  (https://sketchfab.com/3d-models/d1ce2b8009b8401481408aeecea903d0). Clothing was rebuilt procedurally for the film.
- Textures, props and HDRI: **Poly Haven** (polyhaven.com), CC0 — dark_brick_wall, brick_wall_08, red_brick_03, asphalt_03,
  concrete_wall_006, concrete_pavement, rusty_metal_02, plastered_wall_04; street_lamp_01/02, metal_trash_can, trashbag,
  rollershutter_door, rollershutter_window_01, utility_box_01, power_box_01, industrial_wall_lamp, cardboard_box_01,
  wooden_crate_01, modular_pipes, street_rat, old_tyre, barrel_03, plastic_crate_01; HDRI modern_buildings_night.
- Voice ("Adam") and sound effects: ElevenLabs.
- Rendered in Blender 4.5 (Cycles).

How to rebuild: `python3 tools/fetch_assets.py`, `blender -b -P shots.py -- render/film.blend`,
`blender -b render/film.blend -P tools/render_all.py -- render/frames .8 10`, `python3 audio/mix.py`, `python3 tools/post.py`.
