# PureBDCraft Palettes, Material Families & Component Recipes

*Note: Color discipline ("Don't use flashy or highly saturated colors", "Only use 3 colors when shading", darker-than-primary outlines) comes directly from `BDcraft-Patches/Guides/guides/styleguide_pure_items.png`. The concrete hex palettes and material recipes below are **original working defaults** calibrated to honor those rules so generated packs stay cohesive without copying BDcraft assets.*

---

## 1. Color Calibration Rules

1. **Moderate-to-rich saturation, never neon:**
   - Keep base HSV saturation in `35%–75%` for most materials (`10%–30%` for stones, irons, and neutrals).
   - Avoid `#FF0000`, `#00FF00`, `#0000FF`, `#00FFFF`, `#FF00FF`.
2. **Headroom for Overlay shading:**
   - Keep base HSV value (brightness) between `35%` and `82%` so both the `80%` White Overlay Inner Shadow (top-left highlight) and `80%` Black Overlay Inner Glow (inner border) visibly separate into 3 clear tones.
3. **Outline derivation (darker than primary):**
   - Derive each component's stroke by reducing HSV value by `~45%–60%` and slightly shifting hue toward cooler shadows (or slightly boosting saturation by `~5–10%` so shadows stay rich instead of muddy).
   - Example: Ruby fill `#C83232` → stroke `#5A1114` (not `#000000`).
   - Example: Cyan crystal fill `#56C2BE` → stroke `#1D5658`.
   - Example: Oak handle fill `#9B6B43` → stroke `#462B18`.

---

## 2. Cohesive Material Palette Defaults (Convention)

| Material | Primary Base | Darker Stroke | Accent / Rivet / Core | Notes |
| --- | --- | --- | --- | --- |
| **Iron / Steel** | `#A8B0B8` | `#404750` | `#CDD4DC` | Cool blue-gray slate; avoid flat neutral gray |
| **Dark Steel / Cast Iron** | `#5A6068` | `#24282E` | `#838B96` | Good for tool ferrules, gear hubs, machine frames |
| **Copper** | `#C86D44` | `#5E2C18` | `#5C9E82` (patina) | Warm terracotta orange, not neon orange |
| **Bronze** | `#B37D43` | `#523519` | `#D1A46B` | Muted antique gold-brown |
| **Gold / Electrum** | `#D4A53B` | `#694B12` | `#ECD179` | Warm ochre-gold; never `#FFFF00` |
| **Diamond / Crystal** | `#57C5C2` | `#1C595D` | `#9DE4E1` | Sea-glass cyan; sharp faceted white overlay planes |
| **Ruby / Redstone** | `#C93035` | `#591015` | `#E36B67` | Deep comic crimson; pentagon gem default |
| **Emerald / Jade** | `#3DA35D` | `#164A28` | `#74C989` | Forest-emerald; avoid neon lime |
| **Sapphire / Lapis** | `#3B68B8` | `#182F5E` | `#6F9AE0` | Rich cobalt; distinct from cyan crystal |
| **Amethyst / Magic** | `#8D54B5` | `#3E1F59` | `#BA88DB` | Controlled royal violet; avoid magenta neon |
| **Oak / Wood Handle** | `#9B6A41` | `#462C17` | `#B8865A` | Warm chestnut; pair with dark leather/iron bands |
| **Dark Wood / Leather** | `#6B452A` | `#2E1B0E` | `#8C5F3E` | Bindings, straps, grips, chests |
| **Stone / Cobble** | `#85898E` | `#3B3E42` | `#A5A9AE` | Angular interlocking slabs with cool shadow cracks |
| **Deepslate / Basalt** | `#4E525A` | `#1F2126` | `#6D727C` | High-contrast dark base for deep ores/machines |
| **Nether / Magma** | `#A83B28` | `#4A140D` | `#D9853B` | **Only material family where curved shapes are allowed** |

---

## 3. Component Decomposition Patterns

Follow PureBDCraft's rule: *each major shape gets its own outline and shading*.

### Gems & Crystals
- Outer shape: slightly asymmetric **pentagon** (or hexagon/octagon for specific crystals).
- Layer styles: darker primary stroke + Black Overlay Inner Glow + White Overlay 135° Inner Shadow.
- Facet overlays: 1 crisp white overlay triangle/quad (`~30%`) on the upper-left facet + 1 crisp black overlay polygon (`~30%`) on the lower-right facet.

### Ingots & Bars
- Chunky isometric trapezoidal bar built strictly from straight segments:
  - Top face (lightest — catches 135° light)
  - Front-left bevel face (midtone)
  - Front-right shadow face (darkest — 30% black overlay)
- Optional stamped pentagonal emblem or recess on top face.

### Tools & Weapons (Pickaxe, Sword, Axe, Wrench, Hammer)
- Orient diagonally bottom-left to top-right (matching standard Minecraft item orientation).
- Decompose into **separate outlined parts**:
  1. Wooden/metal shaft (segmented if wrapped)
  2. Pommel cap (pentagon/diamond polygon at bottom-left)
  3. Grip bindings / rivets (dark bands + tiny bright 2–3px square/pentagonal rivets)
  4. Collar / guard / ferrule (dark metal connector where head meets handle)
  5. Head / blade (faceted angular geometry with crisp white 30% overlay along the cutting/top-left bevel and dark 30% overlay along the lower-right plane)

### Gears, Circuits & Tech Parts
- Hub: octagon or pentagon center ring + dark inner hole.
- Teeth: 6 to 8 chunky trapezoidal teeth (straight edges only, never rounded fillets), each shaded consistently with the 135° top-left light source.
- Machine casings: chamfered outer frame + recessed center panel + 4 corner pentagon bolts.

### Organic Items (Fish, Food, Plants)
- Overworld/End organic items STILL obey **"no curves, ≤8 angles"**:
  - Build bodies from 6–8 sided polygons.
  - Separate eyes (pentagon/octagon sclera + dark pupil + tiny white top-left catchlight), mouth/lips, fins/leaves/stems as independent outlined shapes.
- Nether organic items may use curved organic silhouettes while retaining darker-than-primary outlines, 3-tone shading, top-left lighting, and zero outer anti-aliasing.
