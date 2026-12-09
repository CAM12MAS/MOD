# Hybrid planet-generation design: what can actually ship

## Executive summary

The proposed two-part idea is sound as a **cross-platform project architecture**, but not as a single native Minecraft Education `.mcaddon` that overrides vanilla world generation. An add-on archive is only a bundle of packs; it cannot supply terrain hooks, custom biomes, or Script API support if the target game version does not expose them.

The repository's Education-compatible target is therefore a **prebuilt/command-built globe exhibit**. A separate **Minecraft Bedrock Retail** target can be investigated for data-driven world generation, but its files and version requirements must be validated against that edition and must not be advertised as Education-compatible without a successful in-game test.

## Requested feature assessment

| Requested feature | Education project path | Reliable implementation boundary |
| --- | --- | --- |
| Eroded continents, mountain chains, shelves and ocean basins | Generate a prebuilt map or manually place terrain with small functions | Does not replace vanilla new-world terrain generation. Use a disposable test world and chunk the build. |
| Hydrologic rivers and valleys | Bake into a generated map/build functions | A static authored drainage layout is possible; it is not a live worldgen hydrology system. |
| Interconnected stratified caves and underground rivers | Bake/carve into a generated map if the build limits allow | Not a vanilla cave-carver override in this Education pack. |
| Tropical, temperate and polar climates | Use latitude-based block palettes in the generated exhibit | Visual climate bands only; do not claim native biome IDs or biome temperature. |
| Surface builders and elevation-based treelines | Bake surface layers and vegetation into the map | JSON biome surface-builder hooks cannot be assumed in Education. |
| Fog, sky and ocean visuals | Resource-pack assets may be tested individually | Effects and schemas are version-dependent; custom-biome-linked visuals require the relevant biome support. |
| Boulders, driftwood, coral, mineral veins | Place deterministically in the map builder | This is authored placement, not automatic `feature_rules` world generation. |
| `.mcworld` distribution | Export a world from an editor/game workflow that supports it | `.mcaddon` alone is not a world file. The project does not fabricate a LevelDB world database. |

## Proposed hybrid architecture

### Target A — Minecraft Education exhibit (this repository's current target)

1. Generate a finite globe-inspired heightfield offline. Keep the radius modest for school hardware.
2. Bake macro terrain, coast shelves, rivers, surface layers, and optional cave geometry into a world or chunked build functions.
3. Use mirrored latitude bands for polar snow/ice, temperate grasslands, and tropical vegetation palettes. These are block choices, not actual biome assignment.
4. Package a behavior pack for available command functions and a resource pack for tested textures/labels. Build `.mcpack`/`.mcaddon` archives from those source directories.
5. Import and test on the exact Education version/device. If behavior-pack import or `/function` is unavailable, distribute a world created in-game instead; do not claim the add-on is operational there.

The existing `tools/generate_globe.py` implements only the small curved cap and latitude-themed palette portion of this plan. It does not yet generate large-scale drainage, cave networks, or a full `.mcworld`.

### Target B — Standard Bedrock world-generation experiment (separate compatibility target)

1. Choose and pin a specific Retail Bedrock version and its supported creator schema/API version.
2. Prototype custom biome definitions, feature placement, and terrain generation in that exact version, with experiments enabled only where required.
3. Validate pack manifests and every JSON file against the matching official schema; launch a fresh world and inspect generated chunks.
4. Keep this output in a separate pack or branch. Never silently include unsupported worldgen files in the Education deliverable and call them functional.

This repository does not yet implement Target B. Compatibility cannot be inferred merely from JSON files being accepted by a pack importer.

## Visual design notes

A small world cannot preserve Earth-scale curvature at Minecraft's 1-block-per-meter scale. The existing exhibit exaggerates curvature intentionally. To make a future prebuilt globe feel cohesive from orbit and the ground, use the same heightfield for both views: consistent continental silhouettes, a sea-level contour that follows the curved baseline, raised alpine regions, and river channels that join lower basins. Keep polar climates symmetric about the equator. Treat the planet's outer edge as a map boundary, not a wraparound seam.

## Validation checklist before calling any build Education-compatible

- Record the Minecraft Education app version, platform, and device.
- Confirm both packs appear in world settings after import.
- Confirm `/function` works in that version and run one small generated chunk in a disposable world.
- Confirm all used block identifiers exist in the target version.
- Confirm import/activation on a second clean test world.
- Test performance on a Chromebook before increasing radius or adding underground geometry.
- Describe unsupported worldgen files as experimental/retail-only, never as Education overrides.
