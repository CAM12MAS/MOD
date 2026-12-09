# Planet MOD — Education-first hybrid planet build

The Education target is a **prebuilt terrain exhibit**, not a vanilla world-generation override. It uses chunked Bedrock command functions to construct a finite curved globe-inspired map. An independent standard-Bedrock worldgen target can be added later after the Education version has been tested and pushed as far as it can go.

## Generate a map build package

Requires Python 3; no third-party packages are needed. From `Planet_MOD/`:

```bash
python tools/generate_globe.py
```

This defaults to a radius of **512 blocks**. For a smaller Chromebook test, use:

```bash
python tools/generate_globe.py --radius 128
```

To create the maximum supported build plan (radius 1024):

```bash
python tools/generate_globe.py --radius 1024
```

The radius must be a multiple of 16, between 64 and 1024. Change the deterministic terrain with `--seed 42`. The generator emits a behavior pack, a companion resource pack, and a combined `.mcaddon` in `dist/`, plus lists of in-game batch functions. Running the Python command generates pack/build files; it does **not** create a fresh native `.mcworld` or replace the game's new-world terrain generator.

## Build the terrain in-game

Generated chunks are divided into 16×16 areas. The generator groups four chunks into each `/function globe/build_batch_####` operation by default. Start with one batch at a time, using `dist/batch_functions.txt` as the command list. Do not execute every batch rapidly or create a single all-world function: at radius 512/1024, this is a very large number of block edits. Use a disposable flat test world with commands enabled, and back up anything important. The generated structure is centered at X/Z 0 and writes from Y=0 upward.

The functions only work if the installed Minecraft Education version supports importing behavior packs and running `/function`. Test the first batch before running more. If not, the current Education installation cannot use this command-built delivery; it will need a world created through a compatible in-game/editor workflow. The package does not fabricate a LevelDB database.

## Terrain concept

- **Orbit/high-altitude silhouette:** the terrain baseline is a curved circular cap, with curvature intentionally exaggerated and vertically compressed to fit Minecraft's build height. It is not Earth-scale curvature and the map edge does not wrap.
- **Continents and relief:** deterministic multi-scale value noise creates broad continental regions and rougher uplands/ridge belts.
- **Oceans and shelves:** ocean floors vary by distance from the coast score, with shallow coastal shelves and deeper basin blocks, then fill to a curved local sea level.
- **River-like valleys:** low-value channels in the terrain field lower narrow routes across land. These are stylized drainage corridors, not a physically simulated watershed or flowing river network.
- **Climate palette:** Z is latitude. Snow/packed-ice blocks mark the poles; grass/dirt represents temperate bands; coarse dirt/grass marks the equatorial region. Elevation changes the highland palette. These are block palettes, not native biome IDs or biome temperatures.
- **Caves:** no cave network is generated in this first Education-first pass. Carving thousands of underground coordinates would make the command workload significantly larger; add a separately configurable, low-resolution cave pass after the surface build is tested.

## Pack output and layout

```text
Planet_MOD/
├── README.md
├── HYBRID_WORLDGEN.md
├── GlobeDemo_BP/
│   ├── manifest.json
│   └── functions/globe/
│       ├── info.mcfunction
│       ├── build_chunk_*.mcfunction
│       └── build_batch_*.mcfunction
├── GlobeDemo_RP/
│   ├── manifest.json
│   └── texts/
│       ├── en_US.lang
│       └── languages.json
├── tools/generate_globe.py
└── dist/
    ├── GlobeExhibit.mcaddon
    ├── GlobeExhibit_BP.mcpack
    ├── GlobeExhibit_RP.mcpack
    ├── batch_functions.txt
    └── chunk_functions.txt
```

Generated functions and archives are local build outputs and are recreated by the Python command.

## Import into Minecraft Education

1. Generate the archives with Python and find `dist/GlobeExhibit.mcaddon`.
2. Back up important worlds and create a disposable flat test world with commands enabled.
3. Open the `.mcaddon` through the import workflow offered by your platform. If the combined archive is not recognized, try the `.mcpack` files separately where supported.
4. Activate the behavior and resource packs in world settings if they appear.
5. Confirm `/function` works in your installed Education version, then run one batch command from `dist/batch_functions.txt`.
6. Inspect performance and the resulting terrain before running another batch. Creative flight is useful to see the exaggerated curvature.

Pack importing, command functions, available blocks, and organization policy vary by Education release/platform. A successful archive build does not prove that the target Education installation supports every pack feature.

## Hybrid plan

Education is the current target: offline macro-terrain generation plus command-built blocks and pack packaging. Once the Education version is validated, a separate `BedrockRetail/` target can add version-pinned native worldgen experiments (custom biomes, feature rules, structures and Script API where supported). Do not put unsupported retail worldgen JSON in the Education pack and claim it changes Education's vanilla generation.
