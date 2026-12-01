#!/usr/bin/env python3
"""
PureBDCraft Vector-First Texture Renderer, Archetype Templates & Post-Processor.

Implements the official PureBDCraft Item Style Guidelines from
https://github.com/BDcraft-Patches/Guides (styleguide_pure_items.png) plus
empirical block/tech/GUI archetypes from Vanilla PureBDcraft 1.21 and modern
1.21 mod patches:
  - Faceted polygon geometry (<= 8 vertices unless Nether; pentagons favored)
  - 45-deg mitered bevel_frame primitive (lit top/left, shadowed bottom/right + rivets)
  - Per-component darker-than-primary outlines (4px @ 512x, 2px @ 256x, 1px @ <=128x)
  - Exact Photoshop-equivalent Layer Styles:
      * Stroke (Center, Normal, 100%)
      * Inner Glow (Edge, Black, Overlay 80%, Choke 95%, Size ~12px @ 512x)
      * Inner Shadow (135 deg top-left, White, Overlay 80%, Size 0px hard edge)
  - 3-tone flat comic shading via crisp black/white Overlay facets (no gradients)
  - Hard 1-bit binary outer alpha (zero anti-aliasing edge halos)
  - PNG-8 (<=256 colors, No Dither, binary alpha, no ICC) for opaque items
    and PNG-24 (RGBA, binary outer silhouette, no ICC) for inner-alpha items.

Dependencies: Python 3.10+ and Pillow (PIL).
"""

from __future__ import annotations

import argparse
import colorsys
import json
import math
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageChops, ImageDraw, ImageFilter

MASTER_SIZE = 512


def parse_hex_color(value: str) -> tuple[int, int, int]:
    """Parse '#RRGGBB' or '#RGB' into an (R, G, B) tuple."""
    s = value.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        raise ValueError(f"Invalid hex color: {value!r}")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"


def adjust_hsv(rgb: tuple[int, int, int], v_mul: float = 1.0, s_mul: float = 1.0) -> tuple[int, int, int]:
    r, g, b = (c / 255.0 for c in rgb)
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    ns = max(0.0, min(1.0, s * s_mul))
    nv = max(0.04, min(0.98, v * v_mul))
    nr, ng, nb = colorsys.hsv_to_rgb(h, ns, nv)
    return (int(round(nr * 255)), int(round(ng * 255)), int(round(nb * 255)))


def derive_stroke_color(fill_rgb: tuple[int, int, int], darken: float = 0.42) -> tuple[int, int, int]:
    """Derive a PureBDCraft darker-than-primary outline color from a part's base fill."""
    r, g, b = (c / 255.0 for c in fill_rgb)
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    new_v = max(0.06, min(v * darken, v - 0.12))
    new_s = min(1.0, s * 1.12) if s > 0.05 else s
    nr, ng, nb = colorsys.hsv_to_rgb(h, new_s, new_v)
    return (int(round(nr * 255)), int(round(ng * 255)), int(round(nb * 255)))


def stroke_width_for_size(size: int) -> int:
    """Official PureBDCraft outline width scaling: 4px@512, 2px@256, 1px@<=128."""
    if size >= 512:
        return 4
    if size >= 256:
        return 2
    return 1


def overlay_blend(base_rgb: Image.Image, top_rgb: Image.Image, opacity: float) -> Image.Image:
    """Photoshop-equivalent Overlay blend at given opacity in [0, 1]."""
    blended = ImageChops.overlay(base_rgb, top_rgb)
    if opacity >= 1.0:
        return blended
    if opacity <= 0.0:
        return base_rgb
    return Image.blend(base_rgb, blended, opacity)


def pad_periodic(mask: Image.Image, pad: int) -> Image.Image:
    """Pad an image periodically on all 4 edges so morphological ops tile seamlessly."""
    if pad <= 0:
        return mask
    w, h = mask.size
    out = Image.new(mask.mode, (w + 2 * pad, h + 2 * pad), 0)
    for oy in (-h, 0, h):
        for ox in (-w, 0, w):
            out.paste(mask, (pad + ox, pad + oy))
    return out


def morph_erode(mask: Image.Image, radius: int, tile_wrap: bool = False) -> Image.Image:
    """Fast crisp morphological erosion on a binary L mask (0/255)."""
    if radius <= 0:
        return mask.copy()
    w, h = mask.size
    out = pad_periodic(mask, radius) if tile_wrap else mask
    remaining = radius
    while remaining > 0:
        step = min(remaining, 2)
        k = step * 2 + 1
        out = out.filter(ImageFilter.MinFilter(k))
        remaining -= step
    if tile_wrap:
        return out.crop((radius, radius, radius + w, radius + h))
    return out


def morph_dilate(mask: Image.Image, radius: int, tile_wrap: bool = False) -> Image.Image:
    """Fast crisp morphological dilation on a binary L mask (0/255)."""
    if radius <= 0:
        return mask.copy()
    w, h = mask.size
    out = pad_periodic(mask, radius) if tile_wrap else mask
    remaining = radius
    while remaining > 0:
        step = min(remaining, 2)
        k = step * 2 + 1
        out = out.filter(ImageFilter.MaxFilter(k))
        remaining -= step
    if tile_wrap:
        return out.crop((radius, radius, radius + w, radius + h))
    return out


