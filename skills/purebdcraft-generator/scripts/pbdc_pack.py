#!/usr/bin/env python3
"""
PureBDCraft Resource Pack Scaffolding, Blockstate Variants, Mod JAR Inspector,
Contact Sheet & Zip Packager.

Dependencies: Python 3.10+ and Pillow (PIL).
"""

from __future__ import annotations

import argparse
import io
import json
import math
import sys
import zipfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

# Minecraft Java Edition resource pack_format lookup table
MC_VERSION_FORMATS: dict[str, tuple[int, bool]] = {
    "1.12": (3, False),
    "1.12.2": (3, False),
    "1.13": (4, False),
    "1.14": (4, False),
    "1.14.4": (4, False),
    "1.15": (5, False),
    "1.16": (5, False),
    "1.16.1": (5, False),
    "1.16.2": (6, False),
    "1.16.5": (6, False),
    "1.17": (7, False),
    "1.17.1": (7, False),
    "1.18": (8, False),
    "1.18.2": (8, False),
    "1.19": (9, False),
    "1.19.2": (9, False),
    "1.19.3": (12, False),
    "1.19.4": (13, False),
    "1.20": (15, False),
    "1.20.1": (15, False),
    "1.20.2": (18, False),
    "1.20.3": (22, False),
    "1.20.4": (22, False),
    "1.20.5": (32, False),
    "1.20.6": (32, False),
    "1.21": (34, False),
    "1.21.1": (34, False),
    "1.21.2": (42, False),
    "1.21.3": (42, False),
    "1.21.4": (46, False),
    "1.21.5": (55, False),
    "1.21.6": (63, False),
    "1.21.7": (64, False),
    "1.21.8": (64, False),
    "1.21.9": (69, True),
    "1.21.10": (69, True),
    "1.21.11": (75, True),
}


def build_pack_mcmeta(
    mc_version: str,
    title: str,
    author: str,
    resolution: int | None = None,
    mc_range: str | None = None,
) -> dict[str, Any]:
    if mc_version not in MC_VERSION_FORMATS:
        supported = ", ".join(sorted(MC_VERSION_FORMATS.keys()))
        raise ValueError(f"Unknown Minecraft version {mc_version!r}. Supported: {supported}")
    fmt, uses_min_max = MC_VERSION_FORMATS[mc_version]
    res_tag = f" ({resolution}x)" if resolution else ""
    description = f"{title}{res_tag}\n\u00a76By {author} \u00a7r| \u00a7cPureBDCraft style: bdcraft.net"

    if mc_range:
        if "-" not in mc_range:
            raise ValueError("--mc-range must look like '1.21-1.21.11'")
        lo_ver, hi_ver = (s.strip() for s in mc_range.split("-", 1))
        if lo_ver not in MC_VERSION_FORMATS or hi_ver not in MC_VERSION_FORMATS:
            raise ValueError(f"Unknown version in --mc-range {mc_range!r}")
        lo_fmt = MC_VERSION_FORMATS[lo_ver][0]
        hi_fmt = MC_VERSION_FORMATS[hi_ver][0]
        # Universal PureBDcraft 1.21 pattern: compatible with both <=1.21.8 and 1.21.9+
        pack_obj: dict[str, Any] = {
            "description": description,
            "pack_format": lo_fmt,
            "min_format": lo_fmt,
            "max_format": hi_fmt,
            "supported_formats": {
                "min_inclusive": lo_fmt,
                "max_inclusive": hi_fmt,
            },
        }
        return {"pack": pack_obj}

    if uses_min_max:
        pack_obj = {
            "min_format": fmt,
            "max_format": fmt,
            "description": description,
        }
    else:
        pack_obj = {
            "pack_format": fmt,
            "description": description,
        }
        if fmt >= 18:
            pack_obj["supported_formats"] = {"min_inclusive": fmt, "max_inclusive": fmt}
    return {"pack": pack_obj}


def classify_texture_path(rel_path: str) -> str:
    parts = rel_path.split("/")
    if len(parts) >= 4 and parts[0] == "assets" and parts[2] == "textures":
        cat = parts[3]
        if cat in ("item", "items"):
            return "item"
        if cat in ("block", "blocks"):
            return "block"
        if cat == "gui":
            return "gui"
        if cat in ("entity", "models", "equipment"):
            return "entity"
        if cat == "particle":
            return "particle"
        return cat
    return "other"


