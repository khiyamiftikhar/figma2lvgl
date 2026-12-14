# Changelog

## [Unreleased]

## [0.10.0] - 2026-12-14

Stub files for callbacks you haven't written, and a callback report on
every run (design repo, `docs/design/15_callback_contract.md`, rev 5);
callback names qualified one part at a time (N39,
`docs/planning/proposals/2026-12_N39_callback_qualification.md`).

### Added
- **`--callbacks DIR`** (optional). figma2lvgl reads the `.c`, `.cc` and
  `.cpp` files directly in `DIR` and, for each screen with callbacks it
  doesn't find there, creates `DIR/ui_<screen>_callbacks.c` with an empty
  body for each. The file is created once and never changed: callbacks
  the design adds later are reported with a stub to paste. No file when
  every callback is found. figma2lvgl doesn't add the file to your build.
  `DIR` must exist and must not be inside `ui_src/`'s generated folders.
- **Callback report on every run.** One line per screen (with
  `--callbacks`: `home: 4 callbacks: 3 found in main/, 1 in
  ui_home_callbacks.c (created now)`; without: `home: 4 callbacks,
  unchanged` or `…, 1 new, 1 no longer generated`), plus warnings for a
  callback not found, found only as `static`, defined in two files, no
  longer called, or in a file that doesn't include the screen's header.
  The report never changes the exit code.

### Breaking
- **Callback names qualified one path part at a time (N39).** Since 0.5.0,
  a button whose callbacks clashed with other widgets' (two or more
  events, such as `_press` or `_lp`) got one parent name added for each
  clashing callback in the same step, past the shortest unique name (doc
  10, 4.6). A button changes when, in at least one step, two or more of its
  callback names clash and its path has enough parents for more than one
  to be added. All its callbacks change together; its setter, and every
  other widget, don't. For example, `btn_ok_press` inside `title` →
  `title`, next to a `btn_ok_press` on the screen:
  `ui_home_on_title_title_btn_ok_clicked` → `ui_home_on_title_btn_ok_clicked`
  (and `_pressed`). A project that defined the old names gets a link error
  naming the new ones. Found by the nightly property test.

## [0.9.0] - 2026-12-06

The image step converts only the images the design uses, finds each PNG
by a rule that includes Figma's export names, and reports every problem
before writing anything (design repo, `docs/design/14_image_contract.md`
rev 3; findings N8, N10).

### Breaking
- **A PNG the design doesn't use is no longer converted.** Application code
  that declared such an image itself (`LV_IMG_DECLARE(logo)`) loses it: add
  the image to the design, or convert it with LVGL's `LVGLImage.py` (bundled
  in `tools/`).

### Changed
- **Which PNG:** a PNG directly in the images folder is an image's when its
  name is the image's name, or becomes it the way a layer's name does:
  Figma's export name (`Wi-Fi Icon.png` for the layer `Wi-Fi Icon`) works
  without renaming. An image named from the counter (`image_1`) needs its
  exact name.
- **Errors, before anything is written:** a missing PNG names the image,
  the layers that use it, and the names that would work; two PNGs for one
  image (even with one exact) are an error naming both. Every problem is
  listed in one run; the previous `ui_src/` stays as it was.
- **Unused files** are ignored and never opened; the run counts them at
  INFO level and lists them with `-v`.
- **A design without images** converts nothing and doesn't need `pypng`,
  `lz4` or `LVGLImage.py`.
- The generated image file and symbol are always the image's name,
  whatever the PNG is called.

### Fixed
- **Image files include `"lvgl.h"`** like every other generated file (N10).
  Until now they fell back to `"lvgl/lvgl.h"` unless
  `LV_LVGL_H_INCLUDE_SIMPLE` (or ESP-IDF) was defined, so a project that
  compiled the screens could fail on the images.
- An unused PNG with a name that isn't a C identifier (`my icon.png`) made
  every screen fail to compile, even in a design without images.
- An unused `assets.png` or `ui_style.png` stopped generation.
- On Windows and macOS, `Icon_Heart.png` for the image `icon_heart` passed
  the check but produced the symbol `Icon_Heart`, so the build failed to
  link.
- An empty or corrupt PNG in the folder crashed the run, used or not; a
  used one is now an error naming the file, and an unused one is ignored.

### Tests
- Every rule of doc 14 as an exact test, written before the change (29
  failed on 0.8.0, each at a named check): matching for every spelling,
  exact error texts, output unchanged after every error, the N10 include,
  a design without images with `pypng` and `lz4` blocked.
- Conversion fidelity: an opaque and a transparent PNG, named unlike their
  images, compared byte for byte with LVGL's RGB565 and RGB565A8 formats.
- A property test against a reference model written from the doc (random
  designs and folders: spellings, duplicates, unused names, subfolders),
  and a compiled variant.

## [0.8.0] - 2026-11-29

Screens look like their Figma frames: the screen's fill, buttons, lists and
grids, bars and sliders (design repo, `docs/design/13_styling_contract.md`
rev 3). No generated name or function changes.

### Looks different
Every visible change, so you can check the screens your firmware depends on:

- **Screen background:** the frame's solid fill (0.7.0: LVGL's theme
  background). A frame without a fill keeps the theme's background.
- **Several fills on one layer:** the topmost visible solid fill is used
  (0.7.0: the first, which is the bottom one). Gradient and image fills are
  skipped with a warning.
- **Buttons at rest:** no LVGL rounded corners (Figma's corner radius if
  set), no shadow, no padding. Pressed, focused, checked and disabled still
  look as LVGL's theme draws them; released, a button is exactly back to
  its at-rest look (N29).
