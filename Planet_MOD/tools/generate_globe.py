#!/usr/bin/env python3
"""Planet_MOD alpha generator.

This standard-library-only tool creates a deterministic, curved, latitude-themed
terrain plan and packages it for Minecraft Bedrock-format tools.

Usage:
    python3 tools/generate_globe.py --radius 512 --seed 27491

It emits source packs and archives but intentionally does not create a native
LevelDB `.mcworld` or claim to replace Minecraft Education world generation.
"""

from __future__ import annotations

import argparse
import json
import math
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BP = ROOT / "GlobeDemo_BP"
RP = ROOT / "GlobeDemo_RP"
FUNCTIONS = BP / "functions" / "globe"
DIST = ROOT / "dist"

CHUNK = 16
SEA_Y = 128
BASE_Y = 0
CURVATURE_SCALE = 0.11

BP_HEADER_UUID = "bb57843b-ea10-4bcf-a9e7-5e4d8b23f2c1"
BP_MODULE_UUID = "6ebfcdb8-6ab1-4c7f-aa12-c8ae3fcb9a71"
RP_HEADER_UUID = "b8844c6a-4a56-4bd5-935e-1c998275eb43"
RP_MODULE_UUID = "d8e0474d-39df-4a71-9e90-d5ee8a1385d9"


def manifest(name: str, description: str, header_uuid: str, module_uuid: str, module_type: str) -> dict:
    """Create a Bedrock behavior/resource-pack manifest dictionary."""
    return {
        "format_version": 2,
        "header": {
            "name": name,
            "description": description,
            "uuid": header_uuid,
            "version": [1, 0, 0],
            "min_engine_version": [1, 19, 0],
        },
        "modules": [{"type": module_type, "uuid": module_uuid, "version": [1, 0, 0]}],
    }


def hash_noise(ix: int, iz: int, seed: int) -> float:
    """Return a stable pseudo-random number between -1 and 1 for integer grid points."""
    n = (ix * 374761393 + iz * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274125047) & 0xFFFFFFFF
    n ^= n >> 16
    return (n / 4294967295.0) * 2.0 - 1.0


def value_noise(x: float, z: float, scale: int, seed: int) -> float:
    """Bilinerarly interpolate hash noise and smooth it for continental shapes."""
    gx, gz = math.floor(x / scale), math.floor(z / scale)
    tx = x / scale - gx
    tz = z / scale - gz
    tx = tx * tx * (3 - 2 * tx)
    tz = tz * tz * (3 - 2 * tz)

    a = hash_noise(gx, gz, seed) * (1 - tx) + hash_noise(gx + 1, gz, seed) * tx
    b = hash_noise(gx, gz + 1, seed) * (1 - tx) + hash_noise(gx + 1, gz + 1, seed) * tx
    return a * (1 - tz) + b * tz


