"""v0.8.0 bars and sliders (design doc 13, 3.3), read back from LVGL 9.3.

Exact checks on the round 4 fixtures (tests/fixtures/styling) after the
generated init:

- start values: Form A at the first endpoint of every range (normal, offset,
  negative, reversed); Form B from the indicator's drawn length;
- per-part colours, opacities, corners and knob padding read back with
  lv_obj_get_style_*(obj, LV_PART_MAIN / INDICATOR / KNOB);
- Form A's track pixels on a light and a dark panel, with a saturated and a
  dull colour, equal LVGL's blend formula;
- drawn lengths: the indicator covers the same length as in Figma;
- knobs: a Form A knob never sticks out across the slider; a Form B knob
  has Figma's size and sits within a pixel of Figma's place.

The XML-level edge cases (unnamed indicator, ambiguous children, zero and
overlong indicators, ignored children) are in tests/test_bar_forms.py.
"""

import os
import re
import subprocess

import pytest

from tests.golden_cases import generate
from tests.runtime.harness import build
from tests.runtime.lvgl_lib import ASAN_OPTIONS, UBSAN_OPTIONS, build_library
from tests.runtime.test_transparency import mix565, rgb565

W, H = 320, 240

PROGRAM = r"""
#include <stdio.h>
#include "lvgl.h"
#include "%(src)s/ui_%(screen)s.c"
static uint16_t fb[%(w)d * %(h)d];
static uint32_t now;
static uint32_t tick(void) { return now; }
static void flush(lv_display_t *d, const lv_area_t *a, uint8_t *p) { (void)a; (void)p; lv_display_flush_ready(d); }
static void part(const char *name, lv_obj_t *o, const char *pname, lv_part_t p)
{
    lv_color_t c = lv_obj_get_style_bg_color(o, p);
    printf("PART %%s %%s %%02x%%02x%%02x opa=%%d radius=%%d pad=%%d,%%d,%%d,%%d\n", name, pname,
           c.red, c.green, c.blue, (int)lv_obj_get_style_bg_opa(o, p), (int)lv_obj_get_style_radius(o, p),
           (int)lv_obj_get_style_pad_left(o, p), (int)lv_obj_get_style_pad_right(o, p),
           (int)lv_obj_get_style_pad_top(o, p), (int)lv_obj_get_style_pad_bottom(o, p));
}
static void widget(const char *name, lv_obj_t *o, int slider)
{
    lv_obj_update_layout(o);
    lv_area_t a; lv_obj_get_coords(o, &a);
    printf("VAL %%s %%d at=%%d,%%d,%%d,%%d\n", name, (int)lv_bar_get_value(o), (int)a.x1, (int)a.y1, (int)a.x2, (int)a.y2);
    part(name, o, "main", LV_PART_MAIN);
    part(name, o, "indicator", LV_PART_INDICATOR);
    if (slider) part(name, o, "knob", LV_PART_KNOB);
}
static void dump(lv_display_t *d, const char *screen)
{
    lv_refr_now(d);
    char path[64]; snprintf(path, sizeof path, "%%s.raw", screen);
    FILE *f = fopen(path, "wb"); fwrite(fb, sizeof fb, 1, f); fclose(f);
}
#define BAR(s, m) widget(#m, s.m.lv_obj, 0)
#define SLIDER(s, m) widget(#m, s.m.lv_obj, 1)
int main(void)
{
    lv_init(); lv_tick_set_cb(tick);
    lv_display_t *d = lv_display_create(%(w)d, %(h)d);
    lv_display_set_buffers(d, fb, NULL, sizeof fb, LV_DISPLAY_RENDER_MODE_FULL);
    lv_display_set_flush_cb(d, flush);

%(body)s
    return 0;
}
"""