- **Lists and grids:** only their Figma fill, stroke, radius and opacity;
  no theme background, border or padding. Direction, padding (less the
  border width) and gaps come from the frame's auto layout; without auto
  layout, none (N31).
- **Bars and sliders** (N7, N30):
  - **one layer (Form A):** the track is the fill at 25 % of its opacity,
    the indicator is the fill, corners are the layer's (square if none),
    and a slider's knob is round, in the fill's colour, as thick as the
    slider;
  - **frame with an `indicator` (and `knob`) child (Form B):** the frame's
    fill is the track, and the indicator and knob are drawn as in Figma,
    the knob at Figma's size;
  - all corners and knobs no longer come from the theme.

### Changed
- **Bars and sliders start at the first number of their range**
  (`temp_bar_n20_50` at −20, `drain_bar_100_0` at 100, full); 0.7.0 started
  at 0. A Form B bar or slider starts at the value its indicator shows: its
  length. A reversed bar's indicator drawn from the near end keeps its edge,
  with a warning, because LVGL fills a reversed bar from the far end.

### Added
- Warnings for a bar's or slider's child layers that aren't drawn (N37),
  for several possible indicators, for an indicator longer than the track,
  and for gradient and image fills.

### Known limits
- Strokes are always inside the layer: a Figma stroke centred on the edge
  or outside it differs by up to its width (N38, open).
- At the ends of a slider's range, LVGL centres the knob on the end of the
  track, so half of it is past the end.

### Tests
- Exact tests for each rule, read back from LVGL or checked against its
  pixel formulas: screen fills; buttons at rest, pressed and released back
  to the exact at-rest pixels, disabled; list and grid rows and cells at
  their auto-layout places; bar and slider start values for every range,
  per-part styles, Form A track pixels on light and dark panels, Form B
  indicator lengths and knob size and place; every Form B edge case at the
  XML level; Form A and B bars and sliders with random children in the
  property tests.
- **Similarity gate** (`tests/runtime/similarity_gate.json`): each frame of
  the Figma fixtures is compared with Figma's PNG (share of pixels with
  every channel within 10). Targeted frames must reach a threshold, others
  must not fall below a floor; frames that differ by design are named
  exceptions. Enforced from this release.

| Frame | 0.7.0 | 0.8.0 | Threshold |
|---|---|---|---|
| f_screen_fill | 0.0 % | 99.7 % | 99 % |
| f_screen_two_fills | 0.0 % | 99.1 % | 99 % |
| f_button_style | 96.5 % | 98.2 % | 98 % |
| f_button_events | 96.4 % | 98.5 % | 98 % |
| f_list | 86.5 % | 90.1 % | 90 % |
| f_list_layout | 97.2 % | 99.99 % | 98 % |
| f_bars_b | 71.0 % | 95.8 % | 95 % |
| f_sliders_b | 85.5 % | 98.9 % | 95 % |
| f_strokes | 89.5 % | 89.98 % | 89.95 % |
| showcase | 83.9 % | 84.8 % | — |

## [0.7.0] - 2026-11-28

Screens can be freed and rebuilt, and each screen's values live in RAM
whether or not it is built (design repo, `docs/design/11_screen_lifecycle_contract.md`).

### Breaking
- **A long press on an `_lp` or `_lpr` button no longer also calls
  `clicked`.** Its `clicked` callback is registered on
  `LV_EVENT_SHORT_CLICKED`: a short tap calls it, a hold calls only the
  long-press callback. Plain buttons, and buttons with only `_press` or
  `_release`, keep `LV_EVENT_CLICKED`. An application that relied on
  `clicked` after a hold must handle it in the long-press callback (N25).
- **Images show from `init`.** 0.6.0 showed an image only after
  `…_display()`. Call the new `…_hide()` after `init`, or before it, to
  start hidden (N32).
- **A second `init` does nothing.** 0.6.0 built a second copy of the
  screen and leaked the first.

### Added
- `ui_<screen>_deinit()`: frees a screen's LVGL objects (children,
  callbacks, animations) and resets its pointers; refused for the active
  screen. It reads back each slider's value first; a bar keeps the target of
  its animation; `init` rebuilds the screen as it was.
- `ui_<screen>_<image>_hide()`.
- `-DUI_LIFECYCLE_DEBUG`: an LVGL warning when a call reaches a screen that
  isn't built or a `deinit` is refused. Without it, no log calls.
- `UI_MAX_STRING_LENGTH` can be overridden (`-DUI_MAX_STRING_LENGTH=64`).
  It is now the minimum size of every text buffer.

### Changed
- **Every setter stores its value first,** then updates the screen if it is
  built. Values set before `init`, or while a screen is freed, show when it
  is built.
- **`load` does nothing** for a screen that isn't built (0.6.0 passed `NULL`
  to LVGL).
- **Design text is never cut:** a text buffer is sized for its design text
  if that is longer than `UI_MAX_STRING_LENGTH` (N34). Text set from code is
  cut at its buffer's size, at a whole UTF-8 character (new `ui_copy_text`).
- **PNGs with transparency keep it:** with the default colour format they
  are converted to `RGB565A8`; transparent pixels were black (N35).
- **RAM:** the screen structs grow by the button label buffers (an 8-byte
  pointer became a 30-byte buffer) and by design texts longer than 29
  bytes. On the test designs: golden +24, example +24, events +192,
  classify +216, hostile +96, features +488 bytes.

