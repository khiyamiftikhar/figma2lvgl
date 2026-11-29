"""v0.8.0 styling, behaviour by behaviour (design doc 13 rev 2, section 5).

Exact checks on the round 4 fixtures (tests/fixtures/styling), read back
from LVGL 9.3 after the generated init, beside the similarity gate:

- screen fills (3.1): the frame's fill is the screen's background; with
  two fills the topmost (last in the XML) wins; a gradient-only frame and a
  frame without fill keep the theme's background;
- lists and grids (3.4): no theme card; rows the application adds stack
  with Figma's padding and gap; the list scrolls when they overflow; a grid
  wraps cells with both gaps; a list without auto layout has no layout.
"""

import os
import subprocess

import pytest

from tests.golden_cases import generate
from tests.runtime.harness import build
from tests.runtime.lvgl_lib import ASAN_OPTIONS, UBSAN_OPTIONS, build_library

PROGRAM = r"""
#include <stdio.h>
#include "lvgl.h"
#include "%(src)s/ui_f_screen_fill.c"
#include "%(src)s/ui_f_screen_two_fills.c"
#include "%(src)s/ui_f_screen_gradient.c"
#include "%(src)s/ui_f_screen_no_fill.c"
#include "%(src)s/ui_f_list_layout.c"
static uint16_t fb[320 * 240];
static uint32_t now;
static uint32_t tick(void) { return now; }
static void flush(lv_display_t *d, const lv_area_t *a, uint8_t *p) { (void)a; (void)p; lv_display_flush_ready(d); }
static void bg(const char *name, lv_obj_t *o)
{
    lv_color_t c = lv_obj_get_style_bg_color(o, LV_PART_MAIN);
    printf("BG %%s %%02x%%02x%%02x %%d\n", name, c.red, c.green, c.blue, (int)lv_obj_get_style_bg_opa(o, LV_PART_MAIN));
}
static void items(const char *name, lv_obj_t *parent, int n, int w, int h)
{
    for (int i = 0; i < n; i++) { lv_obj_t *c = lv_obj_create(parent); lv_obj_remove_style_all(c); lv_obj_set_size(c, w, h); }
    lv_obj_update_layout(parent);
    for (int i = 0; i < n; i++) {
        lv_obj_t *c = lv_obj_get_child(parent, i);
        lv_area_t pa, ca; lv_obj_get_coords(parent, &pa); lv_obj_get_coords(c, &ca);
        /* From the container's outer edge, as Figma measures padding. */
        printf("AT %%s %%d %%d %%d\n", name, i, (int)(ca.x1 - pa.x1), (int)(ca.y1 - pa.y1));
    }
    printf("SCROLL %%s %%d %%d\n", name, (int)lv_obj_get_scroll_bottom(parent),
           lv_obj_has_flag(parent, LV_OBJ_FLAG_SCROLLABLE) ? 1 : 0);
    printf("CARD %%s border=%%d radius=%%d\n", name,
           (int)lv_obj_get_style_border_width(parent, LV_PART_MAIN), (int)lv_obj_get_style_radius(parent, LV_PART_MAIN));
}
int main(void)
{
    lv_init(); lv_tick_set_cb(tick);
    lv_display_t *d = lv_display_create(320, 240);
    lv_display_set_buffers(d, fb, NULL, sizeof fb, LV_DISPLAY_RENDER_MODE_FULL);
    lv_display_set_flush_cb(d, flush);
    lv_obj_t *theme = lv_obj_create(NULL);
    bg("theme", theme);
    ui_f_screen_fill_init(); bg("fill", s_f_screen_fill.lv_screen);
    ui_f_screen_two_fills_init(); bg("two_fills", s_f_screen_two_fills.lv_screen);
    ui_f_screen_gradient_init(); bg("gradient", s_f_screen_gradient.lv_screen);
    ui_f_screen_no_fill_init(); bg("no_fill", s_f_screen_no_fill.lv_screen);
    ui_f_list_layout_init(); ui_f_list_layout_load();
    items("list_padded", s_f_list_layout.list_padded.lv_obj, 12, 100, 20);
    items("grid_cells", s_f_list_layout.grid_cells.lv_obj, 4, 25, 25);
    items("list_plain", s_f_list_layout.list_plain.lv_obj, 2, 30, 20);
    return 0;
}
"""


