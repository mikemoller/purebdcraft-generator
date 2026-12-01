# PureBDCraft Palettes, Material Families & Component Recipes

*Color discipline ("Don't use flashy or highly saturated colors", "Only use 3 colors when shading", darker-than-primary outlines) comes directly from `BDcraft-Patches/Guides/guides/styleguide_pure_items.png`. Saturation/value targets and GUI tones are calibrated against empirical measurements of Vanilla PureBDcraft 1.21 (`64x`) and modern 1.21 mod patches; all hex values below are original working defaults.*

---

## 1. Color Calibration Rules

1. **Empirical Saturation & Value Sweet Spot (Observed — Vanilla 64x):**
   - Official PureBDcraft items average **HSV `S = 0.42`**, **`V = 0.54`**; blocks average **`S = 0.41`**, **`V = 0.53`**.
   - Keep typical base fills in `S = 0.30–0.75` (`0.08–0.28` for stones, irons, and parchment neutrals).
   - Reserve `S > 0.85` strictly for small emissive accents (LEDs, circuit cores, redstone sparks, active furnace flames).
2. **Headroom for Overlay shading:**
   - Keep base HSV value between `0.35` and `0.82` so both `80%` White Overlay Inner Shadow (top-left highlight) and `80%` Black Overlay Inner Glow (inner border) visibly separate into 3 clear tones.
3. **Outline derivation (darker than primary):**
   - Derive each component's stroke by reducing HSV value by `~45%–60%` and slightly boosting saturation by `~10%` so shadows stay rich instead of muddy.
   - Example: Ruby fill `#C93035` → stroke `#591015` (not `#000000`).
   - Example: Cyan crystal fill `#57C5C2` → stroke `#1C595D`.
   - Example: Oak handle fill `#9B6A41` → stroke `#462C17`.

---

## 2. Cohesive World & Item Material Defaults

| Material | Primary Base | Darker Stroke | Accent / Rivet / Core | Notes |
| --- | --- | --- | --- | --- |
| **Iron / Steel** | `#A8B0B8` | `#404750` | `#CDD4DC` | Cool blue-gray slate; avoid flat neutral gray |
| **Dark Steel / Cast Iron** | `#5A6068` | `#24282E` | `#838B96` | Tool ferrules, gear hubs, Mekanism casings |
| **Brass (Create)** | `#C99D44` | `#634818` | `#E3BE6A` | Warm antique brass; pair with dark oak planks |
| **Copper** | `#C86D44` | `#5E2C18` | `#5C9E82` (patina) | Warm terracotta orange, not neon orange |
| **Bronze** | `#B37D43` | `#523519` | `#D1A46B` | Muted antique gold-brown |
| **Gold / Electrum** | `#D4A53B` | `#694B12` | `#ECD179` | Warm ochre-gold; never `#FFFF00` |
| **Osmium (Mekanism)** | `#72A6C7` | `#2C4B61` | `#A9D2EB` | Cool powder-blue steel |
| **Diamond / Crystal** | `#57C5C2` | `#1C595D` | `#9DE4E1` | Sea-glass cyan; sharp faceted white overlay planes |
| **Ruby / Redstone** | `#C93035` | `#591015` | `#E36B67` | Deep comic crimson; pentagon gem default |
| **Emerald / Jade** | `#3DA35D` | `#164A28` | `#74C989` | Forest-emerald; etched rune on cut gems/blocks |
| **Sapphire / Lapis** | `#3B68B8` | `#182F5E` | `#6F9AE0` | Rich cobalt; distinct from cyan crystal |
| **Amethyst / Magic** | `#8D54B5` | `#3E1F59` | `#BA88DB` | Controlled royal violet; avoid neon magenta |
| **Oak / Wood Handle** | `#9B6A41` | `#462C17` | `#B8865A` | Warm chestnut; pair with dark leather/iron bands |
| **Dark Wood / Leather** | `#6B452A` | `#2E1B0E` | `#8C5F3E` | Bindings, straps, grips, chests |
| **Stone / Cobble** | `#85898E` | `#3B3E42` | `#A5A9AE` | Voronoi interlocking slabs with cool shadow cracks |
| **Deepslate / Basalt** | `#4E525A` | `#1F2126` | `#6D727C` | Layered dark slate for deep ores & heavy frames |
| **Nether / Magma** | `#A83B28` | `#4A140D` | `#D9853B` | **Only material family where curved shapes are allowed** |

