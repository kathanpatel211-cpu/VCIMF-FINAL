# FRPIM division film

A 2:05 film of the Forest Restoration Priority and Intervention Model for the whole Sabarkantha Forest Division, cut to "Rise of Legends" (Alex-Productions).

- `src/film.html` holds the scenes, timings and on-screen text; `engine.js` the renderer; `world.js` the terrain, blocks, globe, satellite and block model.
- `src/render.js` renders frames in headless Chromium; `enc.sh` encodes them with the music.
- The `get_*` and `prep_*` scripts fetch and prepare the imagery, terrain and block data. The prepared data is not stored here because of its size.

Everything on the map comes from the scored division blocks. The clouds, valley mist, satellite and trees are illustrations.
