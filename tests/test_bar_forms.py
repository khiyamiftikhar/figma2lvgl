"""Bars and sliders at the XML level (design doc 13, 3.3; N37).

Which child is the indicator and which is the knob, the start value from
the indicator's length, and a warning for every child that isn't drawn.
The pixels are checked in tests/runtime/test_bars_sliders.py.
"""

import xml.etree.ElementTree as ET

import pytest

from figma2lvgl.core.figma_parser import (
    RADIUS_CIRCLE, ParsedStyle, bar_parts, parse_style, round_half_away, value_from_length)
from figma2lvgl.core.widget_type import WidgetType


def _layer(tag, name, w, h, fill=None, radius=None, x=0, y=0, visible=True, children=()):
    attrs = {"name": name, "x": str(x), "y": str(y), "width": str(w), "height": str(h)}
    if tag == "Frame":
        attrs["type"] = "FRAME"
    if radius is not None:
        attrs["cornerRadius"] = str(radius)
    if not visible:
        attrs["visible"] = "false"
    el = ET.Element(tag, attrs)
    if fill:
        fills = ET.SubElement(el, "fills")
        ET.SubElement(fills, "fill", {"blendMode": "NORMAL", "color": fill})
    if children:
        kids = ET.SubElement(el, "children")
        kids.extend(children)
    return el


def _run(xml, wtype=WidgetType.BAR, value_range=(0, 100)):
    warnings = []
    style = parse_style(xml, wtype)
    w, h = int(float(xml.get("width"))), int(float(xml.get("height")))
    value = bar_parts(xml, wtype, style, w, h, value_range, warnings.append)
    return value, style.parts, warnings


def _bar(*children, w=200, h=16, tag="Frame"):
    return _layer(tag, "level_bar", w, h, fill="#E0E0E0", children=children)


def _rect(name, length, w=None, h=16, fill="#43A047", **kw):
    return _layer("Rectangle", name, length if w is None else w, h, fill=fill, **kw)


# ── Rounding and the length formula ──────────────────────────────────────────

@pytest.mark.parametrize("x,expected", [(0.5, 1), (1.5, 2), (2.5, 3), (-0.5, -1), (-2.5, -3),
                                        (2.49, 2), (-2.49, -2), (0, 0)])
def test_halves_round_away_from_zero(x, expected):
    assert round_half_away(x) == expected


@pytest.mark.parametrize("first,second,f,expected", [
    (0, 100, 0.3, 30), (20, 80, 0.5, 50), (-50, 50, 0.25, -25),
    (100, 0, 0.3, 30),          # reversed, drawn at the far end: LVGL fills 30 % from there
    (0, 100, 0.005, 1),         # 0.5 rounds away from zero
    (-50, 50, 0.495, -1),       # -0.5 rounds away from zero
])
def test_value_from_length(first, second, f, expected):
    assert value_from_length(first, second, f) == expected


# ── Form A ───────────────────────────────────────────────────────────────────

def test_form_a_one_layer():
    value, parts, warnings = _run(_layer("Rectangle", "level_bar", 140, 14, fill="#E53935"),
                                  value_range=(100, 0))
    assert value == 100                                  # the first endpoint
    assert (parts.track_opa, parts.indic_color, parts.indic_opa) == (64, 0xE53935, 255)
    assert warnings == []


def test_form_a_slider_knob_round_and_as_thick_as_the_slider():
    _, parts, _ = _run(_layer("Rectangle", "vol_slider", 140, 16, fill="#8E24AA", radius=4),
                       WidgetType.SLIDER)
    assert (parts.knob_color, parts.knob_radius, parts.knob_pad) == (0x8E24AA, RADIUS_CIRCLE, (0, 0, 0, 0))
    assert parts.indic_radius == 4


def test_frame_without_children_is_form_a():
    value, parts, warnings = _run(_layer("Frame", "level_bar", 140, 14, fill="#E53935"),
                                  value_range=(20, 80))
    assert (value, parts.track_opa, warnings) == (20, 64, [])


# ── Form B: which child is the indicator ─────────────────────────────────────

def test_named_indicator_wins_over_other_rectangles():
    value, parts, warnings = _run(_bar(_rect("shine", 200, fill="#FFFFFF"),
                                       _rect("bar indicator", 60)))
    assert (value, parts.indic_color) == (30, 0x43A047)
    assert warnings == ["Layer 'level_bar': child 'shine' ignored; "
                        "a bar or slider draws only its track, indicator and knob."]


