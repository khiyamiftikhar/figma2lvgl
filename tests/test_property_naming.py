"""Property tests (L8): random designs always give valid, unique names.

Design doc 10, sections 2 and 8. For any design the strategies produce:
the run either succeeds with every invariant C1-C5 and C8 holding, or stops
with a NamingError naming a layer; and generating twice gives the same
output (C6). Example counts per trigger: tests/conftest.py. The same
designs are compiled in tests/compile/test_property_compile.py.
"""

import pytest

pytest.importorskip("hypothesis")

from hypothesis import given, note  # noqa: E402

from tests.naming_strategies import designs  # noqa: E402
from tests.property_support import check_invariants, run_design, to_xml  # noqa: E402


@given(designs())
def test_random_designs_keep_the_invariants(page):
    note(to_xml(page))
    run = run_design(page)
    check_invariants(run, page)


@given(designs())
def test_random_designs_are_deterministic(page):  # C6
    note(to_xml(page))
    first, second = run_design(page), run_design(page)
    assert (first.error is None) == (second.error is None)
    if first.error is None:
        assert first.files == second.files
    else:
        assert first.error.diagnostic == second.error.diagnostic


def test_text_layer_named_text_found_by_the_nightly_run():
    """Nightly 2026-11-28: a Text named "text" becomes the member label_text
    (the type prefix), which is also the button's field name. Allowed by C2
    (doc 10 rev 6): buttons hold no members, so it never meets that field."""
    import xml.etree.ElementTree as ET
    page = ET.fromstring(
        '<page name="Page_1" type="PAGE"><children><Frame name="home" type="FRAME" '
        'x="0" y="0" width="320" height="480"><children><Text name="text" type="TEXT" '
        'x="0" y="0" width="1" height="1" characters="t" fontSize="12" rotation="30" />'
        '</children><fills><fill color="#ffffff" /></fills></Frame></children></page>')
    run = run_design(page)
    check_invariants(run, page)
    assert [n.id for n in run.screens[0].children] == ["label_text"]


def test_qualified_member_found_by_the_nightly_run():
    """Nightly 2026-12-07: `btn_ok` on the screen and `btn_ok_press` (member
    `btn_ok`, events clicked and pressed) in the panel `title`. Their
    `clicked` callbacks clash, so the inner widget is qualified as a whole
    (doc 10, 4.6): `title_btn_ok` for both its callbacks, though the short
    `..._on_btn_ok_pressed` is free. The test's invariant used to check
    each name alone."""
    import xml.etree.ElementTree as ET
    page = ET.fromstring(
        '<page name="Page_1" type="PAGE"><children><Frame name="home" type="FRAME" '
        'x="0" y="0" width="320" height="480"><children>'
        '<Rectangle name="btn_ok" type="RECTANGLE" x="0" y="0" width="1" height="1" />'
        '<Frame name="title" type="FRAME" x="0" y="0" width="160" height="120"><children>'
        '<Rectangle name="btn_ok_press" type="RECTANGLE" x="0" y="0" width="1" height="1" />'
        '</children><fills><fill color="#eeeeee" /></fills></Frame>'
        '</children><fills><fill color="#ffffff" /></fills></Frame></children></page>')
    run = run_design(page)
    check_invariants(run, page)
    inner = run.screens[0].children[1].children[0]
    assert sorted(inner.symbols.values()) == [
        "ui_home_on_title_btn_ok_clicked", "ui_home_on_title_btn_ok_pressed",
        "ui_home_title_btn_ok_set_label"]


def test_one_qualifying_step_per_round_found_by_the_nightly_run():
    """Nightly 2026-12-10: `btn_ok_press` on the screen and in `title` →
    `title`. Both callbacks (clicked, pressed) clash, and the generator
    added one path part for each clashing name in the same round: the inner
    widget jumped to `title_title_btn_ok`, past the shortest unique form.
    Doc 10, 4.6 grows a widget one part at a time: `title_btn_ok`."""
    import xml.etree.ElementTree as ET
    btn = ('<Rectangle name="btn_ok_press" type="RECTANGLE" x="0" y="0" width="1" '
           'height="1" />')
    fill = '<fills><fill color="#eeeeee" /></fills>'
    page = ET.fromstring(
        '<page name="Page_1" type="PAGE"><children><Frame name="home" type="FRAME" '
        f'x="0" y="0" width="320" height="480"><children>{btn}'
        '<Frame name="title" type="FRAME" x="0" y="0" width="160" height="120"><children>'
        '<Frame name="title" type="FRAME" x="0" y="0" width="80" height="60"><children>'
        f'{btn}</children>{fill}</Frame></children>{fill}</Frame>'
        f'</children>{fill}</Frame></children></page>')
    run = run_design(page)
    check_invariants(run, page)
    inner = run.screens[0].children[1].children[0].children[0]
    assert sorted(inner.symbols.values()) == [
        "ui_home_on_title_btn_ok_clicked", "ui_home_on_title_btn_ok_pressed",
        "ui_home_title_title_btn_ok_set_label"]


def test_one_qualifying_step_when_two_names_clash_with_different_widgets():
    """N39, the case the review asked for: one button whose two callbacks
    clash with two different widgets in the same round. Only a button can
    give two names (one per event; a slider gives one callback, a list or
    grid one accessor). `btn_ok_lp` (clicked, long_pressed) in title →
    title clashes on clicked with `btn_ok` on the screen and on both with
    `btn_ok_lp` in `b`: one part per round, `title_btn_ok`, not
    `title_title_btn_ok`."""
    import xml.etree.ElementTree as ET

    def button(name):
        return (f'<Rectangle name="{name}" type="RECTANGLE" x="0" y="0" width="1" '
                'height="1" />')

    def panel(name, inner):
        return (f'<Frame name="{name}" type="FRAME" x="0" y="0" width="80" height="60">'
                f'<children>{inner}</children><fills><fill color="#eeeeee" /></fills></Frame>')

    page = ET.fromstring(
        '<page name="Page_1" type="PAGE"><children><Frame name="home" type="FRAME" '
        'x="0" y="0" width="320" height="480"><children>'
        + button("btn_ok") + panel("b", button("btn_ok_lp"))
        + panel("title", panel("title", button("btn_ok_lp")))
        + '</children><fills><fill color="#ffffff" /></fills></Frame></children></page>')
    run = run_design(page)
    check_invariants(run, page)
    top, b, title = run.screens[0].children
    inner = title.children[0].children[0]
    callbacks = lambda n: sorted(v for k, v in n.symbols.items() if isinstance(k, tuple))  # noqa: E731
    assert callbacks(top) == ["ui_home_on_btn_ok_clicked"]
    assert callbacks(b.children[0]) == ["ui_home_on_b_btn_ok_clicked",
                                        "ui_home_on_b_btn_ok_long_pressed"]
    assert callbacks(inner) == ["ui_home_on_title_btn_ok_clicked",
                                "ui_home_on_title_btn_ok_long_pressed"]