# One program per screen: each screen's .c is included for its static struct.
BODIES = {
    "f_bars_a": """
    ui_f_bars_a_init(); ui_f_bars_a_load();
    BAR(s_f_bars_a, panel_light.level_bar);   BAR(s_f_bars_a, panel_light.dull_bar);
    BAR(s_f_bars_a, panel_light.offset_bar);  BAR(s_f_bars_a, panel_light.neg_bar);
    BAR(s_f_bars_a, panel_light.rev_bar);
    SLIDER(s_f_bars_a, panel_light.slider_a); SLIDER(s_f_bars_a, panel_light.slider_av);
    BAR(s_f_bars_a, panel_dark.level_bar);    BAR(s_f_bars_a, panel_dark.dull_bar);
    dump(d, "f_bars_a");""",
    "f_bars_b": """
    ui_f_bars_b_init(); ui_f_bars_b_load();
    BAR(s_f_bars_b, empty_bar); BAR(s_f_bars_b, third_bar); BAR(s_f_bars_b, full_bar);
    BAR(s_f_bars_b, round_bar); BAR(s_f_bars_b, rev_bar); BAR(s_f_bars_b, tall_bar);
    BAR(s_f_bars_b, tall_round_bar);
    dump(d, "f_bars_b");""",
    "f_sliders_b": """
    ui_f_sliders_b_init(); ui_f_sliders_b_load();
    SLIDER(s_f_sliders_b, round_slider); SLIDER(s_f_sliders_b, square_slider);
    SLIDER(s_f_sliders_b, empty_slider); SLIDER(s_f_sliders_b, tall_slider);
    dump(d, "f_sliders_b");""",
}


@pytest.fixture(scope="module")
def run(lvgl, tmp_path_factory):
    work = tmp_path_factory.mktemp("bars")
    ui_src = generate("styling", work / "gen")
    lib = build_library(lvgl)
    env = dict(os.environ, ASAN_OPTIONS=ASAN_OPTIONS, UBSAN_OPTIONS=UBSAN_OPTIONS)
    out, frames = [], {}
    for screen, body in BODIES.items():
        program = work / f"{screen}_test.c"
        # The application's slider callbacks: empty stubs from the header.
        header = (ui_src / "include" / f"ui_{screen}.h").read_text(encoding="utf-8")
        stubs = "".join(f"void {cb}(lv_event_t *e) {{ (void)e; }}\n" for cb in
                        sorted(set(re.findall(r"void (ui_\w+_on_\w+)\(lv_event_t", header))))
        program.write_text(PROGRAM % {"src": (ui_src / "src").as_posix(), "w": W, "h": H,
                                      "screen": screen, "body": body} + stubs, encoding="utf-8")
        exe = build(program, ui_src, lvgl, lib)
        result = subprocess.run([str(exe)], capture_output=True, text=True, env=env,
                                timeout=120, cwd=work)
        assert result.returncode == 0, result.stdout + result.stderr
        out += result.stdout.splitlines()
        raw = (work / f"{screen}.raw").read_bytes()
        frames[screen] = [int.from_bytes(raw[i:i + 2], "little") for i in range(0, len(raw), 2)]
    return out, frames


def _value(out, name):
    return next(int(l.split()[2]) for l in out if l.startswith(f"VAL {name} "))


def _box(out, name):
    line = next(l for l in out if l.startswith(f"VAL {name} "))
    return tuple(map(int, line.split("at=")[1].split(",")))


def _part(out, name, part):
    line = next(l for l in out if l.startswith(f"PART {name} {part} "))
    f = line.split()
    pad = tuple(map(int, f[6].split("=")[1].split(",")))
    return f[3], int(f[4].split("=")[1]), int(f[5].split("=")[1]), pad


def _px(frames, screen, x, y):
    return frames[screen][y * W + x]


# ── Start values ─────────────────────────────────────────────────────────────

