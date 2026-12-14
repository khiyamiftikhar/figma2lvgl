# figma2lvgl — Figma to LVGL C Code Generator

A **code-generation tool** that converts **Figma UI layouts** into
**LVGL C source files** ready to drop into any embedded project.

- Works with **any LVGL v9 project** (ESP-IDF, Zephyr, bare-metal, etc.)
- Installable via **pip** — no manual script setup
- Fully cross-platform — Windows, Linux, macOS

---

## ✨ Key Features

- 📐 Figma XML → Deterministic, reproducible C code
- 🎨 Figma styles (color, font, radius, border) → LVGL style calls, baked into the generated struct
- 🔤 Figma label text → baked into generated struct as design-time default
- 🧱 Per-screen typed C struct — firmware accesses `home.panel_top.time`, not `children[2]`
- 📦 Generates self-contained `ui_src/` folder
- 🧩 Buttons, sliders, bars, images, labels, panels, dynamic containers
- 🎯 Zero dynamic layout parsing at runtime
- 🔁 Named event callbacks — implement `ui_home_on_btn_ok_clicked()` and it just works

---

## 🚀 Installation

```bash
pip install figma2lvgl
```

### Prerequisites

- **Figma** with the **FigML — Figma XML Exporter** plugin installed
- **Python 3.10+**
- **LVGL 9.3** in your firmware project: the free, open-source library (MIT).
  LVGL Pro, LVGL's paid editor, is **not** needed; figma2lvgl doesn't use it.
  Image files are converted with LVGL's own `LVGLImage.py` from LVGL v9.3.0,
  which ships inside the package (MIT licence, provenance in its header).
  Nothing is downloaded. For a different LVGL version, pass that version's
  `LVGLImage.py` with `--lvgl-tool`.

### Upgrading from 0.8.x

