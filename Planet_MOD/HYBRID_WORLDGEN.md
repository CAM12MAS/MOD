# Hybrid planet-generation roadmap

## Phase 1 — Minecraft Education (current)

Build a finite globe-inspired map offline and construct it in-game from bounded command batches. The map uses procedural macro noise for continents and ridges, shallow/deep ocean-floor bands, curved sea level, valley corridors, and symmetric latitude/elevation block palettes. The generator defaults to radius 512 and accepts radii through 1024. It packages behavior/resource pack archives and prints batch-function commands.

This is the furthest honest Education-first route without claiming unsupported generation hooks. The Python tool creates the construction pack; the in-game functions place its blocks. They do not generate a native `.mcworld`, execute as a new-world hook, assign biome IDs, replace cave carvers, change sea-level rules, or wrap the map. Scripted watershed erosion, interconnected caves, and dynamic atmosphere are not included yet.

### Education test gates

1. Run `python tools/generate_globe.py --radius 128` first.
2. Import in the exact Education platform/version and activate both packs if available.
3. Verify `/function` and run one batch in a throwaway flat world.
4. Check pack loading, block identifiers, height limits, command execution time, and Chromebook memory.
5. Only then try radius 512. Radius 1024 is a stress-scale output, not a Chromebook recommendation.
6. Keep caves and added features as later opt-in passes; they multiply the amount of block placement and should not be enabled until the surface generator is measured.

A single in-game command that constructs the entire radius-512/1024 planet is intentionally not provided: that would invoke hundreds of thousands to millions of edits in one run and risks freezing the client or hitting function/command limits. Use the generated batch list and execute batches gradually.

## Phase 2 — Standard Bedrock (later)

After the Education build is tested, create a separate, version-pinned Retail Bedrock project. Test native biome definitions, feature/feature-rule placement, terrain generation APIs and scripts against that exact Bedrock version and its official schemas. Keep retail-only files in a separate pack/root and do not assume they import or run in Education.

## Phase 3 — World artifact and validation

A `.mcaddon` contains packs, not a saved world database. A `.mcworld` must be exported by a compatible game/editor workflow that can save the generated terrain. Once a test world has been built successfully, export it from Minecraft Education if the platform offers that option. Validate the exported world on a clean installation before distributing it.