### Not done
- `init` doesn't recover from an allocation failure: LVGL 9.3 crashes
  inside its own code at most failure points when its asserts are off, and
  stops in its assert handler when they're on (the default). Measured;
  recorded as N36.

### Tests
- Lifecycle tests on every test design: second `init`, values before
  `init`, `deinit` of the active and of an inactive screen (pixel-checked
  replacement screen, memory back to the byte), 100 cycles without growth,
  values after `deinit`, a slider dragged by the virtual pointer, a bar
  freed mid-animation, the image show/hide matrix, exact text bytes, and the
  two build options. Written first and run on 0.6.0's code, where each
  failed at its named check.
- Eight deliberately broken versions of the generated code, each caught by
  its own check.
- Exact-pixel transparency test against LVGL's blend formula.
- L11: a tap and a hold on every `_lp`/`_lpr` button, with exact counts.
- An LVGL assert now ends a test program with `ASSERT file:line` instead of
  hanging.

## [0.6.0] - 2026-11-27

Generated code is now run, drawn and touched on every PR (design repo,
`docs/design/12_runtime_harness_contract.md`). No generated name, field or
function changes from 0.5.0. Fixes for what that found change how some
text looks.

### Fixed
- **Button text** no longer gets the button's box style: a button with a
  stroke drew a second border around its text, and a 50 % button's text was
  drawn at 25 %. Button text now takes the colour, size and alignment of
  its Figma Text layer, which were ignored (text was always LVGL's white
  14 px). New internal function `ui_apply_text_style()` in `ui_style.c`.
- **Font sizes 8 and 26–48** drew at 14: only 10–24 were mapped. Every
  even Montserrat size from 8 to 48 is mapped now, each when enabled in
  `lv_conf.h`.
