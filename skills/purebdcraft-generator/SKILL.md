---
name: purebdcraft-generator
description: >-
  Generate, convert, validate, and package PureBDCraft-style Minecraft resource
  packs and mod support patches grounded in BDcraft-Patches/Guides and empirical
  analysis of Vanilla PureBDcraft 1.21 and modern mod patches. Use whenever asked
  to create PureBDCraft / Sphax textures (items, blocks, tools, ores, ingots,
  machines, tech chips, GUIs), build a PureBDCraft mod patch or multi-resolution
  resource pack (512x/256x/128x/64x/32x), post-process AI/SVG textures to remove
  anti-aliased edge halos, or audit existing textures against official BDcraft
  style guidelines and Terms of Use.
---

# PureBDCraft Resource Pack Generator

Creates cohesive comic-book Minecraft resource packs and mod support patches grounded in [BDcraft-Patches/Guides](https://github.com/BDcraft-Patches/Guides) (`styleguide_pure_items.png`, `README.md`, `TermsOfUse.txt`) and empirical design conventions from Vanilla PureBDcraft 1.21 and modern 1.21 mod patches (Create, Mekanism, Refined Storage, Actually Additions, JEI, Curios).

## Non-Negotiable Style Rules

Every texture you generate or approve must satisfy these core rules:

1. **No curves (except Nether content).** Build Overworld, End, and tech forms from faceted polygons with **at most 8 sides (octagons)** — and favor **pentagons** for gems, ores, studs, rivets, ports, GUI slots, and HUD icons. Curves are reserved strictly for **Nether** assets (netherrack veins, magma, flames, soul sand, nether wart).
2. **Per-component outlines and shading.** Break objects into distinct major parts (blade, collar, grip wrap, rivets, pommel; or body, fins, lips, eye). Each major part gets its own outline and shading.
3. **Darker-than-primary outlines with resolution-locked widths.** Outlines are a **darker shade of each part's primary color** (not flat `#000000` on colored parts), centered on the edge:
   - `512x` → **4 px** | `256x` → **2 px** | `128x` and lower (`64x`, `32x`, `16x`) → **1 px**
4. **3-color flat shading, never gradients.** Shade each part with **at most 3 tones** (base, light, dark) using crisp black/white Overlay shape layers (`~30%` opacity) — **never** gradients or soft blurs.
5. **Top-left light source (`135°`).** Light always enters from the top-left corner across items, blocks, mitered casing bevels, and GUIs.
6. **Signature PureBDCraft layer styles (at `512x`):**
   - **Stroke:** `4 px`, Center, Normal, `100%` (darker primary color).
   - **Inner Glow:** Black `#000000`, Overlay `80%`, Edge, Choke `95%`, Size `12 px` (`~8 px` at `128x`).
   - **Inner Shadow:** White `#FFFFFF`, Overlay `80%`, Angle `135°`, Distance `120 px` (scaled to part), Choke `0%`, Size `0 px` (razor-sharp hard edge).
7. **Controlled saturation.** Official PureBDcraft averages HSV **`S ≈ 0.42`, `V ≈ 0.54`**. Avoid neon/flashy colors; get vibrancy from bold value contrast and clean geometry.
8. **Author in 512x vector, export with zero outer anti-aliasing.**
   - Outer silhouettes must have **strict binary alpha (`0` or `255`)** — 100% of Vanilla PureBDcraft items have zero outer AA fringe and `≤ 256` colors.
   - Use partial transparency **only on inner parts** (glass, ice, fluids, potion interiors).
   - Export opaque items/blocks as **PNG-8 (≤256 colors, No Dither, binary transparency, no ICC profile, non-interlaced)** and inner-alpha items as **PNG-24 (RGBA, binary outer silhouette, no ICC profile)**.

## Canonical Archetypes (Match Vanilla PureBDcraft)

Read [references/visual-grammar.md](references/visual-grammar.md) before authoring blocks, tech items, or GUIs:

- **Ingots:** 3/4 isometric chamfered trapezoid angled bottom-left → top-right (top lit, left midtone, right dark).
- **Tech chips / processors / circuits / disks:** 3/4 isometric chamfered slab with dark extruded 3D bottom wall, gold contact pins, and glowing tier-colored **pentagon/octagon core**.
- **Tools / weapons:** Diagonal bottom-left (pommel) → top-right (tip) with faceted pommel, riveted grip, collar, and beveled blade.
- **Potions:** Hollow outlined octagonal glass + cork (`potion.png`) over white tintable `potion_overlay.png`.
- **Natural stone & ores:** Voronoi interlocking angular flagstones (`tile_wrap: true`) with embedded faceted **pentagon** ore crystals and recessed bottom-right pocket shadows. Break terrain tiling with weighted `blockstates` variants (`pbdc_pack.py blockstate-variants`).
- **Metal blocks & tech casings:** 4-piece **45°-mitered beveled frame** (`bevel_frame`: top/left lit, bottom/right shadowed), corner rivets/bolts, and recessed panel (diagonal brushed sheen, planks, grille, or **pentagonal** axle socket).
- **GUIs:** Author at **`4×` scale** (`1024×1024` container sheets, `72×72` slot sprites) even for `32x`/`64x` packs. Keep player inventory in PureBDCraft's warm **wood frame + parchment tan (`#9C8D75`) + centered darker pentagon slots (`#8C7F69`)**; style upper tech panels in brushed steel-gray (`#8B9096`) with chamfered frames and `nine_slice` wide-endcap buttons (`left: 10, right: 10`).

Full rules & layer math: [references/style-guide.md](references/style-guide.md) | Palettes & GUI tokens: [references/palette-and-materials.md](references/palette-and-materials.md) | Pack formats & CTM: [references/pack-structure.md](references/pack-structure.md).

## Workflow

### 1. Inspect Target Assets & Pack Scope

- Determine target Minecraft version(s) → check [references/pack-structure.md](references/pack-structure.md) (for MC `1.21.0–1.21.11`, use `--mc-range 1.21-1.21.11` to emit universal `pack_format` + `supported_formats` + `min_format`/`max_format`).
- If patching a mod `.jar`, extract its exact asset manifest first:
  ```bash
  python scripts/pbdc_pack.py inspect-jar path/to/mod.jar --out manifest.json
  ```

### 2. Generate Textures (Vector-First 512x + Archetype Templates)

Use `pbdc_render.py` for deterministic, resolution-exact PureBDCraft rendering (with built-in `bevel_frame`, `chamfer_rect`, `regular_polygon`, `polygon`, `tile_wrap: true`, and canonical archetype templates):

```bash
# Generate canonical PureBDCraft specs from built-in templates:
python scripts/pbdc_render.py template ingot --name brass_ingot --fill "#C99D44" --out specs/brass_ingot.json
python scripts/pbdc_render.py template casing --name steel_casing --frame "#6E757E" --inner "#3D4249" --style grille --out specs/steel_casing.json
python scripts/pbdc_render.py template tech_chip --name elite_circuit --body "#5A9EBA" --core "#45B6CC" --out specs/elite_circuit.json
python scripts/pbdc_render.py template gui_slot --name slot --out specs/slot.json

# Render specs natively at each target resolution (exact 4/2/1px outlines):
python scripts/pbdc_render.py batch ./specs --out-dir ./my-patch --sizes 128 --strict
python scripts/pbdc_render.py batch ./specs --out-dir ./my-patch-repo --sizes 512 256 128 64 32 --multi-res --strict
```

For complex organic mobs/illustrations generated externally (image model or SVG), always clean outer alpha & export format:

```bash
python scripts/pbdc_render.py postprocess raw.png --out out.png --size 128 --mode opaque
# Preserve translucent inner glass/fluids while keeping binary outer silhouette:
python scripts/pbdc_render.py postprocess raw_glass.png --out out.png --size 128 --mode inner-alpha
```

### 3. Assemble Resource Pack, Variants & Metadata

```bash
python scripts/pbdc_pack.py init ./my-patch --mc-version 1.21.1 --mc-range 1.21-1.21.11 --modid mymod --title "MyMod PureBDCraft Patch" --author "YourName"
# Optional: add weighted random blockstate variants to eliminate terrain tiling grids
python scripts/pbdc_pack.py blockstate-variants ./my-patch --modid mymod --block slate_stone --variants 4 --weights 50 30 15 5 --rotate-y
python scripts/pbdc_pack.py zip ./my-patch --out MyMod-PureBDCraft-128x-1.21.zip
```

### 4. Mandatory Audit & Visual Review Gate

Never finish without running **both** automated compliance auditing and visual inspection:

1. **Automated audit:**
   ```bash
   python scripts/pbdc_audit.py ./my-patch --resolution 128 --strict
   # Optional: verify coverage against the source mod .jar
   python scripts/pbdc_audit.py ./my-patch --resolution 128 --against-jar path/to/mod.jar
   ```
2. **Visual inspection:**
   ```bash
   python scripts/pbdc_pack.py sheet ./my-patch --out contact_sheet.png
   python scripts/pbdc_pack.py tile-check ./my-patch/assets/mymod/textures/block/slate_stone.png --out tile_check.png
   ```
   Open `contact_sheet.png` (and `tile_check.png` for blocks) and verify silhouettes, light direction (`135°`), color cohesion, pentagon motifs, and seamless tiling.

### 5. Respect BDcraft Terms of Use

Before distributing any pack or mod patch, check [references/licensing-and-terms.md](references/licensing-and-terms.md). Never redistribute original PureBDCraft files outside BDcraft's Mod Support Patch exception rules, and credit `https://bdcraft.net` properly where required.

## Pre-Delivery Checklist

- [ ] Non-Nether geometry uses clean polygons (`≤ 8` sides; pentagons favored); curves used only on Nether assets.
- [ ] Every major component has its own darker-than-primary outline (`4 px` @ 512x, `2 px` @ 256x, `1 px` @ ≤128x) and independent 3-tone shading.
- [ ] Zero gradients; light strictly from top-left (`135°`); mitered casing frames lit top/left, shadowed bottom/right.
- [ ] Controlled saturation (target median `S ≈ 0.40–0.45`; no neon slabs); items `≤ 256` unique RGB colors.
- [ ] Zero semi-transparent outer edge pixels; opaque items exported as PNG-8 (no dither, no ICC, non-interlaced), inner-alpha items as PNG-24.
- [ ] Container GUIs scaled `4×` (`1024×1024`) with warm wood + tan pentagon player inventory slots and exact UV alignment.
- [ ] `pack.mcmeta` (plus any `.png.mcmeta` animations, `nine_slice`, `ctm`, `overlays`, and `blockstates`) validated.
- [ ] `pbdc_audit.py` passes cleanly and `contact_sheet.png` / `tile_check.png` visually reviewed.