def test_the_only_rectangle_is_the_indicator():
    value, parts, warnings = _run(_bar(_rect("fill", 150)))
    assert (value, parts.track_opa, parts.indic_color, warnings) == (75, 255, 0x43A047, [])


def test_several_unnamed_candidates_fall_back_to_form_a():
    value, parts, warnings = _run(_bar(_rect("a", 60), _rect("b", 120)), value_range=(0, 100))
    assert value == 0
    assert parts.track_opa == 64 and parts.indic_color == 0xE0E0E0      # the frame's fill
    assert warnings == ["Layer 'level_bar': several possible indicators ('a', 'b') and none "
                        "named 'indicator'; drawn as one layer (Form A)."]


def test_no_indicator_child_falls_back_to_form_a():
    text = ET.Element("Text", {"name": "label", "type": "TEXT", "width": "20", "height": "10"})
    value, parts, warnings = _run(_bar(text))
    assert (value, parts.track_opa) == (0, 64)
    assert warnings == [
        "Layer 'level_bar': no indicator child; drawn as one layer (Form A).",
        "Layer 'level_bar': child 'label' ignored; a bar or slider draws only its track, "
        "indicator and knob."]


def test_hidden_indicator_doesnt_count():
    value, _, warnings = _run(_bar(_rect("indicator", 60, visible=False), _rect("fill", 100)))
    assert value == 50
    assert warnings == ["Layer 'level_bar': child 'indicator' ignored; a bar or slider draws "
                        "only its track, indicator and knob."]


# ── Form B: the start value ──────────────────────────────────────────────────

def test_zero_length_is_the_empty_end():
    assert _run(_bar(_rect("indicator", 0.01)))[0] == 0
    # Reversed, drawn at the end LVGL fills from (right): empty.
    assert _run(_bar(_rect("indicator", 0.01, x=199.99)), value_range=(100, 0))[0] == 0


def test_longer_than_the_track_is_the_full_end_with_a_warning():
    value, _, warnings = _run(_bar(_rect("indicator", 230)), value_range=(-20, 50))
    assert value == 50
    assert warnings == ["Layer 'level_bar': indicator 'indicator' is longer than the track; "
                        "the value is the end of the range."]


def test_position_doesnt_matter_only_length():
    assert _run(_bar(_rect("indicator", 60, x=140)))[0] == 30


def test_vertical_uses_the_height():
    xml = _bar(_rect("indicator", None, w=20, h=48, y=112), w=20, h=160)
    assert _run(xml)[0] == 30


# ── Reversed ranges (doc 13 rev 3): LVGL fills from the right, or the top ───

NEAR_END_WARNING = ("Layer 'level_bar': indicator 'indicator' is drawn at the start of a "
                    "reversed range; LVGL fills it from the other end, so the edge stays where "
                    "it is drawn and the colours on either side swap. Draw it at the {} end to "
                    "match.")


def test_reversed_drawn_at_the_far_end_keeps_the_length():
    # 60 of 200 against the right end: LVGL fills the same 60 from the right.
    assert _run(_bar(_rect("indicator", 60, x=140)), value_range=(100, 0)) [0::2] == (30, [])


def test_reversed_drawn_at_the_near_end_keeps_the_edge_and_warns():
    # 60 of 200 from the left: the edge at 60 stays, LVGL fills 140 from the right.
    value, _, warnings = _run(_bar(_rect("indicator", 60)), value_range=(100, 0))
    assert (value, warnings) == (70, [NEAR_END_WARNING.format("right")])


def test_reversed_full_length_is_full():
    assert _run(_bar(_rect("indicator", 200)), value_range=(100, 0))[0::2] == (100, [])


def test_reversed_zero_length_at_the_near_end_is_full():
    value, _, warnings = _run(_bar(_rect("indicator", 0.01)), value_range=(100, 0))
    assert (value, warnings) == (100, [NEAR_END_WARNING.format("right")])


def test_reversed_in_the_middle_keeps_the_length():
    assert _run(_bar(_rect("indicator", 60, x=70)), value_range=(100, 0))[0::2] == (30, [])


def test_reversed_vertical():
    def tall(y):
        return _bar(_rect("indicator", None, w=20, h=48, y=y), w=20, h=160)
    assert _run(tall(0), value_range=(100, 0))[0::2] == (30, [])       # top: far end
    value, _, warnings = _run(tall(112), value_range=(100, 0))          # bottom: near end
    assert (value, warnings) == (70, [NEAR_END_WARNING.format("top")])