def terrain_field(x: int, z: int, radius: int, seed: int) -> tuple[int, int, float]:
    """Calculate one column's land/ocean height, sea level, and river flag."""
    radial = math.hypot(x, z)
    sagitta = radius - math.sqrt(max(0.0, radius * radius - min(radial, radius) ** 2))
    local_sea = max(24, round(SEA_Y - CURVATURE_SCALE * sagitta))

    continent = (
        0.58 * value_noise(x, z, max(24, radius // 3), seed + 11)
        + 0.29 * value_noise(x, z, max(16, radius // 7), seed + 23)
        + 0.13 * value_noise(x, z, max(8, radius // 18), seed + 37)
    )

    ridge = 1.0 - abs(value_noise(x, z, max(12, radius // 10), seed + 53))
    fine = value_noise(x, z, max(6, radius // 35), seed + 71)
    river = abs(value_noise(x + 19, z - 31, max(9, radius // 24), seed + 97))

    if continent > -0.015:
        elevation = 8 + max(0.0, continent) * 56 + max(0.0, ridge - 0.48) * 85 + fine * 5
        if river < 0.105:
            elevation -= 7 + (0.105 - river) * 45
        return round(max(2, elevation)), local_sea, river

    coast = max(0.0, 1.0 - abs(continent) / 0.28)
    depth = 14 + (1.0 - coast) * 48 + abs(value_noise(x, z, max(10, radius // 16), seed + 101)) * 10
    return -round(depth), local_sea, 1.0


def climate_blocks(z: int, radius: int, elevation: int, river: float) -> tuple[str, str, str]:
    """Choose deep, subsurface, and surface blocks for a stylized climate palette."""
    latitude = min(1.0, abs(z) / radius)

    if elevation < 0:
        if elevation >= -23:
            return "minecraft:stone", "minecraft:gravel", "minecraft:sand"
        return "minecraft:stone", "minecraft:clay", "minecraft:gravel"
    if river < 0.105:
        return "minecraft:stone", "minecraft:gravel", "minecraft:gravel"
    if latitude >= 0.73 or elevation >= 82:
        return "minecraft:stone", "minecraft:packed_ice", "minecraft:snow"
    if latitude <= 0.23:
        return "minecraft:stone", "minecraft:coarse_dirt", "minecraft:grass"
    if elevation >= 48:
        return "minecraft:stone", "minecraft:stone", "minecraft:stone"
    return "minecraft:stone", "minecraft:dirt", "minecraft:grass"


def chunk_token(value: int) -> str:
    """Convert negative chunk coordinates to a valid Minecraft function filename fragment."""
    return f"m{abs(value)}" if value < 0 else str(value)


def write_json(path: Path, content: object) -> None:
    """Create parent directories and write consistently formatted JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, indent=2) + "\n", encoding="utf-8")


def build_pack(radius: int, seed: int, batch_size: int) -> tuple[list[str], int]:
    """Generate pack manifests, terrain chunk functions, and small dispatcher batches."""
    BP.mkdir(parents=True, exist_ok=True)
    RP.mkdir(parents=True, exist_ok=True)
    FUNCTIONS.mkdir(parents=True, exist_ok=True)

    write_json(BP / "manifest.json", manifest(
        "Planet MOD Alpha Behavior Pack",
        "Chunked globe-terrain exhibit for Minecraft Education.",
        BP_HEADER_UUID,
        BP_MODULE_UUID,
        "data",
    ))
    write_json(RP / "manifest.json", manifest(
        "Planet MOD Alpha Resource Pack",
        "Companion resource pack labels for the planet exhibit.",
        RP_HEADER_UUID,
        RP_MODULE_UUID,
        "resources",
    ))
    write_json(RP / "texts" / "languages.json", ["en_US"])
    (RP / "texts" / "en_US.lang").write_text(
        "pack.name=Planet MOD Alpha Resource Pack\n"
        "pack.description=Companion pack for the Education planet exhibit.\n",
        encoding="utf-8",
    )

    # Remove stale chunk/batch files so a regenerated smaller radius cannot leave old builds.
    for old in FUNCTIONS.glob("*.mcfunction"):
        old.unlink()

    (FUNCTIONS / "info.mcfunction").write_text(
        'tellraw @s {"rawtext":[{"text":"Planet MOD Alpha: run one build_batch_#### function at a time."}]}\n',
        encoding="utf-8",
    )

    first = -(radius // CHUNK)
    last = radius // CHUNK
    chunk_commands: list[str] = []
    columns = 0

    for cx in range(first, last + 1):
        for cz in range(first, last + 1):
            lines: list[str] = []
            for x in range(cx * CHUNK, (cx + 1) * CHUNK):
                for z in range(cz * CHUNK, (cz + 1) * CHUNK):
                    if x * x + z * z > radius * radius:
                        continue

                    elevation, sea_level, river = terrain_field(x, z, radius, seed)
                    deep, subsoil, surface = climate_blocks(z, radius, elevation, river)

                    if elevation >= 0:
                        surface_y = min(310, sea_level + elevation)
                        stone_top = max(BASE_Y, surface_y - 3)
                        lines.append(f"fill {x} {BASE_Y} {z} {x} {stone_top} {z} {deep}")
                        if surface_y - 2 > stone_top:
                            lines.append(f"setblock {x} {surface_y - 2} {z} {subsoil}")
                        lines.append(f"fill {x} {surface_y - 1} {z} {x} {surface_y} {z} {surface}")
                    else:
                        floor_y = max(BASE_Y + 2, sea_level + elevation)
                        lines.append(f"fill {x} {BASE_Y} {z} {x} {floor_y - 2} {z} {deep}")
                        lines.append(f"fill {x} {floor_y - 1} {z} {x} {floor_y} {z} {subsoil}")
                        if floor_y + 1 <= sea_level:
                            lines.append(f"fill {x} {floor_y + 1} {z} {x} {sea_level} {z} minecraft:water")
                    columns += 1

            if not lines:
                continue
            name = f"build_chunk_x{chunk_token(cx)}_z{chunk_token(cz)}"
            (FUNCTIONS / f"{name}.mcfunction").write_text("\n".join(lines) + "\n", encoding="utf-8")
            chunk_commands.append(f"/function globe/{name}")

    batches: list[str] = []
    for start in range(0, len(chunk_commands), batch_size):
        batch_name = f"build_batch_{start // batch_size:04d}"
        body = chunk_commands[start:start + batch_size]
        (FUNCTIONS / f"{batch_name}.mcfunction").write_text("\n".join(body) + "\n", encoding="utf-8")
        batches.append(f"/function globe/{batch_name}")

    DIST.mkdir(parents=True, exist_ok=True)
    (DIST / "chunk_functions.txt").write_text("\n".join(chunk_commands) + "\n", encoding="utf-8")
    (DIST / "batch_functions.txt").write_text("\n".join(batches) + "\n", encoding="utf-8")
    return batches, columns


def zip_directory(source: Path, output: Path, prefix: str = "") -> None:
    """Zip a pack directory into an .mcpack archive."""
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(source.rglob("*")):
            if path.is_file():
                relative = path.relative_to(source)
                archive_name = (Path(prefix) / relative).as_posix() if prefix else relative.as_posix()
                archive.write(path, archive_name)


def package() -> None:
    """Create two .mcpack archives and one combined .mcaddon archive."""
    DIST.mkdir(parents=True, exist_ok=True)
    zip_directory(BP, DIST / "GlobeExhibit_BP.mcpack")
    zip_directory(RP, DIST / "GlobeExhibit_RP.mcpack")

    with zipfile.ZipFile(DIST / "GlobeExhibit.mcaddon", "w", zipfile.ZIP_DEFLATED) as archive:
        for pack in (BP, RP):
            for path in sorted(pack.rglob("*")):
                if path.is_file():
                    archive.write(path, (Path(pack.name) / path.relative_to(pack)).as_posix())


def parse_args() -> argparse.Namespace:
    """Parse and validate command-line radius, seed, and batch options."""
    parser = argparse.ArgumentParser(description="Generate the Planet MOD Education alpha pack")
    parser.add_argument("--radius", type=int, default=512, help="Map radius: 64–1024, multiple of 16")
    parser.add_argument("--seed", type=int, default=27491, help="Deterministic terrain seed")
    parser.add_argument("--batch-size", type=int, default=4, help="Chunk functions per batch: 1–8")
    args = parser.parse_args()

    if not 64 <= args.radius <= 1024:
        parser.error("--radius must be between 64 and 1024")
    if args.radius % CHUNK != 0:
        parser.error("--radius must be a multiple of 16")
    if not 1 <= args.batch_size <= 8:
        parser.error("--batch-size must be between 1 and 8")
    return args


def main() -> None:
    """Generate sources, batch lists, and importable Bedrock archives."""
    args = parse_args()
    batches, columns = build_pack(args.radius, args.seed, args.batch_size)
    package()
    print(f"Generated radius={args.radius}, seed={args.seed}, columns={columns:,}")
    print(f"Created {len(batches):,} in-game batches and archives in {DIST}")
    print("Run one batch command at a time in a disposable test world.")


if __name__ == "__main__":
    main()
