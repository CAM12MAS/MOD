#!/usr/bin/env python3
"""Generate a Bedrock-style, command-built planet exhibit pack.

Usage from Planet_MOD:
    python tools/generate_globe.py                 # radius 512
    python tools/generate_globe.py --radius 128    # quick test
    python tools/generate_globe.py --radius 1024   # maximum; very large output
    python tools/generate_globe.py --radius 512 --seed 42

This produces packs and chunk functions, not a native LevelDB .mcworld and not
an override to Minecraft Education's vanilla world-generation algorithm.
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BP = ROOT / "GlobeDemo_BP"
RP = ROOT / "GlobeDemo_RP"
FUNCTIONS = BP / "functions" / "globe"
DIST = ROOT / "dist"
CHUNK = 16
CENTER_Y = 128
BASE_Y = 0
CURVATURE_SCALE = 0.09

BP_HEADER_UUID = "bb57843b-ea10-4bcf-a9e7-5e4d8b23f2c1"
BP_MODULE_UUID = "6ebfcdb8-6ab1-4c7f-aa12-c8ae3fcb9a71"
RP_HEADER_UUID = "b8844c6a-4a56-4bd5-935e-1c998275eb43"
RP_MODULE_UUID = "d8e0474d-39df-4a71-9e90-d5ee8a1385d9"


def manifest(name: str, description: str, header_uuid: str, module_uuid: str, module_type: str) -> dict:
    return {
        "format_version": 2,
        "header": {
            "name": name,
            "description": description,
            "uuid": header_uuid,
            "version": [1, 0, 0],
            "min_engine_version": [1, 19, 0],
        },
        "modules": [
            {"type": module_type, "uuid": module_uuid, "version": [1, 0, 0]}
        ],
    }


def hash_noise(ix: int, iz: int, seed: int) -> float:
    """Stable pseudo-random value in [-1, 1], independent of Python's hash seed."""
    n = (ix * 374761393 + iz * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274125047) & 0xFFFFFFFF
    n ^= n >> 16
    return (n / 4294967295.0) * 2.0 - 1.0


def value_noise(x: float, z: float, scale: int, seed: int) -> float:
    gx, gz = math.floor(x / scale), math.floor(z / scale)
    tx, tz = x / scale - gx, z / scale - gz
    # Smooth interpolation prevents blocky macro-continent boundaries.
    tx = tx * tx * (3 - 2 * tx)
    tz = tz * tz * (3 - 2 * tz)
    a = hash_noise(gx, gz, seed) * (1 - tx) + hash_noise(gx + 1, gz, seed) * tx
    b = hash_noise(gx, gz + 1, seed) * (1 - tx) + hash_noise(gx + 1, gz + 1, seed) * tx
    return a * (1 - tz) + b * tz


