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

Generating PureBDCraft-style textures with an AI agent usually fails in predictable ways: rounded blobs instead of faceted pentagons, soft gradients instead of flat 3-tone shading, neon oversaturated colors, and anti-aliased semi-transparent outer edges that turn into dark fringes in Minecraft's 3D item renderer.

**purebdcraft-generator** encodes the official style rules from [BDcraft-Patches/Guides](https://github.com/BDcraft-Patches/Guides) into a portable `SKILL.md` workflow plus three lightweight Python tools (Python 3.10+ and Pillow only) so your agent can author, post-process, audit, preview, and package cohesive PureBDCraft resource packs and mod patches.

## What's inside

```text
skills/purebdcraft-generator/
├── SKILL.md                         # Master workflow, non-negotiable style rules, checklist
├── references/
│   ├── style-guide.md               # Distilled BDcraft-Patches/Guides rules & layer style math
│   ├── pack-structure.md            # pack_format table (1.12–1.21.11), mod JARs, multi-res layout
│   ├── palette-and-materials.md     # Grounded material palettes, darker stroke math, part breakdown
│   └── licensing-and-terms.md       # BDcraft Terms of Use & Mod Support Patch waiver rules
├── scripts/
│   ├── pbdc_render.py               # 512x vector JSON renderer + outer-alpha post-processor
│   ├── pbdc_pack.py                 # Mod JAR inspector, pack scaffolder, contact sheet, 3x3 tile check, zipper
│   └── pbdc_audit.py                # Automated style, edge-AA, saturation, color-budget & pack_format auditor
└── examples/
    ├── ruby_gem.json                # Faceted pentagon gem (Inner Glow + 135° Inner Shadow + 3-tone facets)
    ├── crystal_pickaxe.json         # Multi-component tool (separate outlined parts + overlay blade facets)
    ├── angular_fish.json            # Multi-part Overworld organic item (<=8 angles, no curves)
    └── pentagon_ore_block.json      # Seamless tileable ore block (tile_wrap + pentagonal crystals)
```

## Style Rules Enforced

Directly traced to [BDcraft-Patches/Guides](https://github.com/BDcraft-Patches/Guides) (`guides/styleguide_pure_items.png`, `README.md`, `TermsOfUse.txt`):

- **Geometry:** No curves outside Nether assets; cap rounded forms at **8 angles (octagons)** and favor **pentagons**.
- **Per-component outlines:** Every major shape gets its own outline darker than its primary color — **`4 px` at 512x**, **`2 px` at 256x**, **`1 px` at 128x and below**.
- **3-tone flat shading & layer styles:** Strictly **3 colors** per part, **no gradients**, light source from **top-left (`135°`)**, with exact Photoshop-equivalent **Stroke**, **Inner Glow** (Black, Overlay `80%`, Choke `95%`), and **Inner Shadow** (White, Overlay `80%`, `135°`, Size `0 px`).
- **Color discipline:** Vibrant through clean value contrast, never flashy or neon-oversaturated.
- **Zero outer anti-aliasing:** Hard 1-bit binary outer alpha (`PNG-8`, 256 colors, No Dither, no ICC profile for opaque items; `PNG-24` with binary outer silhouette and inner transparency only where needed).

## Install

With the [skills CLI](https://github.com/vercel-labs/skills) (Claude Code, Cursor, Codex, and other `SKILL.md` agents):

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
# 1. Inspect a mod .jar to list all target textures and animations
python skills/purebdcraft-generator/scripts/pbdc_pack.py inspect-jar path/to/mod.jar --out manifest.json

# 2. Scaffold a 1.21.1 PureBDCraft resource pack (or --multi-res for 512x..32x)
python skills/purebdcraft-generator/scripts/pbdc_pack.py init ./my-patch --mc-version 1.21.1 --modid mymod --title "MyMod PureBDCraft Patch" --author "YourName"

# 3. Render declarative vector specs across multiple resolutions with exact 4/2/1px outlines
python skills/purebdcraft-generator/scripts/pbdc_render.py batch skills/purebdcraft-generator/examples --out-dir ./my-patch --sizes 128

# 4. Clean an externally generated PNG (strip outer AA fringe + export PNG-8)
python skills/purebdcraft-generator/scripts/pbdc_render.py postprocess raw_item.png --out my-patch/assets/mymod/textures/item/custom.png --size 128 --mode opaque

# 5. Audit every texture + pack.mcmeta, then render a visual contact sheet
python skills/purebdcraft-generator/scripts/pbdc_audit.py ./my-patch --resolution 128 --strict
python skills/purebdcraft-generator/scripts/pbdc_pack.py sheet ./my-patch --out contact_sheet.png

# 6. Package a Minecraft-ready .zip
python skills/purebdcraft-generator/scripts/pbdc_pack.py zip ./my-patch --out MyMod-PureBDCraft-128x-1.21.1.zip
```

## Credits & BDcraft Terms Notice

- Style guidelines are based on [BDcraft-Patches/Guides](https://github.com/BDcraft-Patches/Guides) (`styleguide_pure_items.png` © 2021 BDcraft, guide by StickerMonster) and the [BDcraft](https://bdcraft.net) community created by Sphax.
- This repository contains **no copyrighted BDcraft textures, logos, or guide artwork** — all scripts, docs, and declarative examples are original and MIT-licensed.
- If you create or distribute a Minecraft Mod Support Patch referencing or building upon PureBDCraft assets, you must comply with BDcraft's [Terms of Use](https://github.com/BDcraft-Patches/Guides/blob/main/TermsOfUse.txt) and [Mod Patch Rules](https://bdcraft.net/community/viewtopic.php?t=312).

## License

[MIT](LICENSE)