def test_form_a_starts_at_the_first_endpoint(run):
    out, _ = run
    # level_bar 0..100, offset_bar_20_80, neg_bar_n50_50, rev_bar_100_0,
    # slider_a and slider_av 0..100. The first endpoint of 100..0 is 100.
    assert [_value(out, n) for n in ("panel_light.level_bar", "panel_light.offset_bar",
                                     "panel_light.neg_bar", "panel_light.rev_bar",
                                     "panel_light.slider_a", "panel_light.slider_av")] \
        == [0, 20, -50, 100, 0, 0]


def test_form_b_value_from_the_drawn_length(run):
    out, _ = run
    # Indicators: 0.01, 60, 200, 60 (of 200); vertical 48 and 160 of 160.
    # Reversed 100..0 with 60 of 200 drawn from the left: the edge is kept (70).
    # Sliders: 60, 140, 0.01 of 200; 54 of 180.
    assert [_value(out, n) for n in ("empty_bar", "third_bar", "full_bar", "round_bar",
                                     "rev_bar", "tall_bar", "tall_round_bar")] \
        == [0, 30, 100, 30, 70, 30, 100]
    assert [_value(out, n) for n in ("round_slider", "square_slider", "empty_slider",
                                     "tall_slider")] == [30, 70, 0, 30]


# ── Parts read back from LVGL ────────────────────────────────────────────────

def test_form_a_parts(run):
    out, _ = run
    # level_bar: fill e53935, no corner radius; track the fill at 25 %.
    assert _part(out, "panel_light.level_bar", "main")[:3] == ("e53935", 64, 0)
    assert _part(out, "panel_light.level_bar", "indicator")[:3] == ("e53935", 255, 0)
    # rev_bar: cornerRadius 7 on track and indicator.
    assert _part(out, "panel_light.rev_bar", "main")[2] == 7
    assert _part(out, "panel_light.rev_bar", "indicator")[2] == 7
    # slider_a: knob round, the fill's colour, as thick as the slider.
    assert _part(out, "panel_light.slider_a", "knob") == ("8e24aa", 255, 0x7FFF, (0, 0, 0, 0))


def test_form_b_parts(run):
    out, _ = run
    # The frame's own fill is the track, opaque; the indicator child's fill.
    assert _part(out, "third_bar", "main")[:3] == ("e0e0e0", 255, 0)
    assert _part(out, "third_bar", "indicator")[:3] == ("43a047", 255, 0)
    assert _part(out, "round_bar", "main")[2] == 8
    assert _part(out, "round_bar", "indicator")[2] == 8
    # Knobs: an ellipse is round; a rectangle keeps its corner radius. The
    # padding grows LVGL's knob (the slider's thickness) to Figma's size:
    # 12 thick, knob 24 x 24 -> 6 on every side; 20 x 20 -> 4.
    assert _part(out, "round_slider", "knob") == ("0d47a1", 255, 0x7FFF, (6, 6, 6, 6))
    assert _part(out, "square_slider", "knob") == ("b71c1c", 255, 2, (4, 4, 4, 4))


# ── Pixels ───────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("name,fill,panel,x0", [
    ("level_bar", 0xE53935, 0xFFFFFF, 0),       # saturated on light
    ("dull_bar", 0x8D8D8D, 0xFFFFFF, 0),        # dull on light
    ("level_bar", 0xE53935, 0x212121, 160),     # saturated on dark
    ("dull_bar", 0x8D8D8D, 0x212121, 160),      # dull on dark
])
def test_form_a_track_is_the_fill_at_25_percent(run, name, fill, panel, x0):
    """Every track pixel equals LVGL's RGB565 blend of the fill at opacity
    64 (25 % of 255, halves away from zero) over the panel."""
    _, frames = run
    y = {"level_bar": 10, "dull_bar": 34}[name]
    split = lambda c: ((c >> 16) & 0xFF, (c >> 8) & 0xFF, c & 0xFF)
    expected = mix565(rgb565(*split(fill)), rgb565(*split(panel)), 64)
    pixels = {_px(frames, "f_bars_a", x, yy)
              for x in range(x0 + 10, x0 + 150) for yy in range(y, y + 14)}
    assert pixels == {expected}


