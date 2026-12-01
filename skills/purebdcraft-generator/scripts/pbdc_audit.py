#!/usr/bin/env python3
"""
PureBDCraft Style & Technical Compliance Auditor.

Audits individual PNG textures or entire Minecraft resource packs against the
rules in BDcraft-Patches/Guides (styleguide_pure_items.png) and empirical
baselines from Vanilla PureBDcraft 1.21:
  - Outer silhouette anti-aliasing / partial-alpha fringe detection (hard error)
  - Power-of-2 dimensions & animation strip / .mcmeta pairing
  - Embedded ICC profile & PNG interlacing checks (Vanilla 64x: 0% / 0%)
  - PNG-8 vs PNG-24 export format verification (Vanilla 64x: 82.5% PNG-8)
  - High-saturation / neon color discipline check (Vanilla 64x avg S~0.42, V~0.54)
  - Item <=256 unique RGB color budget (Vanilla 64x: 100% of items <=256 colors)
  - pack.mcmeta schema + overlays directory validation
  - .png.mcmeta JSON validation (animation, gui.scaling, ctm)
  - Optional mod .jar coverage comparison

Dependencies: Python 3.10+ and Pillow (PIL).
"""

from __future__ import annotations

import argparse
import colorsys
import json
import sys
import zipfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from PIL import Image


@dataclass
class Finding:
    severity: str  # ERROR, WARN, INFO
    target: str
    rule: str
    message: str


def is_power_of_two(n: int) -> bool:
    return n > 0 and (n & (n - 1)) == 0


def detect_outer_partial_alpha(rgba: Image.Image) -> tuple[int, int]:
    """
    Returns (outer_partial_count, inner_partial_count).
    Any semi-transparent pixel (1 <= alpha <= 254) adjacent to a transparent pixel
    (alpha == 0) counts as an outer anti-aliasing halo defect.
    """
    w, h = rgba.size
    a = rgba.getchannel("A")
    extrema = a.getextrema()
    if extrema[0] == 255 or extrema[1] == 0:
        return (0, 0)

    px = a.load()
    outer_partial = 0
    inner_partial = 0

    for y in range(h):
        for x in range(w):
            v = px[x, y]
            if 0 < v < 255:
                touches_zero = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny] == 0:
                        touches_zero = True
                        break
                if touches_zero:
                    outer_partial += 1
                else:
                    inner_partial += 1
    return (outer_partial, inner_partial)