0.9.0 converts **only the images the design uses** (see
[Images](#images-and-the-images-folder) below). Generated names don't
change. Two things to check:

- **A PNG your application declared itself** (`LV_IMG_DECLARE(logo)` for a
  PNG in the images folder that no layer uses) is no longer converted: add
  the image to the design, or convert it with LVGL's `LVGLImage.py`
  (bundled in figma2lvgl's `tools/`).
- **Image files include `"lvgl.h"`** like the rest of `ui_src/`, so
  `LV_LVGL_H_INCLUDE_SIMPLE` is no longer needed for them.

Folders that worked with 0.8.0 keep working: a PNG named exactly as its
image is still found. A PNG named like its Figma layer (`Wi-Fi Icon.png`) is
now found too, and a folder holding two PNGs for one image is now an error
naming both.

### Upgrading from 0.7.x

0.8.0 keeps every generated name and function. Screens look more like
Figma ([CHANGELOG.md](CHANGELOG.md), 0.8.0 → Looks different): the screen
takes its frame's fill, buttons lose LVGL's rounded corners and shadow
(the pressed, focus and disabled looks stay), lists and grids draw only
their Figma style and auto layout, and bars and sliders follow the Figma
drawing. Bars and sliders now **start at the first number of their range**
(0.7.0 started at 0); a Form B bar starts at the value its indicator shows.
Check screens whose look your firmware depends on, and read the bar and
slider guide below.

### Upgrading from 0.6.x

0.7.0 keeps every generated name. Three things behave differently
([CHANGELOG.md](CHANGELOG.md), 0.7.0 → Breaking):

- A long press on an `_lp`/`_lpr` button calls only the long-press
  callback, not `clicked` too.
- Images show from `init`; call `…_hide()` to start with one hidden.
- A second `init` does nothing (0.6.0 built a second copy); use the new
  `deinit` to free a screen you don't show.

### Upgrading from 0.4.x

0.5.0 changes what some Figma layers become and what some generated names
are. A design that compiled with 0.4.6 keeps its names unless it uses one of
the cases below; every case is listed with old and new names in
[CHANGELOG.md](CHANGELOG.md) under 0.5.0 → Breaking. In short:

- **Containers without a fill or stroke are no longer panels**, even when
  renamed (`Content`): they are dropped and their children move up a level,
  so their names lose that level (`ui_home_content_btn_ok_set_label` →
  `ui_home_btn_ok_set_label`). Name a container `panel_…` to keep it.
- **Keywords are whole words**: `toolbar_bg` is no longer a bar,
  `silicone_pad` no longer an image. They can now use any separator:
  `Btn OK` and `volume-slider` work.
- **Repeated names** are numbered `_2`, `_3`, … per parent, and the same
  name in two different panels is no longer renamed.
- **Widgets inside Groups and dropped frames are placed where Figma shows
  them.** 0.4.6 drew many of them at the wrong position or not at all.
- **Panels look like the Figma layer**: no LVGL theme background, border or
  padding.
- **Hidden layers** are no longer generated.

figma2lvgl prints a warning, naming the Figma layer, for every name it
changes or fixes. Run it on your design and read the warnings.

---

## 📖 Usage

```bash
figma2lvgl -x layout.xml
```

### All Arguments

| Argument | Description | Default |
|---|---|---|
| `-x` / `--xml` | Path to Figma XML file | **Required** |
| `-i` / `--images` | Folder with the design's PNG images ([which files](#images-and-the-images-folder)) | Same directory as XML |
| `-d` / `--dest` | Destination for generated output | Same directory as XML |
| `-y` / `--yes` | Skip the overwrite prompt | off |
| `--lvgl-tool PATH` | Use a different `LVGLImage.py` (for example a newer LVGL's) | bundled (LVGL v9.3.0) |
| `-f` / `--color-format` | PNG pixel encoding: `RGB565`, `RGB888`, `ARGB8888`, `L8` | `RGB565` |
| `--patch-esp-includes` | **Deprecated**: image files include `"lvgl.h"` on every platform. Kept for backward compatibility, has no effect. | — |
| `--callbacks DIR` | Folder with your callback definitions (for example `main/`). Callbacks not defined there get a stub file `DIR/ui_<screen>_callbacks.c`, created once and never changed | — |
| `-v` / `--verbose` | Enable debug-level logging | off |
| `--verify-compile` | Syntax-check the generated C with `gcc` against real LVGL headers before replacing the output; a failed check keeps the previous output | off |
| `--lvgl-include PATH` | Include folder for `--verify-compile`: the LVGL folder with `lvgl.h`, and the one with `lv_conf.h` if separate. Repeat as needed | — |

Every generated file, image files included, has `#include "lvgl.h"`: put
LVGL's folder on your include path, as for any LVGL project.

### Examples

```bash
# Minimal — everything next to the XML
figma2lvgl -x layout.xml

# Full control
figma2lvgl -x layout.xml -i assets/images -d build/output

# CI pipeline (no prompts, 32-bit display)
figma2lvgl -x layout.xml --yes -f ARGB8888

# Check the generated C against your LVGL before replacing the output
figma2lvgl -x layout.xml --yes --verify-compile --lvgl-include ../lvgl --lvgl-include ./config

# ESP-IDF: no special flags needed
figma2lvgl -x layout.xml
```

---

## 📁 Output Layout

```
ui_src/
  src/              ← Generated screen .c files (one per Figma frame)
  include/          ← Generated screen .h files
  priv_src/         ← Converted image .c files + ui_style.c
  priv_include/     ← assets.h, ui_config.h, ui_defs.h, ui_style.h
```

Drop `ui_src/` into your project and add the source files to your build system.

**Regenerating is safe.** The new output is generated and checked next to
`ui_src/` (in `ui_src.staging/`) and only then swapped in, so a failed run
leaves the previous `ui_src/` exactly as it was. Files you add to `ui_src/`
yourself (for example a `CMakeLists.txt`) are kept across runs. A
`ui_src.lock` file next to it stops two runs from writing at once. If a run
was killed, the next run tidies up and tells you what it did.

> **Build system note:** ensure `priv_include/` is on the include path for
> **all** source files in `ui_src/`. ESP-IDF and Zephyr handle this automatically.
> For bare-metal Makefiles, add `-Iui_src/priv_include` to your CFLAGS.

### Using a generated screen

```c
#include "ui_home.h"

// Implement event callbacks in your application .c
// (linker error if missing — see Event Callbacks section below)
void ui_home_on_btn_ok_clicked(lv_event_t *e)    { /* navigate, update state */ }
void ui_home_on_btn_ok_long_pressed(lv_event_t *e) { /* hold action */ }

// In your app init:
ui_home_init();   // creates LVGL objects, applies styles, shows Figma text and images
ui_home_load();   // makes this screen active

// At runtime — update widgets:
ui_home_time_set_text("16:30");
ui_home_battery_bar_set_value(85, 300);   // animated over 300 ms
ui_home_icon_wifi_hide();                 // and ui_home_icon_wifi_display()
ui_home_btn_ok_set_label("Confirm");
```

### Screen lifecycle

Each screen's values (texts, bar and slider values, which images show) live
in RAM whether or not the screen is built. Setters store the value and, if
the screen is built, show it; `init` builds the screen from the stored
values.

```c
ui_home_time_set_text("16:30");   // fine before init: shown when it's built
ui_home_init();                   // builds it; a second call does nothing
ui_home_load();                   // shows it; does nothing if it isn't built

ui_settings_init();
ui_settings_load();               // switch first: the active screen can't be freed
ui_home_deinit();                 // frees home's LVGL objects, keeps its values
ui_home_init();                   // later: rebuilt as it was
```

- `deinit` does nothing for the active screen; load another screen first.
- It reads back each slider's position, so a value the user dragged is kept.
  A bar keeps the target of its animation.
- Pointers from the accessors (`ui_home_<list>_get()`) and anything your
  application added to the screen's objects (children, styles) are gone
  after `deinit`; add them again after `init`.
- Call these from the thread that runs LVGL, or with LVGL locked.
- Build with `-DUI_LIFECYCLE_DEBUG` to get an LVGL warning when a call
  reaches a screen that isn't built, or a `deinit` is refused.
- `init` doesn't recover from running out of memory: LVGL 9.3 can't (it
  stops in its assert handler by default). Give LVGL enough memory for the
  screens you build at the same time.

---

## 🎨 Designing in Figma

figma2lvgl reads the **Figma node name** to identify each UI element type and
**Figma styles** to generate matching LVGL style calls.

### Exporting XML from Figma

figma2lvgl reads XML exported via the **FigML — Figma XML Exporter Plugin**.

1. Right-click your frame in Figma
2. Go to **Plugins → FigML - Figma XML Exporter Plugin → FigML**
3. Export and save the `.xml` file
4. Pass it to figma2lvgl with `-x`

![FigML Usage](https://raw.githubusercontent.com/khiyamiftikhar/figma2lvgl/v0.4.4/docs/figma-export.png)
---

### Supported Widgets

figma2lvgl splits each layer name into words (separated by `_`, spaces,
hyphens or camelCase: `Btn OK`, `btn-ok`, `BtnOk` and `btn_ok` all give the
words *btn* and *ok*) and looks for type keywords among them. Keywords are
**whole words**: `toolbar` doesn't contain the keyword `bar`.

#### Text / Label

Any `Text` layer becomes an LVGL label. The text typed in Figma is the
initial value.

```
Figma layer:  Text (any name, e.g. "time", "welcome_label")
Maps to:      lv_label_create()
```

#### Button

First word `btn` or `button`. The button's text is its first `Text` child.

```
Figma name:   "btn_ok", "button_cancel", "Btn OK", "BtnSave"
Maps to:      lv_button_create()
```

**Event suffixes**: a last word that registers one more event.
`LV_EVENT_CLICKED` is always registered:

| Figma name | Events registered |
|-----------|----------------------|
| `btn_ok` | click |
| `btn_ok_lp` | click (a short tap only) + `LV_EVENT_LONG_PRESSED` |
| `btn_ok_lpr` | click (a short tap only) + `LV_EVENT_LONG_PRESSED_REPEAT` |
| `btn_ok_press` | click + `LV_EVENT_PRESSED` |
| `btn_ok_release` | click + `LV_EVENT_RELEASED` |

The suffix isn't part of the name: `btn_ok_lp` gives the field `btn_ok`.
Suffixes only apply to buttons, and only when something remains after the
keyword: `btn_press` is a button named `btn_press` (a label named
`time_click` keeps its full name too).

#### Image / Icon

A word `icon` or `image` anywhere in the name, or a component instance that
contains vector shapes.

```
Figma name:   "icon_wifi", "image_logo", "Wi-Fi Icon"
Maps to:      lv_image_create()
Image:        icon_wifi, image_logo, wi_fi_icon (the layer's name as an identifier)
PNG:          icon_wifi.png, or named like the layer ("Wi-Fi Icon.png")
```

Several layers with the same name show the same image. If they are
instances of *different* components, figma2lvgl stops with an error naming
both; if it can't tell (plain layers), it warns. Which PNG is used: see
[Images and the images folder](#images-and-the-images-folder).

The image shows from `init`, as in Figma; `…_hide()` clears it and
`…_display()` shows it again. A PNG with transparency keeps it (converted to
`RGB565A8`, 3 bytes a pixel); opaque PNGs are `RGB565` (2 bytes a pixel).

#### Images and the images folder

figma2lvgl converts **only the images the design uses**, each once, from a
PNG directly in the images folder (`-i`, else the XML's folder). A PNG is an
image's when its name without `.png` (any case) is:

- the image's name: `wi_fi_icon.png`; or
- a name that becomes it the way a layer's name does: `Wi-Fi Icon.png`,
  `WI-FI ICON.PNG`, `wi fi icon.png`. So the PNG Figma exports for a layer,
  named after it, works as it is.

An image named from its position because its layer's name has no usable
characters (a layer named `★` gives `image_1`) needs exactly
`image_1.png`; renaming the layer gives it a stable name.

The C file and symbol are always the image's name (`priv_src/wi_fi_icon.c`,
`wi_fi_icon`), whatever the PNG is called.

Before writing anything, figma2lvgl checks every image and lists every
problem; the previous `ui_src/` stays as it was:

```
ERROR: image 'wi_fi_icon' has no PNG in /work/images
       used by: home/header/Wi-Fi Icon, settings/Wi-Fi Icon
       add a PNG named 'wi_fi_icon.png', or named like the layer ('Wi-Fi Icon.png')
ERROR: image 'icon_heart' matches several PNGs in /work/images: 'Icon Heart.png', 'icon_heart.png'
       used by: home/icon_heart
       keep one
```

Two PNGs for one image are an error even when one of them has the exact
name, because they may be different pictures.

Everything else in the folder is ignored: it isn't opened, converted or
checked, so screenshots or unused icons can stay there. The run says how
many (`INFO: 3 PNGs in … aren't used by the design; ignored`; `-v` lists
them). Subfolders aren't searched, and Figma's scale suffixes
(`icon@2x.png`) aren't recognised. A design without images converts
nothing, and doesn't need `pypng` or `lz4`.

#### Bar

A word `bar` anywhere in the name. Put the range in the last two words:

```
Figma name:   battery_bar          → range 0–100 (default)
              battery_bar_0_100    → range 0–100, field "battery_bar"
              temp_bar_n20_50      → range −20–50 (n = negative)
Maps to:      lv_bar_create()
```

#### Slider

First or last word `slider` (before the range):

```
Figma name:   slider_volume, volume-slider
              brightness_slider_0_255  → range 0–255
              slider_rev_100_0         → reversed (LVGL supports min > max)
Maps to:      lv_slider_create()
```

#### Drawing bars and sliders in Figma

*Since 0.8.0 (design doc 13 rev 3).* There are two ways to draw one.
Pictures from the test fixtures: Figma's export, then what LVGL draws from
it.

**Form A — one layer.** A rectangle (or frame without children) named as a
bar or slider, with one fill: the colour of the filled part.

![Form A: one rectangle per bar or slider, on a light and a dark panel](docs/figma_guide/bars_form_a_figma.png)

![The same frame drawn by LVGL: tracks at 25 %, bars at their first value](docs/figma_guide/bars_form_a_lvgl.png)

- The filled part (indicator) is your fill; the track behind it is the same
  colour at 25 % opacity, so progress is always visible.
- Corners follow the layer's corner radius (square if none).
- A slider's knob is round, your colour, as tall as the slider is thick, so
  it never sticks out above or below (at the very ends of the range, LVGL
  centres it on the end, so half of it is past the end).
- It starts at the first number of its range: one rectangle shows a colour,
  not a value, and your code sets the value. That's empty for a normal range
  (`temp_bar_n20_50` at −20) and **full** for a reversed one
  (`drain_bar_100_0` at 100, like a battery that drains).

**Form B — track, indicator and knob as layers.** A frame named as a bar or
slider. Its own fill (and stroke) is the track. Inside it:

- a child named with the word `indicator`: the filled part's colour and
  corners. **Its length is the starting value:** an indicator drawn across
  30 % of the track starts the bar at 30 % of its range. Draw it from the
  end LVGL fills from: the left (or bottom) end for a normal range, the
  **right (or top) end for a reversed range** such as `_100_0`.
- for a slider, a child named with the word `knob`: its colour, size and
  shape (an ellipse gives a round knob).

![Form B bars: 0 %, 30 %, 100 %, rounded, reversed, vertical](docs/figma_guide/bars_form_b_figma.png)

![The same frame drawn by LVGL](docs/figma_guide/bars_form_b_lvgl.png)

The blue bar is reversed (`_100_0`) and its indicator is drawn from the
left, so LVGL keeps its edge and swaps the colours (see the rules below).

![Form B sliders: round and square knobs, horizontal and vertical](docs/figma_guide/sliders_form_b_figma.png)

![The same frame drawn by LVGL](docs/figma_guide/sliders_form_b_lvgl.png)

Rules that keep Form B predictable:

- Only the indicator's **length** counts, not where it sits. The one
  exception: a reversed bar's indicator drawn from the left (or bottom) end.
  LVGL fills a reversed bar from the other end, so figma2lvgl keeps the
  edge where you drew it, the colours on either side swap, and it warns.
- No child named `indicator`: the only rectangle that isn't the knob is
  used. If there are several, the bar is drawn as Form A and figma2lvgl
  warns, naming them. Name your indicator to avoid this.
- Any other child is ignored with a warning; none becomes a widget.

#### Panel (Container)

A Frame with a visible fill or stroke, or any layer whose first word is
`panel`. Its children become nested struct fields. A leaf Rectangle or Frame
with a fill or stroke becomes an empty panel (a coloured box). A panel draws
only what the Figma layer has (no LVGL theme background, border or padding)
and clips its children only if the Frame has "Clip content" on.

```
Figma layer:  Frame with a visible fill or stroke, or "panel_…"
Maps to:      lv_obj_create()
```

Containers without a visible fill or stroke (Groups, plain Frames) are
**dropped**: their children are placed directly in the parent, at the
position Figma shows. Name a container `panel_…` to keep it as an
(invisible) panel, for example as a slot your firmware fills at run time.

#### Dynamic Container

First word `list` or `grid`: a scrollable container whose children are not
generated; firmware fills it at run time.

```
Figma name:   "list_devices", "grid_apps"
Maps to:      lv_obj_create() with LV_SCROLLBAR_MODE_AUTO
Accessor:     ui_home_get_list_devices() → returns lv_obj_t*
```

### Naming Rules Summary

| Widget | Name |
|--------|----------------|
| Label | Any `Text` layer |
| Button | First word `btn` or `button` |
| Slider | First or last word `slider` |
| Dynamic | First word `list` or `grid` |
| Bar | Word `bar` anywhere |
| Image | Word `icon` or `image` anywhere |
| Panel | First word `panel`, or a visible fill/stroke |

> **When two keywords meet**, the earlier row wins: `btn_slider` is a button,
> `bar_icon` a bar, `panel_btn` a panel. figma2lvgl warns which keyword it
> ignored.

> **Skipped layers:** hidden layers (with everything inside them), vectors,
> component instances without vector shapes, and leaf shapes with no keyword
> and nothing visible. Each skip is logged with the layer name and how to
> fix it.

> **Rotation** is not supported: a rotated layer is drawn unrotated, with a
> warning.

### Generated names

Each layer's name becomes a struct field: lowercased, with anything other
than letters and digits turned into `_` (`Brightness Slider` →
`brightness_slider`; camelCase is kept together, so `BatteryBar` →
`batterybar`). Functions are built from the screen name and the path of
fields: `ui_home_panel_top_time_set_text()`.

figma2lvgl fixes names that can't be used in C, and warns for each one:

| Layer name | Becomes | Why |
|---|---|---|
| `2nd row` | `label_2nd_row` | starts with a digit |
| `default`, `class` | `label_default`, `label_class` | C or C++ keyword |
| `style`, `text` | `label_style`, `label_text` | used by the generated struct |
| `lv_logo` | `image_lv_logo` | LVGL's own prefix |
| `★` | `label_1` | no usable characters |
| `title`, `title` (same parent) | `title`, `title_2` | repeated name |

The same name in two different panels is fine (`panel_a.title`,
`panel_b.title`). If two buttons share a name, their callbacks include the
parent: `ui_home_on_panel_a_btn_ok_clicked()`. Two frames that give the same
screen name (`Home` and `home`) are an error; a screen named `style`, `defs`
or `config` is renamed (`style_2`) because figma2lvgl's own files use those
names.

> **Nesting depth limits** — depth > 5 emits a warning; depth > 7 skips
> the subtree with an error. Aim for 2–3 levels in practice.

---

### Supported Styles

Styles applied in Figma are extracted and baked into the generated C struct.
`ui_apply_style()` is called at init time — no manual style code needed.

| Figma Property | Applies To | LVGL Call |
|---|---|---|
| Fill color | All widgets | `lv_obj_set_style_bg_color` |
| Fill opacity | All widgets | `lv_obj_set_style_bg_opa` |
| Text color | Labels, button labels | `lv_obj_set_style_text_color` |
| Font size | Labels, button labels | `lv_obj_set_style_text_font` |
| Text alignment (left, center, right) | Labels, button labels | `lv_obj_set_style_text_align` |
| Corner radius | All widgets | `lv_obj_set_style_radius` |
| Stroke color | All widgets | `lv_obj_set_style_border_color` |
| Stroke weight | All widgets | `lv_obj_set_style_border_width` |
| Opacity | All widgets | `lv_obj_set_style_opa` |

> **Button text** takes the colour, size and alignment of the button's first
> Text layer in Figma, applied to LVGL's label inside the button. The
> button's own fill, stroke, radius and opacity stay on the button.

> **Line breaks and wrapping:** line breaks in Figma text are kept. Text with
> a fixed width in Figma ("Auto height" or "Fixed size") wraps at that width;
> "Auto width" text doesn't. The design's own text is never cut. Text set
> from code is kept in a buffer of at least `UI_MAX_STRING_LENGTH` bytes
> (30 by default; `-DUI_MAX_STRING_LENGTH=64` raises it), larger if the
> design text needs it; longer text is cut, with a whole character
> and escape at the end.

> **Multiple fills:** the topmost visible solid fill is used (Figma lists
> fills bottom to top). Gradient and image fills aren't supported: they are
> skipped with a warning.

> **The screen** takes its frame's solid fill as its background. A frame
> without a fill keeps LVGL's theme background.

> **Buttons** are drawn as their Figma layer when untouched: no LVGL rounded
> corners (Figma's corner radius if set), no shadow, no padding. LVGL's
> theme still shows pressed (darker, slightly larger), focused, checked and
> disabled.

> **Lists and grids** draw only their Figma fill, stroke, radius and
> opacity. The frame's auto layout sets the direction (vertical → column,
> horizontal → row, wrap → wrapped), padding (Figma measures it from the
> outer edge, so the border width is taken off) and gaps. Without auto
> layout: no padding, no gaps, no layout.

> **Strokes** are always drawn inside the layer. Figma can also draw them
> centred on the edge or outside it; such a stroke differs by up to its
> width (finding N38).

#### Font Sizes

Figma font sizes are mapped to LVGL Montserrat fonts.
Supported: every even size from `8` to `48`. Any other size, or a size not
enabled in `lv_conf.h`, falls back to `LV_FONT_DEFAULT`.

Enable only what your design uses in `lv_conf.h`:
```c
#define LV_FONT_MONTSERRAT_12  1
#define LV_FONT_MONTSERRAT_14  1
```

---

## 🔔 Event Callbacks

Every button and slider gets named event callback functions declared in its `.h`:

```c
// Declared in ui_home.h — you must implement these
void ui_home_on_btn_ok_clicked(lv_event_t *e);
void ui_home_on_btn_ok_long_pressed(lv_event_t *e);   // only if btn_ok_lp in Figma
                                                      // (then clicked is a short tap only)
void ui_home_on_brightness_slider(lv_event_t *e);
```

The generated `_init()` registers them with `lv_obj_add_event_cb()` automatically.
**You just implement the functions — no registration needed.**

```c
void ui_home_on_btn_ok_clicked(lv_event_t *e)
{
    lv_obj_t *btn = lv_event_get_target(e);
    ui_home_welcome_set_text("Button clicked!");
}
```

> **Linker error if not implemented.** If a callback is declared but you
> haven't defined it, the linker will report an undefined reference. This
> is intentional — it makes missing handlers explicit rather than silently
> doing nothing. Implement a no-op body if you don't need the callback yet:
> ```c
> void ui_home_on_btn_ok_clicked(lv_event_t *e) { (void)e; }
> ```

> **MSVC / Visual Studio:** `__attribute__((weak))` is not supported on MSVC.
> figma2lvgl does not use weak linking — callbacks are plain `extern` declarations,
> so the same linker-error model applies on all compilers including MSVC.

---

## 🧠 Architecture Overview

```
Figma XML + PNG assets
        │
        ▼
    figma_parser.py     reads XML → ParsedScreen / ParsedNode tree
        │
        ▼
    node_emitter.py     emits per-screen typed C struct + initializer
    init_emitter.py     emits flat BFS _init() body
    setter_emitter.py   emits setters + callback declarations
        │
        ▼
    generator.py        assembles .c and .h per screen
        │
        ▼
  ui_src/
    src/            ← ui_home.c, ui_settings.c, ...
    include/        ← ui_home.h, ui_settings.h, ...
    priv_src/       ← image .c files + ui_style.c
    priv_include/   ← assets.h, ui_config.h, ui_defs.h, ui_style.h
```

The generated struct mirrors the Figma hierarchy exactly:

```c
// Firmware accesses named fields — not generic arrays
s_home.panel_top.time.lv_obj
s_home.panel_top.icon_wifi.lv_obj
s_home.btn_ok.lv_obj
```

---

## 💡 Example Integrations

See the `examples/` folder for ready-to-use project setups:

```
examples/
  espidf/
    ili9486/        ← ESP32 + ILI9486 320×480 display: a starting point for your app
    board_check/    ← test frames and pictures to check a release on that board
    common/         ← the display and touch driver both share
```

Each has its build steps in its README.md.

More platform examples (STM32, Zephyr, bare-metal) coming soon.

---

## 🧪 Development and Tests

The test sessions mirror CI. With [nox](https://nox.thea.codes/) installed:

```bash
nox                  # tests, compile, wheel
nox -s tests         # parser and generator tests
nox -s compile       # generated output compiled as C and C++ against LVGL 9.3
nox -s wheel         # build the wheel, install it offline, run it with no network
nox -s runtime       # generated designs run under LVGL with sanitizers (gcc, Linux)
nox -s compile_msvc  # the compile check with MSVC (Visual Studio Developer prompt)
nox -s espidf        # build the ESP-IDF example (ESP-IDF terminal)
```

The compile session fetches LVGL v9.3.0 once into `.nox/`. To run the
compile tests directly, set `LVGL_DIR` to an LVGL checkout and run
`pytest tests/compile`.

The run-time tests (`tests/runtime/`) build each test design into a C
program with LVGL, compiled with AddressSanitizer and UndefinedBehavior-
Sanitizer, and check every setter's result. The sanitizer build of LVGL is
cached in `~/.cache/figma2lvgl/runtime`. To debug one design or screen:
`LVGL_DIR=... python -m tests.runtime.harness example --screen home`, which
keeps the C program and its output in the folder it prints.

They also render every screen and compare it, pixel for pixel, with its
reviewed reference image in `tests/snapshots/<design>/<screen>.png`. After
an intended change to how screens look, regenerate the references with
`LVGL_DIR=... python tests/regen_snapshots.py` (narrow it with `--case` and
`--screen`); it lists added, changed and removed screens and writes old, new
and difference images to `snapshot_review/` to check before committing.

When a reference doesn't match on CI, the failure names the screen and the
number of changed pixels, and the job's `runtime-artifacts-<runner>`
artifact holds three images per screen under `<design>/snapshots/`:
`<screen>.new.png` (what the code draws now), `<screen>.ref.png` (the
committed reference) and `<screen>.diff.png` (changed pixels in red over a
faded reference). If the change is intended, regenerate and commit the
references; if not, the red pixels show where to look.

`tests/fixtures/features/` holds one small Figma frame per feature (built by
`tools/figma_fixture_plugin/round3/`) with Figma's own PNG of each frame,
`tests/fixtures/styling/` the styling frames (round 4), and
`tests/fixtures/showcase/` a screen with everything, including features
not supported yet. CI prints, per frame, how many layers were generated and
how close LVGL's render is to Figma's PNG (`tests/runtime/test_showcase.py`).
`tests/runtime/similarity_gate.json` sets, per frame, the similarity it
must reach (with the reason) or a floor it must not fall below; frames that
differ from Figma by design are named exceptions. A frame below its
threshold or floor fails the run.

The naming property tests use Hypothesis profiles: `ci` (50 examples, the
default), `full` (200, compiled) and `nightly` (200, random seed). Pick one
with `HYPOTHESIS_PROFILE=full`. After an intended change to the generated
output, regenerate the reference files with `python tests/regen_golden.py`
and review the diff.

---

## 🏁 Design Philosophy

| Principle | What it means |
|-----------|--------------|
| **Figma = layout + style** | All geometry, colors, fonts come from Figma — nothing hardcoded in C |
| **Naming = semantics** | Layer names (and visible fills) determine widget types; rename in Figma to change the generated widget |
| **Struct mirrors hierarchy** | Generated struct matches Figma's layer tree exactly — named fields, no generic arrays |
| **Output = portable C** | No dependencies beyond LVGL v9 |
| **Initial state = Figma** | Generated structs carry Figma text and styles as the design-time default; firmware updates from there |