---

## 3. PureBDCraft GUI & Tech Tier Palettes (Observed)

### Vanilla & Hybrid Container GUIs
| Role | Hex | Usage |
| --- | --- | --- |
| **Parchment Light** | `#EDE2C3` | Crafting grid diamond cloth, light recipe parchment |
| **Parchment Mid** | `#D5CBAF` | Parchment shadow/fold accents |
| **Slot Backing Tan** | `#9C8D75` | Main player inventory panel & `72×72` JEI/container slot base |
| **Pentagon Slot Fill** | `#8C7F69` | Centered subtle pentagon inside every inventory slot |
| **Wood Frame Base** | `#805E36` | Outer comic wood container border |
| **Wood Frame Lit** | `#997141` | Top & left inner wood frame bevel |
| **Wood Frame Shadow** | `#674B2B` | Bottom & right inner wood frame bevel |
| **Wood Frame Outline** | `#493820` | Crisp outer border around wood frames |
| **Tech Steel Panel** | `#8B9096` | Upper brushed-steel panel for tech mod GUIs (Refined Storage, Mekanism) |
| **Tech Slot Backing** | `#6E737A` | Dark steel grid panel behind tech machine slots |
| **Tech Pentagon Slot** | `#5B6066` | Subtle darker pentagon inside tech machine slots |
| **Blueprint Grid Cyan** | `#1E7DA8` | Tech crafting grid overlay (Refined Storage / digital interfaces) |
| **Button Highlight Blue** | `#6A74B8` | Hovered/focused PureBDCraft comic button fill |

### Tech Mod Progression Tiers (Mekanism / Refined Storage / Thermal)
| Tier | Core Glow Color | Darker Outline | Examples |
| --- | --- | --- | --- |
| **Tier 1 (Basic)** | `#45B852` (or `#969DA6` stone) | `#1A5422` | Basic circuit, basic processor |
| **Tier 2 (Advanced / Improved)** | `#D9682B` (or `#E0B434` gold) | `#6E2C0E` | Advanced circuit, improved processor |
| **Tier 3 (Elite / Advanced)** | `#45B6CC` | `#175260` | Elite circuit, diamond processor |
| **Tier 4 (Ultimate / Creative)** | `#B845A8` | `#54184E` | Ultimate circuit, creative upgrade |

---

## 4. Component Decomposition Patterns

Follow PureBDCraft's rule: *each major shape gets its own outline and shading*.

- **Gems & Crystals:** Asymmetric pentagon (or 3/4 isometric diamond-cut lozenge) + darker stroke + Black Overlay Inner Glow + White Overlay 135° Inner Shadow + 1–2 crisp 30% overlay facets.
- **Ingots:** 3/4 isometric trapezoid brick (top lit plane + front-left midtone bevel + right shadow endcap) — generate via `pbdc_render.py template ingot`.
- **Tech Chips / Circuits / Disks:** 3/4 isometric chamfered octagon/square slab + dark extruded bottom wall + gold contact pins + glowing centered pentagon/octagon tier core — generate via `pbdc_render.py template tech_chip`.
- **Tools & Weapons:** Diagonal bottom-left→top-right; separate outlined pommel, riveted grip wrap, shaft, collar/guard, and multi-facet beveled blade.
- **Metal Blocks & Machine Casings:** 4-piece mitered `bevel_frame` (top/left lit, bottom/right dark) + corner rivets/bolts + recessed interior panel (brushed sheen, planks, grille, or pentagonal axle socket) — generate via `pbdc_render.py template casing`.
- **Organic Overworld Items:** Polygons `≤ 8` sides, every limb/fin/eye/lip outlined and shaded independently.
