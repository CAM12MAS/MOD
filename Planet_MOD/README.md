# Planet MOD — curved-globe prototype

This folder contains a small **Bedrock behavior-pack generator** for a globe-shaped terrain demonstration. It is aimed at the idea discussed in the project: when viewed from above, the terrain surface itself bends down toward a circular horizon, so flying higher makes the curvature easier to see.

## What this prototype does

- Generates a 128-block-diameter circular terrain cap with a deliberately visible spherical drop toward its rim.
- Adds small deterministic terrain variation and latitude-inspired surface bands: snowy high-latitude edges, a sandy equatorial strip, and dirt elsewhere.
- Splits construction into small per-chunk functions. Run one chunk at a time to reduce the chance of freezing a Chromebook.
- Uses ordinary Bedrock blocks and command functions; it does not depend on MakeCode or a custom model.

## Important limitations

This is a **curved terrain exhibit**, not a complete spherical planet or a replacement for vanilla world generation. Bedrock add-ons do not provide a reliable Education-compatible hook to bend the naturally generated Overworld, wrap the world edge, or make gravity point toward a globe's center. Players still have normal Minecraft gravity, and the world beyond the disk does not wrap around.

The climate bands are surface-block choices, not actual biome assignment. The demo does not replace the world's bedrock/void or implement underground heat. Those features need capabilities that vary by Minecraft version and are not assumed here.

The build functions place columns from Y=0 upward in the selected coordinates. Use a **new, disposable flat test world**, ensure the area around X/Z 0 is clear, and make a backup before testing. The functions change blocks in that footprint. They are intentionally chunked; do not generate or run one giant function on a Chromebook.

## Generate the behavior pack

From this directory, run:

```bash
python tools/generate_globe.py
```

This creates `GlobeDemo_BP/functions/globe/` with 81 chunk-build functions and a helper info function. The pack manifest is already in `GlobeDemo_BP/manifest.json`.

Import the generated `GlobeDemo_BP` folder as a Bedrock behavior pack using the import workflow available on your device. If the Education build does not expose behavior-pack import or function commands, the pack cannot be run in that build; test with the exact Education version before building on it.

In a test world with the behavior pack enabled, execute chunk functions one at a time, for example:

```text
/function globe/build_chunk_xm4_zm4
/function globe/build_chunk_xm4_zm3
```

The generator prints the complete command list for all chunks. Each chunk is 16×16 blocks, and only columns within the circular footprint are written. You can fly upward (Creative flight is easiest) to inspect the curved outline.

## File layout

```text
Planet_MOD/
├── README.md
├── tools/
│   └── generate_globe.py
└── GlobeDemo_BP/
    └── manifest.json
```

After generation, the behavior pack also contains `functions/globe/info.mcfunction` and `functions/globe/build_chunk_*.mcfunction`.
