# Planet MOD — Education-first alpha

The Planet MOD generates a finite, globe-inspired terrain exhibit for Minecraft Education. It is a **prebuilt command-built map**, not a replacement for Education's vanilla world-generation engine.

## Generate

```bash
cd Planet_MOD
python3 tools/generate_globe.py --radius 512 --seed 27491
```

Supported radius is 64–1024 blocks and must be a multiple of 16.

```bash
python3 tools/generate_globe.py --radius 128 --seed 27491
python3 tools/generate_globe.py --radius 1024 --seed 27491 --batch-size 2
```

The generator writes behavior/resource-pack sources, creates `.mcpack` and `.mcaddon` archives, and produces chunk/batch command lists.

## Important scope

- Education support is not assumed: `/function` and pack importing must be tested in the exact installed app/version.
- The map is a terrain exhibit, not a native biome/world-generation override.
- It does not wrap, change gravity, replace bedrock/void, or implement Earth-scale planetary physics.
- Run only one generated batch at a time in a disposable test world.

## Import

1. Run the generator on a workstation or platform where Python 3 is available.
2. Open `dist/GlobeExhibit.mcaddon` with Minecraft Education, or import the two `.mcpack` files separately if needed.
3. In a backup test world, activate both packs.
4. Enable cheats/commands and verify `/function globe/info` is available.
5. Execute one command from `dist/batch_functions.txt` and inspect performance before continuing.

See `HYBRID_WORLDGEN.md` for the later Retail Bedrock phase.
