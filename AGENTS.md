# Working on this repo

A reusable agent skill repository for generating PureBDCraft-style Minecraft resource packs and mod patches.

- The skill lives at `skills/purebdcraft-generator/SKILL.md` with progressive-disclosure documentation in `references/`, executable Python utilities in `scripts/`, and declarative example specs in `examples/`.
- Every PureBDCraft art rule traces to `BDcraft-Patches/Guides` (`guides/styleguide_pure_items.png`, `README.md`, `TermsOfUse.txt`) or the official `BDcraft-Patches` patch repositories; community conventions beyond the explicit guide are labelled as conventions.
- Do not commit copyrighted BDcraft textures, logos, or guide PNGs into this repository. Link to `https://github.com/BDcraft-Patches/Guides` instead, and keep all bundled examples original.
- Keep `SKILL.md` concise enough to load in full (workflow, hard rules, tool invocations, checklist). Put detailed specs and lookup tables in `references/`.
- Scripts in `skills/purebdcraft-generator/scripts/` must stay portable (Python 3.10+ and Pillow only; no external native rendering binaries required).
- Verify before pushing:
  - Render all examples and audit them with `pbdc_audit.py`.
  - Check skill discovery: `npx skills add . --list`.
