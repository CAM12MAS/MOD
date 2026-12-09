# Planet MOD — Education-compatible globe prototype

This project contains a **Bedrock-format add-on source generator** for a small curved-terrain exhibit. It is not a vanilla world-generation replacement. Minecraft Education's Bedrock engine lineage does not mean every Retail Bedrock creator feature is exposed in Education; an `.mcaddon` archive cannot enable engine features that the installed Education version does not implement.

## What the current prototype does

Run `python tools/generate_globe.py` from this folder. It generates behavior/resource pack folders, chunked `/function` terrain builders, `.mcpack` files, and a combined `.mcaddon` under `dist/`.

The builder creates a 64-block-radius curved land cap with latitude-inspired surface palettes: tropical near the equator, temperate in mid-latitudes, and snow/ice near the poles. It uses ordinary blocks and deliberately exaggerated curvature so the arc is visible from high altitude. These are **block palettes**, not native biome assignments. Builders are divided into 16×16 chunks so they can be run individually.

## What it cannot do in Education

This package does not replace vanilla terrain noise, sea level, caves, or biome placement. It does not create custom native biomes or alter generation through `biomes/*.json`, `feature_rules`, or Script API. Those features must not be assumed available in Education just because the engine is Bedrock-based. The current build functions explicitly place blocks into an existing world; they are not called by the new-world terrain generator.

It also does not produce a true sphere, seamless world wrapping, Earth-scale curvature, custom gravity, bedrock/void replacement, or depth-triggered heat. Read [HYBRID_WORLDGEN.md](HYBRID_WORLDGEN.md) for a feasible split between an Education exhibit and a separate full-Bedrock worldgen target.

## Generate and import

Requires Python 3; no third-party packages are needed:

```bash
python tools/generate_globe.py
```

This produces:

```text
dist/
├── GlobeCurvatureDemo.mcaddon
├── GlobeDemo_BP.mcpack
├── GlobeDemo_RP.mcpack
└── chunk_functions.txt
```

Use a new, disposable flat test world with cheats/commands enabled; generated commands overwrite blocks around X/Z 0 from Y=0 upward. Back up important worlds. Open the `.mcaddon` in Minecraft Education using the import workflow offered by your platform. If the combined archive is not recognized, try importing the two `.mcpack` files separately, if supported. Activate both packs in world settings if they appear. Import support and available commands can vary by Education release and device policy.

Check that `/function` is available in your installed Education version. If it is, run the generated functions **one at a time** using `dist/chunk_functions.txt`; otherwise the package cannot construct its terrain in that installation. Creative flight makes the curved horizon easier to inspect.

## Source layout

```text
Planet_MOD/
├── README.md
├── HYBRID_WORLDGEN.md
├── GlobeDemo_BP/
│   └── manifest.json
├── GlobeDemo_RP/
│   ├── manifest.json
│   └── texts/
│       ├── en_US.lang
│       └── languages.json
└── tools/
    └── generate_globe.py
```

Generated function files and archives are created locally by the generator.