@pytest.fixture(scope="module")
def output(lvgl, tmp_path_factory):
    work = tmp_path_factory.mktemp("styling")
    ui_src = generate("styling", work / "gen")
    program = work / "styling.c"
    program.write_text(PROGRAM % {"src": (ui_src / "src").as_posix()}, encoding="utf-8")
    exe = build(program, ui_src, lvgl, build_library(lvgl))
    env = dict(os.environ, ASAN_OPTIONS=ASAN_OPTIONS, UBSAN_OPTIONS=UBSAN_OPTIONS)
    run = subprocess.run([str(exe)], capture_output=True, text=True, env=env, timeout=120)
    assert run.returncode == 0, run.stdout + run.stderr
    return run.stdout.splitlines()


def _bg(output, name):
    return next(l.split()[2:] for l in output if l.startswith(f"BG {name} "))


def _at(output, name):
    return [tuple(map(int, l.split()[3:])) for l in output if l.startswith(f"AT {name} ")]


def test_screen_fill(output):
    assert _bg(output, "fill") == ["1e88e5", "255"]


def test_topmost_of_two_fills_wins(output):
    # XML: red first, green second; Figma shows green (round 4 export).
    assert _bg(output, "two_fills") == ["43a047", "255"]


def test_gradient_and_no_fill_keep_the_theme_background(output):
    theme = _bg(output, "theme")
    assert _bg(output, "gradient") == theme
    assert _bg(output, "no_fill") == theme


def test_list_rows_stack_with_figma_padding_and_gap(output):
    # list_padded: auto layout VERTICAL, padding 8 left, 12 top, gap 6,
    # measured from the outer edge as in Figma (its 1 px inside stroke
    # doesn't push the rows in Figma; LVGL's border would, unless the
    # padding is reduced by it).
    assert _at(output, "list_padded") == [(8, 12 + 26 * i) for i in range(12)]


def test_list_scrolls_when_rows_overflow(output):
    line = next(l for l in output if l.startswith("SCROLL list_padded "))
    bottom, scrollable = map(int, line.split()[2:])
    # 12 rows: 12 + 12*20 + 11*6 + 12 = 330 > 200 high.
    assert scrollable == 1 and bottom == 330 - 200


def test_grid_wraps_with_both_gaps(output):
    # grid_cells: 70 wide, padding 4, gaps 4: two 25 px cells per row.
    assert _at(output, "grid_cells") == [(4, 4), (33, 4), (4, 33), (33, 33)]


def test_no_theme_card(output):
    for name in ("list_padded", "grid_cells", "list_plain"):
        line = next(l for l in output if l.startswith(f"CARD {name} "))
        border = int(line.split("border=")[1].split()[0])
        assert border in (0, 1) if name == "list_padded" else border == 0, line
        assert line.endswith("radius=6") if name == "list_padded" else line.endswith("radius=0"), line


def test_list_without_auto_layout_has_no_layout(output):
    # The application positions its own rows, as in 0.7.0.
    assert _at(output, "list_plain") == [(0, 0), (0, 0)]


# Buttons (doc 13 rev 2, 3.2): at rest only the Figma layer; the theme's
# state styles still apply, and a released button is back to the exact
# at-rest pixels.

