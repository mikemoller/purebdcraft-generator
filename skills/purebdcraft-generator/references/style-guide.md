# PureBDCraft Style Guidelines Reference

Primary source: [BDcraft-Patches/Guides](https://github.com/BDcraft-Patches/Guides) — specifically `guides/styleguide_pure_items.png` (© 2021 BDcraft, guide by StickerMonster) and `README.md`. Where community conventions extend beyond the explicit items guide (such as blocks and GUIs), they are explicitly marked as **Convention**.

---

## 1. Visual Identity: Pure vs Vanilla vs Grunge

From `BDcraft-Patches/Guides/README.md`:
- **PureBDCraft:** Vibrant, comic-book style, **cartoony, clean, and smooth**, with stylized reinterpretations of items, blocks, and mobs.
- **VanillaBDCraft:** Same PureBDCraft comic style and geometry, but retains vanilla Minecraft's exact colors and designs.
- **GrungeBDCraft:** Semi-realistic, noisy, and dirty twist on PureBDCraft.

When generating for **PureBDCraft**, avoid photorealistic noise, grit, grunge overlays, and muddy pixel dithering. Keep surfaces clean, crisp, and comic-drawn.

---

## 2. Geometry & Silhouette Rules (Primary Source)

- **No curves (unless Nether):** Avoid smooth circles, ellipses, and Bézier arcs on Overworld/End/tech/fantasy items. Smooth curves are reserved exclusively for **Nether** content (magma, ghast, blaze, nether wart, fleshy/hellish organic elements).
- **8-angle ceiling:** Represent circular or rounded concepts (gems, eyes, coins, apples, gears, vials, spheres) with polygons of **at most 8 sides (octagons)**.
- **Signature pentagon motif:** Prefer **pentagons** (5-sided polygons, often slightly irregular/asymmetric for hand-drawn comic charm) for gems, ores, studs, rivets, particles, crystals, and decorative facets.
- **Per-component construction:** Break complex items into distinct major shapes. Each major shape receives its **own outline and its own shading** (for example: on a fish, the body, lips, eye, and each individual fin are separate outlined/shaded shapes; on a pickaxe, the blade facets, collar/ferrule, leather wraps, shaft, rivets, and pommel are distinct shapes).

---

## 3. Outlines / Strokes (Primary Source)

Every item and major component requires an outline:
- **Color:** Darker shade of the **primary color of that specific component** (e.g., deep crimson for a red gem, dark teal for a cyan diamond blade, dark umber for a wood handle, dark slate for iron). Avoid slapping pure `#000000` outlines onto bright or pastel components unless the material itself is charcoal/obsidian/black.
- **Stroke width by resolution:**
  | Target Resolution | Stroke Width | Notes |
  | --- | --- | --- |
  | `512x` | `4 px` | Authoring master resolution |
  | `256x` | `2 px` | Exact half-scale |
  | `128x` | `1 px` | Minimum crisp outline |
  | `64x` / `32x` / `16x` | `1 px` | Never sub-pixel; re-render or crisp-stroke at 1 px |
- **Position:** `Center`, Blend Mode `Normal`, Opacity `100%`.

---

## 4. Shading, Lighting & Layer Styles (Primary Source)

### Core Shading Principles
- **3-color shading limit:** Use **only 3 colors** (base, light, dark) when shading a part to add depth.
- **Overlay facet technique (PROTIP from guide):** Create crisp black or white polygon shape layers on top of a component and set them to **Overlay** (or `~30%` opacity) to carve hard cel-shaded planes (like the lit top edge and shadowed underside of a pickaxe blade).
- **No gradients:** Never use linear gradients, radial gradients, soft shadows, or feathered airbrush strokes.
- **Light source:** Always from the **top-left corner** of the canvas (`135°` in Photoshop angle coordinates).

### Exact Common PureBDCraft Photoshop Layer Styles (`512x` master)

Transcribed directly from `styleguide_pure_items.png`:

1. **Stroke**
   - Size: `4 px` (at 512x; `2 px` at 256x; `1 px` at ≤128x)
   - Position: `Center`
   - Blend Mode: `Normal`
   - Opacity: `100%`
   - Overprint: unchecked
   - Color: Darker tone of component's primary fill color

2. **Inner Glow** (darkens the inner perimeter of simple items and components)
   - Blend Mode: `Overlay`
   - Opacity: `80%`
   - Noise: `0%`
   - Color: Black (`#000000`)
   - Technique: `Softer`
   - Source: `Edge`
   - Choke: `95%` *(creates a sharp, flat inner band rather than a soft gradient)*
   - Size: `12 px` *(panel shows `12 px` at `512x`; callout text notes `~8 px` for `128x` on simple items — keep the border bold and clearly legible without swallowing thin parts)*

3. **Inner Shadow** (adds crisp top-left highlight depth)
   - Blend Mode: `Overlay`
   - Color: White (`#FFFFFF`)
   - Opacity: `80%`
   - Angle: `135°` *(Use Global Light: unchecked)*
   - Distance: `120 px` *(at 512x; proportionally scale down for smaller/narrow components so the lit band covers roughly 25–40% of the component's top-left interior)*
   - Choke: `0%`
   - Size: `0 px` *(zero blur = razor-sharp cel boundary)*

### Mathematical Equivalent (Used by `pbdc_render.py`)

For RGB channels normalized to `[0, 1]`, Photoshop's **Overlay** blend of base `b` and source `s` is:

```text
overlay(b, s) = 2 * b * s                  if b < 0.5
              = 1 - 2 * (1 - b) * (1 - s)  if b >= 0.5
```

- **Pure black (`s = 0`):** `overlay(b, 0) = 0` when `b < 0.5`, and `2b - 1` when `b >= 0.5`. Blended at `opacity = 0.80`, this deepens midtones richly while keeping colors vibrant rather than muddy gray.
- **Pure white (`s = 1`):** `overlay(b, 1) = 2b` when `b < 0.5`, and `1` when `b >= 0.5`. Blended at `opacity = 0.80`, this lifts top-left facets cleanly without chalky washout.
- **135° Inner Shadow mask:** Shift the binary shape mask `M` down-right by `(+d * cos 45°, +d * sin 45°)` to get `M_shifted`. The exposed top-left strip `M AND (NOT M_shifted)` receives White in Overlay mode at `80%`.

---

## 5. Color Discipline (Primary Source)

- **Avoid flashy or highly saturated colors.** PureBDCraft looks vibrant through **clean value contrast** (crisp dark outlines + Overlay highlights + bold geometric shapes), not neon HSV saturation (`S = 100%`).
- Keep typical base fills in moderate-to-rich saturation (`~35%–75%` HSV saturation; reserve `>80%` only for tiny glowing accents like redstone dust, magic runes, or emissive cores).
- Never use pure `#FFFFFF` or pure `#000000` as large base fill colors (otherwise Overlay highlights/shadows have no headroom!).

---

## 6. Transparency, Anti-Aliasing & Export Settings (Primary Source)

- **Work in 512x vector:** Author shapes with vector geometry at `512×512` so downscales to `256x`, `128x`, `64x`, and `32x` remain sharp.
- **No outer anti-aliasing:** Minecraft extrudes 2D item textures into 3D pixel-thick meshes. Any semi-transparent pixel (`1 <= alpha <= 254`) on an outer edge renders as a solid dark fringe or floating gap in-game.
- **Inner transparency only:** Semi-transparent pixels are allowed **only inside** an opaque border (e.g., glass bottle interiors, fluid gauges, translucent crystals), never on the outer silhouette.
- **Export format (Photoshop Save for Web reference):**
  - **Fully opaque items** (binary cutout only): `PNG-8`, `Perceptual`, `256` colors, `No Dither`, `Transparency: ON`, `Matte: None`, `No Transparency Dither`, `Interlaced: OFF`, `Embed Color Profile: OFF`.
  - **Items with inner transparency:** `PNG-24`, `Transparency: ON`, `Interlaced: OFF`, `Embed Color Profile: OFF` (outer silhouette still binary alpha!).

---

## 7. Blocks, Ores & GUIs (Community Conventions)

*Note: `BDcraft-Patches/Guides` currently publishes the visual guide for Items. The rules below are **Conventions** observed across PureBDCraft and the official `BDcraft-Patches` repositories (`Sphaxified`, `Pure-ThermalFoundation`, `Pure-JEI`, `Pure-IronChests`).*

- **Seamless tiling (Convention):** Full-cube block textures must tile cleanly across all 4 edges with zero visible seam lines. Verify with a `3×3` tiled preview.
- **Pentagonal & angular block motifs (Convention):**
  - **Stone / Ore / Cobblestone:** Built from interlocking angular/pentagonal slabs and bevelled plates with dark recessed mortar/cracks; ore deposits are pentagonal crystals/veins embedded in the stone facets with top-left specular highlights.
  - **Wood / Planks:** Bold angular grain facets, notched plank seams, dark bevelled gaps, occasional angular nail/peg heads.
  - **Metal / Machine Casings:** Heavy bevelled comic frames, chamfered corners (45° cuts), pentagonal bolts/rivets in corners, crisp recessed vents or indicator panels.
  - **Foliage / Organic:** Overlapping angular leaf polygons (no soft painterly blobs), clear 3-tone clusters.
- **GUIs & HUDs (Convention):**
  - Comic-panel framing with bold dark borders, chamfered/bevelled corners, clean flat panel fills (typically warm neutral grays/tans or dark comic slate depending on the mod theme), and crisp recessed inventory slots with top-left dark inner shadow + bottom-right subtle light bevel so slots read as sunken.
  - Keep GUI pixel alignment exact to the mod's UV coordinates! Never shift slot positions, button bounds, or progress bar sprites by even 1 pixel.
