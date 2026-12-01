<h1 align="center">purebdcraft-generator</h1>

<p align="center">
  <strong>A reusable agent skill for generating, validating, and packaging PureBDCraft-style Minecraft resource packs and mod patches.</strong>
</p>

<p align="center">
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-black"></a>
  <img alt="1 skill" src="https://img.shields.io/badge/skills-1-black">
  <img alt="Works with Claude Code, Cursor, Codex, Antigravity" src="https://img.shields.io/badge/works%20with-Claude%20Code%20·%20Cursor%20·%20Codex-black">
</p>

---

Generating PureBDCraft-style textures with an AI agent usually fails in predictable ways: rounded blobs instead of faceted pentagons, soft gradients instead of flat 3-tone shading, neon oversaturated colors, flat front-on icons instead of PureBDCraft's canonical isometric archetypes, vanilla-gray GUIs instead of warm wood & parchment pentagon slots, and anti-aliased semi-transparent outer edges that turn into dark fringes in Minecraft's 3D item renderer.

**purebdcraft-generator** encodes both the official style specification from [BDcraft-Patches/Guides](https://github.com/BDcraft-Patches/Guides) and empirical design analysis of Vanilla PureBDcraft 1.21 (`32x`/`64x`) plus 11 modern 1.21 mod patches (Create 6, Mekanism, Refined Storage, Actually Additions, CC:Tweaked, Patchouli, JEI, Curios, AppleSkin, Xaero's) into a portable `SKILL.md` workflow and three lightweight Python tools (Python 3.10+ and Pillow only).

## What's inside

```text
skills/purebdcraft-generator/
├── SKILL.md                         # Master workflow, non-negotiable style rules, archetypes, checklist
├── references/
│   ├── style-guide.md               # Distilled BDcraft-Patches/Guides rules & Photoshop layer style math
│   ├── visual-grammar.md            # Empirical Vanilla 1.21 + mod patch design grammar (items, blocks, GUIs, pixel baselines)
│   ├── pack-structure.md            # Universal 1.21.x pack.mcmeta, overlays, blockstate variants, CTM, 4x GUIs
│   ├── palette-and-materials.md     # Controlled material palettes (S~0.42), GUI parchment/steel tokens, tech tiers
│   └── licensing-and-terms.md       # BDcraft Terms of Use & Mod Support Patch waiver rules
├── scripts/
│   ├── pbdc_render.py               # 512x vector JSON renderer, bevel_frame macro, archetype templates, AA post-processor
│   ├── pbdc_pack.py                 # Mod JAR inspector, universal pack scaffolder, blockstate variants, contact sheet, tile check, zipper
│   └── pbdc_audit.py                # Automated style, edge-AA, saturation, color-budget, overlays & .png.mcmeta auditor
└── examples/
    ├── ruby_gem.json                # Faceted pentagon gem (Inner Glow + 135° Inner Shadow + 3-tone facets)
    ├── crystal_pickaxe.json         # Multi-component diagonal tool (pommel, riveted grip, overlay blade facets)
    ├── angular_fish.json            # Multi-part Overworld organic item (<=8 angles, no curves)
    ├── pentagon_ore_block.json      # Seamless periodic tileable Voronoi stone & pentagon ore block
    ├── brass_ingot.json             # Canonical 3/4 isometric chamfered ingot
    ├── brass_casing.json            # Canonical 45°-mitered bevel_frame casing with corner rivets & planks
    ├── elite_circuit.json           # Canonical 3/4 isometric chamfered tech chip with contact pins & pentagon core
    └── gui_pentagon_slot.json       # Canonical warm parchment-tan GUI slot with corner pins & centered pentagon
```

## Style Rules & Empirical Baselines Enforced

Grounded in [BDcraft-Patches/Guides](https://github.com/BDcraft-Patches/Guides) (`styleguide_pure_items.png`, `README.md`, `TermsOfUse.txt`) and empirical measurements across Vanilla PureBDcraft 1.21 (4,232 PNGs):

- **Geometry:** No curves outside Nether assets; cap rounded forms at **8 angles (octagons)** and favor **pentagons** (gems, ores, rivets, machine sockets, GUI slots, HUD icons).
- **Per-component outlines:** Every major shape gets its own outline darker than its primary color — **`4 px` at 512x**, **`2 px` at 256x**, **`1 px` at 128x and below**.
- **3-tone flat shading & layer styles:** Strictly **3 tones** per part, **no gradients**, light strictly from **top-left (`135°`)**, with exact Photoshop-equivalent **Stroke**, **Inner Glow** (Black, Overlay `80%`, Choke `95%`), and **Inner Shadow** (White, Overlay `80%`, `135°`, Size `0 px`).
- **Color discipline:** Vanilla PureBDcraft averages HSV **`S ≈ 0.42`, `V ≈ 0.54`** — rich through clean value contrast, never neon.
- **Zero outer anti-aliasing & PNG-8 hygiene:** 100% of Vanilla PureBDcraft items have zero outer AA pixels, `≤ 256` unique RGB colors, zero ICC profiles, and zero interlacing (82.5% indexed PNG-8 overall).
- **Canonical archetypes:** 3/4 isometric trapezoid ingots, 3/4 isometric tech chips with extruded walls & gold contact pins, 45°-mitered riveted `bevel_frame` machine casings, `4×` scaled GUIs (`1024×1024` containers, `72×72` parchment-tan pentagon slots), weighted random `blockstates` terrain variants, and universal `1.21.0–1.21.11` `pack.mcmeta`.

## Install

With the [skills CLI](https://github.com/vercel-labs/skills) (Claude Code, Cursor, Codex, Antigravity, and other `SKILL.md` agents):

```bash
npx skills add mikemoller/purebdcraft-generator
```

As a Claude Code plugin:

```bash
/plugin marketplace add mikemoller/purebdcraft-generator
/plugin install purebdcraft-generator@purebdcraft-generator
```

### Requirements for helper scripts

The scripts require **Python 3.10+** and **Pillow**:

```bash
pip install pillow
```

## Quick CLI Examples

```bash
# 1. Inspect a mod .jar to list all target textures and animation strips
python skills/purebdcraft-generator/scripts/pbdc_pack.py inspect-jar path/to/mod.jar --out manifest.json

# 2. Scaffold a universal MC 1.21–1.21.11 resource pack (or --multi-res for 512x..32x)
python skills/purebdcraft-generator/scripts/pbdc_pack.py init ./my-patch --mc-version 1.21.1 --mc-range 1.21-1.21.11 --modid mymod --title "MyMod PureBDCraft Patch" --author "YourName"

# 3. Generate canonical PureBDCraft specs from built-in archetype templates
python skills/purebdcraft-generator/scripts/pbdc_render.py template ingot --name brass_ingot --fill "#C99D44" --modid mymod --out specs/brass_ingot.json
python skills/purebdcraft-generator/scripts/pbdc_render.py template casing --name steel_casing --frame "#6E757E" --inner "#454A52" --style grille --modid mymod --out specs/steel_casing.json
python skills/purebdcraft-generator/scripts/pbdc_render.py template tech_chip --name elite_circuit --body "#5A9EBA" --core "#45B6CC" --modid mymod --out specs/elite_circuit.json
python skills/purebdcraft-generator/scripts/pbdc_render.py template gui_slot --name slot --modid mymod --out specs/slot.json

# 4. Batch-render specs natively at each resolution (exact 4/2/1px outlines)
python skills/purebdcraft-generator/scripts/pbdc_render.py batch ./specs --out-dir ./my-patch --sizes 128 --strict

# 5. Add weighted random blockstate variants to break natural terrain tiling
python skills/purebdcraft-generator/scripts/pbdc_pack.py blockstate-variants ./my-patch --modid mymod --block slate_stone --variants 4 --weights 50 30 15 5 --rotate-y

# 6. Clean an externally generated PNG (strip outer AA fringe + export PNG-8)
python skills/purebdcraft-generator/scripts/pbdc_render.py postprocess raw_item.png --out my-patch/assets/mymod/textures/item/custom.png --size 128 --mode opaque

# 7. Audit textures, .png.mcmeta & pack.mcmeta, then render visual previews & package .zip
python skills/purebdcraft-generator/scripts/pbdc_audit.py ./my-patch --resolution 128 --strict
python skills/purebdcraft-generator/scripts/pbdc_pack.py sheet ./my-patch --out contact_sheet.png
python skills/purebdcraft-generator/scripts/pbdc_pack.py zip ./my-patch --out MyMod-PureBDCraft-128x-1.21.zip
```

## Credits & BDcraft Terms Notice

- Style guidelines are based on [BDcraft-Patches/Guides](https://github.com/BDcraft-Patches/Guides) (`styleguide_pure_items.png` © 2021 BDcraft, guide by StickerMonster) and the [BDcraft](https://bdcraft.net) community created by Sphax.
- This repository contains **no copyrighted BDcraft textures, logos, or guide artwork** — all scripts, docs, and declarative examples are original and MIT-licensed.
- If you create or distribute a Minecraft Mod Support Patch referencing or building upon PureBDCraft assets, you must comply with BDcraft's [Terms of Use](https://github.com/BDcraft-Patches/Guides/blob/main/TermsOfUse.txt) and [Mod Patch Rules](https://bdcraft.net/community/viewtopic.php?t=312).

## License

[MIT](LICENSE)
