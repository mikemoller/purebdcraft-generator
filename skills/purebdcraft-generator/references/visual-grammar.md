# PureBDCraft Visual Grammar & Archetypes

Empirical design reference distilled from inspecting the official Vanilla PureBDcraft 1.21 pack (`32x`/`64x`) alongside 11 modern MC 1.21 PureBDcraft mod patches (Create 6, Mekanism, Mekanism Generators, Refined Storage, Actually Additions, CC:Tweaked, Patchouli, JEI, Curios, AppleSkin, Xaero's Minimap).

Where a rule originates from [BDcraft-Patches/Guides](https://github.com/BDcraft-Patches/Guides), it is marked **(Guide)**. Patterns observed directly in official PureBDcraft and community mod patches are marked **(Observed)**.

---

## 1. Empirical Pixel & Technical Baseline (Observed — Vanilla 64x MC 1.21)

Measurements across 4,232 PNGs (563 items, 1,175 blocks, 499 GUIs, 673 entities, 254 particles):

| Metric | Measured Value | Takeaway for Generation |
| --- | --- | --- |
| PNG-8 (`P`) usage | **82.5%** (3,492 / 4,232 PNGs) | Export opaque & binary-cutout textures as PNG-8 (no dither) |
| Embedded ICC profiles | **0** (0.0%) | Never embed color profiles |
| Interlaced PNGs | **0** (0.0%) | Never interlace |
| Outer anti-aliasing on items | **0 / 563** (0.0%) | Outer item silhouettes must be 100% binary alpha (`0` or `255`) |
| Items with ≤ 256 unique RGB colors | **563 / 563** (100.0%) | Keep every item within a 256-color palette ceiling |
| Item HSV Saturation (mean / median) | **0.418 / 0.419** | Rich, controlled comic color — never neon |
| Item HSV Value (mean) | **0.543** | Mid-range value preserves headroom for Overlay highlights & shadows |
| Block HSV Saturation (mean / median) | **0.414 / 0.444** | Cohesive earth/stone/metal saturation across worlds |
| Block HSV Value (mean) | **0.526** | Balanced contrast so items & UI pop over world terrain |
| Animations (`interpolate: false` vs `true`) | **68% false / 32% true** | Default to crisp frame steps (`frametime: 1–2`); interpolate only fluids/glows |
| Container GUI sheet resolution | **`1024×1024`** (4× vanilla `256×256`) | Author GUIs at 4× (`72×72` per `18×18` slot) even in `32x`/`64x` packs |

---

## 2. Canonical Item Perspectives & Archetypes (Observed)

PureBDCraft does not draw every item flat front-on. Matching each category's canonical perspective makes modded items feel immediately native beside vanilla PureBDCraft:

### Ingots & Metal Bars
- **Perspective:** 3/4 isometric chamfered trapezoid brick, angled **bottom-left → top-right**.
- **3-plane lighting:** Bright top table face (catches 135° light), midtone front-left bevel, darkest shadowed right/front-right end face, plus a crisp highlight ridge along the top-left edge and a darker-than-primary outline.
- Used identically across vanilla (`iron`, `gold`, `copper`, `netherite`) and tech mods (`brass`, `osmium`, `steel`, `quartz_enriched_iron`).

### Gems, Crystals, Dusts & Nuggets
- **Cut gems (diamond / emerald):** Isometric 3/4 faceted diamond-cut lozenge angled bottom-left → top-right; special gems (like emerald) carry a faint stylized rune etched into the top table facet.
- **Redstone / Ruby / Simple gems:** Slightly asymmetric **pentagon** with darker inner glow and hard 135° top-left inner shadow **(Guide + Observed)**.
- **Nuggets:** Sharp downward-pointing triangular/kite crystal shard split cleanly into a lit left facet and shadowed right facet.
- **Raw ores:** Chunky angular rock matrix (muted warm/cool stone gray) inlaid with bright faceted metal veins/chunks.
- **Lapis / Paired crystals:** Two tilted chunky angular crystal bars side by side.

### Tools, Weapons & Handheld Tech (Pickaxes, Swords, Axes, Wrenches, Configurators)
- **Orientation:** Strictly diagonal **bottom-left (pommel) → top-right (head/tip)**.
- **Required part decomposition (Guide + Observed):**
  1. Faceted metallic pommel cap at bottom-left
  2. Wrapped/ribbed grip band with 2–3 small square/pentagonal rivets
  3. Wooden or composite shaft with darker underside overlay
  4. Guard / ferrule / collar joining shaft to head
  5. Angular faceted head/blade with crisp white Overlay edge highlight along the upper-left bevel and dark Overlay shadow along the lower-right plane

### Tech Parts: Circuits, Processors, Storage Disks, Cores & Upgrades
Observed consistently across Mekanism, Refined Storage, and Create:
- **Perspective:** 3/4 isometric chamfered octagonal/square chip slab viewed from above-left, showing a **dark extruded 3D side wall** along the bottom edges.
- **Details:** Gold/copper contact pins arranged along the bottom-right rim, crisp trace lines on the top plate, and a **tier-colored glowing pentagon or octagon core** at the center.
- **Alloys & Mechanical Medallions:** Hexagonal or octagonal faceted badges with geometric radial inlays (triangles, pentagon recesses, or crystal stars).
- **Mechanisms / Assemblies:** Isometric octagonal tray/housing showing tiny angular interlocking gears inside.

### Potions, Bottles & Buckets
- **Potions (`potion.png` + `potion_overlay.png`):** Faceted octagonal flask + flared neck + chunky cork stopper. Keep `potion.png` hollow/transparent inside the glass walls so Minecraft's dynamically tinted `potion_overlay.png` (pure white/light-gray faceted liquid blob) shows cleanly behind it.
- **Buckets:** 3/4 top-down tapered faceted metal pail with a thick beveled rim, angled bail handle, and flat-shaded angular liquid surface.

### Organic Overworld vs Nether Items
- **Overworld organic (apples, fish, food, ender pearls, eyes):** Stay faceted and angular (`≤ 8` sides; fish have separate outlined lips, octagonal/heptagonal eye, body, and individual fins) **(Guide + Observed)**.
- **Nether items (blaze powder, nether wart, magma cream, ghast tear):** **Explicit curve exception (Guide + Observed)** — curling flame tongues, rounded mushroom caps, swirling molten spirals, smooth teardrops — while keeping crisp comic outlines, controlled saturation, and zero outer anti-aliasing.

---

## 3. Block Material Archetypes (Observed)

### Natural Stone & Rock Family
- Built from **Voronoi-like interlocking irregular polygons** (4–6 sides) separated by dark recessed mortar/crack seams.
- Each stone slab gets a crisp top-left light bevel edge and subtle warm/cool value variation between adjacent slabs.
- **Material differentiation:**
  - *Stone / Andesite:* Mid-size smooth interlocking slabs.
  - *Cobblestone:* Smaller, tighter, more varied rounded-polygon pebbles with deeper mortar.
  - *Granite / Diorite:* Sharper angular faceted crystal shards with high facet contrast.
  - *Deepslate:* Horizontally stratified dark slate slabs/courses.
  - *Obsidian:* Deep indigo-charcoal angular glass fractures with subtle violet highlights.

### Ores
- Start from the **exact host stone/deepslate Voronoi slab texture**, then embed **5–7 scattered small-to-medium faceted pentagons** (mixing sizes plus 1–2 tiny crystal flecks).
- Add a dark recessed socket shadow along the bottom-right edge of each pentagon so the crystal reads as physically embedded into the rock face.
- **Nether ores:** Embed diagonal crystal slivers into curved, organic crimson netherrack veins.

### Metal Blocks & Tech Machine Casings (The Signature PureBDCraft Frame)
Almost every metal block (`iron`, `gold`, `copper`, `diamond`, `emerald`) and tech casing (`Create` brass/andesite/copper casings, `Mekanism` steel/reactor casings, `Actually Additions` iron/wood casings) follows this exact grammar:
1. **Beveled 4-piece outer border frame** (`~10–14%` of block width per side) with **45° mitered corners**:
   - **Top & Left bevel bars:** Lit (brighter shade / White Overlay)
   - **Bottom & Right bevel bars:** Shadowed (darker shade / Black Overlay)
   - Crisp dark seam separating the outer frame from the recessed interior panel.
2. **Corner hardware:** Small square or pentagonal rivets/bolts in the 4 mitered corners (or spaced along each edge for industrial iron/steel casings).
3. **Recessed center panel:**
   - *Solid metal:* Subtle diagonal brushed-metal sheen bands (`45°` top-left to bottom-right).
   - *Wood-inlaid tech casing (Create):* Framed horizontal or vertical planks inside the metal border.
   - *Ventilated/industrial casing (Mekanism):* Recessed dark vertical grille bars or chamfered steel plate.
   - *Axle/port sockets (Create gearbox, machines):* Use a **pentagonal** socket opening whenever styling circular shafts or ports!

### Wood Planks & Logs
- **Planks:** **2 wide horizontal boards** per block (not 4 narrow strips), with crisp top-edge bevel highlight, deep dark horizontal groove between boards, and subtle angular wood-grain facets.
- **Logs:** Concentric comic spiral on the top cut face inside a faceted bark ring; vertical wavy-angular bark ridges on the side face.

### Nether Terrain Blocks
- **Netherrack:** Curved, winding organic fleshy crimson veins/folds (uses the Nether curve exception).
- **Soul Sand:** Rounded organic wailing faces with dark oval sockets.
- **Magma:** Curved glowing molten-orange channels winding around dark jagged crust islands.

### Glass & Functional Blocks
- **Glass:** Thin crisp wood or dark-metal outer frame with subtle diagonal comic reflection streaks across the transparent pane.
- **Crafting / Mechanical Wood:** Framed wood with diagonal **X-braced cross beams**, corner metal brackets, and a center pentagonal bolt; crafting top uses a `45°`-rotated cream parchment diamond grid.

---

## 4. GUI & HUD Design System (Observed)

PureBDCraft's GUI language is immediately recognizable and consistent across Vanilla, JEI, Curios, Create, Refined Storage, and Actually Additions:

### Resolution & Crispness
- Author container sheets at **`1024×1024`** (`4×` vanilla `256×256`) and individual slots/icons at `4×` (e.g., `72×72` for an `18×18` vanilla/JEI slot). This is why GUI patches are distributed as `[512x - 32x]` universal packs.

### Player Inventory Section (Always Consistent!)
Even in high-tech mods (Refined Storage, Create, Actually Additions), the **bottom player inventory block** stays faithful to PureBDCraft's signature warm comic style:
- **Outer Wood Frame:** Warm comic wood border (`#805E36` base, `#997141` top-left lit bevel, `#674B2B` bottom-right shadow, `#493820` crisp dark outline) with **tiny diagonal X-shaped pin/stitch marks** at the 4 frame corners.
- **Slot Backing Panel:** Warm parchment tan (`#9C8D75`) with slightly chamfered corners and tiny silver/cream corner pin dots.
- **Pentagon Inventory Slots:** Every `18×18` (`72×72` at 4×) slot is marked by a **centered darker-tan pentagon** (`#8C7F69`) instead of vanilla's recessed gray square box! Slightly alternating pentagon angles across adjacent slots gives the inventory organic comic rhythm.

### Upper Machine / Mod-Specific Panel
- **Rustic / Vanilla / Wood-tier machines:** Match the wood frame with cream parchment (`#EDE2C3`) work areas, comic stone-brick kiln art (furnace), or dark-framed plank interiors (chests).
- **Tech / Digital / Industrial machines (Refined Storage, Create, Mekanism):** Use a **brushed comic steel-gray** panel (`#8B9096` with subtle `45°` lighter sheen strips and `#5A6068` darker pentagon slots), chamfered steel borders, crisp glowing **blueprint cyan (`#1E7DA8`)** crafting grids or progress bars, and optional brass/yellow accent headers (Create).

### Buttons, Progress Indicators & HUD
- **Buttons (`nine_slice`):** Wide chamfered/faceted stone-gray bevel bar (`left: 10, right: 10, top: 2, bottom: 2` on a `210×20` logical sprite). Highlighted/hovered state shifts to **comic periwinkle-blue (`#6A74B8`)**; disabled state shifts to dark charcoal.
- **Progress Arrows & Flames:** Chunky, high-contrast flat comic white arrows and 3-tone yellow/orange/red angular flames.
- **HUD Pentagons:** Vanilla PureBDcraft replaces hearts with **ruby pentagons** (half-heart = jagged diagonal crack), armor with **steel pentagon shields**, and the hotbar selection box with a **bold crimson pentagon outline** over slightly tilted charcoal hotbar tiles.

---

## 5. Breaking Tiling Repetition & Connected Textures (Observed)

Official PureBDcraft and modern mod patches never rely solely on a single static tile for large surfaces:
1. **Weighted Random `blockstates` (Vanilla):** Natural blocks (`stone`, `cobblestone`, `dirt`, `grass_block`, `oak_planks`) define 3–11 variant models under `models/block/_bdc/` with weighted probabilities and `y: 0/90/180/270` rotations, plus rare `multipart` surface detail overlays (e.g., clover/pebbles at `weight: 1–2` vs `blank: 160`).
2. **CTM `.png.mcmeta` (Modded Multiblocks):** Tech mods like Mekanism pair multiblock casings (`boiler_casing`, `induction_casing`, `reactor_frame`, `sps_casing`) with `"ctm"` `.png.mcmeta` definitions and `textures/ctm/` connected-border atlases so multi-block frames merge cleanly into a single comic outline.

---

## 6. Common Failure Modes & Anti-Patterns to Reject

Caught directly in real-world agent mod-patch reviews:

| Anti-Pattern | What Goes Wrong In-Game | Required Fix |
| --- | --- | --- |
| **Blind sub-region UV painting** | Blockbench pipe/cable/leg models sample tiny strips (e.g. `uv: [0,0,1,6]`); painting edge-only bevels or blank gray around UV islands turns pipes into broken flat stripes | Run `pbdc_pack.py inspect-jar` first; keep `subregion_uv` textures as seamless full-surface materials (stone/metal/bricks) |
| **Floating item cards on full blocks** | Reusing a rounded/chamfered item badge with bright white outer borders on `textures/block/*.png` causes glaring white cube seams in-world | Full blocks must bleed edge-to-edge with dark/midtone mitered `bevel_frame` borders or seamless `tile_wrap` materials |
| **Lazy sepia-tinted vanilla GUIs** | Tinting a 2× vanilla gray GUI brown leaves harsh vanilla 1px square slot gridlines, monochrome flatness, and accidentally stamps pentagons onto non-slot tab widgets | Author fresh `4×` (`1024×1024`) PureBDCraft panels: distinct brushed-steel/themed upper machine zone + warm wood-framed parchment (`#9C8D75`) player inventory with pentagons (`#8C7F69`) on verified slot rects only |
| **32x micro-outline crowding** | Wrapping 6+ tiny sub-shapes in 1px strokes inside `32×32` consumes 60%+ of pixels and turns icons into muddy dark clumps | Simplify `32x` icons to 2–4 bold shapes, omit strokes on `< 6 px` micro-details, and rely on value/color contrast |
| **Dreary flat-gray module monotony** | Repeating one unshaded flat-gray 2D box across 20+ upgrade items with uniform charcoal outlines drops pack saturation below `S < 0.30` | Use 3/4 isometric depth (`template tech_chip`), 3-tone Overlay shading, darker-than-primary colored outlines, and pack mean `S ≈ 0.38–0.50` |
| **Semantic icon drift** | Replacing recognizable mod metaphors (e.g., crafting table → barrel, pipe frame → padlock) confuses players | Always run `pbdc_pack.py compare <mod.jar> <pack>` and inspect every Original vs New pair before shipping |