def expand_bevel_frame_parts(part: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Expand a 'bevel_frame' macro into PureBDCraft's canonical 4-piece 45-deg mitered
    frame (top/left lit, bottom/right shadowed) plus optional pentagonal corner rivets.
    """
    x = float(part.get("x", 0.0))
    y = float(part.get("y", 0.0))
    w = float(part.get("w", MASTER_SIZE))
    h = float(part.get("h", MASTER_SIZE))
    b = float(part.get("border", 60.0))
    fill_rgb = parse_hex_color(part["fill"])
    stroke = part.get("stroke", "auto")
    if stroke == "auto":
        stroke = rgb_to_hex(derive_stroke_color(fill_rgb))
    pid = part.get("id", "frame")

    lit_top = rgb_to_hex(adjust_hsv(fill_rgb, v_mul=1.18, s_mul=0.92))
    lit_left = rgb_to_hex(adjust_hsv(fill_rgb, v_mul=1.08, s_mul=0.96))
    dark_right = rgb_to_hex(adjust_hsv(fill_rgb, v_mul=0.82, s_mul=1.06))
    dark_bottom = rgb_to_hex(adjust_hsv(fill_rgb, v_mul=0.70, s_mul=1.10))

    sub_parts: list[dict[str, Any]] = [
        {
            "id": f"{pid}_top",
            "shape": "polygon",
            "points": [[x, y], [x + w, y], [x + w - b, y + b], [x + b, y + b]],
            "fill": lit_top,
            "stroke": stroke,
        },
        {
            "id": f"{pid}_left",
            "shape": "polygon",
            "points": [[x, y], [x + b, y + b], [x + b, y + h - b], [x, y + h]],
            "fill": lit_left,
            "stroke": stroke,
        },
        {
            "id": f"{pid}_right",
            "shape": "polygon",
            "points": [[x + w, y], [x + w, y + h], [x + w - b, y + h - b], [x + w - b, y + b]],
            "fill": dark_right,
            "stroke": stroke,
        },
        {
            "id": f"{pid}_bottom",
            "shape": "polygon",
            "points": [[x + b, y + h - b], [x + w - b, y + h - b], [x + w, y + h], [x, y + h]],
            "fill": dark_bottom,
            "stroke": stroke,
        },
    ]

    if part.get("rivets", False):
        rivet_fill = part.get("rivet_color") or rgb_to_hex(adjust_hsv(fill_rgb, v_mul=1.22, s_mul=0.85))
        rivet_stroke = stroke
        rr = float(part.get("rivet_radius", max(10.0, b * 0.24)))
        inset = b * 0.5
        corners = [
            (x + inset, y + inset),
            (x + w - inset, y + inset),
            (x + inset, y + h - inset),
            (x + w - inset, y + h - inset),
        ]
        for idx, (rx, ry) in enumerate(corners):
            sub_parts.append(
                {
                    "id": f"{pid}_rivet_{idx}",
                    "shape": "regular_polygon",
                    "cx": rx,
                    "cy": ry,
                    "radius": rr,
                    "sides": 5,
                    "rotation": -90 + idx * 18,
                    "fill": rivet_fill,
                    "stroke": rivet_stroke,
                    "inner_shadow": {"enabled": True, "opacity": 0.70, "angle": 135, "distance": max(8, int(rr * 0.8)), "color": "#FFFFFF"},
                }
            )
    return sub_parts


def expand_shape_points(part: dict[str, Any], allow_curves: bool) -> list[tuple[float, float]]:
    """Convert a declarative part definition into polygon vertices in 512x master space."""
    shape = part.get("shape", "polygon")

    if shape == "polygon":
        raw = part["points"]
        pts = [(float(p[0]), float(p[1])) for p in raw]
    elif shape == "regular_polygon":
        cx = float(part["cx"])
        cy = float(part["cy"])
        radius = float(part["radius"])
        sides = int(part.get("sides", 5))
        rotation_deg = float(part.get("rotation", -90.0))
        jitter = part.get("jitter")
        pts = []
        for i in range(sides):
            ang = math.radians(rotation_deg + (360.0 * i / sides))
            r_mul = float(jitter[i % len(jitter)]) if jitter else 1.0
            pts.append((cx + math.cos(ang) * radius * r_mul, cy + math.sin(ang) * radius * r_mul))
    elif shape == "rect":
        x = float(part["x"])
        y = float(part["y"])
        w = float(part["w"])
        h = float(part["h"])
        pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    elif shape == "chamfer_rect":
        x = float(part["x"])
        y = float(part["y"])
        w = float(part["w"])
        h = float(part["h"])
        c = float(part.get("chamfer", min(w, h) * 0.15))
        c = max(0.0, min(c, w / 2.0 - 1.0, h / 2.0 - 1.0))
        pts = [
            (x + c, y),
            (x + w - c, y),
            (x + w, y + c),
            (x + w, y + h - c),
            (x + w - c, y + h),
            (x + c, y + h),
            (x, y + h - c),
            (x, y + c),
        ]
    else:
        raise ValueError(f"Unsupported shape type: {shape!r}")

    if len(pts) < 3:
        raise ValueError(f"Part {part.get('id', '?')!r} must have at least 3 vertices")
    if not allow_curves and len(pts) > 8:
        part_id = part.get("id", "<unnamed>")
        if not part.get("allow_complex_polygon", False):
            raise ValueError(
                f"Part {part_id!r} has {len(pts)} vertices (>8). PureBDCraft forbids curves "
                f"and caps rounded shapes at 8 angles (octagons) outside Nether textures. "
                f"Decompose into separate <=8-sided parts, or set 'nether': true for Nether assets."
            )
    return pts


def check_color_discipline(color_rgb: tuple[int, int, int], part_id: str, warnings: list[str]) -> None:
    """Warn when a base fill violates PureBDCraft's 'no flashy/highly saturated colors' rule."""
    r, g, b = (c / 255.0 for c in color_rgb)
    _, s, v = colorsys.rgb_to_hsv(r, g, b)
    if s > 0.88 and v > 0.78:
        warnings.append(
            f"Part {part_id!r} fill #{color_rgb[0]:02X}{color_rgb[1]:02X}{color_rgb[2]:02X} "
            f"is highly saturated (S={s:.2f}, V={v:.2f}); PureBDCraft advises avoiding flashy colors."
        )


def draw_polygon_mask(
    size: int,
    points_512: list[tuple[float, float]],
    tile_wrap: bool = False,
) -> Image.Image:
    """Rasterize a polygon into a strict binary L mask (0 or 255) with zero anti-aliasing."""
    scale = size / float(MASTER_SIZE)
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    offsets = (
        [
            (-size, -size), (0, -size), (size, -size),
            (-size, 0),     (0, 0),     (size, 0),
            (-size, size),  (0, size),  (size, size),
        ]
        if tile_wrap
        else [(0, 0)]
    )
    scaled_base = [(round(x * scale), round(y * scale)) for x, y in points_512]
    for ox, oy in offsets:
        shifted = [(x + ox, y + oy) for x, y in scaled_base]
        draw.polygon(shifted, fill=255)
    return mask.point(lambda p: 255 if p >= 128 else 0)


def apply_inner_shadow(
    rgb: Image.Image,
    part_mask: Image.Image,
    size: int,
    cfg: dict[str, Any],
    tile_wrap: bool = False,
) -> Image.Image:
    """
    Photoshop Inner Shadow (default: White, Overlay 80%, Angle 135 deg, Size 0px hard edge).
    Angle 135 deg = top-left light source -> shift mask down-right so top-left interior is lit.
    """
    if not cfg or not cfg.get("enabled", True):
        return rgb
    scale = size / float(MASTER_SIZE)
    distance = max(1, int(round(float(cfg.get("distance", 120.0)) * scale)))
    angle_deg = float(cfg.get("angle", 135.0))
    opacity = float(cfg.get("opacity", 0.80))
    color_rgb = parse_hex_color(cfg.get("color", "#FFFFFF"))
    mode = cfg.get("mode", "overlay")

    rad = math.radians(angle_deg)
    dx = int(round(-math.cos(rad) * distance))
    dy = int(round(math.sin(rad) * distance))

    if tile_wrap:
        shifted = ImageChops.offset(part_mask, dx, dy)
    else:
        shifted = Image.new("L", (size, size), 0)
        shifted.paste(part_mask, (dx, dy))
    lit_band = ImageChops.subtract(part_mask, shifted)

    top_img = Image.new("RGB", (size, size), color_rgb)
    if mode == "overlay":
        styled = overlay_blend(rgb, top_img, opacity)
    else:
        styled = Image.blend(rgb, top_img, opacity)
    return Image.composite(styled, rgb, lit_band)


def apply_inner_glow(
    rgb: Image.Image,
    part_mask: Image.Image,
    size: int,
    cfg: dict[str, Any],
    tile_wrap: bool = False,
) -> Image.Image:
    """
    Photoshop Inner Glow (default: Black, Overlay 80%, Edge, Choke 95%, Size 12px @ 512x).
    Produces a crisp darkened interior border inside the shape.
    """
    if not cfg or not cfg.get("enabled", True):
        return rgb
    scale = size / float(MASTER_SIZE)
    glow_size_512 = float(cfg.get("size", 12.0))
    radius = max(1, int(round(glow_size_512 * scale)))
    opacity = float(cfg.get("opacity", 0.80))
    color_rgb = parse_hex_color(cfg.get("color", "#000000"))
    mode = cfg.get("mode", "overlay")

    eroded = morph_erode(part_mask, radius, tile_wrap=tile_wrap)
    border_mask = ImageChops.subtract(part_mask, eroded)

    top_img = Image.new("RGB", (size, size), color_rgb)
    if mode == "overlay":
        styled = overlay_blend(rgb, top_img, opacity)
    else:
        styled = Image.blend(rgb, top_img, opacity)
    return Image.composite(styled, rgb, border_mask)


def apply_facets(
    rgb: Image.Image,
    part_mask: Image.Image,
    size: int,
    facets: list[dict[str, Any]],
    tile_wrap: bool = False,
) -> Image.Image:
    """Apply crisp 3-tone black/white overlay facet polygons clipped inside the part."""
    out = rgb
    for facet in facets:
        pts = [(float(p[0]), float(p[1])) for p in facet["points"]]
        fmask = draw_polygon_mask(size, pts, tile_wrap=tile_wrap)
        clipped = ImageChops.darker(fmask, part_mask)
        color_rgb = parse_hex_color(facet.get("color", "#FFFFFF"))
        opacity = float(facet.get("opacity", 0.30))
        mode = facet.get("mode", "overlay")

        top_img = Image.new("RGB", (size, size), color_rgb)
        if mode == "overlay":
            styled = overlay_blend(out, top_img, opacity)
        else:
            styled = Image.blend(out, top_img, opacity)
        out = Image.composite(styled, out, clipped)
    return out


def compute_center_stroke_mask(part_mask: Image.Image, width: int, tile_wrap: bool = False) -> Image.Image:
    """Compute a crisp Center-positioned stroke mask of exact pixel width `width`."""
    if width <= 0:
        return Image.new("L", part_mask.size, 0)
    if width == 1:
        eroded = morph_erode(part_mask, 1, tile_wrap=tile_wrap)
        return ImageChops.subtract(part_mask, eroded)
    outer_r = width // 2
    inner_r = width - outer_r
    dilated = morph_dilate(part_mask, outer_r, tile_wrap=tile_wrap)
    eroded = morph_erode(part_mask, inner_r, tile_wrap=tile_wrap)
    return ImageChops.subtract(dilated, eroded)


def render_spec(
    spec: dict[str, Any],
    size: int = 512,
    strict: bool = False,
) -> tuple[Image.Image, list[str]]:
    """Render a declarative PureBDCraft JSON spec directly at `size x size`."""
    warnings: list[str] = []
    allow_curves = bool(spec.get("nether", False))
    tile_wrap = bool(spec.get("tile_wrap", False))
    category = spec.get("category", "item")

    bg_hex = spec.get("background")
    if bg_hex:
        bg_rgb = parse_hex_color(bg_hex)
        canvas = Image.new("RGBA", (size, size), (*bg_rgb, 255))
    elif category == "block" and spec.get("transparency", "opaque") == "opaque":
        canvas = Image.new("RGBA", (size, size), (128, 128, 128, 255))
    else:
        canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))

    base_stroke_w = stroke_width_for_size(size)

    # Expand macro shapes (e.g. bevel_frame) before rendering
    expanded_parts: list[dict[str, Any]] = []
    for part in spec.get("parts", []):
        if part.get("shape") == "bevel_frame":
            expanded_parts.extend(expand_bevel_frame_parts(part))
        else:
            expanded_parts.append(part)

    for idx, part in enumerate(expanded_parts):
        part_id = part.get("id", f"part_{idx}")
        pts = expand_shape_points(part, allow_curves=allow_curves)
        fill_rgb = parse_hex_color(part["fill"])
        part_alpha = int(part.get("alpha", 255))
        check_color_discipline(fill_rgb, part_id, warnings)

        part_mask = draw_polygon_mask(size, pts, tile_wrap=tile_wrap)
        part_rgb = Image.new("RGB", (size, size), fill_rgb)

        inner_shadow_cfg = part.get("inner_shadow")
        if inner_shadow_cfg:
            part_rgb = apply_inner_shadow(part_rgb, part_mask, size, inner_shadow_cfg, tile_wrap=tile_wrap)

        inner_glow_cfg = part.get("inner_glow")
        if inner_glow_cfg:
            part_rgb = apply_inner_glow(part_rgb, part_mask, size, inner_glow_cfg, tile_wrap=tile_wrap)

        facets = part.get("facets", [])
        if facets:
            part_rgb = apply_facets(part_rgb, part_mask, size, facets, tile_wrap=tile_wrap)

        if part_alpha >= 255:
            part_rgba = Image.merge("RGBA", (*part_rgb.split(), part_mask))
        else:
            scaled_mask = part_mask.point(lambda p: int(round(p * (part_alpha / 255.0))))
            part_rgba = Image.merge("RGBA", (*part_rgb.split(), scaled_mask))
        canvas = Image.alpha_composite(canvas, part_rgba)

        stroke_cfg = part.get("stroke", "auto")
        if stroke_cfg not in (None, False, "none"):
            if stroke_cfg == "auto":
                stroke_rgb = derive_stroke_color(fill_rgb)
            else:
                stroke_rgb = parse_hex_color(stroke_cfg)

            stroke_scale = float(part.get("stroke_scale", 1.0))
            if "stroke_width" in part:
                sw = max(1, int(round(float(part["stroke_width"]) * (size / float(MASTER_SIZE)))))
            else:
                sw = max(1, int(round(base_stroke_w * stroke_scale))) if stroke_scale > 0 else 0

            if sw > 0:
                # At low resolutions (32x/64x), avoid crushing micro-details (<=16 px^2) solid with a 1px outline
                part_area = part_mask.histogram()[255]
                if part_area > 16 or part.get("force_stroke", False):
                    stroke_mask = compute_center_stroke_mask(part_mask, sw, tile_wrap=tile_wrap)
                    stroke_layer = Image.merge(
                        "RGBA",
                        (*Image.new("RGB", (size, size), stroke_rgb).split(), stroke_mask),
                    )
                    canvas = Image.alpha_composite(canvas, stroke_layer)

    if strict and warnings:
        raise ValueError("Strict style check failed:\n  - " + "\n  - ".join(warnings))

    return canvas, warnings


