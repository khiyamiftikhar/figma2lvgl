# Board check

A fixed reference for checking a release on hardware. The board shows the
same Figma test frames the automated tests compare with Figma's PNGs, one at
a time, and each has a picture of exactly what the display must show.

```
board_check/
  board_check.xml      22 frames from tests/fixtures (make_design.py)
  icon_heart.png       images used by f_images
  icon_star.png
  expected/            per frame: Figma's export | what the display must show
  make_design.py       rebuilds board_check.xml and main/board_check_screens.c
  render_expected.py   renders expected/ on a PC with LVGL 9.3
```

The frames are 320 × 240, so they fill the top half of the 320 × 480
display. The bottom half is the board check's own status area (on LVGL's
top layer): the frame's number and name, the last event, and **Prev** and
**Next** buttons.

## Build and flash

From the repository root, in an ESP-IDF terminal. First generate the UI
from the board check design (this replaces the home screen's `ui_src/`;
generate from `design/ili9486.xml` again to go back):

```
python -m figma2lvgl.main -x examples/espidf/ili9486/board_check/board_check.xml -i examples/espidf/ili9486/board_check -d examples/espidf/ili9486 -y
cd examples/espidf/ili9486
```

Then build with the board check's settings file listed last. It turns on
"figma2lvgl example" → "Board check" and the fonts the frames use.

**ESP32-C3** (PowerShell)

```
$env:IDF_TARGET="esp32c3"
idf.py -B build_board_check_esp32c3 -D SDKCONFIG=sdkconfig.board_check_esp32c3 -D SDKCONFIG_DEFAULTS="sdkconfig.defaults;sdkconfig.defaults.esp32c3;sdkconfig.defaults.board_check" -D IDF_TARGET=esp32c3 build flash monitor
```

For an ESP32, replace `esp32c3` with `esp32` everywhere in the command.
The example's README (Build) explains each part of the command.

## What to check

For each frame, open `expected/<nn>_<frame>.png`. The right half is what the
display must show, pixel for pixel on a PC; the left half is Figma's export
of the frame, for reference. Small differences in text edges are normal
(the panel's colours and viewing angle also differ from a monitor). Look
for anything **in a different place, size, colour or shape**.

Then try the frame's widgets: every button and slider writes its event on
the status line (a slider shows its value).

| # | Frame | Look for | Try |
|---|---|---|---|
| 1 | f_screen_fill | whole screen blue (frame fill) | |
| 2 | f_screen_two_fills | green: the top of two fills | |
| 3 | f_screen_gradient | theme background: gradients aren't supported | |
| 4 | f_screen_no_fill | theme background (light grey) | |
| 5 | f_button_style | square, round, pill, stroked buttons; no shadows | press: darker and slightly larger; release: back exactly |
| 6 | f_button_events | five buttons | Tap → `btn_tap_clicked`; hold Hold → `btn_hold_long_pressed` only; Repeat held repeats; Down → `pressed` on touch; Up → `released` on lift |
| 7 | f_bars_a | Form A: pale tracks on the light panel, dark on the dark; sliders' knobs at the start | drag the sliders |
| 8 | f_bars_b | Form B: 0 %, 30 %, 100 %, rounded, the reversed blue bar filled from the right, vertical bars | |
| 9 | f_sliders_b | knobs at Figma's size: round 24, square 20 | drag them; values on the status line |
| 10 | f_bars | bars with ranges | |
| 11 | f_sliders | sliders with ranges | drag: values within each range |
| 12 | f_list_layout | list rows and grid cells at their auto-layout places | scroll the list |
| 13 | f_list | list without theme card | |
| 14 | f_strokes | inside stroke as Figma; centred and outside strokes drawn inside (known limit) | |
| 15 | f_opacity | 50 % layers blended | |
| 16 | f_nesting | nested panels | |
| 17 | f_covering | the grey box and the red Top button cover two blue buttons | Top → `btn_on_top_clicked`; a visible blue edge → that button's own event |
| 18 | f_hidden | hidden layers absent | |
| 19 | f_images | two stars and two hearts, with transparent edges (no black corners). The lower heart sits in `panel_icons`, a 120 × 50 panel with Figma's fill #F5F5F5 and no border: almost white, so it's barely visible, more when the display is tilted. It checks the icon's edges over a coloured panel | |
| 20 | f_text_multiline | line breaks and wrapping | |
| 21 | f_rotated | drawn unrotated (not supported) | |
| 22 | f_tiny | tiny widgets present | |

Moving between frames also checks the lifecycle: each **Next** builds the
new screen, loads it and frees the previous one (`deinit`). Going round
several times must keep working without running out of memory.

Touch isn't calibrated (example README, Known issues): near the edges a tap
can land a few pixels off. That's the touch input, not the drawing.

## Keeping it current

`tests/runtime/test_board_check.py` renders the pictures again on every
test run and fails if they differ from `expected/`. After an intended
change, run (from the repository root)

```
LVGL_DIR=<LVGL v9.3.0 checkout> python examples/espidf/ili9486/board_check/render_expected.py
```

and review the new pictures. To change which frames are shown, edit
`FRAMES` in `make_design.py`, run it, then render again. CI builds the
board check for ESP-IDF and checks that `board_check.xml` and
`main/board_check_screens.c` match the script.