def terrain_fields(x: int, z: int, radius: int, seed: int) -> tuple[float, float, int, float]:
    """Return continent score, elevation above sea, sea Y, and river strength."""
    radial = math.hypot(x, z)
    # Curvature is exaggerated enough to read as a globe, but scaled to fit the
    # vertical range even at radius 1024. It is not Earth-scale curvature.
    sag = radius - math.sqrt(max(0.0, radius * radius - min(radial, radius) ** 2))
    sea_y = max(24, round(CENTER_Y - CURVATURE_SCALE * sag))

    continent = (
        0.58 * value_noise(x, z, max(24, radius // 3), seed + 11)
        + 0.29 * value_noise(x, z, max(16, radius // 7), seed + 23)
        + 0.13 * value_noise(x, z, max(8, radius // 18), seed + 37)
    )
    land = continent > -0.015

    ridge_field = 1.0 - abs(value_noise(x, z, max(12, radius // 10), seed + 53))
    fine = value_noise(x, z, max(6, radius // 35), seed + 71)
    if land:
        # Broad uplands, rough ridge belts, and lowered valley corridors.
        elevation = 8 + max(0.0, continent) * 56 + max(0.0, ridge_field - 0.48) * 85
        elevation += fine * 5
        river_field = abs(value_noise(x + 19, z - 31, max(9, radius // 24), seed + 97))
        if river_field < 0.105:
            elevation -= 7 + (0.105 - river_field) * 45
        elevation = max(2, round(elevation))
    else:
        # Broad shallow shelves near coast; deeper basins farther offshore.
        coast_proximity = max(0.0, 1.0 - abs(continent) / 0.28)
        depth = 14 + (1.0 - coast_proximity) * 48
        depth += abs(value_noise(x, z, max(10, radius // 16), seed + 101)) * 10
        elevation = -round(depth)
        river_field = 1.0
    return continent, elevation, sea_y, river_field


def latitude_materials(z: int, radius: int, elevation: int, river_field: float) -> tuple[str, str, str]:
    lat = min(1.0, abs(z) / radius)
    if elevation < 0:
        if elevation >= -23:
            return "minecraft:stone", "minecraft:gravel", "minecraft:gravel"
        return "minecraft:stone", "minecraft:clay", "minecraft:gravel"
    if river_field < 0.105:
        return "minecraft:stone", "minecraft:gravel", "minecraft:gravel"
    if lat >= 0.73 or elevation >= 82:
        return "minecraft:stone", "minecraft:packed_ice", "minecraft:snow"
    if lat <= 0.23:
        return "minecraft:stone", "minecraft:coarse_dirt", "minecraft:grass"
    if elevation >= 48:
        return "minecraft:stone", "minecraft:stone", "minecraft:stone"
    return "minecraft:stone", "minecraft:dirt", "minecraft:grass"


def chunk_token(value: int) -> str:
    return f"m{abs(value)}" if value < 0 else str(value)


def write_json(path: Path, content: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, indent=2) + "\n", encoding="utf-8")


def build_packs(radius: int, seed: int, batch_size: int) -> tuple[list[str], int]:
    BP.mkdir(parents=True, exist_ok=True)
    RP.mkdir(parents=True, exist_ok=True)
    FUNCTIONS.mkdir(parents=True, exist_ok=True)
    write_json(BP / "manifest.json", manifest(
        "Globe Exhibit Behavior Pack", "Chunked block-placement functions for a curved planet exhibit.",
        BP_HEADER_UUID, BP_MODULE_UUID, "data"))
    write_json(RP / "manifest.json", manifest(
        "Globe Exhibit Resource Pack", "Companion pack with localized pack labels.",
        RP_HEADER_UUID, RP_MODULE_UUID, "resources"))
    write_json(RP / "texts" / "languages.json", ["en_US"])
    (RP / "texts" / "en_US.lang").write_text(
        "pack.name=Globe Exhibit Resource Pack\n"
        "pack.description=Companion resource pack for the planet exhibit.\n",
        encoding="utf-8")

    # Regeneration must not leave obsolete chunks from a larger earlier setting.
    for old in FUNCTIONS.glob("*.mcfunction"):
        old.unlink()

    first = -(radius // CHUNK)
    last = radius // CHUNK
    chunk_functions: list[str] = []
    block_columns = 0
    for cx in range(first, last + 1):
        for cz in range(first, last + 1):
            commands: list[str] = []
            for x in range(cx * CHUNK, (cx + 1) * CHUNK):
                for z in range(cz * CHUNK, (cz + 1) * CHUNK):
                    if x * x + z * z > radius * radius:
                        continue
                    _, relative_height, sea_y, river_field = terrain_fields(x, z, radius, seed)
                    deep, subsoil, top_block = latitude_materials(z, radius, relative_height, river_field)
                    if relative_height >= 0:
                        surface_y = min(310, sea_y + relative_height)
                        stone_top = max(BASE_Y, surface_y - 3)
                        commands.append(f"fill {x} {BASE_Y} {z} {x} {stone_top} {z} {deep}")
                        if surface_y - 2 > stone_top:
                            commands.append(f"setblock {x} {surface_y - 2} {z} {subsoil}")
                        commands.append(f"fill {x} {surface_y - 1} {z} {x} {surface_y} {z} {top_block}")
                    else:
                        floor_y = max(BASE_Y + 2, sea_y + relative_height)
                        commands.append(f"fill {x} {BASE_Y} {z} {x} {floor_y - 2} {z} {deep}")
                        commands.append(f"fill {x} {floor_y - 1} {z} {x} {floor_y} {z} {subsoil}")
                        if floor_y + 1 <= sea_y:
                            commands.append(f"fill {x} {floor_y + 1} {z} {x} {sea_y} {z} minecraft:water")
                    block_columns += 1
            if not commands:
                continue
            name = f"build_chunk_x{chunk_token(cx)}_z{chunk_token(cz)}"
            (FUNCTIONS / f"{name}.mcfunction").write_text("\n".join(commands) + "\n", encoding="utf-8")
            chunk_functions.append(f"/function globe/{name}")

    # Dispatcher batches stay small. A single whole-world command would execute
    # millions of block edits and is deliberately not generated.
    batches: list[str] = []
    for start in range(0, len(chunk_functions), batch_size):
        batch_name = f"build_batch_{start // batch_size:04d}"
        body = chunk_functions[start:start + batch_size]
        (FUNCTIONS / f"{batch_name}.mcfunction").write_text("\n".join(body) + "\n", encoding="utf-8")
        batches.append(f"/function globe/{batch_name}")

    (FUNCTIONS / "info.mcfunction").write_text(
        'tellraw @s {"rawtext":[{"text":"Planet exhibit: use the generated build_batch_#### functions one at a time. This is a prebuilt terrain construction, not vanilla world generation."}]}\n',
        encoding="utf-8")
    DIST.mkdir(parents=True, exist_ok=True)
    (DIST / "chunk_functions.txt").write_text("\n".join(chunk_functions) + "\n", encoding="utf-8")
    (DIST / "batch_functions.txt").write_text("\n".join(batches) + "\n", encoding="utf-8")
    return batches, block_columns


def zip_pack(source: Path, output: Path, prefix: str = "") -> None:
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(source.rglob("*")):
            if path.is_file():
                rel = path.relative_to(source)
                name = (Path(prefix) / rel).as_posix() if prefix else rel.as_posix()
                archive.write(path, name)


def package() -> None:
    zip_pack(BP, DIST / "GlobeExhibit_BP.mcpack")
    zip_pack(RP, DIST / "GlobeExhibit_RP.mcpack")
    with zipfile.ZipFile(DIST / "GlobeExhibit.mcaddon", "w", zipfile.ZIP_DEFLATED) as archive:
        for pack in (BP, RP):
            for path in sorted(pack.rglob("*")):
                if path.is_file():
                    archive.write(path, (Path(pack.name) / path.relative_to(pack)).as_posix())


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a latitude-themed curved planet exhibit pack.")
    parser.add_argument("--radius", type=int, default=512, help="Map radius in blocks, from 64 to 1024 (default: 512).")
    parser.add_argument("--seed", type=int, default=27491, help="Deterministic terrain seed.")
    parser.add_argument("--batch-size", type=int, default=4, help="Chunk functions per in-game batch (default: 4).")
    args = parser.parse_args()
    if not 64 <= args.radius <= 1024 or args.radius % CHUNK:
        parser.error("--radius must be a multiple of 16 between 64 and 1024")
    if not 1 <= args.batch_size <= 8:
        parser.error("--batch-size must be between 1 and 8 to keep execution batches modest")
    return args


def main() -> None:
    args = parse_args()
    batches, columns = build_packs(args.radius, args.seed, args.batch_size)
    package()
    print(f"Generated radius={args.radius}, seed={args.seed}, {columns:,} terrain columns.")
    print(f"Created {len(batches):,} in-game build batches plus BP/RP/.mcaddon under {DIST}")
    print("Start with one command from dist/batch_functions.txt in a disposable test world.")
    if args.radius >= 512:
        print("Large build: run batches slowly and monitor performance; do not make one all-world function call.")


if __name__ == "__main__":
    main()