def enforce_outer_binary_alpha(img: Image.Image, alpha_threshold: int = 128, preserve_inner: bool = False) -> Image.Image:
    """
    Eliminate semi-transparent outer anti-aliasing fringe pixels.
    - preserve_inner=False (opaque items): every pixel becomes strictly alpha 0 or 255.
    - preserve_inner=True (inner-alpha items): only pixels touching transparent exterior
      are binarized; interior translucency stays intact.
    """
    rgba = img.convert("RGBA")
    r, g, b, a = rgba.split()

    if not preserve_inner:
        bin_a = a.point(lambda p: 255 if p >= alpha_threshold else 0)
        return Image.merge("RGBA", (r, g, b, bin_a))

    w, h = rgba.size
    a_px = a.load()
    visited = [[False] * w for _ in range(h)]
    stack: list[tuple[int, int]] = []

    for x in range(w):
        for y in (0, h - 1):
            if a_px[x, y] < alpha_threshold:
                stack.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if a_px[x, y] < alpha_threshold:
                stack.append((x, y))

    exterior_zero: set[tuple[int, int]] = set()
    while stack:
        cx, cy = stack.pop()
        if visited[cy][cx]:
            continue
        visited[cy][cx] = True
        if a_px[cx, cy] < alpha_threshold:
            exterior_zero.add((cx, cy))
            for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                    stack.append((nx, ny))

    out_a = a.copy()
    out_px = out_a.load()
    for cx, cy in exterior_zero:
        out_px[cx, cy] = 0
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in exterior_zero:
                if 0 < out_px[nx, ny] < 255:
                    out_px[nx, ny] = 255

    return Image.merge("RGBA", (r, g, b, out_a))