def audit_png(
    path: Path,
    rel_label: str,
    expected_res: int | None = None,
) -> tuple[list[Finding], dict[str, float] | None]:
    findings: list[Finding] = []
    try:
        im = Image.open(path)
        im.load()
    except Exception as exc:
        findings.append(Finding("ERROR", rel_label, "readable-png", f"Failed to open PNG: {exc}"))
        return findings, None

    w, h = im.size
    is_gui = "/gui/" in rel_label or rel_label.startswith("gui/")
    is_entity = any(seg in rel_label for seg in ("/entity/", "/models/", "/equipment/", "/ctm/"))
    is_item = "/item/" in rel_label or "/items/" in rel_label
    is_block = "/block/" in rel_label or "/blocks/" in rel_label

    if not is_gui and not is_entity:
        if not is_power_of_two(w):
            findings.append(Finding("ERROR", rel_label, "power-of-two", f"Width {w} is not a power of 2."))
        if expected_res and w != expected_res:
            findings.append(Finding("WARN", rel_label, "resolution-match", f"Width {w}px differs from expected {expected_res}px."))
        if h != w:
            if w > 0 and h > w and h % w == 0:
                mcmeta_path = Path(str(path) + ".mcmeta")
                if not mcmeta_path.is_file():
                    findings.append(
                        Finding("WARN", rel_label, "animation-mcmeta", f"Vertical strip ({w}x{h}) missing companion .png.mcmeta.")
                    )
            else:
                findings.append(Finding("ERROR", rel_label, "aspect-ratio", f"Non-square non-strip dimensions: {w}x{h}."))

    if im.info.get("icc_profile"):
        findings.append(Finding("WARN", rel_label, "no-icc-profile", "Embedded ICC color profile detected (BDcraft export disables Embed Color Profile)."))
    if im.info.get("interlace"):
        findings.append(Finding("WARN", rel_label, "no-interlace", "Interlaced PNG detected (BDcraft export disables Interlaced)."))

    rgba = im.convert("RGBA")
    outer_partial, inner_partial = detect_outer_partial_alpha(rgba)
    if outer_partial > 0 and not is_gui:
        findings.append(
            Finding(
                "ERROR",
                rel_label,
                "no-outer-antialiasing",
                f"Found {outer_partial} semi-transparent outer edge pixel(s) adjacent to transparency; "
                f"causes Minecraft edge artifacts. Run pbdc_render.py postprocess to binarize outer alpha.",
            )
        )

    if inner_partial == 0 and im.mode != "P" and not is_gui:
        findings.append(
            Finding(
                "INFO",
                rel_label,
                "png8-recommended",
                f"Mode is {im.mode} with no inner partial transparency; BDcraft recommends PNG-8 (indexed, no dither) for opaque textures.",
            )
        )
    elif inner_partial > 0:
        findings.append(
            Finding(
                "INFO",
                rel_label,
                "inner-transparency",
                f"Uses inner partial transparency ({inner_partial} px) with clean binary outer edges (PNG-24).",
            )
        )

    raw_pixels = rgba.get_flattened_data() if hasattr(rgba, "get_flattened_data") else rgba.getdata()
    opaque_rgb = [px[:3] for px in raw_pixels if px[3] >= 128]
    metrics: dict[str, float] | None = None
    if opaque_rgb:
        hyper_sat = 0
        s_sum = 0.0
        v_sum = 0.0
        for r, g, b in opaque_rgb:
            _, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            s_sum += s
            v_sum += v
            if s > 0.90 and v > 0.78:
                hyper_sat += 1
        n_px = len(opaque_rgb)
        avg_s = s_sum / n_px
        avg_v = v_sum / n_px
        sat_ratio = hyper_sat / n_px
        metrics = {"avg_s": avg_s, "avg_v": avg_v, "unique_colors": float(len(set(opaque_rgb)))}

        if sat_ratio > 0.15:
            findings.append(
                Finding(
                    "WARN",
                    rel_label,
                    "color-saturation",
                    f"{sat_ratio * 100:.1f}% of opaque pixels are neon/hyper-saturated (S>0.90, V>0.78). "
                    f"PureBDCraft averages S~0.42 and advises avoiding flashy colors.",
                )
            )

        unique_colors = int(metrics["unique_colors"])
        if (is_item or (not is_gui and not is_entity and not is_block)) and unique_colors > 256:
            findings.append(
                Finding(
                    "WARN",
                    rel_label,
                    "no-gradients-color-budget",
                    f"Texture contains {unique_colors} unique opaque RGB colors (>256; 100% of Vanilla PureBDcraft items stay <=256). "
                    f"PureBDCraft forbids gradients and uses flat 3-tone shading.",
                )
            )

        # Block-specific structural defects caught in real-world pack reviews:
        if is_block and len(opaque_rgb) >= (w * h * 0.90):
            top_color, top_count = Counter(opaque_rgb).most_common(1)[0]
            dom_ratio = top_count / len(opaque_rgb)
            if dom_ratio > 0.72:
                findings.append(
                    Finding(
                        "WARN",
                        rel_label,
                        "block-blank-dominant",
                        f"{dom_ratio * 100:.1f}% of block face is a single flat color #{top_color[0]:02X}{top_color[1]:02X}{top_color[2]:02X}. "
                        f"Full blocks and sub-region UV materials (pipes/legs/stones) must carry cohesive PureBDCraft surface geometry, not empty flat fills.",
                    )
                )

            # Check for glaring bright white/near-white outer rim on full-cube blocks
            px = rgba.load()
            top_edge = [colorsys.rgb_to_hsv(px[x, 0][0] / 255.0, px[x, 0][1] / 255.0, px[x, 0][2] / 255.0) for x in range(w)]
            left_edge = [colorsys.rgb_to_hsv(px[0, y][0] / 255.0, px[0, y][1] / 255.0, px[0, y][2] / 255.0) for y in range(h)]
            bright_top = sum(1 for _, s, v in top_edge if v > 0.84 and s < 0.14) / max(1, w)
            bright_left = sum(1 for _, s, v in left_edge if v > 0.84 and s < 0.14) / max(1, h)
            if (bright_top > 0.65 or bright_left > 0.65) and avg_v < 0.68:
                findings.append(
                    Finding(
                        "WARN",
                        rel_label,
                        "block-bright-outer-rim",
                        f"Bright near-white outer rim detected on block border (top={bright_top*100:.0f}%, left={bright_left*100:.0f}% vs interior mean V={avg_v:.2f}). "
                        f"Causes glaring white seams between adjacent blocks; never wrap full-cube blocks in floating item-card frames.",
                    )
                )

        # Container GUI resolution check (PureBDCraft standard is 4x = 1024x1024 even in 32x/64x packs)
        if is_gui and "/sprites/" not in rel_label and w == h and 256 <= w < 1024:
            findings.append(
                Finding(
                    "WARN",
                    rel_label,
                    "gui-resolution-low",
                    f"Container GUI is {w}x{h} (<1024x1024). Official PureBDCraft authors container GUIs at 4x (1024x1024) even in 32x/64x packs so comic frames and pentagon slots stay sharp.",
                )
            )

    return findings, metrics


