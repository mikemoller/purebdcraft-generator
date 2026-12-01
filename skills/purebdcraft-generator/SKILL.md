---
name: purebdcraft-generator
description: >-
  Generate, convert, validate, and package PureBDCraft-style Minecraft resource
  packs and mod support patches grounded in BDcraft-Patches/Guides. Use whenever
  asked to create PureBDCraft / Sphax textures (items, blocks, tools, ores,
  ingots, machines, GUIs), build a PureBDCraft mod patch or multi-resolution
  resource pack (512x/256x/128x/64x/32x), post-process AI/SVG textures to remove
  anti-aliased edge halos, or audit existing textures against official BDcraft
  style guidelines and Terms of Use.
---

# PureBDCraft Resource Pack Generator

Creates cohesive comic-book Minecraft resource packs and mod support patches that follow the official [BDcraft-Patches/Guides](https://github.com/BDcraft-Patches/Guides) style specification (`styleguide_pure_items.png`, `README.md`, `TermsOfUse.txt`) and `BDcraft-Patches` multi-resolution pack conventions.

## Non-Negotiable Style Rules

Every texture you generate or approve must satisfy these primary rules from `BDcraft-Patches/Guides`:

1. **No curves (except Nether content).** Build all forms from faceted polygons with **at most 8 sides (octagons)** for rounded shapes — and favor the **pentagon** whenever appropriate. Curves are permitted **only** for Nether-themed textures.
2. **Per-component outlines and shading.** Decompose objects into distinct major parts (e.g., blade, guard, grip, rivets, pommel; or body, fins, lips, eye). Each major part gets its own outline and shading.
3. **Darker-than-primary outlines with resolution-locked widths.** Outlines must be a **darker shade of that part's primary color** (not uniform pure `#000000` on light/colored parts), centered on the edge:
   - `512x` → **4 px**
   - `256x` → **2 px**
   - `128x` and lower (`64x`, `32x`, `16x`) → **1 px**
4. **3-color flat shading, never gradients.** Shade each part with **at most 3 tones** (base, light, dark). Use crisp black/white overlay shape layers (`~30%` opacity or Photoshop Overlay blend) — **never** linear/radial gradients or soft airbrush blurs.
5. **Top-left light source (135°).** Light always enters from the **top-left corner** of the canvas.
6. **Signature PureBDCraft layer styles (at 512x):**
   - **Stroke:** `4 px`, Center, Normal, `100%` (darker primary color).
   - **Inner Glow:** Black `#000000`, Overlay `80%`, Edge, Choke `95%`, Size `12 px` (`~8 px` at `128x` for simple items/components).
   - **Inner Shadow:** White `#FFFFFF`, Overlay `80%`, Angle `135°`, Distance `120 px` (scales with shape), Choke `0%`, Size `0 px` (razor-sharp hard edge).
7. **Controlled saturation.** Never use flashy, neon, or hyper-saturated colors. Keep palettes grounded and harmonious with PureBDCraft's comic palette.
8. **Author in 512x vector, export with zero outer anti-aliasing.**
   - Outer silhouette edges must have **hard 1-bit binary alpha** (0 or 255). Minecraft's extruded item renderer turns semi-transparent outer pixels into ugly dark/floating fringe artifacts.
   - Use partial transparency **only on inner parts** (glass, vials, liquid cores, energy overlays).
   - Export fully opaque items as **PNG-8 (256 colors, Perceptual/Adaptive, No Dither, binary transparency, no ICC profile)** and items with inner transparency as **PNG-24 (RGBA, binary outer silhouette, no ICC profile)**.

Full rules, block/GUI conventions, and exact Photoshop-to-math formulas: [references/style-guide.md](references/style-guide.md).

## Workflow

### 1. Inspect Target Assets & Pack Scope

Determine:
- Target Minecraft version → look up exact `pack_format` (or `min_format`/`max_format` for 1.21.9+) in [references/pack-structure.md](references/pack-structure.md).
- Target resolutions (default: author at `512x`, export requested targets such as `128x`, `64x`, `32x`, `256x`, `512x`).
- Source textures to replace:
  - If patching a mod `.jar`, extract its texture inventory first:
    ```bash
    python scripts/pbdc_pack.py inspect-jar path/to/mod.jar --out manifest.json
    ```
  - If creating custom assets (e.g., KubeJS / datapack / custom mod), read the existing asset paths and vanilla/mod textures so every path (`assets/<modid>/textures/item/...`, `textures/block/...`, `textures/gui/...`), aspect ratio, and `.png.mcmeta` animation frame layout matches 1:1.

### 2. Choose the Generation Path per Texture

| Asset Category | Recommended Path | Why |
| --- | --- | --- |
| Gems, ingots, nuggets, dusts, gears, ores, tools, weapons, machines, tiles, blocks, GUI widgets, icons | **Declarative vector JSON + `pbdc_render.py`** | Exact polygons (≤8 sides), exact 135° Inner Shadow + Inner Glow + 3-tone overlay facets, exact `4/2/1 px` strokes per resolution, zero edge AA halos |
| Complex organic mobs, paintings, detailed creatures or intricate multi-element foods | **Image generation / hand-authored SVG → `pbdc_render.py postprocess`** | Captures organic silhouettes, then strips outer AA fringe, enforces palette discipline, and exports crisp multi-res PNG-8/PNG-24 |

For palette selection and material recipes (metals, gems, woods, stones, Nether): read [references/palette-and-materials.md](references/palette-and-materials.md).

### 3. Generate Textures (Vector-First 512x Pipeline)

Write declarative JSON specs (see [examples/ruby_gem.json](examples/ruby_gem.json), [examples/crystal_pickaxe.json](examples/crystal_pickaxe.json), [examples/angular_fish.json](examples/angular_fish.json)) and render all target resolutions directly from the 512x vector source:

```bash
# Render one spec to 512x, 256x, 128x, 64x, 32x with resolution-exact strokes
python scripts/pbdc_render.py render spec.json --out-dir ./build --sizes 512 256 128 64 32

# Batch-render a directory of specs directly into a pack tree
python scripts/pbdc_render.py batch ./specs --out-dir ./pack --size 128
```

When post-processing externally generated PNGs (image-gen / SVG exports):

```bash
python scripts/pbdc_render.py postprocess input.png --out output.png --size 128 --mode opaque
# For items with semi-transparent inner parts (glass, potions):
python scripts/pbdc_render.py postprocess input.png --out output.png --size 128 --mode inner-alpha
```

### 4. Assemble the Resource Pack

Scaffold `pack.mcmeta`, `pack.png`, and directory layout (single-resolution pack or BDcraft-style multi-resolution repo with `src/`, `512x/`, `256x/`, `128x/`, `64x/`, `32x/`):

```bash
python scripts/pbdc_pack.py init ./my-patch --mc-version 1.21.1 --author "YourName" --title "MyMod PureBDCraft Patch"
python scripts/pbdc_pack.py zip ./my-patch --out MyMod-PureBDCraft-128x-1.21.1.zip
```

Preserve all `.png.mcmeta` files for animated textures, and match animation strip dimensions (`height = width * frames`).

### 5. Mandatory Audit & Visual Review Gate

Never ship textures without passing **both** automated auditing and visual inspection:

1. **Automated compliance audit:**
   ```bash
   python scripts/pbdc_audit.py ./my-patch --resolution 128 --strict
   ```
   Catches outer anti-aliasing / partial-alpha edge halos, non-power-of-two dimensions, excessive color saturation, gradient/color-count bloat, embedded ICC profiles, and invalid `pack.mcmeta`.
2. **Visual contact sheet review:**
   ```bash
   python scripts/pbdc_pack.py sheet ./my-patch --out contact_sheet.png
   ```
   Open `contact_sheet.png` and inspect every texture visually against the checklist below. Fix any rounded non-Nether shapes, soft gradients, washed-out/neon colors, inconsistent light direction, or muddy downscales before finishing.

### 6. Respect BDcraft Terms of Use

Before publishing or distributing any pack or mod patch, check [references/licensing-and-terms.md](references/licensing-and-terms.md):
- Never bundle or redistribute original PureBDCraft textures outside BDcraft's Mod Support Patch exception rules.
- Credit `BDcraft.net` properly when using or referencing PureBDCraft conventions/assets in permitted contexts.

## Pre-Delivery Checklist

- [ ] Every non-Nether shape uses clean polygons (`≤ 8` sides; pentagons favored) — no smooth circles or Bézier curves.
- [ ] Every major component has its own darker-than-primary outline (`4 px` @ 512x, `2 px` @ 256x, `1 px` @ ≤128x) and independent shading.
- [ ] Shading uses at most 3 tones per part, flat cel planes only (no gradients), light strictly from top-left (`135°`).
- [ ] Colors are vibrant yet controlled (no neon/flashy oversaturation).
- [ ] Outer silhouette edges have strict binary alpha (`0` or `255`); inner transparency used only where materials require it.
- [ ] Opaque items exported as PNG-8 (no dither, no ICC); inner-transparent items exported as PNG-24 (no ICC).
- [ ] `pack.mcmeta` matches target Minecraft `pack_format` (or `min_format`/`max_format` for 1.21.9+); all mod asset paths and `.mcmeta` animations verified.
- [ ] `pbdc_audit.py` passes with zero errors and `contact_sheet.png` visually inspected.