def save_pbdc_png(img: Image.Image, out_path: Path, mode: str = "opaque", colors: int = 256) -> None:
    """
    Export PNG following BDcraft Photoshop Save-for-Web guidelines:
      - mode='opaque': PNG-8 indexed (<=256 colors, No Dither, binary transparency, no ICC)
      - mode='inner-alpha': PNG-24 RGBA (binary outer silhouette, no ICC)
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rgba = enforce_outer_binary_alpha(img, preserve_inner=(mode == "inner-alpha"))

    if mode == "inner-alpha":
        rgba.save(out_path, format="PNG", optimize=True)
        return

    r, g, b, a = rgba.split()
    has_transparency = a.getextrema()[0] == 0

    if not has_transparency:
        pal = rgba.convert("RGB").quantize(
            colors=min(256, colors),
            method=Image.Quantize.MEDIANCUT,
            dither=Image.Dither.NONE,
        )
        pal.save(out_path, format="PNG", optimize=True)
        return

    max_opaque_colors = min(255, max(2, colors - 1))
    raw_pixels = rgba.get_flattened_data() if hasattr(rgba, "get_flattened_data") else rgba.getdata()
    opaque_pixels = [px[:3] for px in raw_pixels if px[3] >= 128]
    fill_bg = opaque_pixels[0] if opaque_pixels else (0, 0, 0)
    rgb_clean = Image.new("RGB", rgba.size, fill_bg)
    rgb_clean.paste(rgba.convert("RGB"), mask=a)

    quantized = rgb_clean.quantize(
        colors=max_opaque_colors,
        method=Image.Quantize.MEDIANCUT,
        dither=Image.Dither.NONE,
    )
    palette = quantized.getpalette() or [0] * 768
    if len(palette) < 768:
        palette = palette + [0] * (768 - len(palette))
    palette[255 * 3 : 255 * 3 + 3] = [0, 0, 0]
    quantized.putpalette(palette)

    q_px = quantized.load()
    a_px = a.load()
    w, h = quantized.size
    for y in range(h):
        for x in range(w):
            if a_px[x, y] < 128:
                q_px[x, y] = 255

    quantized.save(out_path, format="PNG", transparency=255, optimize=True)


def postprocess_image(
    input_path: Path,
    out_path: Path,
    size: int | None,
    mode: str,
    alpha_threshold: int,
    colors: int,
) -> None:
    """Clean and export an externally generated PNG/SVG-raster to PureBDCraft specs."""
    img = Image.open(input_path).convert("RGBA")
    if size is not None:
        w, h = img.size
        if w == h:
            target = (size, size)
        else:
            scale = size / float(w)
            target = (size, max(1, int(round(h * scale))))
        rgb = img.convert("RGB").resize(target, Image.Resampling.LANCZOS)
        alpha = img.getchannel("A").resize(target, Image.Resampling.BICUBIC)
        img = Image.merge("RGBA", (*rgb.split(), alpha))

    img = enforce_outer_binary_alpha(
        img,
        alpha_threshold=alpha_threshold,
        preserve_inner=(mode == "inner-alpha"),
    )
    save_pbdc_png(img, out_path, mode=mode, colors=colors)


# ---------------------------------------------------------------------------
# Canonical PureBDCraft Archetype Spec Builders (observed in Vanilla 1.21 + mods)
# ---------------------------------------------------------------------------

def build_ingot_spec(name: str, fill_hex: str, modid: str) -> dict[str, Any]:
    """Canonical 3/4 isometric chamfered PureBDCraft ingot (bottom-left -> top-right)."""
    base = parse_hex_color(fill_hex)
    stroke = rgb_to_hex(derive_stroke_color(base))
    top_hex = rgb_to_hex(adjust_hsv(base, v_mul=1.18, s_mul=0.88))
    left_hex = fill_hex
    right_hex = rgb_to_hex(adjust_hsv(base, v_mul=0.72, s_mul=1.08))
    return {
        "name": name,
        "output": f"assets/{modid}/textures/item/{name}.png",
        "category": "item",
        "nether": False,
        "transparency": "opaque",
        "parts": [
            {
                "id": "ingot_left_bevel",
                "shape": "polygon",
                "points": [[60, 316], [108, 224], [276, 304], [254, 412]],
                "fill": left_hex,
                "stroke": stroke,
                "inner_glow": {"enabled": True, "opacity": 0.65, "size": 10, "color": "#000000"},
                "inner_shadow": {"enabled": True, "opacity": 0.75, "angle": 135, "distance": 36, "color": "#FFFFFF"},
            },
            {
                "id": "ingot_right_side",
                "shape": "polygon",
                "points": [[276, 304], [420, 206], [452, 294], [254, 412]],
                "fill": right_hex,
                "stroke": stroke,
                "inner_glow": {"enabled": True, "opacity": 0.70, "size": 10, "color": "#000000"},
            },
            {
                "id": "ingot_top_face",
                "shape": "polygon",
                "points": [[108, 224], [272, 114], [420, 206], [276, 304]],
                "fill": top_hex,
                "stroke": stroke,
                "inner_shadow": {"enabled": True, "opacity": 0.85, "angle": 135, "distance": 62, "color": "#FFFFFF"},
                "facets": [
                    {
                        "points": [[108, 224], [272, 114], [326, 148], [164, 250]],
                        "color": "#FFFFFF",
                        "mode": "overlay",
                        "opacity": 0.32,
                    }
                ],
            },
        ],
    }


def build_casing_spec(
    name: str,
    frame_hex: str,
    inner_hex: str,
    style: str,
    rivets: bool,
    modid: str,
) -> dict[str, Any]:
    """Canonical PureBDCraft beveled casing / storage block (Create, Mekanism, Vanilla)."""
    inner_rgb = parse_hex_color(inner_hex)
    inner_stroke = rgb_to_hex(derive_stroke_color(inner_rgb))
    parts: list[dict[str, Any]] = [
        {
            "id": "inner_panel",
            "shape": "rect",
            "x": 54,
            "y": 54,
            "w": 404,
            "h": 404,
            "fill": inner_hex,
            "stroke": "none",
            "inner_glow": {"enabled": True, "opacity": 0.65, "size": 14, "color": "#000000"},
        }
    ]

    if style == "brushed":
        parts[0]["facets"] = [
            {"points": [[54, 150], [150, 54], [250, 54], [54, 250]], "color": "#FFFFFF", "mode": "overlay", "opacity": 0.25},
            {"points": [[210, 458], [458, 210], [458, 290], [290, 458]], "color": "#FFFFFF", "mode": "overlay", "opacity": 0.18},
            {"points": [[280, 458], [458, 280], [458, 458]], "color": "#000000", "mode": "overlay", "opacity": 0.25},
        ]
    elif style == "planks":
        plank_alt = rgb_to_hex(adjust_hsv(inner_rgb, v_mul=0.92, s_mul=1.04))
        for i in range(4):
            py = 60 + i * 98
            parts.append(
                {
                    "id": f"plank_{i}",
                    "shape": "rect",
                    "x": 60,
                    "y": py,
                    "w": 392,
                    "h": 98,
                    "fill": inner_hex if i % 2 == 0 else plank_alt,
                    "stroke": inner_stroke,
                    "inner_shadow": {"enabled": True, "opacity": 0.55, "angle": 135, "distance": 18, "color": "#FFFFFF"},
                }
            )
    elif style == "grille":
        bar_dark = rgb_to_hex(adjust_hsv(inner_rgb, v_mul=0.55, s_mul=1.05))
        for i in range(4):
            gx = 96 + i * 86
            parts.append(
                {
                    "id": f"grille_slot_{i}",
                    "shape": "chamfer_rect",
                    "x": gx,
                    "y": 94,
                    "w": 52,
                    "h": 324,
                    "chamfer": 10,
                    "fill": bar_dark,
                    "stroke": inner_stroke,
                    "inner_glow": {"enabled": True, "opacity": 0.75, "size": 10, "color": "#000000"},
                }
            )
    elif style == "pentagon_port":
        port_dark = rgb_to_hex(adjust_hsv(inner_rgb, v_mul=0.30))
        parts.append(
            {
                "id": "port_ring",
                "shape": "regular_polygon",
                "cx": 256,
                "cy": 256,
                "radius": 132,
                "sides": 5,
                "rotation": -90,
                "fill": rgb_to_hex(adjust_hsv(inner_rgb, v_mul=0.80)),
                "stroke": inner_stroke,
                "inner_shadow": {"enabled": True, "opacity": 0.75, "angle": 135, "distance": 36, "color": "#FFFFFF"},
            }
        )
        parts.append(
            {
                "id": "port_hole",
                "shape": "regular_polygon",
                "cx": 256,
                "cy": 256,
                "radius": 82,
                "sides": 5,
                "rotation": -90,
                "fill": port_dark,
                "stroke": inner_stroke,
            }
        )

    parts.append(
        {
            "id": "outer_frame",
            "shape": "bevel_frame",
            "x": 0,
            "y": 0,
            "w": 512,
            "h": 512,
            "border": 62,
            "fill": frame_hex,
            "stroke": "auto",
            "rivets": rivets,
        }
    )
    return {
        "name": name,
        "output": f"assets/{modid}/textures/block/{name}.png",
        "category": "block",
        "nether": False,
        "transparency": "opaque",
        "background": inner_hex,
        "parts": parts,
    }


def build_tech_chip_spec(name: str, body_hex: str, core_hex: str, pin_hex: str, modid: str) -> dict[str, Any]:
    """Canonical 3/4 isometric chamfered PureBDCraft processor / circuit / disk item."""
    body_rgb = parse_hex_color(body_hex)
    body_stroke = rgb_to_hex(derive_stroke_color(body_rgb))
    wall_hex = rgb_to_hex(adjust_hsv(body_rgb, v_mul=0.68, s_mul=1.08))
    core_rgb = parse_hex_color(core_hex)
    core_stroke = rgb_to_hex(derive_stroke_color(core_rgb))
    pin_rgb = parse_hex_color(pin_hex)
    pin_stroke = rgb_to_hex(derive_stroke_color(pin_rgb))

    parts: list[dict[str, Any]] = [
        {
            "id": "chip_base_wall",
            "shape": "polygon",
            "points": [[62, 266], [256, 390], [450, 266], [450, 316], [256, 442], [62, 316]],
            "fill": wall_hex,
            "stroke": body_stroke,
            "inner_glow": {"enabled": True, "opacity": 0.75, "size": 10, "color": "#000000"},
        }
    ]
    # Contact pins along front-right edge
    for i in range(4):
        ox = 294 + i * 36
        oy = 368 - i * 23
        parts.append(
            {
                "id": f"contact_pin_{i}",
                "shape": "polygon",
                "points": [[ox, oy], [ox + 22, oy - 14], [ox + 22, oy + 16], [ox, oy + 30]],
                "fill": pin_hex,
                "stroke": pin_stroke,
            }
        )
    parts.extend(
        [
            {
                "id": "chip_top_plate",
                "shape": "polygon",
                "points": [[62, 256], [256, 130], [450, 256], [256, 382]],
                "fill": body_hex,
                "stroke": body_stroke,
                "inner_glow": {"enabled": True, "opacity": 0.70, "size": 12, "color": "#000000"},
                "inner_shadow": {"enabled": True, "opacity": 0.80, "angle": 135, "distance": 74, "color": "#FFFFFF"},
            },
            {
                "id": "chip_socket",
                "shape": "polygon",
                "points": [[162, 256], [256, 194], [350, 256], [256, 318]],
                "fill": rgb_to_hex(adjust_hsv(body_rgb, v_mul=0.76)),
                "stroke": body_stroke,
            },
            {
                "id": "tier_core",
                "shape": "regular_polygon",
                "cx": 256,
                "cy": 248,
                "radius": 62,
                "sides": 5,
                "rotation": -90,
                "fill": core_hex,
                "stroke": core_stroke,
                "inner_glow": {"enabled": True, "opacity": 0.75, "size": 10, "color": "#000000"},
                "inner_shadow": {"enabled": True, "opacity": 0.85, "angle": 135, "distance": 42, "color": "#FFFFFF"},
            },
        ]
    )
    return {
        "name": name,
        "output": f"assets/{modid}/textures/item/{name}.png",
        "category": "item",
        "nether": False,
        "transparency": "opaque",
        "parts": parts,
    }


def build_gui_slot_spec(name: str, bg_hex: str, pentagon_hex: str, modid: str) -> dict[str, Any]:
    """Canonical PureBDCraft GUI slot (warm parchment tan + corner pins + centered pentagon)."""
    bg_rgb = parse_hex_color(bg_hex)
    border_hex = rgb_to_hex(adjust_hsv(bg_rgb, v_mul=0.78, s_mul=1.08))
    pin_outer = rgb_to_hex(adjust_hsv(bg_rgb, v_mul=0.84))
    pin_inner = rgb_to_hex(adjust_hsv(bg_rgb, v_mul=1.22, s_mul=0.65))
    parts: list[dict[str, Any]] = [
        {
            "id": "slot_plate",
            "shape": "chamfer_rect",
            "x": 16,
            "y": 16,
            "w": 480,
            "h": 480,
            "chamfer": 28,
            "fill": bg_hex,
            "stroke": border_hex,
        },
        {
            "id": "slot_pentagon",
            "shape": "regular_polygon",
            "cx": 256,
            "cy": 262,
            "radius": 116,
            "sides": 5,
            "rotation": -54,
            "fill": pentagon_hex,
            "stroke": "none",
        },
    ]
    for idx, (px, py) in enumerate([(76, 76), (436, 76), (76, 436), (436, 436)]):
        parts.append(
            {
                "id": f"corner_pin_{idx}",
                "shape": "regular_polygon",
                "cx": px,
                "cy": py,
                "radius": 28,
                "sides": 8,
                "fill": pin_outer,
                "stroke": "none",
            }
        )
        parts.append(
            {
                "id": f"corner_pin_dot_{idx}",
                "shape": "regular_polygon",
                "cx": px,
                "cy": py,
                "radius": 10,
                "sides": 5,
                "fill": pin_inner,
                "stroke": "none",
            }
        )
    return {
        "name": name,
        "output": f"assets/{modid}/textures/gui/sprites/{name}.png",
        "category": "gui",
        "nether": False,
        "transparency": "opaque",
        "background": border_hex,
        "parts": parts,
    }


def cmd_render(args: argparse.Namespace) -> int:
    spec_path = Path(args.spec)
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    mode = spec.get("transparency", "opaque")
    sizes: list[int] = args.sizes or [512]

    if args.out and len(sizes) > 1:
        print("Error: --out can only be used with a single size; use --out-dir for multiple sizes.", file=sys.stderr)
        return 2

    all_warnings: list[str] = []
    for size in sizes:
        img, warnings = render_spec(spec, size=size, strict=args.strict)
        all_warnings.extend(warnings)
        if args.out:
            out_path = Path(args.out)
        else:
            out_dir = Path(args.out_dir or ".")
            rel = spec.get("output")
            if args.multi_res and rel:
                out_path = out_dir / f"{size}x" / rel
            elif rel and len(sizes) == 1:
                out_path = out_dir / rel
            else:
                name = spec.get("name", spec_path.stem)
                out_path = out_dir / f"{name}_{size}x.png"
        save_pbdc_png(img, out_path, mode=mode)
        print(f"Rendered {out_path} ({size}x{size}, {mode})")

    for w in dict.fromkeys(all_warnings):
        print(f"WARNING: {w}", file=sys.stderr)
    return 0


def cmd_batch(args: argparse.Namespace) -> int:
    specs_dir = Path(args.specs_dir)
    out_dir = Path(args.out_dir)
    sizes: list[int] = args.sizes or [128]
    spec_files = sorted(specs_dir.rglob("*.json"))
    if not spec_files:
        print(f"No .json specs found in {specs_dir}", file=sys.stderr)
        return 1

    count = 0
    for spec_path in spec_files:
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        if "parts" not in spec:
            continue
        mode = spec.get("transparency", "opaque")
        rel = spec.get("output") or f"{spec.get('name', spec_path.stem)}.png"
        for size in sizes:
            img, warnings = render_spec(spec, size=size, strict=args.strict)
            target = (out_dir / f"{size}x" / rel) if (args.multi_res or len(sizes) > 1) else (out_dir / rel)
            save_pbdc_png(img, target, mode=mode)
            count += 1
            for w in warnings:
                print(f"WARNING [{spec_path.name}]: {w}", file=sys.stderr)
    print(f"Batch rendered {count} texture(s) from {len(spec_files)} spec file(s).")
    return 0


def cmd_postprocess(args: argparse.Namespace) -> int:
    postprocess_image(
        input_path=Path(args.input),
        out_path=Path(args.out),
        size=args.size,
        mode=args.mode,
        alpha_threshold=args.alpha_threshold,
        colors=args.colors,
    )
    print(f"Post-processed {args.input} -> {args.out} (mode={args.mode}, size={args.size or 'keep'})")
    return 0


def cmd_template(args: argparse.Namespace) -> int:
    kind = args.kind
    if kind == "ingot":
        spec = build_ingot_spec(args.name, args.fill or "#C99D44", args.modid)
    elif kind == "casing":
        spec = build_casing_spec(
            args.name,
            args.frame or "#6E757E",
            args.inner or "#454A52",
            args.style or "brushed",
            not args.no_rivets,
            args.modid,
        )
    elif kind == "tech_chip":
        spec = build_tech_chip_spec(
            args.name,
            args.body or "#5A9EBA",
            args.core or "#45B6CC",
            args.pins or "#D49B35",
            args.modid,
        )
    elif kind == "gui_slot":
        spec = build_gui_slot_spec(
            args.name,
            args.bg or "#9C8D75",
            args.pentagon or "#8C7F69",
            args.modid,
        )
    else:
        raise ValueError(f"Unknown template: {kind!r}")

    text = json.dumps(spec, indent=2) + "\n"
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(text, encoding="utf-8")
        print(f"Wrote {kind} template spec -> {out_path}")
    else:
        print(text)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="PureBDCraft vector-first renderer, templates, and post-processor.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_render = sub.add_parser("render", help="Render a single declarative PureBDCraft JSON spec.")
    p_render.add_argument("spec", help="Path to JSON texture spec.")
    p_render.add_argument("--out", help="Exact output PNG path (single size only).")
    p_render.add_argument("--out-dir", help="Output directory.")
    p_render.add_argument("--sizes", type=int, nargs="+", default=[512], help="Target resolution(s), e.g. 512 256 128 64 32.")
    p_render.add_argument("--multi-res", action="store_true", help="Write under <out-dir>/<size>x/<spec.output>.")
    p_render.add_argument("--strict", action="store_true", help="Fail on style warnings.")
    p_render.set_defaults(func=cmd_render)

    p_batch = sub.add_parser("batch", help="Batch-render all JSON specs in a directory.")
    p_batch.add_argument("specs_dir", help="Directory containing JSON specs.")
    p_batch.add_argument("--out-dir", required=True, help="Pack root or output directory.")
    p_batch.add_argument("--sizes", type=int, nargs="+", default=[128], help="Target resolution(s).")
    p_batch.add_argument("--multi-res", action="store_true", help="Write into <size>x/ subdirectories.")
    p_batch.add_argument("--strict", action="store_true", help="Fail on style warnings.")
    p_batch.set_defaults(func=cmd_batch)

    p_pp = sub.add_parser("postprocess", help="Clean outer edge alpha and export PNG-8/PNG-24 from an existing image.")
    p_pp.add_argument("input", help="Source image path.")
    p_pp.add_argument("--out", required=True, help="Destination PNG path.")
    p_pp.add_argument("--size", type=int, help="Optional target width (square or aspect-preserving).")
    p_pp.add_argument("--mode", choices=["opaque", "inner-alpha"], default="opaque", help="Export mode.")
    p_pp.add_argument("--alpha-threshold", type=int, default=128, help="Alpha threshold for binarization (0-255).")
    p_pp.add_argument("--colors", type=int, default=256, help="Max palette colors for opaque PNG-8.")
    p_pp.set_defaults(func=cmd_postprocess)

    p_tpl = sub.add_parser("template", help="Generate a canonical PureBDCraft declarative JSON spec.")
    p_tpl.add_argument("kind", choices=["ingot", "casing", "tech_chip", "gui_slot"], help="Archetype template.")
    p_tpl.add_argument("--name", required=True, help="Texture name (without .png).")
    p_tpl.add_argument("--modid", default="example", help="Target mod namespace (default: example).")
    p_tpl.add_argument("--out", help="Output JSON spec path (stdout if omitted).")
    p_tpl.add_argument("--fill", help="Primary hex color (ingot).")
    p_tpl.add_argument("--frame", help="Outer bevel frame hex color (casing).")
    p_tpl.add_argument("--inner", help="Recessed interior hex color (casing).")
    p_tpl.add_argument("--style", choices=["brushed", "planks", "grille", "pentagon_port"], default="brushed", help="Casing interior style.")
    p_tpl.add_argument("--no-rivets", action="store_true", help="Disable corner rivets on casing.")
    p_tpl.add_argument("--body", help="Chip body hex color (tech_chip).")
    p_tpl.add_argument("--core", help="Glowing center pentagon hex color (tech_chip).")
    p_tpl.add_argument("--pins", help="Contact pins hex color (tech_chip).")
    p_tpl.add_argument("--bg", help="Slot background hex color (gui_slot, default #9C8D75).")
    p_tpl.add_argument("--pentagon", help="Slot pentagon hex color (gui_slot, default #8C7F69).")
    p_tpl.set_defaults(func=cmd_template)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