- **Multi-line text.** Line breaks in Figma text arrived as spaces (the
  exporter writes them raw inside an XML attribute, which XML turns into
  spaces); they are kept now. Fixed-width text ("Auto height", "Fixed
  size") wraps. Horizontal alignment is read.
- **Text truncation** to the 29-byte label buffer counted `\n` as two
  characters and measured characters instead of UTF-8 bytes, so non-ASCII
  text could overflow and a cut could split an escape. It now fits the
  bytes and never splits a character or an escape.
- **A frame exported on its own** (the exporter's `<frame>` root, no page)
  was read as a page: each child became a screen. It is now one screen,
  with the same code as a page export of that frame (N33). Thanks to
  xrischan for the idea and first report (#18).

### Tests
- **L9, run:** every test design is built into a program with LVGL 9.3
  under AddressSanitizer, UndefinedBehaviorSanitizer and LeakSanitizer;
  every setter is called with edge values and checked.
- **L10, look:** every screen is rendered and compared pixel for pixel
  with a reviewed reference image (`tests/snapshots/`). Renders were
  measured identical across optimization levels and gcc 11.4/13.3, so the
  comparison is exact. `tests/regen_snapshots.py` regenerates selectively,
  with images to review.
- **L11, touch:** a virtual pointer taps, holds and drags every button and
  slider and checks which callbacks run, in which order, and that no
  widget is covered by another.
- **Feature fixtures and showcase** (`tests/fixtures/features/`,
  `tests/fixtures/showcase/`), built by a Figma plugin, with Figma's own
  PNGs. CI prints how much of each is generated and how close it looks.
- CI runs the run-time job on ubuntu-24.04 and ubuntu-22.04.

### Known
Found by the new tests, for later releases (design repo,
`docs/planning/01_findings_2026-11.md`): the screen's fill is ignored
(N22); buttons, lists, bars and sliders keep parts of LVGL's theme (N29–N31);
images only show after `…_display()` (N32) and lose transparency (N35);
label text is limited to 29 bytes (N34); a long press also calls `clicked` (N25).

## [0.5.0] - 2026-11-27

One rule set, in `figma2lvgl/core/naming.py`, now decides what each Figma
layer becomes and what it is called (design repo,
`docs/design/10_identifier_and_classification_contract.md`). Every name it
changes or fixes is reported as a warning naming the Figma layer.

### Breaking

Names and widgets change only in these cases. A design that compiled with
0.4.6 and hits none of them gets the same names. "0.4.6 → 0.5.0" pairs below
are real output of both versions.

- **Containers without a visible fill or stroke are dropped**, even with a
  meaningful name; their children move up to the parent. 0.4.6 kept any
  renamed container as a panel. Name it `panel_…` to keep it.
  `Content` → `btn_ok`: `ui_home_content_btn_ok_set_label()` →
  `ui_home_btn_ok_set_label()`.
- **Keywords are whole words.** `toolbar_bg`: a bar
  (`ui_home_toolbar_bg_set_value()`) → a panel (no setter). `silicone_pad`: an
  image → skipped. Keywords also work with any separator now, not only `_`,
  and alone: `Btn OK`, `btn-ok`, `BtnOk`, `btn`: skipped → button
  (`ui_home_btn_ok_set_label()`). `volume-slider` → slider.
- **Sliders named `<name>_slider_<min>_<max>`** were skipped (the `_slider`
  check ran before the range was removed): `brightness_slider_0_255` →
  slider 0..255, `ui_home_brightness_slider_set_value()`.
- **Bar ranges are removed from the name**, like slider ranges:
  `ui_home_battery_bar_0_100_set_value()` → `ui_home_battery_bar_set_value()`.
- **Repeated names** are numbered per parent: three `title` layers gave
  `title`, `title_0`, `title_0` (didn't compile) → `title`, `title_2`,
  `title_3`. The same name in two different panels is no longer renamed:
  `ui_home_panel_b_btn_go_1_set_label()` → `ui_home_panel_b_btn_go_set_label()`.
  Their callbacks name the parent instead:
  `ui_home_on_btn_go_1_clicked()` → `ui_home_on_panel_b_btn_go_clicked()`
  (and `ui_home_on_btn_go_clicked()` → `ui_home_on_panel_a_btn_go_clicked()`).
- **Event suffixes apply to buttons only**, and never take the whole name:
  label `time_click`: `ui_home_time_set_text()` →
  `ui_home_time_click_set_text()`. Button `btn_press`: field `btn` with a
  press callback → field `btn_press`, click callback
  (`ui_home_on_btn_pressed()` → `ui_home_on_btn_press_clicked()`).
- **Setters use the full path.** 0.4.6 kept the last three levels, so deep
  widgets could collide: `ui_home_b_c_deep_set_text()` →
  `ui_home_a_b_c_deep_set_text()`. Widgets three levels deep or less are
  unchanged.
- **Image files are named after the layer**, so repeated image layers share
  one PNG: a second `icon_wifi` needed `icon_wifi_0.png` → uses
  `icon_wifi.png`.
- **Names unusable in C are fixed with a type prefix** (0.4.6 generated
  invalid C): `2nd row` → `label_2nd_row`, `default` → `label_default`,
  `style` → `label_style`, `lv_logo` → `image_lv_logo`, `★` → `label_1`.
- **Screens:** two frames that give the same screen name (`Home` and `home`)
  are an error; 0.4.6 silently overwrote one with the other. A screen named
  `style`, `defs` or `config` is renamed (`ui_style_2.c`): 0.4.6 wrote
  `ui_style.c`, which replaced figma2lvgl's own file and broke the build.
- **Panels look like the Figma layer.** They start without LVGL's theme
  style: 0.4.6 drew every panel with a white background, a 2 px border and
  about 13 px padding, which also moved every child by about 15 px. A frame
  without "Clip content" no longer clips its children.
- **Widgets inside Groups and dropped frames are placed where Figma shows
  them.** In 0.4.6 a Group's children were offset twice and usually clipped
  away: in the coordinate fixture, three of four nested buttons weren't drawn
  at all (`tests/fixtures/coords/README.md`).
- **Hidden layers are not generated**, with everything inside them.
- **Leaf Rectangles and Frames with a fill or stroke** become empty panels
  (coloured boxes); 0.4.6 skipped them.

### Added
- Errors for designs that can't be generated correctly, before anything is
  written: two screens with one name, image layers with one name but
  different components, a range outside int32, a PNG named like one of
  figma2lvgl's files.
- A check of the planned output: every function, header guard and file
  (case-insensitively) must be generated once.
- Warnings for every renamed or fixed name, ignored keyword, skipped layer,
  image that can't be verified as the same picture, and rotated layer.

### Changed
- Internal names follow the C rules too: `_bar_anim_exec_cb` →
  `bar_anim_exec_cb` (file-static, not part of the API).
- ESP-IDF example: touch X was mirrored since driver 2.0.0; "Mirror touch X"
  and "Mirror touch Y" are now settings in the example's menu. README notes
  that touch isn't calibrated near the screen edges.
- README: the free LVGL library is all you need (not LVGL Pro); "Upgrading
  from 0.4.x"; the naming rules rewritten.

### Tests
- `tests/test_naming.py`: every table of the naming contract.
- `tests/golden/full/`: the complete output of eight designs, compared file by
  file.
- `tests/fixtures/coords/`: two exports built by Figma plugins
  (`tools/figma_fixture_plugin/`) with Figma's own positions; checked in
  Python and by running the generated code under LVGL 9.3.
- `tests/fixtures/naming_classify.xml`, `tests/fixtures/hostile/`: every
  classification rule, and names built to break naming, compiled as C and
  C++.
- Property tests (Hypothesis): random designs keep every naming invariant;
  compiled on PRs, main and tags; random seed nightly.

## [0.4.6] - 2026-11-26

### Fixed
- **Screens whose name starts with "s"** (such as `settings`) generated a
  button callback without the "s" (`ui_ettings_on_…`), so the C did not
  compile. Callback names now keep the full screen name. (B1)
- **C++:** an empty style was emitted as `{ .text = {0}, .box = {0} }`, out of
  declaration order, which g++ rejects (MSVC warns). It is now
  `{ .box = {0}, .text = {0}, .effects = {0} }`. The C++ fix announced in
  0.4.5 did not cover this. (B2)
- **Python version:** the package declared Python 3.8+ but needs 3.10. It now
  requires 3.10. (B3)
- **Image conversion on a clean install** failed because `pypng` and `lz4`
  were not dependencies. They are now. (B5)
- **`LVGLImage.py`** was downloaded from LVGL's `master` branch, unpinned. The
  package now uses its bundled copy, LVGL v9.3.0's file unmodified, with the
  tag, commit, SHA-256 and LVGL's MIT licence in its header. Nothing is
  downloaded; `platformdirs` is no longer a dependency. (B6)
- **`--verify-compile`** never had LVGL headers, so it could not pass. It now
  requires `--lvgl-include` and compiles against the real headers. (B7)

### Changed
- **A failed run no longer destroys the previous output.** figma2lvgl
  generates into `ui_src.staging/`, validates it (and runs
  `--verify-compile` there), then swaps it in. Before, the old output was
  deleted before anything was generated. Files you keep in `ui_src/` are
  carried over, a `ui_src.lock` file prevents two runs at once, and a run
  that was killed is tidied up by the next one.
- `--yes` now only skips the overwrite prompt (there is no download to confirm).
- Image files now come from LVGL v9.3.0's converter. Outside ESP-IDF, define
  `LV_LVGL_H_INCLUDE_SIMPLE` so they include `"lvgl.h"` (as in 0.4.5, whose
  downloaded converter had the same fallback).

### Changed
- Repository: removed the stale copy of the v0.4.0 tree under
  `docs/figma2lvgl_v040_fixed/` and its zip. Package code is unchanged.
- ESP-IDF example: the ILI9486 driver now comes from the ESP Component
  Registry (`khiyamiftikhar/esp-lcd-ili9486 ^1.1.0`) instead of a git
  branch, with the init code updated for that driver version.

- ESP-IDF example: LVGL held to the 9.3 line (`~9.3.0`) instead of any 9.x.
  `dependencies.lock` is not committed (it records the target). The design
  inputs moved to `examples/espidf/ili9486/design/`, the example builds
  every generated file from its own `ui_src/` (or `FIGMA2LVGL_UI_SRC`),
  and the generated `sdkconfig.old` was removed.
- ESP-IDF example: ESP32-C3 support (`sdkconfig.defaults.esp32c3`). Pins
  are split into per-target defaults files. Touch CS is a setting
  (`CONFIG_EXAMPLE_TOUCH_PIN_CS`) instead of a hardcoded GPIO, and touch uses
  the display's SPI host and MISO settings instead of fixed values.
- ESP-IDF example: `esp-lcd-ili9486` 2.0.0 (ESP-IDF 5.5.2 and 6.x). The
  horizontal-mirror workaround is removed (the driver fixed the cause),
  `rgb_endian` is replaced by `rgb_ele_order` (removed in IDF 6), and the
  example requires `esp_driver_spi` / `esp_driver_gpio` explicitly.
- `.gitignore`: `*.txt` now applies to the repo root only, so new
  `CMakeLists.txt` files are no longer ignored.
- `selection.xml` moved to `tests/fixtures/real/` (compile test fixture).

### Added
- CI (`.github/workflows/test.yml`): pytest on Python 3.10–3.13 (Ubuntu) and
  3.13 (Windows); generated output compiled as C and C++ with gcc/g++ and
  MSVC against LVGL 9.3.0 (`tests/compile`); the wheel installed offline and
  run with no network (`tests/wheel`); the ESP-IDF example built for
  ESP32-C3 with ESP-IDF 5.5.2 and 6.0.3. A single "CI result" check.
- `publish.yml` now publishes only from a `vX.Y.Z` tag on `main` with green
  tests, reruns the full suite, builds once, tests and publishes that same
  build, and checks the SHA-256 on PyPI. It no longer fires on other `v*` tags.
- `noxfile.py`: local sessions that mirror CI.
- `.gitattributes`: LF line endings for all text files.
- `RELEASING.md`: version rules, tagging rules and the release checklist.
- ESP-IDF example README: build steps, wiring and the verified configuration.

## [0.4.5] — 2026-05-17

### Fixed
- **Style zero-initializer fails in C++ mode** — `.style = {0}` is valid C99
  aggregate initialization but some ESP-IDF project configurations compile
  generated `.c` files as C++, where `{0}` on a nested struct is rejected.
  Changed to `.style = { .text = {0}, .box = {0} }` — explicit per-member
  zero-init, unambiguous on all compilers and language modes.

- **LVGLImage.py include block fails on ESP-IDF without user intervention** —
  LVGLImage.py emits a chain of `#if defined(LV_LVGL_H_INCLUDE_SIMPLE) / ...`
  guards whose `#else` fallback uses `#include "lvgl/lvgl.h"`, which fails on
  ESP-IDF. Previously required `--patch-esp-includes` flag or a CMake define.
  `image_converter.py` now patches this block automatically after every
  conversion, adding `|| defined(ESP_PLATFORM)` to the first condition so
  ESP-IDF projects work out of the box.

### Deprecated
- **`--patch-esp-includes`** — now a no-op. ESP-IDF include patching is
  applied automatically. Flag retained for backward compatibility; passing
  it logs a deprecation warning.

---

## [0.4.4] — 2026-05-15

### Changed
- **Callback model: weak linking removed, linker-error model adopted** —
  `__attribute__((weak))` stub definitions are no longer emitted in generated
  `.c` files. Callbacks are declared in `.h` and registered in `_init()` but
  have no default body. If not implemented, the linker reports an undefined
  reference. This works correctly on all compilers including MSVC (Visual
  Studio simulator). Implement a no-op body if you don't need the callback:
  `void ui_home_on_btn_ok_clicked(lv_event_t *e) { (void)e; }`

### Docs
- **README**: full rewrite to reflect v0.4.x architecture — typed per-screen
  struct, named event callbacks, bar/slider range encoding, button event
  suffixes, all widget types documented, linker-error callback model explained.
  Removed all v0.3.0 references (`ui_child_t`, `UI_MAX_CHILDREN`, `ChildSpec`,
  `ParsedChild`, generic array access).

---

## [0.4.3] — 2026-05-15

### Fixed
- **Styles never applied at runtime** — `emit_node_initializer()` never
  called `render_style_init()`, leaving every `.style` field
  zero-initialized. Since `ui_apply_style()` gates every property on
  `has_*` flags, all styles silently did nothing at runtime despite
  `ui_apply_style()` being called correctly in `_init()`.

  Fix: `.style` is now always the first field emitted in every node's
  initializer block — empty style → `.style = {0}`, non-empty →
  populated sub-structs with `has_*` flags set.

- **PANEL children with only a style block were silently dropped** from
  the initializer — the `if body.strip()` guard in
  `emit_screen_initializer()` treated a style-only body as empty.
  Guard removed; every node always has at least `.style = {0}`.

### Docs
- `05_code_generation.md`: corrected `emit_node_initializer` description
  from "emits only fields with non-default values" to "always emits
  `.style` first, then widget-specific fields"

---

## [0.4.2] — 2026-05-15

### Fixed
- **Callback name corruption for screens starting with 's'** — `_callback_name_for()`
  used `lstrip("s_")` which strips individual characters, not the prefix string.
  Screen names like `settings` or `splash` produced broken callback names
  (`ettings`, `plash`). Changed to `removeprefix("s_")`.

- **`UI_MAX_CHILDREN` phantom macro** — `config_writer.py` computed a max-children
  value and `main.py` logged and printed it as `UI_MAX_CHILDREN`, but this macro
  was never written to `ui_config.h`. Removed the dead computation and all
  references to the non-existent macro.

### Implemented
- **BAR range from Figma name** — bar widgets now support the same range encoding
  as sliders: `battery_bar_0_100` → range 0–100, `temp_bar_n20_50` → range −20–50.
  Adds `bar_min`/`bar_max` to `ParsedNode`, `int32_t min/max` to the generated BAR
  struct, and `lv_bar_set_range` now uses struct fields instead of the previous
  hardcoded `0, 100` with a `/* TODO */` comment.

### Removed
- **8 dead v0.3.0 files** that were never imported by the v0.4.0 pipeline:
  `core/generic_child.py`, `core/child_registry.py`, `core/utils/template_loader.py`,
  `core/templates/label_templates.py`, `core/templates/image_templates.py`,
  `core/templates/bar_templates.py`, `core/templates/screen_template.py`,
  `core/emit/layouts.py`. These contained the old `ui_child_t *c = &children[index]`
  pattern that contradicted the v0.4.0 architecture in docs and confused anyone
  reading the source tree.

### Tests
- `regen_golden.py` rewritten to use the current `parse_screen()` API
  (previously referenced deleted `ParsedChild` class and would not run)
- Added `test_bar_range_fields` and `test_bar_init_uses_struct_range` to
  `test_generator.py`
- Added `test_bar_range_from_name` to `test_parser.py`
- Golden files regenerated to reflect bar struct changes
- All 67 tests pass

### Docs
- `01_architecture.md`: corrected module map — `_C_LAYOUT`/`_H_LAYOUT` are defined
  in `core/generator.py`, not `core/emit/layouts.py` (which no longer exists)

## 0.4.1 — 2026-05-15

## Changed
- Added support for parsing **Figma event modifiers** from widget names.
- Introduced `parse_widget_name()` to separate widget IDs from modifiers.
- Added `EVENT_SUFFIX_MAP` and `BUTTON_DEFAULT_EVENT` for standardized event handling.
- Extended `ParsedNode` to store `event_modifiers`.
- Generator now strips event modifiers and slider range values before forming struct IDs.
- Buttons now always register `LV_EVENT_CLICKED` and can optionally register additional callbacks for explicitly defined modifiers.
- Weak callback generation now follows the naming pattern:
  `on_<widget_id>_<event>()`

## Fixed
- Fixed button text styling behavior in generated LVGL code.
- Previously, text styles were applied to the button container and relied on LVGL inheritance.
- Text styles are now applied directly to the internal label object.
- Button containers now only receive box-related styling (background, border, radius).
- Button text styles are now extracted from the Figma `Text` child and merged into `style.text`.
- This makes button styling behavior explicit and predictable.

## Documentation
- Added documentation for widget name parsing (base names vs modifiers).
- Documented that modifiers are stripped before `normalize_id()`.
- Documented slider range stripping behavior.
- Rewrote button architecture docs to reflect two-target styling:
  - box styles → button container
  - text styles → internal label
- Added full event suffix mapping tables with generated struct fields and callback examples.
- Updated code generation docs with new button initialization flow.
- Updated runtime styling docs to clarify that text styling applies to `LABEL` only.
- Updated Figma guide with new button behavior, callback naming, and event examples.
- Documented why `LV_EVENT_ALL` is intentionally not used.
- Updated tests and regenerated golden UI outputs.

---

## 0.4.0 — 2026-05-14

### Changed — Architecture (Breaking)

- **Per-screen hierarchical struct replaces generic flat array** — each Figma
  `<Frame>` now generates its own typed, file-static C struct that mirrors the
  Figma node hierarchy exactly. The firmware developer accesses widgets by name
  (`s_home.panel_top.time.lv_obj`) instead of by index
  (`children[2]`). The struct is never exposed in the `.h` file — only the
  generated API functions are public.
- **`ui_child_t` and `ui_screen_t` removed from `ui_defs.h`** — these generic
  structs are replaced by the per-screen generated structs. `ui_defs.h` now
  contains only `ui_child_type_t`, `ui_style_t`, and its sub-structs.
- **`UI_MAX_CHILDREN` removed from `ui_config.h`** — no longer needed since
  the screen struct is always exactly the right size for the design.
- **Parser is now a recursive tree walker** — replaces the flat direct-children
  walk from v0.3.0. The full Figma hierarchy is parsed to arbitrary depth.
  `ParsedNode` replaces `ParsedChild`; each node carries a `children` list.
- **Generator is now a three-pass emitter** — struct emitter (recursive),
  init emitter (BFS flat sequence), setter emitter (setters + callbacks).
  String templates (`core/templates/`) are no longer used for code generation.
- **API function names encode the hierarchy** — `ui_home_panel_top_time_set_text()`
  tells the developer exactly where in the Figma design the widget lives.
  No need to open Figma or read the struct to understand the path.

### Added

- **Button widget** (`btn_*` / `button_*` naming) — generates
  `lv_button_create()` with an internal label. Button label text is read from
  the first `<Text>` child inside the Figma button frame. Falls back to
  deriving label from the node name if no text child is present.
- **Slider widget** (`slider_*` / `*_slider` naming) — generates
  `lv_slider_create()` with configurable range. Range encoded in name:
  `brightness_slider_0_255` → min=0, max=255.
- **Panel / container** — any named Figma frame with visual properties
  (fill, border, or radius) becomes an `lv_obj_create()` container with
  scrollbars disabled and clickable flag off. Children of the panel are
  parsed recursively and nested in the generated struct.
- **Dynamic container escape hatch** (`list_*` / `grid_*` naming) — generator
  stops recursion at these nodes. Only the container `lv_obj_t*` is generated.
  Firmware fills it at runtime via `ui_{screen}_get_{id}()`.
- **Weak event callbacks** — BUTTON and SLIDER nodes generate
  `__attribute__((weak))` callbacks. Firmware overrides in its own `.c` file
  with no registration needed.
- **Structural frame promotion** — Figma frames with no fill, no border, no
  radius, and an auto-generated name (e.g. "Frame 12") are silently dropped.
  Their children are promoted to the parent level. Transparent to both
  designer and firmware developer.
- **Static vs dynamic text** — button `label_text` is `const char *` (Flash).
  All other label text is `char text[UI_MAX_STRING_LENGTH]` (RAM) with a
  setter generated.
- **Nesting depth limits** — warning at depth > 5, hard stop at depth > 7.
  Generator emits actionable log messages with the screen name and node name.
- **`ui_style.c` extended** — `ui_apply_style()` now handles
  `UI_CHILD_BUTTON`, `UI_CHILD_SLIDER`, `UI_CHILD_PANEL`. Slider indicator
  receives fill color on `LV_PART_INDICATOR` (same pattern as bar).
- **64 tests** across updated `test_parser.py` (37) and `test_generator.py`
  (27) — covers tree walker, button label extraction, panel nesting, dynamic
  container stop, BFS ordering, hierarchical struct and API name correctness.

### Removed

- `core/templates/label_templates.py`, `bar_templates.py`,
  `image_templates.py` — replaced by the three emitter modules.
- `core/utils/template_loader.py` — no longer needed.
- `core/child_registry.py`, `core/generic_child.py` — `ChildSpec` registry
  pattern replaced by direct emitter logic per `WidgetType`.
- `core/emit/layouts.py` — replaced by inline layout strings in `generator.py`.
- `validate_assets()` no longer takes a `child_registry` argument — IMAGE
  nodes are discovered via the parser tree directly.

### Known Limitations (deferred to v1.0.0)

Screen navigation, font family support, gradients, shadows, scrolling
containers, and Auto Layout / flex are not supported in this release.
See `DESIGN_SPEC_v040.md` for the full scope boundary.

---

## 0.3.0 — 2026-05-13

### Fixed
- **Label text never rendered** — `figma_parser.py` now reads text
  content from the FigML `characters` attribute (not `child.text`).
  Text is baked into `data.label.text` in the generated struct.
  `LABEL_INIT` applies it via `lv_label_set_text()` on first render.
  Label text lifecycle: Figma value is the design-time default;
  the generated setter provides full runtime control after that.
- **Control characters in label text** — `sanitize_c_string()` now
  escapes `\n`, `\r`, `\t`, and U+2028/U+2029 (FigML line separators).
  Previously, a label like "Time is\n15:00" produced invalid C.
- **Silent garbage from unrecognized Figma nodes** — structural nodes
  (grouping frames, component instances, decorative shapes) no longer
  silently become empty labels. Unrecognized nodes are now skipped with
  a `WARNING` that names the screen, the node, and the exact rename
  needed in Figma to generate a widget from it.
- **Image widgets ignored Figma dimensions** — `IMAGE_INIT` now calls
  `lv_obj_set_size(c->lv_obj, c->w, c->h)`. Previously, @2x PNG exports
  rendered at double the intended size.
- **`UI_MAX_CHILDREN` overflow** — removed the hardcoded `#define 16`.
  `config_writer.py` now computes the actual maximum child count from
  the parsed XML and writes it to `ui_config.h`. The struct array is
  always exactly the right size; no cap, no overflow, no user action.
- **`safe_substitute()` masking template bugs** — all template
  substitution now uses `substitute()`. A missing variable raises
  `KeyError` at generation time instead of leaving `${variable}` in
  generated C that fails at compile time.
- **`textAlignHorizontal` always returning None** — attribute does not
  exist in FigML exports; the read was dead code. Removed with a comment.
- **`UI_MAX_STRING_LENGTH` mismatch** — Python side was 64, C side 30.
  Both now use 30 (defined in `ui_config.h`).
- **Non-deterministic generated output** — `unique_types` was a `set()`;
  init case ordering varied between Python runs. Changed to an ordered
  list (first-appearance order). Same XML always produces the same C.

### Added
- **`WidgetType` enum** (`core/widget_type.py`) — replaces bare string
  type identifiers like `"UI_CHILD_LABEL"`. Typos now raise
  `AttributeError` at import time. `.c_enum_name()` emits the C literal.
- **`config_writer.py`** — writes `priv_include/ui_config.h` on every
  run. Contains `UI_MAX_CHILDREN`, `UI_MAX_STRING_LENGTH`,
  `UI_MAX_ID_LENGTH`, `UI_MAX_ICON_STATES`.
- **Naming patterns in `ChildSpec`** — `setter_name_pattern` and
  `callback_name_pattern` fields with `derive_setter_name()` and
  `derive_callback_name()` methods. `generator.py` no longer has
  per-type `if/elif` branches; adding a new widget type requires
  zero changes to the generator.
- **Per-screen bar range comment** — if a screen contains bar widgets,
  a `/* TODO: Bar range is hardcoded to 0-100 ... */` comment is emitted
  once above `_init()` listing each bar widget ID by name.
- **CLI flags**: `--yes` / `-y` (skip all prompts, auto-download
  `LVGLImage.py`), `--lvgl-tool PATH` (bypass cache and download —
  for CI and air-gapped builds), `--color-format` / `-f` (pixel
  encoding for PNG conversion: `RGB565`, `RGB888`, `ARGB8888`, `L8`),
  `--patch-esp-includes` (opt-in ESP-IDF include guard patching),
  `--verbose` / `-v` (debug logging), `--verify-compile` (post-generation
  `gcc -fsyntax-only` check on generated `.c` files).
- **Test suite** — 62 tests across `tests/test_parser.py` (38) and
  `tests/test_generator.py` (24). Includes golden-file tests for the
  generator, a realistic FigML XML fixture derived from a real export,
  and regression guards for the label fill routing fix and the
  unresolved template variable fix. `tests/regen_golden.py` helper
  for intentional generator changes.
- **All modules now actively used** — all imports resolve; no orphaned
  dead code remaining in the repo.

### Changed
- **Image converter** (`tools/image_converter.py`) rewritten as an
  importable `convert_images()` function. `main.py` calls it directly —
  no subprocess boundary. Color format is now a parameter, not a
  hardcoded constant.
- **Logging** — all diagnostic output in `main.py`,
  `figma_parser.py`, `figma_helpers.py`, and `image_converter.py`
  now uses Python's `logging` module. UX banners remain `print()`.
- **`normalize_id()`** now splits camelCase and PascalCase boundaries.
  `"BatteryBar"` → `"battery_bar"`, `"HTTPStatus"` → `"http_status"`.
- **`--patch-esp-includes` is now opt-in** (previously ran
  unconditionally). Recommended alternative: set
  `LV_LVGL_H_INCLUDE_SIMPLE=1` in `CMakeLists.txt`.
- **Design docs** — all 10 docs updated to reflect the post-fix
  codebase. Docs 05, 06, 08, 09 newly written.

### Removed
- Dead code: `core/model/`, `core/context.py`, `core/emit/c_file.py`,
  `core/emit/h_file.py`, `core/utils/code_buffer.py`,
  `core/cmake_generator.py`, `core/config_name.py`.
- `UI_CHILD_ICON` from `ui_child_type_t` — no spec, no template, no
  detection rule.
- `int_attr()` duplicate in `figma_helpers.py` — single definition
  in `utils.py`.

### Breaking Changes
- **`ui_defs.h` now includes `ui_config.h`** (auto-generated into
  `priv_include/` on every run). Any `.c` file that includes
  `ui_defs.h` now requires `priv_include/` on its include path —
  including `ui_style.c` in `priv_src/`.
  - ESP-IDF / Zephyr: handled automatically by component include dirs.
  - Bare-metal Makefile: add `-Iui_src/priv_include` to CFLAGS for
    all `ui_src/` source files.
- **Generated C output format changed** — struct initialisers, setter
  names, and init cases are regenerated. Existing hand-edited
  `ui_src/` output must be regenerated from the XML.

---

## 0.2.0 — 2026-03-29

### Added
- **Style foundation** — new `ui_style_t` struct with sub-structs `ui_style_box_t`, `ui_style_text_t`,
  and `ui_style_effects_t` added to `ui_defs.h`. Every widget now carries style data automatically.
- **Style extraction in parser** — `figma_parser.py` now reads fill color, text color, font size,
  corner radius, border color/width, and opacity from Figma XML per node type.
- **Style code generation** — `generator.py` emits `.style` initializer blocks in the generated
  screen structs. Nodes with no style emit `.style = { .box = {0}, .text = {0}, .effects = {0} }`.
- **Runtime style application** — new `ui_style.h` / `ui_style.c` added to the runtime library,
  exposing `ui_apply_style()`. Called once per widget at the end of the init loop — same call,
  same signature for every widget type. All future widgets get styling for free.
- **Font mapping** — `ui_get_font()` maps Figma font sizes to LVGL `lv_font_montserrat_*` pointers,
  guarded by `#if LV_FONT_MONTSERRAT_XX` so only enabled fonts compile.

### Fixed
- Image converter generated include block falling through to `#include "lvgl/lvgl.h"` on ESP32,
  causing a build error. Fixed by adding `LV_LVGL_H_INCLUDE_SIMPLE` guard.

---

## 0.1.3 — 2026-03-10
- Added author, classifiers, keywords and project URLs to pyproject.toml

## 0.1.2 — 2026-03-10
- Added Figma to XML conversion details in the README.md
- Added Figma XML export screenshot and example Figma file links

## 0.1.1 — 2026-03-08
- README updated: removed CMakeLists reference, added Figma design guide with element naming rules

## 0.1.0 — 2026-03-08
- Initial release