def audit_png_mcmeta(path: Path, rel_label: str) -> list[Finding]:
    findings: list[Finding] = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        findings.append(Finding("ERROR", rel_label, "mcmeta-json", f"Invalid JSON in .png.mcmeta: {exc}"))
        return findings

    if not isinstance(data, dict) or not data:
        findings.append(Finding("WARN", rel_label, "mcmeta-empty", "Empty or non-object .png.mcmeta."))
        return findings

    if "animation" in data and not isinstance(data["animation"], dict):
        findings.append(Finding("ERROR", rel_label, "mcmeta-animation", "'animation' must be a JSON object."))
    if "gui" in data:
        scaling = data["gui"].get("scaling") if isinstance(data["gui"], dict) else None
        if scaling is not None and not isinstance(scaling, dict):
            findings.append(Finding("ERROR", rel_label, "mcmeta-gui-scaling", "'gui.scaling' must be a JSON object."))
    if "ctm" in data and not isinstance(data["ctm"], dict):
        findings.append(Finding("ERROR", rel_label, "mcmeta-ctm", "'ctm' must be a JSON object."))
    return findings


def audit_pack_mcmeta(pack_dir: Path) -> list[Finding]:
    findings: list[Finding] = []
    mcmeta = pack_dir / "pack.mcmeta"
    if not mcmeta.is_file():
        findings.append(Finding("ERROR", "pack.mcmeta", "pack-mcmeta-exists", "Missing pack.mcmeta at resource pack root."))
        return findings
    try:
        data = json.loads(mcmeta.read_text(encoding="utf-8"))
    except Exception as exc:
        findings.append(Finding("ERROR", "pack.mcmeta", "pack-mcmeta-json", f"Invalid JSON in pack.mcmeta: {exc}"))
        return findings

    pack = data.get("pack")
    if not isinstance(pack, dict):
        findings.append(Finding("ERROR", "pack.mcmeta", "pack-mcmeta-schema", "Missing top-level 'pack' object."))
        return findings

    has_legacy = isinstance(pack.get("pack_format"), int)
    has_modern = isinstance(pack.get("min_format"), (int, list)) and isinstance(pack.get("max_format"), (int, list))
    if not (has_legacy or has_modern):
        findings.append(
            Finding(
                "ERROR",
                "pack.mcmeta",
                "pack-format",
                "pack.mcmeta must define integer 'pack_format' (<=1.21.8) or 'min_format'+'max_format' (1.21.9+).",
            )
        )
    if "description" not in pack:
        findings.append(Finding("WARN", "pack.mcmeta", "pack-description", "Missing 'pack.description'."))

    overlays = data.get("overlays")
    if isinstance(overlays, dict):
        entries = overlays.get("entries", [])
        if isinstance(entries, list):
            for idx, entry in enumerate(entries):
                d = entry.get("directory") if isinstance(entry, dict) else None
                if not d or not (pack_dir / d).is_dir():
                    findings.append(
                        Finding("ERROR", "pack.mcmeta", "overlay-directory", f"Overlay entry #{idx} directory {d!r} does not exist.")
                    )
    return findings


