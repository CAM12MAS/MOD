#!/usr/bin/env python3
"""Generate a small, chunked Bedrock behavior pack for a curved globe demo.

No third-party packages are required. Run from Planet_MOD or invoke this file
from any working directory; output is written beside the tools directory.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "GlobeDemo_BP"
FUNCTIONS = PACK / "functions" / "globe"

RADIUS = 64
CENTER_Y = 110
BASE_Y = 0
CHUNK_SIZE = 16
SEED = 27491

MANIFEST = {
    "format_version": 2,
    "header": {
        "name": "Globe Curvature Demo",
        "description": "Chunk-built curved terrain cap for a Minecraft globe visualization.",
        "uuid": "bb57843b-ea10-4bcf-a9e7-5e4d8b23f2c1",
        "version": [1, 0, 0],
        "min_engine_version": [1, 19, 0],
    },
    "modules": [
        {
            "type": "data",
            "uuid": "6ebfcdb8-6ab1-4c7f-aa12-c8ae3fcb9a71",
            "version": [1, 0, 0],
        }
    ],
}


def smooth_noise(x: int, z: int) -> float:
    """Bilinearly interpolate deterministic coarse-grid noise in [-2, 2]."""
    grid = 8
    gx, gz = math.floor(x / grid), math.floor(z / grid)
    tx, tz = (x - gx * grid) / grid, (z - gz * grid) / grid

    def value(ix: int, iz: int) -> float:
        # Small deterministic integer hash; no dependency on Python hash randomization.
        n = (ix * 374761393 + iz * 668265263 + SEED * 1442695041) & 0xFFFFFFFF
        n = ((n ^ (n >> 13)) * 1274125047) & 0xFFFFFFFF
        n ^= n >> 16
        return ((n & 0xFFFF) / 65535.0) * 4.0 - 2.0

    a = value(gx, gz) * (1 - tx) + value(gx + 1, gz) * tx
    b = value(gx, gz + 1) * (1 - tx) + value(gx + 1, gz + 1) * tx
    return a * (1 - tz) + b * tz


def surface_y(x: int, z: int) -> int:
    radial_distance = math.sqrt(x * x + z * z)
    # Sphere sagitta: R - sqrt(R^2 - r^2). Scaled slightly for a clearly
    # visible horizon on a small Minecraft map.
    drop = RADIUS - math.sqrt(max(0.0, RADIUS * RADIUS - radial_distance**2))
    y = round(CENTER_Y - 0.9 * drop + smooth_noise(x, z))
    return max(BASE_Y + 3, y)


def top_block(z: int) -> str:
    latitude_band = abs(z) / RADIUS
    if latitude_band >= 0.72:
        return "minecraft:snow"
    if latitude_band <= 0.22:
        return "minecraft:sand"
    return "minecraft:dirt"


def chunk_token(index: int) -> str:
    return f"m{abs(index)}" if index < 0 else str(index)


def write_pack() -> list[str]:
    FUNCTIONS.mkdir(parents=True, exist_ok=True)
    (PACK / "manifest.json").write_text(
        json.dumps(MANIFEST, indent=2) + "\n", encoding="utf-8"
    )

    info = [
        'tellraw @s {"rawtext":[{"text":"Globe Curvature Demo: run one generated /function globe/build_chunk_x*_z* at a time. See the project README for safety and limits."}]}',
    ]
    (FUNCTIONS / "info.mcfunction").write_text("\n".join(info) + "\n", encoding="utf-8")

    # Remove stale generated chunk functions if the generator settings changed.
    for old in FUNCTIONS.glob("build_chunk_*.mcfunction"):
        old.unlink()

    min_chunk = -(RADIUS // CHUNK_SIZE)
    max_chunk = RADIUS // CHUNK_SIZE
    generated: list[str] = []

    for cx in range(min_chunk, max_chunk + 1):
        for cz in range(min_chunk, max_chunk + 1):
            commands: list[str] = []
            x_start = cx * CHUNK_SIZE
            z_start = cz * CHUNK_SIZE
            for x in range(x_start, x_start + CHUNK_SIZE):
                for z in range(z_start, z_start + CHUNK_SIZE):
                    if x * x + z * z > RADIUS * RADIUS:
                        continue
                    top = surface_y(x, z)
                    material = top_block(z)
                    # Fill a stone core and a two-block climate-colored surface.
                    commands.append(
                        f"fill {x} {BASE_Y} {z} {x} {top - 2} {z} minecraft:stone"
                    )
                    commands.append(
                        f"fill {x} {top - 1} {z} {x} {top} {z} {material}"
                    )

            if not commands:
                continue
            name = f"build_chunk_x{chunk_token(cx)}_z{chunk_token(cz)}"
            path = FUNCTIONS / f"{name}.mcfunction"
            path.write_text("\n".join(commands) + "\n", encoding="utf-8")
            generated.append(f"/function globe/{name}")

    return generated


def main() -> None:
    commands = write_pack()
    print(f"Generated behavior pack: {PACK}")
    print(f"Generated {len(commands)} chunk functions. Run them one at a time:")
    print("\n".join(commands))


if __name__ == "__main__":
    main()
