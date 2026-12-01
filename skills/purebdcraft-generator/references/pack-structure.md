# Minecraft Resource Pack & Mod Patch Structure

Reference for assembling valid Minecraft Java Edition resource packs, universal multi-version `1.21.x` packs, weighted blockstate variants, CTM multiblock textures, and `BDcraft-Patches`-style multi-resolution repositories.

---

## 1. Standard Resource Pack Layout

A single-resolution resource pack (zipped or folder inside `resourcepacks/`) has this root layout:

```text
MyMod-PureBDCraft-128x/
├── pack.mcmeta
├── pack.png                      # Square power-of-2 pack icon (128x128 or 256x256)
├── pv46/                         # Optional version overlay (MC 1.21.0–1.21.3 overrides)
├── pv55/                         # Optional version overlay (MC 1.21.0–1.21.4 overrides)
└── assets/
    └── <modid>/                  # Exact mod namespace (lowercase, e.g. minecraft, create, mekanism)
        ├── blockstates/          # Optional weighted random block variants
        ├── models/
        │   ├── block/_bdc/       # Shared variant & multipart sub-models (Vanilla PureBDcraft pattern)
        │   └── item/             # Optional custom 3D item models
        ├── items/                # MC 1.21.4+ item model definitions
        └── textures/
            ├── block/            # Block textures (1.13+; was blocks/ in 1.12)
            ├── ctm/              # Optional Fusion/CTM connected multiblock textures
            ├── item/             # Item textures (1.13+; was items/ in 1.12)
            ├── gui/              # 4x scaled container sheets (1024x1024) & sprites/
            ├── entity/           # Mob & block-entity textures
            ├── models/armor/     # Worn armor layers (1.21.1 and earlier)
            ├── equipment/        # Worn armor/equipment layers (1.21.2+)
            └── particle/         # Particle sprites
```

### Multi-Resolution Patch Repo Layout (BDcraft-Patches Convention)

```text
Pure-<ModName>/
├── README.md
├── src/                          # Authoring sources (512x vector JSON / PSD / SVG)
├── 512x/
├── 256x/
├── 128x/
├── 64x/
└── 32x/
```

For GUI-only packs (JEI, Curios, AppleSkin, Xaero's), ship a single **`[512x - 32x]`** pack using `4×` scaled GUI textures (`1024×1024` container sheets, `72×72` slots) because Minecraft maps GUIs by normalized UV coordinates regardless of world block resolution.

---

## 2. `pack.mcmeta` & Universal Multi-Version Format

Primary source: Minecraft Wiki (Java Edition pack format) + official `PureBDcraft 64x MC121.zip`.

| Minecraft Version | `pack_format` | Breaking Changes |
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
| `1.20.2` | `18` | Added `supported_formats`, `overlays`, GUI `textures/gui/sprites/` |
| `1.20.3 – 1.20.4` | `22` | |
| `1.20.5 – 1.20.6` | `32` | |
| `1.21 – 1.21.1` | `34` | Popular modern modded baseline (NeoForge / Fabric 1.21.1) |
| `1.21.2 – 1.21.3` | `42` | Armor moved to `textures/entity/equipment/` |
| `1.21.4` | `46` | Item model definitions (`assets/<ns>/items/*.json`) |
| `1.21.5` | `55` | |
| `1.21.6` | `63` | |
| `1.21.7 – 1.21.8` | `64` | |
| `1.21.9 – 1.21.10` | `69` | Switched primary keys to `min_format` / `max_format` |
| `1.21.11` | `75` | Uses `min_format` / `max_format` |

### Universal `1.21.0 – 1.21.11` `pack.mcmeta` (Official PureBDcraft 1.21 Pattern)

Defining `pack_format`, `supported_formats`, `min_format`, and `max_format` together lets a single pack load cleanly across **all** 1.21 releases without version warnings:

```json
{
  "pack": {
    "description": "PureBDCraft style patch for <ModName> (128x)\n\u00a76By <Author> \u00a7r| \u00a7cPureBDCraft style: bdcraft.net",
    "pack_format": 34,
    "min_format": 34,
    "max_format": 75,
    "supported_formats": {
      "min_inclusive": 34,
      "max_inclusive": 75
    }
  }
}
```

When specific files differ across versions (e.g., 1.21.4 item model layout or 1.21.9+ changes), add an `"overlays"` block pointing to root directories (`pv46/`, `pv55/`, `pv69/`):

```json
"overlays": {
  "entries": [
    {
      "directory": "pv46",
      "min_format": 34,
      "max_format": 42,
      "formats": { "min_inclusive": 34, "max_inclusive": 42 }
    }
  ]
}
```

---

## 3. Texture Dimensions, Animations, GUIs & CTM

- **Standard square textures (items, blocks):** Power-of-2 matching pack resolution (`32`, `64`, `128`, `256`, `512`).
- **Animated strips (`.png` + `.png.mcmeta`):**
  - Vertical strip: `width = resolution`, `height = width * frames`.
  - Default PureBDCraft animation pattern (observed in 68% of vanilla animations):
    ```json
    { "animation": { "frametime": 2, "interpolate": false } }
    ```
  - Use `"interpolate": true` only for smooth fluid flow, glowing portals, or pulsing energy cores.
- **GUI Container Sheets & Nine-Slice Widgets (Observed):**
  - Scale standard `256×256` container GUIs `4×` to **`1024×1024`** (and `18×18` slot sprites to **`72×72`**). Never shift UV coordinates!
  - PureBDCraft chamfered buttons use wide horizontal `nine_slice` borders (`left: 10, right: 10` on a `210×20` logical widget) so angled endcaps never stretch:
    ```json
    {
      "gui": {
        "scaling": {
          "type": "nine_slice",
          "width": 210,
          "height": 20,
          "border": { "left": 10, "top": 2, "right": 10, "bottom": 2 }
        }
      }
    }
    ```
- **Connected Multiblock Textures (`ctm` `.png.mcmeta`, Observed in Mekanism):**
  ```json
  {
    "ctm": {
      "ctm_version": 1,
      "type": "CTM",
      "layer": "SOLID",
      "textures": ["mymod:ctm/machine_casing"],
      "extra": {
        "connect_to": [
          { "block": "mymod:machine_casing" },
          { "block": "mymod:machine_port" }
        ]
      }
    }
  }
  ```

---

## 4. Breaking Natural Block Repetition (`blockstates`)

Observed in official Vanilla PureBDcraft (`stone`, `cobblestone`, `dirt`, `grass_block`, `oak_planks`): instead of relying on one tile for large terrain walls, ship 3+ subtle texture variants under `assets/<modid>/models/block/_bdc/` and wire them with weighted probabilities and optional 90° Y-rotations:

```bash
python scripts/pbdc_pack.py blockstate-variants ./my-patch --modid mymod --block slate_stone --variants 4 --weights 50 30 15 5 --rotate-y
```

---

## 5. Inspecting a Mod `.jar` Before Texturing

Always extract the exact texture paths, dimensions, and animation strip metadata from the target mod `.jar` first:

```bash
python scripts/pbdc_pack.py inspect-jar path/to/mod.jar --out mod_manifest.json
```
