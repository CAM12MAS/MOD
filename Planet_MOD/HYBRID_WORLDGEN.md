# Hybrid planet-generation roadmap

## Education-alpha implementation

The Education implementation is a finite offline heightfield that is constructed in-game using chunked `/function` files.

It includes:

- Continents and ridges from deterministic multi-scale noise
- Shallow continental shelves and deeper ocean basins
- Stylized river valley corridors
- Sea-level filling using water blocks
- Cold polar, temperate, and tropical surface palettes
- 16×16 chunk files grouped into small batches
- Configurable radius from 64 to 1024 blocks
- `.mcpack` and `.mcaddon` packaging

## Explicit Education limitations

Minecraft Education may not expose behavior-packs or `/function` on every platform or organization-managed installation. The mod also does not override native terrain generation, native biome IDs, caves, world wrapping, bedrock/void, or gravity.

All features are implemented by constructing a prepared terrain in a world, not by changing the world's original generator.

## Next stage: Retail Bedrock

After an Education build passes in-game testing, add a separate version-pinned Bedrock Retail project containing only schemas supported by that exact app version.
