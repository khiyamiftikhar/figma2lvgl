# Styling fixtures (round 4)

Design doc 13 rev 2, section 6. Built by `tools/figma_fixture_plugin/round4/`
at commit `e301a5c`, run and exported by the maintainer on 2026-11-29: the
page as one XML with the FigML exporter, and a 1x PNG per frame from Figma's
Export panel (`figma/`, RGBA, saved directly).

| Frame | Case |
|---|---|
| `f_screen_fill`, `f_screen_two_fills`, `f_screen_gradient`, `f_screen_no_fill` | screen fills (doc 13, 3.1) |
| `f_bars_a` | Form A bars and sliders on a light and a dark panel; normal, offset, negative and reversed ranges |
| `f_bars_b`, `f_sliders_b` | Form B: track, indicator (0 %, 30 %, 100 %), knobs |
| `f_list_layout` | a list with auto-layout padding and spacing, a plain list, a wrapping grid |
| `f_strokes` | strokes inside, centred and outside |

What the export showed:

- **Fill order:** `f_screen_two_fills` has two fills; the XML lists the red
  one first and the green one second, and Figma's PNG is green. So the XML
  lists fills bottom to top, and the topmost visible fill is the **last**
  one. figma2lvgl (0.7.0) takes the first: the bottom one (doc 13, 3.1).
- **Default stroke alignment:** the exporter omits `strokeAlign` when it is
  Figma's default for a frame (`INSIDE`): `btn_inside` has none,
  `btn_center` and `btn_outside` have theirs.
- **Form B children** are dropped without a warning by 0.7.0 (N37).
- The no-fill frame's PNG is transparent; similarity composites it over
  white, Figma's canvas colour.

Tests: L9, L10 (references in `tests/snapshots/styling/`, today's look),
L11, the progress report, and the v0.8.0 visual gate
(`tests/runtime/similarity_gate.json`).