def audit_against_jar(pack_dir: Path, jar_path: Path) -> list[Finding]:
    findings: list[Finding] = []
    with zipfile.ZipFile(jar_path, "r") as zf:
        jar_pngs = sorted(
            n for n in zf.namelist()
            if n.startswith("assets/") and "/textures/" in n and n.endswith(".png")
        )
    present = 0
    missing: list[str] = []
    for rel in jar_pngs:
        if (pack_dir / rel).is_file():
            present += 1
        else:
            missing.append(rel)

    total = len(jar_pngs)
    pct = (present / total * 100.0) if total else 100.0
    findings.append(
        Finding("INFO", jar_path.name, "jar-coverage", f"Mod texture coverage: {present}/{total} ({pct:.1f}%).")
    )
    if missing:
        preview = ", ".join(missing[:10]) + (f" (+{len(missing) - 10} more)" if len(missing) > 10 else "")
        findings.append(Finding("WARN", jar_path.name, "jar-missing", f"Missing {len(missing)} mod texture(s): {preview}"))
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit PNG textures or a Minecraft resource pack against PureBDCraft rules.")
    parser.add_argument("target", help="Path to a single .png file or a resource pack directory.")
    parser.add_argument("--resolution", type=int, help="Expected square texture width (e.g. 128, 256, 512).")
    parser.add_argument("--against-jar", help="Optional mod .jar to check texture coverage against.")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero on WARN findings as well as ERROR.")
    parser.add_argument("--json", action="store_true", help="Emit findings as JSON.")
    args = parser.parse_args()

    target = Path(args.target)
    findings: list[Finding] = []
    sat_values: list[float] = []
    val_values: list[float] = []

    if target.is_file():
        f_list, m = audit_png(target, target.name, expected_res=args.resolution)
        findings.extend(f_list)
        if m:
            sat_values.append(m["avg_s"])
            val_values.append(m["avg_v"])
    elif target.is_dir():
        if (target / "pack.mcmeta").is_file() or (target / "assets").is_dir():
            findings.extend(audit_pack_mcmeta(target))
        pngs = sorted(
            p for p in target.rglob("*.png")
            if p.name != "pack.png" and "src" not in p.relative_to(target).parts
        )
        if not pngs:
            findings.append(Finding("WARN", str(target), "no-textures", "No texture PNG files found."))
        for p in pngs:
            rel = p.relative_to(target).as_posix()
            f_list, m = audit_png(p, rel, expected_res=args.resolution)
            findings.extend(f_list)
            if m:
                sat_values.append(m["avg_s"])
                val_values.append(m["avg_v"])
        for mp in sorted(target.rglob("*.png.mcmeta")):
            if "src" in mp.relative_to(target).parts:
                continue
            findings.extend(audit_png_mcmeta(mp, mp.relative_to(target).as_posix()))
        if args.against_jar:
            findings.extend(audit_against_jar(target, Path(args.against_jar)))
    else:
        print(f"Target not found: {target}", file=sys.stderr)
        return 2

    mean_s = round(sum(sat_values) / len(sat_values), 3) if sat_values else None
    mean_v = round(sum(val_values) / len(val_values), 3) if val_values else None
    if len(sat_values) >= 5 and mean_s is not None and mean_s < 0.30:
        findings.append(
            Finding(
                "WARN",
                str(target.name),
                "pack-undersaturated",
                f"Pack-wide mean HSV saturation is {mean_s:.2f} (<0.30; Vanilla PureBDcraft averages S~0.42). "
                f"Textures look washed-out/flat gray; enrich base fills and use darker-than-primary colored outlines instead of uniform charcoal.",
            )
        )

    errors = [f for f in findings if f.severity == "ERROR"]
    warns = [f for f in findings if f.severity == "WARN"]
    infos = [f for f in findings if f.severity == "INFO"]

    if args.json:
        print(
            json.dumps(
                {
                    "errors": len(errors),
                    "warnings": len(warns),
                    "info": len(infos),
                    "palette_metrics": {"mean_hsv_s": mean_s, "mean_hsv_v": mean_v, "vanilla_pbdc_target": {"s": 0.42, "v": 0.54}},
                    "findings": [f.__dict__ for f in findings],
                },
                indent=2,
            )
        )
    else:
        for f in findings:
            print(f"[{f.severity}] {f.target} ({f.rule}): {f.message}")
        metrics_str = f" | Palette mean HSV: S={mean_s:.2f}, V={mean_v:.2f} (Vanilla PureBDcraft ~ S=0.42, V=0.54)" if mean_s is not None else ""
        print(f"\nAudit summary: {len(errors)} error(s), {len(warns)} warning(s), {len(infos)} info.{metrics_str}")

    if errors or (args.strict and warns):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