BUTTONS = r"""
#include <stdio.h>
#include <string.h>
#include "lvgl.h"
#include "%(src)s/ui_f_button_style.c"
#include "ui_f_button_style.h"
static uint16_t fb[320 * 240], rest[320 * 240];
static uint32_t now;
static uint32_t tick(void) { return now; }
static void flush(lv_display_t *d, const lv_area_t *a, uint8_t *p) { (void)a; (void)p; lv_display_flush_ready(d); }
static lv_point_t pt; static int down;
static void read_cb(lv_indev_t *i, lv_indev_data_t *d) { (void)i; d->point = pt; d->state = down ? LV_INDEV_STATE_PRESSED : LV_INDEV_STATE_RELEASED; }
static void cycles(int n) { while (n--) { now += 5; lv_timer_handler(); } }
static void render(lv_display_t *d) { lv_obj_invalidate(lv_screen_active()); lv_refr_now(d); }
static int differ(void) { int n = 0; for (int i = 0; i < 320 * 240; i++) n += fb[i] != rest[i]; return n; }
int main(void)
{
    lv_init(); lv_tick_set_cb(tick);
    lv_display_t *d = lv_display_create(320, 240);
    lv_display_set_buffers(d, fb, NULL, sizeof fb, LV_DISPLAY_RENDER_MODE_FULL);
    lv_display_set_flush_cb(d, flush);
    lv_indev_t *in = lv_indev_create(); lv_indev_set_type(in, LV_INDEV_TYPE_POINTER); lv_indev_set_read_cb(in, read_cb);
    ui_f_button_style_init(); ui_f_button_style_load(); cycles(100);
    lv_obj_t *sq = s_f_button_style.btn_square.lv_obj, *rd = s_f_button_style.btn_round.lv_obj;
    printf("REST square radius=%%d shadow=%%d pad=%%d\n", (int)lv_obj_get_style_radius(sq, 0),
           (int)lv_obj_get_style_shadow_width(sq, 0), (int)lv_obj_get_style_pad_left(sq, 0));
    printf("REST round radius=%%d shadow=%%d\n", (int)lv_obj_get_style_radius(rd, 0), (int)lv_obj_get_style_shadow_width(rd, 0));
    render(d); memcpy(rest, fb, sizeof fb);
    lv_area_t a; lv_obj_get_coords(sq, &a); pt.x = (a.x1 + a.x2) / 2; pt.y = (a.y1 + a.y2) / 2;
    down = 1; cycles(40); render(d);
    printf("PRESSED changed=%%d state=%%d\n", differ(), lv_obj_has_state(sq, LV_STATE_PRESSED) ? 1 : 0);
    down = 0; cycles(200); render(d);
    printf("RELEASED changed=%%d\n", differ());
    lv_obj_add_state(sq, LV_STATE_DISABLED); cycles(100); render(d);
    printf("DISABLED changed=%%d\n", differ());
    lv_obj_remove_state(sq, LV_STATE_DISABLED); cycles(100); render(d);
    printf("ENABLED changed=%%d\n", differ());
    return 0;
}
"""


@pytest.fixture(scope="module")
def buttons(lvgl, tmp_path_factory):
    work = tmp_path_factory.mktemp("buttons")
    ui_src = generate("features", work / "gen")
    program = work / "buttons.c"
    import re
    header = (ui_src / "include" / "ui_f_button_style.h").read_text(encoding="utf-8")
    stubs = "".join(f"void {cb}(lv_event_t *e) {{ (void)e; }}\n"
                    for cb in sorted(set(re.findall(r"void (ui_\w+_on_\w+)\(lv_event_t", header))))
    program.write_text(BUTTONS % {"src": (ui_src / "src").as_posix()} + stubs, encoding="utf-8")
    exe = build(program, ui_src, lvgl, build_library(lvgl))
    env = dict(os.environ, ASAN_OPTIONS=ASAN_OPTIONS, UBSAN_OPTIONS=UBSAN_OPTIONS)
    run = subprocess.run([str(exe)], capture_output=True, text=True, env=env, timeout=120)
    assert run.returncode == 0, run.stdout + run.stderr
    return {l.split()[0] + (" " + l.split()[1] if l.startswith("REST") else ""): l for l in run.stdout.splitlines()}


def test_button_at_rest_is_the_figma_layer(buttons):
    assert buttons["REST square"].endswith("radius=0 shadow=0 pad=0")
    assert buttons["REST round"].endswith("radius=8 shadow=0")      # Figma's cornerRadius


def test_pressed_button_changes_and_comes_back_exactly(buttons):
    pressed = int(buttons["PRESSED"].split("changed=")[1].split()[0])
    assert pressed > 0 and buttons["PRESSED"].endswith("state=1")
    assert buttons["RELEASED"] == "RELEASED changed=0"


def test_disabled_look_applies_and_goes_away(buttons):
    assert int(buttons["DISABLED"].split("changed=")[1]) > 0
    assert buttons["ENABLED"] == "ENABLED changed=0"