def cmd_inspect_jar(args: argparse.Namespace) -> int:
    jar_path = Path(args.jar)
    if not jar_path.is_file():
        print(f"File not found: {jar_path}", file=sys.stderr)
        return 1

    entries: list[dict[str, Any]] = []
    with zipfile.ZipFile(jar_path, "r") as zf:
        names = set(zf.namelist())
        for name in sorted(names):
            if not (name.startswith("assets/") and "/textures/" in name and name.endswith(".png")):
                continue
            raw = zf.read(name)
            with Image.open(io.BytesIO(raw)) as im:
                w, h = im.size
                mode = im.mode
            has_mcmeta = (name + ".mcmeta") in names
            is_strip = has_mcmeta or (h > w and w > 0 and h % w == 0 and classify_texture_path(name) in ("item", "block"))
            frames = (h // w) if (is_strip and w > 0 and h % w == 0) else 1
            parts = name.split("/")
            modid = parts[1] if len(parts) > 1 else "unknown"
            entries.append(
                {
                    "path": name,
                    "modid": modid,
                    "category": classify_texture_path(name),
                    "width": w,
                    "height": h,
                    "mode": mode,
                    "animated": is_strip,
                    "frames": frames,
                    "has_mcmeta": has_mcmeta,
                }
            )

    summary: dict[str, int] = {}
    for e in entries:
        summary[e["category"]] = summary.get(e["category"], 0) + 1

    payload = {
        "source_jar": jar_path.name,
        "total_textures": len(entries),
        "by_category": summary,
        "textures": entries,
    }

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote manifest ({len(entries)} textures) to {out_path}")
        print("Category breakdown:", ", ".join(f"{k}={v}" for k, v in sorted(summary.items())))
    else:
        print(json.dumps(payload, indent=2))
    return 0


def cmd_init(args: argparse.Namespace) -> int:
    root = Path(args.pack_dir)
    root.mkdir(parents=True, exist_ok=True)

    if args.multi_res:
        resolutions = args.sizes or [512, 256, 128, 64, 32]
        (root / "src").mkdir(exist_ok=True)
        for res in resolutions:
            sub = root / f"{res}x"
            (sub / "assets" / args.modid / "textures" / "item").mkdir(parents=True, exist_ok=True)
            (sub / "assets" / args.modid / "textures" / "block").mkdir(parents=True, exist_ok=True)
            mcmeta = build_pack_mcmeta(
                args.mc_version,
                args.title,
                args.author,
                resolution=res,
                mc_range=args.mc_range,
            )
            (sub / "pack.mcmeta").write_text(json.dumps(mcmeta, indent=2) + "\n", encoding="utf-8")
        print(f"Initialized multi-resolution PureBDCraft patch at {root} ({', '.join(f'{r}x' for r in resolutions)})")
    else:
        (root / "assets" / args.modid / "textures" / "item").mkdir(parents=True, exist_ok=True)
        (root / "assets" / args.modid / "textures" / "block").mkdir(parents=True, exist_ok=True)
        mcmeta = build_pack_mcmeta(
            args.mc_version,
            args.title,
            args.author,
            resolution=args.resolution,
            mc_range=args.mc_range,
        )
        (root / "pack.mcmeta").write_text(json.dumps(mcmeta, indent=2) + "\n", encoding="utf-8")
        print(f"Initialized PureBDCraft resource pack at {root} (MC {args.mc_range or args.mc_version})")

    return 0


def cmd_blockstate_variants(args: argparse.Namespace) -> int:
    """
    Generate Vanilla-PureBDcraft-style weighted random blockstate variants +
    _bdc/ variant models to break tiling repetition on natural terrain blocks.
    """
    pack_dir = Path(args.pack_dir)
    modid = args.modid
    block = args.block
    n = args.variants
    if n < 2:
        print("Error: --variants must be at least 2.", file=sys.stderr)
        return 2

    weights = args.weights or ([50] + [max(1, 50 // (n - 1))] * (n - 1))
    if len(weights) != n:
        print(f"Error: --weights length ({len(weights)}) must match --variants ({n}).", file=sys.stderr)
        return 2

    bs_dir = pack_dir / "assets" / modid / "blockstates"
    model_dir = pack_dir / "assets" / modid / "models" / "block" / "_bdc"
    bs_dir.mkdir(parents=True, exist_ok=True)
    model_dir.mkdir(parents=True, exist_ok=True)

    entries: list[dict[str, Any]] = []
    rotations = [0, 90, 180, 270]

    for i in range(n):
        if i == 0:
            model_ref = f"{modid}:block/{block}"
        else:
            var_name = f"{block}_{i:02d}"
            model_ref = f"{modid}:block/_bdc/{var_name}"
            model_json = {
                "parent": "minecraft:block/cube_all",
                "textures": {
                    "all": f"{modid}:block/_bdc/{var_name}",
                },
            }
            (model_dir / f"{var_name}.json").write_text(json.dumps(model_json, indent=2) + "\n", encoding="utf-8")

        entry: dict[str, Any] = {"model": model_ref, "weight": int(weights[i])}
        if args.rotate_y and i > 0:
            rot = rotations[i % len(rotations)]
            if rot:
                entry["y"] = rot
        entries.append(entry)

    bs_path = bs_dir / f"{block}.json"
    bs_json = {"variants": {"": entries}}
    bs_path.write_text(json.dumps(bs_json, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote weighted blockstate ({n} variants) -> {bs_path}")
    print(f"Place extra textures at assets/{modid}/textures/block/_bdc/{block}_01.png .. _{n-1:02d}.png")
    return 0


def make_checkerboard(w: int, h: int, tile: int = 8) -> Image.Image:
    img = Image.new("RGBA", (w, h), (58, 60, 66, 255))
    draw = ImageDraw.Draw(img)
    for y in range(0, h, tile):
        for x in range(0, w, tile):
            if ((x // tile) + (y // tile)) % 2 == 0:
                draw.rectangle([x, y, x + tile - 1, y + tile - 1], fill=(74, 77, 84, 255))
    return img


def cmd_sheet(args: argparse.Namespace) -> int:
    in_dir = Path(args.input_dir)
    pngs = sorted(p for p in in_dir.rglob("*.png") if p.name != Path(args.out).name)
    if not pngs:
        print(f"No PNG files found in {in_dir}", file=sys.stderr)
        return 1

    cell = args.cell_size
    pad = 16
    label_h = 22
    cols = min(args.cols, len(pngs))
    rows = math.ceil(len(pngs) / cols)

    sheet_w = pad + cols * (cell + pad)
    sheet_h = pad + rows * (cell + label_h + pad)
    bg_color = (26, 28, 32, 255) if args.bg != "light" else (238, 240, 244, 255)
    text_color = (232, 235, 240, 255) if args.bg != "light" else (28, 30, 34, 255)
    sheet = Image.new("RGBA", (sheet_w, sheet_h), bg_color)
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(pngs):
        col = idx % cols
        row = idx // cols
        x = pad + col * (cell + pad)
        y = pad + row * (cell + label_h + pad)

        if args.bg == "checkerboard":
            tile_bg = make_checkerboard(cell, cell, tile=max(4, cell // 16))
        elif args.bg == "light":
            tile_bg = Image.new("RGBA", (cell, cell), (220, 224, 230, 255))
        else:
            tile_bg = Image.new("RGBA", (cell, cell), (38, 40, 46, 255))

        with Image.open(p) as im:
            rgba = im.convert("RGBA")
            if rgba.height > rgba.width and rgba.height % rgba.width == 0:
                rgba = rgba.crop((0, 0, rgba.width, rgba.width))
            scale = min(cell / rgba.width, cell / rgba.height)
            nw = max(1, int(round(rgba.width * scale)))
            nh = max(1, int(round(rgba.height * scale)))
            resized = rgba.resize((nw, nh), Image.Resampling.NEAREST)
            ox = (cell - nw) // 2
            oy = (cell - nh) // 2
            tile_bg.alpha_composite(resized, (ox, oy))

        sheet.alpha_composite(tile_bg, (x, y))
        draw.rectangle([x - 1, y - 1, x + cell, y + cell], outline=(95, 100, 110, 255), width=1)
        rel_label = str(p.relative_to(in_dir)).replace("\\", "/")
        if len(rel_label) > 26:
            rel_label = "…" + rel_label[-25:]
        draw.text((x, y + cell + 4), rel_label, fill=text_color)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"Generated contact sheet with {len(pngs)} texture(s) -> {out_path}")
    return 0


def cmd_tile_check(args: argparse.Namespace) -> int:
    src = Image.open(args.texture).convert("RGBA")
    w, h = src.size
    if h > w and h % w == 0:
        src = src.crop((0, 0, w, w))
        h = w
    grid = Image.new("RGBA", (w * 3, h * 3))
    for gy in range(3):
        for gx in range(3):
            grid.paste(src, (gx * w, gy * h))
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    grid.save(out_path, format="PNG")
    print(f"Generated 3x3 tiling preview -> {out_path}")
    return 0


def cmd_zip(args: argparse.Namespace) -> int:
    pack_dir = Path(args.pack_dir)
    if not (pack_dir / "pack.mcmeta").is_file():
        print(f"Error: {pack_dir / 'pack.mcmeta'} not found. Point pack_dir at the pack root.", file=sys.stderr)
        return 1

    out_zip = Path(args.out)
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    ignored = {".DS_Store", "Thumbs.db"}

    count = 0
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for file_path in sorted(pack_dir.rglob("*")):
            if not file_path.is_file():
                continue
            if file_path.name in ignored:
                continue
            rel = file_path.relative_to(pack_dir)
            if rel.parts[0] in ("src", ".git", "__pycache__"):
                continue
            zf.write(file_path, arcname=rel.as_posix())
            count += 1
    print(f"Packaged {count} file(s) -> {out_zip}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="PureBDCraft resource pack scaffolding, inspection, and packaging.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_jar = sub.add_parser("inspect-jar", help="Extract texture inventory from a Minecraft mod .jar.")
    p_jar.add_argument("jar", help="Path to mod .jar file.")
    p_jar.add_argument("--out", help="Optional JSON manifest output path.")
    p_jar.set_defaults(func=cmd_inspect_jar)

    p_init = sub.add_parser("init", help="Scaffold a new PureBDCraft resource pack or multi-res patch repo.")
    p_init.add_argument("pack_dir", help="Destination directory.")
    p_init.add_argument("--mc-version", default="1.21.1", help="Target Minecraft version (default: 1.21.1).")
    p_init.add_argument("--mc-range", help="Optional cross-version range, e.g. '1.21-1.21.11' (emits universal pack.mcmeta).")
    p_init.add_argument("--modid", default="minecraft", help="Target mod namespace (default: minecraft).")
    p_init.add_argument("--title", default="PureBDCraft Custom Patch", help="Pack display title.")
    p_init.add_argument("--author", default="Community", help="Pack author name.")
    p_init.add_argument("--resolution", type=int, default=128, help="Single-pack resolution tag.")
    p_init.add_argument("--multi-res", action="store_true", help="Create BDcraft-Patches multi-resolution repo layout.")
    p_init.add_argument("--sizes", type=int, nargs="+", help="Resolutions for --multi-res (default: 512 256 128 64 32).")
    p_init.set_defaults(func=cmd_init)

    p_bs = sub.add_parser("blockstate-variants", help="Generate PureBDcraft-style weighted random blockstate variants.")
    p_bs.add_argument("pack_dir", help="Resource pack root directory.")
    p_bs.add_argument("--modid", required=True, help="Mod namespace.")
    p_bs.add_argument("--block", required=True, help="Block registry name (e.g. slate_stone).")
    p_bs.add_argument("--variants", type=int, default=3, help="Total variant count including base (default: 3).")
    p_bs.add_argument("--weights", type=int, nargs="+", help="Optional integer weights per variant.")
    p_bs.add_argument("--rotate-y", action="store_true", help="Apply 90/180/270 deg Y-rotations to variants.")
    p_bs.set_defaults(func=cmd_blockstate_variants)

    p_sheet = sub.add_parser("sheet", help="Render a visual contact sheet of PNG textures for review.")
    p_sheet.add_argument("input_dir", help="Directory containing textures.")
    p_sheet.add_argument("--out", required=True, help="Output contact sheet PNG path.")
    p_sheet.add_argument("--cell-size", type=int, default=128, help="Preview cell size in px.")
    p_sheet.add_argument("--cols", type=int, default=6, help="Columns per row.")
    p_sheet.add_argument("--bg", choices=["checkerboard", "dark", "light"], default="checkerboard")
    p_sheet.set_defaults(func=cmd_sheet)

    p_tile = sub.add_parser("tile-check", help="Render a 3x3 tiled preview of a block texture to inspect seams.")
    p_tile.add_argument("texture", help="Block texture PNG path.")
    p_tile.add_argument("--out", required=True, help="Output 3x3 preview PNG path.")
    p_tile.set_defaults(func=cmd_tile_check)

    p_zip = sub.add_parser("zip", help="Package a Minecraft-ready .zip resource pack.")
    p_zip.add_argument("pack_dir", help="Pack root directory containing pack.mcmeta.")
    p_zip.add_argument("--out", required=True, help="Output .zip path.")
    p_zip.set_defaults(func=cmd_zip)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