def test_reversed_negative_range():
    assert _run(_bar(_rect("indicator", 50, x=150)), value_range=(50, -50))[0] == -25
    assert _run(_bar(_rect("indicator", 50)), value_range=(50, -50))[0] == 25


def test_normal_range_ignores_the_position():
    for x in (0, 70, 140):
        assert _run(_bar(_rect("indicator", 60, x=x)))[0::2] == (30, [])


def test_offset_and_negative_ranges():
    assert _run(_bar(_rect("indicator", 60)), value_range=(20, 80))[0] == 38
    assert _run(_bar(_rect("indicator", 50)), value_range=(-50, 50))[0] == -25


def test_no_track_fill_means_no_track():
    xml = _layer("Frame", "level_bar", 200, 16, children=[_rect("indicator", 60)])
    assert _run(xml)[1].track_opa == 0


# ── Form B: the knob ─────────────────────────────────────────────────────────

def _slider(*children):
    return _layer("Frame", "vol_slider", 200, 12, fill="#E0E0E0", children=children)


def test_ellipse_knob_is_round_with_figma_size():
    knob = _layer("Ellipse", "knob", 24, 24, fill="#0D47A1")
    _, parts, warnings = _run(_slider(_rect("indicator", 60, h=12), knob), WidgetType.SLIDER)
    assert (parts.knob_color, parts.knob_radius, parts.knob_pad) == (0x0D47A1, RADIUS_CIRCLE, (6, 6, 6, 6))
    assert warnings == []


def test_rectangle_knob_keeps_its_radius_odd_sizes_split():
    knob = _layer("Rectangle", "Knob 1", 21, 16, fill="#B71C1C", radius=2)
    _, parts, _ = _run(_slider(_rect("indicator", 60, h=12), knob), WidgetType.SLIDER)
    # 21 - 12 = 9 along: 4 left, 5 right; 16 - 12 = 4 across: 2 and 2.
    assert (parts.knob_radius, parts.knob_pad) == (2, (4, 5, 2, 2))


def test_slider_without_knob_child_gets_a_round_knob_in_the_indicator_colour():
    _, parts, _ = _run(_slider(_rect("indicator", 60, h=12)), WidgetType.SLIDER)
    assert (parts.knob_color, parts.knob_radius, parts.knob_pad) == (0x43A047, RADIUS_CIRCLE, (0, 0, 0, 0))


def test_knob_isnt_an_indicator_candidate():
    knob = _layer("Rectangle", "knob", 20, 20, fill="#B71C1C")
    value, _, warnings = _run(_slider(_rect("fill", 100, h=12), knob), WidgetType.SLIDER)
    assert (value, warnings) == (50, [])


def test_bar_has_no_knob():
    knob = _layer("Ellipse", "knob", 24, 24, fill="#0D47A1")
    _, parts, warnings = _run(_bar(_rect("indicator", 60), knob))
    assert parts.knob_color is None
    assert warnings == ["Layer 'level_bar': child 'knob' ignored; a bar or slider draws only "
                        "its track, indicator and knob."]


# ── N37: nothing dropped silently ────────────────────────────────────────────

def test_every_ignored_child_is_named():
    kids = [_rect("indicator", 60), ET.Element("Text", {"name": "50 %", "type": "TEXT"}),
            ET.Element("Vector", {"name": "tick", "type": "VECTOR"}),
            _layer("Frame", "deco", 10, 10, visible=False)]
    _, _, warnings = _run(_bar(*kids))
    assert [w.split("'")[3] for w in warnings] == ["50 %", "tick", "deco"]


def test_round4_fixture_warnings(caplog):
    from figma2lvgl.core.figma_parser import parse_screen
    from figma2lvgl.core.xml_input import read_design, screen_frames
    from tests.golden_cases import CASES
    root = read_design(CASES["styling"][0])
    with caplog.at_level("WARNING"):
        for frame in screen_frames(root):
            if frame.get("name") in ("f_bars_a", "f_bars_b", "f_sliders_b"):
                parse_screen(frame)
    # Only the reversed bar drawn from the left warns (doc 13 rev 3).
    assert [r.getMessage() for r in caplog.records if "indicator" in r.getMessage()
            or "ignored" in r.getMessage()] == [
        "In screen 'f_bars_b': Layer 'rev_bar_100_0': indicator 'indicator' is drawn at the "
        "start of a reversed range; LVGL fills it from the other end, so the edge stays where "
        "it is drawn and the colours on either side swap. Draw it at the right end to match."]


def test_parsed_style_parts_start_empty():
    assert ParsedStyle().parts.is_empty()