@pytest.mark.parametrize("name,horizontal,figma_from,figma_len", [
    ("third_bar", True, 10, 60),
    ("round_bar", True, 10, 60),
    ("tall_bar", False, 10 + 112, 48),
])
def test_form_b_indicator_has_figma_length(run, name, horizontal, figma_from, figma_len):
    """The indicator's colour covers Figma's length along the bar's middle."""
    out, frames = run
    x1, y1, x2, y2 = _box(out, name)
    color = int(_part(out, name, "indicator")[0], 16)
    target = rgb565((color >> 16) & 0xFF, (color >> 8) & 0xFF, color & 0xFF)
    if horizontal:
        mid = (y1 + y2) // 2
        hits = [x for x in range(x1, x2 + 1) if _px(frames, "f_bars_b", x, mid) == target]
    else:
        mid = (x1 + x2) // 2
        hits = [y for y in range(y1, y2 + 1) if _px(frames, "f_bars_b", mid, y) == target]
    assert (hits[0], len(hits)) == (figma_from, figma_len)


def test_reversed_form_b_drawn_from_the_left_keeps_figma_edge(run):
    """100..0, indicator drawn 0..60 from the left: LVGL fills from the
    right, so the edge stays at 60 and the fill is 60..199 (doc 13 rev 3)."""
    out, frames = run
    x1, y1, x2, y2 = _box(out, "rev_bar")
    target = rgb565(0x1E, 0x88, 0xE5)
    mid = (y1 + y2) // 2
    hits = [x for x in range(x1, x2 + 1) if _px(frames, "f_bars_b", x, mid) == target]
    assert (hits[0], hits[-1], len(hits)) == (x1 + 60, x2, 140)


def _knob_pixels(out, frames, screen, name, slider_box_pad=16):
    color = int(_part(out, name, "knob")[0], 16)
    target = rgb565((color >> 16) & 0xFF, (color >> 8) & 0xFF, color & 0xFF)
    x1, y1, x2, y2 = _box(out, name)
    return [(x, y) for y in range(max(0, y1 - slider_box_pad), min(H, y2 + slider_box_pad + 1))
            for x in range(max(0, x1 - slider_box_pad), min(W, x2 + slider_box_pad + 1))
            if _px(frames, screen, x, y) == target]


@pytest.mark.parametrize("name,horizontal", [
    ("panel_light.slider_a", True), ("panel_light.slider_av", False)])
def test_form_a_knob_stays_inside_across_the_slider(run, name, horizontal):
    """Round, as thick as the slider: no knob pixel above or below a
    horizontal slider, or beside a vertical one. (At the ends of the range
    LVGL centres the knob on the end, so half of it is past the end.)"""
    out, frames = run
    x1, y1, x2, y2 = _box(out, name)
    pixels = _knob_pixels(out, frames, "f_bars_a", name)
    assert pixels
    if horizontal:
        assert min(y for _, y in pixels) >= y1 and max(y for _, y in pixels) <= y2
    else:
        assert min(x for x, _ in pixels) >= x1 and max(x for x, _ in pixels) <= x2


@pytest.mark.parametrize("name,figma_box", [
    # Figma's knob layers on f_sliders_b, in screen coordinates.
    ("round_slider", (20 + 48, 20 - 6, 24, 24)),
    ("square_slider", (20 + 130, 70 - 4, 20, 20)),
    ("tall_slider", (270 - 6, 20 + 114, 24, 24)),
])
def test_form_b_knob_has_figma_size_and_place(run, name, figma_box):
    out, frames = run
    pixels = _knob_pixels(out, frames, "f_sliders_b", name)
    xs, ys = [x for x, _ in pixels], [y for _, y in pixels]
    w, h = max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
    fx, fy, fw, fh = figma_box
    assert (w, h) == (fw, fh)
    assert abs(min(xs) - fx) <= 1 and abs(min(ys) - fy) <= 1, (min(xs), min(ys))
