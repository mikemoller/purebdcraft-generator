# Minecraft Resource Pack & Mod Patch Structure

Reference for assembling valid Minecraft Java Edition resource packs and `BDcraft-Patches`-style multi-resolution mod patch repositories.

---

## 1. Standard Resource Pack Layout

A single-resolution resource pack (zipped or folder inside `resourcepacks/`) has this exact root layout:

```text
MyMod-PureBDCraft-128x/
├── pack.mcmeta
├── pack.png                      # Optional 128x128 or 256x256 icon (square power of 2)
└── assets/
    └── <modid>/                  # Exact mod namespace (lowercase, e.g. minecraft, create, kubejs)
        ├── textures/
        │   ├── block/            # Block textures (1.13+; was blocks/ in 1.12)
        │   ├── item/             # Item textures (1.13+; was items/ in 1.12)
        │   ├── gui/              # Container screens, sprites, HUD widgets
        │   ├── entity/           # Mob & block-entity textures (chests, beds, etc.)
        │   ├── models/armor/     # Worn armor layers (1.21.1 and earlier)
        │   ├── equipment/        # Worn armor/equipment layers (1.21.2+)
        │   └── particle/         # Particle sprites
        ├── models/               # Only if adding/overriding 3D JSON models
        └── lang/                 # Only if overriding localization strings
```

### Official `BDcraft-Patches` Multi-Resolution Repo Layout (Convention)

Observed in `BDcraft-Patches/Pure-ThermalFoundation`, `Pure-IronChests`, and `Pure-JEI`:

```text
Pure-<ModName>/
├── README.md
├── src/                          # Authoring sources (512x vector JSON / PSD / SVG)
├── 512x/
│   ├── pack.mcmeta
│   ├── pack.png
│   └── assets/<modid>/...
├── 256x/
├── 128x/
├── 64x/
└── 32x/
```

For GUI-only or mixed packs (like `Pure-JEI`), `BDcraft-Patches` sometimes groups high-res GUIs under a single folder (e.g., `512x-64x/` and `32x/`) because Minecraft scales GUI sheets by UV coordinates.

---

## 2. `pack.mcmeta` and `pack_format` Reference

Primary source: Minecraft Wiki — Pack format (Java Edition).

| Minecraft Version | `pack_format` | Notes |
| --- | --- | --- |
| `1.12 – 1.12.2` | `3` | Legacy folder names: `textures/blocks/`, `textures/items/` |
| `1.13 – 1.14.4` | `4` | Renamed to `textures/block/`, `textures/item/` |
| `1.15 – 1.16.1` | `5` | |
| `1.16.2 – 1.16.5` | `6` | |
| `1.17 – 1.17.1` | `7` | |
| `1.18 – 1.18.2` | `8` | |
| `1.19 – 1.19.2` | `9` | |
| `1.19.3` | `12` | |
| `1.19.4` | `13` | |
| `1.20 – 1.20.1` | `15` | |
| `1.20.2` | `18` | Added `supported_formats`, GUI sprites split into `textures/gui/sprites/` |
| `1.20.3 – 1.20.4` | `22` | |
| `1.20.5 – 1.20.6` | `32` | |
| `1.21 – 1.21.1` | `34` | Popular modern modded baseline (NeoForge / Fabric 1.21.1) |
| `1.21.2 – 1.21.3` | `42` | Armor textures moved under `textures/entity/equipment/` |
| `1.21.4` | `46` | Item model definitions (`assets/<ns>/items/*.json`) |
| `1.21.5` | `55` | |
| `1.21.6` | `63` | |
| `1.21.7 – 1.21.8` | `64` | |
| `1.21.9 – 1.21.10` | `69` | Uses `min_format` and `max_format` |
| `1.21.11` | `75` | Uses `min_format` and `max_format` |

### `pack.mcmeta` Templates

**Minecraft 1.20.2 – 1.21.8 (e.g. 1.21.1):**

```json
{
  "pack": {
    "pack_format": 34,
    "supported_formats": [34, 34],
    "description": "PureBDCraft style patch for <ModName> (128x)\n\u00a76By <Author> \u00a7r| \u00a7cPureBDCraft style: bdcraft.net"
  }
}
```

**Minecraft 1.21.9+ (format 69+):**

```json
{
  "pack": {
    "min_format": 69,
    "max_format": 75,
    "description": "PureBDCraft style patch for <ModName> (128x)\n\u00a76By <Author> \u00a7r| \u00a7cPureBDCraft style: bdcraft.net"
  }
}
```

*Tip: Standard Minecraft section-sign formatting codes use `\u00a7` in JSON (`\u00a76` = gold, `\u00a7c` = red, `\u00a7r` = reset), matching the format used in `BDcraft-Patches` `pack.mcmeta` files.*

---

## 3. Texture Dimensions & Animated Strips

- **Standard square textures (items, blocks):** Must be square powers of 2 matching the pack resolution (`16`, `32`, `64`, `128`, `256`, `512`).
- **Animated textures (`.png` + `.png.mcmeta`):**
  - Vertical strip where `width = resolution` and `height = width * num_frames`.
  - Always copy or generate the matching `<texture>.png.mcmeta` file (e.g., `{"animation": {"frametime": 2, "interpolate": false}}`).
  - Keep `interpolate: false` unless smooth cross-fading is explicitly desired — PureBDCraft's crisp cel aesthetic usually prefers clean frame steps over blurry interpolation.
- **GUI sheets (`textures/gui/*.png`):**
  - Often `256×256` in vanilla/mod bases. When upscaling a `256×256` GUI sheet for a `128x` pack (8× vanilla `16x`), multiply dimensions by the same integer factor (or keep `512×512` / `1024×1024`) while preserving exact normalized UV regions!
  - In Minecraft 1.20.2+, sliced GUI widgets live under `textures/gui/sprites/` and may include `.png.mcmeta` with `"gui": {"scaling": {"type": "nine_slice", ...}}`. Always inspect and scale `width`/`height`/`border` values proportionally when upscaling a nine-slice sprite!
- **Entity / Mob / Armor UV maps:** Preserve the exact UV box aspect ratio and pixel ratios of the source texture (`width_out = width_src * scale`, `height_out = height_src * scale`).

---

## 4. Inspecting a Mod `.jar` Before Texturing

Never guess mod texture paths. Always extract the exact list from the target mod `.jar` (which is a ZIP archive):

```bash
python scripts/pbdc_pack.py inspect-jar path/to/mod.jar --out mod_manifest.json
```

This lists every `assets/<modid>/textures/**/*.png`, its original pixel dimensions, whether it is an animated strip (has a companion `.png.mcmeta`), and its category (`item`, `block`, `gui`, `entity`, etc.).
