# THE GATE — credits

- Characters, village, island and all VFX: modelled procedurally in Blender (build.py), original designs.
- Textures and night-sky HDRI: [Poly Haven](https://polyhaven.com) (CC0) — leafy_grass, cliff_side, cobblestone_floor_04,
  brown_planks_05, clay_roof_tiles_02, castle_wall_slates, plastered_wall_04, dark_rock, rock_face, kloppenheim_02_puresky.
- Narration (voices "Adam" and "Callum"), sound effects and drum loop: ElevenLabs.
- Rendered with Blender 4.5 (Cycles).

## Rebuild
    python3 tools/fetch_assets.py          # textures + HDRI into assets/
    python3 tools/faces.py                 # face decals into faces/
    blender -b -P shots.py -- render render/frames .4 14
    python3 audio/mix.py
    python3 tools/post.py                  # -> the_gate.mp4
