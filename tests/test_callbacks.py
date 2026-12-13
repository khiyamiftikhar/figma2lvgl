"""Callback stub files and the callback report (design doc 15 rev 4).

Tests first (v0.10.0 PR 1). Every test marked ON_0_9 fails on 0.9.0 at the
check its reason names; PR 2 makes them pass and removes the marks. Link
and compile tests are in tests/runtime/test_callbacks_link.py, the property
test in tests/test_property_callbacks.py.

The design used here (`home`): a button `btn_ok` (clicked), a button
`btn_go_press` (member `btn_go`: clicked, pressed) and a slider
`level_slider`, so four callbacks in this header order:
ui_home_on_btn_ok_clicked, ui_home_on_btn_go_clicked,
ui_home_on_btn_go_pressed, ui_home_on_level_slider. A second screen,
`about`, has no callbacks.

Creation failure is simulated through the seam
`figma2lvgl.core.callbacks._create_exclusive(path, text)`, which PR 2
defines and which creates the file with exclusive create: tests run as root
in some environments, where a read-only folder doesn't stop a write.
"""

import logging
from pathlib import Path

import pytest

from tests.callback_support import (
    button, creation_failed, found_twice, frame, generate, header_callbacks, infos,
    new_callback, no_header, no_longer_called, no_longer_generated, not_found, only_static,
    orphan, panel, shown, slider, stub, stub_file, summary, summary_plain, warnings,
    write_design)
from tests.image_support import snapshot


def on_0_9(reason):
    """Fails on 0.9.0 at the named check (v0.10.0 PR 1's list)."""
    return pytest.mark.xfail(strict=True, reason=f"0.9.0: {reason}")


NO_OPTION = "--callbacks doesn't exist (argparse exits with status 2)"
NO_REPORT = "no callback report"

OK = "ui_home_on_btn_ok_clicked"
GO = "ui_home_on_btn_go_clicked"
GO_P = "ui_home_on_btn_go_pressed"
LEVEL = "ui_home_on_level_slider"
ALL = [OK, GO, GO_P, LEVEL]
STUBS = {
    OK: stub(OK, "btn_ok", "btn_ok", "clicked"),
    GO: stub(GO, "btn_go", "btn_go_press", "clicked"),
    GO_P: stub(GO_P, "btn_go", "btn_go_press", "pressed"),
    LEVEL: stub(LEVEL, "level_slider", "level_slider", "value changed"),
}
DEF = "void {}(lv_event_t *e)\n{{\n    (void)e;\n}}\n"
INCLUDE = '#include "ui_home.h"\n'


def home(*extra):
    return frame("home", button("btn_ok"), button("btn_go_press", x=50), slider("level_slider"),
                 *extra)


@pytest.fixture
def work(tmp_path):
    """(design path, destination, callbacks folder)."""
    cb = tmp_path / "main"
    cb.mkdir()
    return tmp_path / "design" / "d.xml", tmp_path / "out", cb


def design(xml, *frames):
    write_design(xml, *(frames or (home(), frame("about", panel("card", button_free())))))


def button_free():
    """A panel child that isn't a widget with callbacks (a plain rectangle)."""
    import xml.etree.ElementTree as ET
    el = ET.Element("Rectangle", {"name": "shade", "type": "RECTANGLE", "x": "0", "y": "0",
                                  "width": "5", "height": "5"})
    ET.SubElement(ET.SubElement(el, "fills"), "fill", {"color": "#000000"})
    return el


def stub_path(cb, screen="home"):
    return cb / f"ui_{screen}_callbacks.c"


# ── 3.1 The order the tests rely on ──────────────────────────────────────────

def test_header_order_of_the_design(work):
    xml, dest, _cb = work
    design(xml)
    assert generate(xml, dest) == 0
    assert header_callbacks(dest / "ui_src", "home") == ALL
    assert header_callbacks(dest / "ui_src", "about") == []


# ── 3.3 The scanner ──────────────────────────────────────────────────────────

NON_STATIC = {
    "void": f"void {OK}(lv_event_t *e) {{ (void)e; }}\n",
    "extern": f"extern void {OK}(lv_event_t *e) {{ (void)e; }}\n",
    "inline": f"inline void {OK}(lv_event_t *e) {{ (void)e; }}\n",
    "extern_inline": f"extern inline void {OK}(lv_event_t *e) {{ (void)e; }}\n",
    "attribute_macro": f"#define IRAM_ATTR\nIRAM_ATTR void {OK}(lv_event_t *e) {{ (void)e; }}\n",
    "star_on_type": f"void {OK}(lv_event_t* e) {{ (void)e; }}\n",
    "brace_next_line": f"void {OK}(lv_event_t *e)\n{{\n    (void)e;\n}}\n",
    "comment_between": f"void /* note */ {OK} (lv_event_t *e) // why\n{{ (void)e; }}\n",
    "extern_c_block": f'extern "C" {{\nvoid {OK}(lv_event_t *e) {{ (void)e; }}\n}}\n',
    "inside_if_0": f"#if 0\nvoid {OK}(lv_event_t *e) {{ (void)e; }}\n#endif\n",
    "names_only": f"void {OK}(void) {{ }}\n",
    "earlier_static_declaration": f"static int counter;\nvoid {OK}(lv_event_t *e) {{ (void)e; }}\n",
    "earlier_static_function": (f"static void helper(void) {{ }}\n"
                                f"void {OK}(lv_event_t *e) {{ helper(); }}\n"),
}

STATIC = {
    "static": f"static void {OK}(lv_event_t *e) {{ (void)e; }}\n",
    "static_inline": f"static inline void {OK}(lv_event_t *e) {{ (void)e; }}\n",
    "inline_static": f"inline static void {OK}(lv_event_t *e) {{ (void)e; }}\n",
    "static_attribute": f"#define IRAM_ATTR\nstatic IRAM_ATTR void {OK}(lv_event_t *e) {{ (void)e; }}\n",
    "attribute_static": f"#define IRAM_ATTR\nIRAM_ATTR static void {OK}(lv_event_t *e) {{ (void)e; }}\n",
    "malformed_words": f"static banana void {OK}(lv_event_t *e) {{ (void)e; }}\n",
}

NOT_FOUND = {
    "declaration": f"void {OK}(lv_event_t *e);\n",
    "call": f"void other(lv_event_t *e) {{ {OK}(e); }}\n",
    "comment": f"/* void {OK}(lv_event_t *e) {{ }} */\n// void {OK}(lv_event_t *e) {{ }}\n",
    "string": f'const char *s = "void {OK}(lv_event_t *e) {{ }}";\n',
    "macro": f"#define CB(n) void n(lv_event_t *e) {{ (void)e; }}\nCB({OK})\n",
}


@on_0_9(NO_OPTION)
@pytest.mark.parametrize("form", sorted(NON_STATIC))
def test_scanner_non_static_finding(work, caplog, form):
    xml, dest, cb = work
    design(xml)
    (cb / "main.c").write_text(INCLUDE + NON_STATIC[form], encoding="utf-8")
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    assert stub_path(cb).read_text(encoding="utf-8") == stub_file(
        "home", [STUBS[n] for n in (GO, GO_P, LEVEL)])
    assert summary("home", 4, cb, in_source=1, in_stub=3, created=True) in infos(caplog)


@on_0_9(NO_OPTION)
@pytest.mark.parametrize("form", sorted(STATIC))
def test_scanner_static_finding(work, caplog, form):
    xml, dest, cb = work
    design(xml)
    (cb / "main.c").write_text(INCLUDE + STATIC[form], encoding="utf-8")
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    # Found only as static: stubbed, so after creation it is in the stub file.
    assert stub_path(cb).read_text(encoding="utf-8") == stub_file(
        "home", [STUBS[n] for n in ALL])
    assert summary("home", 4, cb, in_stub=4, created=True) in infos(caplog)


@on_0_9(NO_OPTION)
def test_static_only_reported_when_the_stub_file_exists(work, caplog):
    xml, dest, cb = work
    design(xml)
    stub_path(cb).write_text(INCLUDE + "".join(DEF.format(n) for n in (GO, GO_P, LEVEL)),
                             encoding="utf-8")
    (cb / "main.c").write_text(INCLUDE + STATIC["static"], encoding="utf-8")
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    assert only_static("home", OK, [f"{shown(cb)}main.c"], STUBS[OK]) in warnings(caplog)
    assert summary("home", 4, cb, in_stub=3, static=1) in infos(caplog)


@on_0_9(NO_OPTION)
@pytest.mark.parametrize("form", sorted(NOT_FOUND))
def test_scanner_not_a_finding(work, caplog, form):
    xml, dest, cb = work
    design(xml)
    (cb / "main.c").write_text(INCLUDE + NOT_FOUND[form], encoding="utf-8")
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    assert stub_path(cb).read_text(encoding="utf-8") == stub_file(
        "home", [STUBS[n] for n in ALL])


@on_0_9(NO_OPTION)
@pytest.mark.parametrize("where", ["sub/main.c", "main.h", "main.txt", "main.c.bak"])
def test_scanner_reads_only_c_files_directly_in_the_folder(work, where):
    xml, dest, cb = work
    design(xml)
    target = cb / where
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(INCLUDE + NON_STATIC["void"], encoding="utf-8")
    assert generate(xml, dest, cb) == 0
    assert OK in stub_path(cb).read_text(encoding="utf-8")


@on_0_9(NO_OPTION)
@pytest.mark.parametrize("ext", [".c", ".cc", ".cpp"])
def test_scanner_reads_c_and_cpp(work, ext):
    xml, dest, cb = work
    design(xml)
    (cb / f"buttons{ext}").write_text(INCLUDE + NON_STATIC["void"], encoding="utf-8")
    assert generate(xml, dest, cb) == 0
    assert OK not in stub_path(cb).read_text(encoding="utf-8")


# ── 3.4 Creation ─────────────────────────────────────────────────────────────

@on_0_9(NO_OPTION)
def test_first_run_creates_one_file_per_screen_with_callbacks(work, caplog):
    xml, dest, cb = work
    design(xml)
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    assert stub_path(cb).read_text(encoding="utf-8") == stub_file("home", [STUBS[n] for n in ALL])
    assert not stub_path(cb, "about").exists()
    assert sorted(p.name for p in cb.iterdir()) == ["ui_home_callbacks.c"]
    assert summary("home", 4, cb, in_stub=4, created=True) in infos(caplog)
    assert summary("about", 0, cb) in infos(caplog)


@on_0_9(NO_OPTION)
def test_only_callbacks_not_found_are_stubbed(work):
    xml, dest, cb = work
    design(xml)
    (cb / "main.c").write_text(INCLUDE + DEF.format(OK) + DEF.format(LEVEL), encoding="utf-8")
    assert generate(xml, dest, cb) == 0
    assert stub_path(cb).read_text(encoding="utf-8") == stub_file("home", [STUBS[GO], STUBS[GO_P]])


@on_0_9(NO_OPTION)
def test_no_file_when_every_callback_is_found(work, caplog):
    xml, dest, cb = work
    design(xml)
    (cb / "main.c").write_text(INCLUDE + "".join(DEF.format(n) for n in ALL), encoding="utf-8")
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    assert not stub_path(cb).exists()
    assert summary("home", 4, cb, in_source=4) in infos(caplog)


# ── 3.4 Never modified ───────────────────────────────────────────────────────

CHANGES = {
    "added": lambda: home(button("btn_new", x=100)),
    "removed": lambda: frame("home", button("btn_ok"), slider("level_slider")),
    "renamed": lambda: frame("home", button("btn_okay"), button("btn_go_press", x=50),
                             slider("level_slider")),
}


@on_0_9(NO_OPTION)
@pytest.mark.parametrize("change", sorted(CHANGES))
@pytest.mark.parametrize("user_edit", ["untouched", "edited", "emptied", "read_only"])
def test_existing_stub_file_is_never_modified(work, change, user_edit):
    xml, dest, cb = work
    design(xml)
    assert generate(xml, dest, cb) == 0
    path = stub_path(cb)
    if user_edit == "edited":
        path.write_text(path.read_text(encoding="utf-8").replace("(void)e;", "do_it(e);"),
                        encoding="utf-8")
    elif user_edit == "emptied":
        path.write_text("", encoding="utf-8")
    elif user_edit == "read_only":
        path.chmod(0o444)
    before = path.read_bytes()
    design(xml, CHANGES[change]())
    assert generate(xml, dest, cb) == 0
    assert path.read_bytes() == before


@on_0_9(NO_OPTION)
def test_a_callback_deleted_from_the_stub_file_is_not_found(work, caplog):
    xml, dest, cb = work
    design(xml)
    assert generate(xml, dest, cb) == 0
    path = stub_path(cb)
    path.write_text(path.read_text(encoding="utf-8").replace(STUBS[GO_P], ""), encoding="utf-8")
    before = path.read_bytes()
    caplog.clear()
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    assert path.read_bytes() == before
    assert not_found("home", GO_P, cb, STUBS[GO_P]) in warnings(caplog)
    assert summary("home", 4, cb, in_stub=3, missing=1) in infos(caplog)


@on_0_9(NO_OPTION)
def test_an_emptied_stub_file_isnt_refilled(work, caplog):
    xml, dest, cb = work
    design(xml)
    assert generate(xml, dest, cb) == 0
    stub_path(cb).write_text("", encoding="utf-8")
    caplog.clear()
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    assert stub_path(cb).read_text(encoding="utf-8") == ""
    assert [m for m in warnings(caplog) if "no definition found" in m] == [
        not_found("home", n, cb, STUBS[n]) for n in ALL]
    assert summary("home", 4, cb, missing=4) in infos(caplog)


@on_0_9(NO_OPTION)
def test_missing_callbacks_folder_is_an_error_before_writing(work):
    xml, dest, cb = work
    design(xml)
    assert generate(xml, dest) == 0
    before = snapshot(dest / "ui_src")
    assert generate(xml, dest, cb / "nope") == 1
    assert snapshot(dest / "ui_src") == before


# ── 3.4, 3.5 Creation failure ────────────────────────────────────────────────

def _fail_with(monkeypatch, exc):
    import figma2lvgl.core.callbacks as callbacks

    def fail(path, text):
        raise exc
    monkeypatch.setattr(callbacks, "_create_exclusive", fail)


@on_0_9("figma2lvgl.core.callbacks doesn't exist")
def test_creation_failure_reports_every_callback_not_found(work, caplog, monkeypatch):
    xml, dest, cb = work
    design(xml)
    (cb / "main.c").write_text(INCLUDE + DEF.format(OK), encoding="utf-8")
    _fail_with(monkeypatch, PermissionError(13, "Permission denied"))
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    assert not stub_path(cb).exists()
    assert warnings(caplog)[:4] == [
        creation_failed("home", cb, "Permission denied"),
        not_found("home", GO, cb, STUBS[GO]),
        not_found("home", GO_P, cb, STUBS[GO_P]),
        not_found("home", LEVEL, cb, STUBS[LEVEL]),
    ]
    assert summary("home", 4, cb, in_source=1, missing=3) in infos(caplog)
    assert not any("in ui_home_callbacks.c" in m for m in infos(caplog))
    # The next run, with nothing failing, creates it.
    monkeypatch.undo()
    caplog.clear()
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    assert stub_path(cb).read_text(encoding="utf-8") == stub_file(
        "home", [STUBS[n] for n in (GO, GO_P, LEVEL)])
    assert summary("home", 4, cb, in_source=1, in_stub=3, created=True) in infos(caplog)


@on_0_9("figma2lvgl.core.callbacks doesn't exist")
def test_creation_failure_reports_static_only_callbacks(work, caplog, monkeypatch):
    xml, dest, cb = work
    design(xml)
    (cb / "main.c").write_text(INCLUDE + DEF.format(GO) + DEF.format(GO_P) + DEF.format(LEVEL)
                               + "static " + DEF.format(OK), encoding="utf-8")
    _fail_with(monkeypatch, PermissionError(13, "Permission denied"))
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    assert warnings(caplog)[:2] == [
        creation_failed("home", cb, "Permission denied"),
        only_static("home", OK, [f"{shown(cb)}main.c"], STUBS[OK]),
    ]
    assert summary("home", 4, cb, in_source=3, static=1) in infos(caplog)


@on_0_9("figma2lvgl.core.callbacks doesn't exist")
def test_a_file_appearing_meanwhile_isnt_replaced(work, caplog, monkeypatch):
    import figma2lvgl.core.callbacks as callbacks
    xml, dest, cb = work
    design(xml)
    original = callbacks._create_exclusive

    def race(path, text):
        Path(path).write_text("/* someone else's */\n", encoding="utf-8")
        original(path, text)                    # exclusive create: FileExistsError
    monkeypatch.setattr(callbacks, "_create_exclusive", race)
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    assert stub_path(cb).read_text(encoding="utf-8") == "/* someone else's */\n"
    assert creation_failed("home", cb, "File exists") in warnings(caplog)
    assert summary("home", 4, cb, missing=4) in infos(caplog)


# ── 3.5 The report with --callbacks ──────────────────────────────────────────

@on_0_9("figma2lvgl.core.callbacks doesn't exist")
def test_summaries_of_the_contract(work, caplog, monkeypatch):
    """3.5's examples: created now; creation failing; second run; B deleted."""
    xml, dest, cb = work
    design(xml)
    (cb / "main.c").write_text(INCLUDE + "".join(DEF.format(n) for n in (OK, GO, LEVEL)),
                               encoding="utf-8")
    import figma2lvgl.core.callbacks as callbacks
    with monkeypatch.context() as m:
        def fail(path, text):
            raise PermissionError(13, "Permission denied")
        m.setattr(callbacks, "_create_exclusive", fail)
        with caplog.at_level(logging.INFO):
            assert generate(xml, dest, cb) == 0
        assert summary("home", 4, cb, in_source=3, missing=1) in infos(caplog)
    for created in (True, False):
        caplog.clear()
        with caplog.at_level(logging.INFO):
            assert generate(xml, dest, cb) == 0
        assert summary("home", 4, cb, in_source=3, in_stub=1, created=created) in infos(caplog)
    (cb / "main.c").write_text(INCLUDE + "".join(DEF.format(n) for n in (OK, LEVEL)),
                               encoding="utf-8")
    caplog.clear()
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    assert summary("home", 4, cb, in_source=2, in_stub=1, missing=1) in infos(caplog)
    assert not_found("home", GO, cb, STUBS[GO]) in warnings(caplog)


@on_0_9(NO_OPTION)
def test_second_run_summary_drops_created_now(work, caplog):
    xml, dest, cb = work
    design(xml)
    (cb / "main.c").write_text(INCLUDE + DEF.format(OK), encoding="utf-8")
    assert generate(xml, dest, cb) == 0
    caplog.clear()
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    assert summary("home", 4, cb, in_source=1, in_stub=3) in infos(caplog)
    assert not [m for m in warnings(caplog) if m.startswith("home:")]


@on_0_9(NO_OPTION)
def test_found_in_two_files(work, caplog):
    xml, dest, cb = work
    design(xml)
    assert generate(xml, dest, cb) == 0
    (cb / "main.c").write_text(INCLUDE + DEF.format(OK), encoding="utf-8")   # pasted
    caplog.clear()
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    assert found_twice("home", OK, [f"{shown(cb)}main.c", f"{shown(cb)}ui_home_callbacks.c"]) \
        in warnings(caplog)
    assert summary("home", 4, cb, in_source=1, in_stub=3) in infos(caplog)


@on_0_9(NO_OPTION)
def test_twice_in_one_file_is_left_to_the_compiler(work, caplog):
    xml, dest, cb = work
    design(xml)
    (cb / "main.c").write_text(INCLUDE + DEF.format(OK) + DEF.format(OK), encoding="utf-8")
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    assert not [m for m in warnings(caplog) if "is found in" in m]


@on_0_9(NO_OPTION)
def test_rename_shows_as_not_found_and_no_longer_called(work, caplog):
    xml, dest, cb = work
    design(xml)
    assert generate(xml, dest, cb) == 0
    design(xml, CHANGES["renamed"]())
    caplog.clear()
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    new = "ui_home_on_btn_okay_clicked"
    assert not_found("home", new, cb, stub(new, "btn_okay", "btn_okay", "clicked")) \
        in warnings(caplog)
    assert no_longer_called("home", OK, [f"{shown(cb)}ui_home_callbacks.c"]) in warnings(caplog)


@on_0_9(NO_OPTION)
def test_n39_rename_in_the_report(work, caplog):
    """N39's compatibility example: the definition written for the old name
    (0.5.0-0.9.0) shows as no longer called, the new name as not found."""
    xml, dest, cb = work
    inner = panel("title", panel("title", button("btn_ok_press")))
    write_design(xml, frame("home", button("btn_ok_press"), inner))
    old_c = "ui_home_on_title_title_btn_ok_clicked"
    old_p = "ui_home_on_title_title_btn_ok_pressed"
    (cb / "main.c").write_text(
        INCLUDE + "".join(DEF.format(n) for n in (
            "ui_home_on_btn_ok_clicked", "ui_home_on_btn_ok_pressed", old_c, old_p)),
        encoding="utf-8")
    stub_path(cb).write_text("", encoding="utf-8")        # keep the report about main.c
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    w = warnings(caplog)
    for old in (old_c, old_p):
        assert no_longer_called("home", old, [f"{shown(cb)}main.c"]) in w
    for new, event in (("ui_home_on_title_btn_ok_clicked", "clicked"),
                       ("ui_home_on_title_btn_ok_pressed", "pressed")):
        assert not_found("home", new, cb, stub(new, "title_btn_ok", "btn_ok_press", event)) in w


@on_0_9(NO_OPTION)
def test_file_without_the_screen_header(work, caplog):
    xml, dest, cb = work
    design(xml)
    (cb / "buttons.c").write_text(DEF.format(OK), encoding="utf-8")
    (cb / "with_header.c").write_text(INCLUDE + DEF.format(GO), encoding="utf-8")
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    w = warnings(caplog)
    assert no_header(f"{shown(cb)}buttons.c", OK, "home") in w
    assert not [m for m in w if "with_header.c" in m or "ui_home_callbacks.c has" in m]


@on_0_9(NO_OPTION)
def test_names_only_without_the_header(work, caplog):
    """A wrong signature is a finding (names only); without the header the
    include warning is all there is (with it, the compiler rejects it: see
    tests/runtime/test_callbacks_link.py)."""
    xml, dest, cb = work
    design(xml)
    (cb / "main.c").write_text(f"void {OK}(void) {{ }}\n", encoding="utf-8")
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    assert no_header(f"{shown(cb)}main.c", OK, "home") in warnings(caplog)
    assert OK not in stub_path(cb).read_text(encoding="utf-8")


@on_0_9(NO_OPTION)
def test_stub_file_of_a_screen_not_in_the_design(work, caplog):
    xml, dest, cb = work
    design(xml)
    (cb / "ui_old_callbacks.c").write_text("/* mine */\n", encoding="utf-8")
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    assert orphan(f"{shown(cb)}ui_old_callbacks.c", "old") in infos(caplog)
    assert (cb / "ui_old_callbacks.c").read_text(encoding="utf-8") == "/* mine */\n"


# ── 3.5 The report without --callbacks ───────────────────────────────────────

@on_0_9(NO_REPORT)
def test_report_without_callbacks_folder(work, caplog):
    xml, dest, _cb = work
    design(xml)
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest) == 0
    assert summary_plain("home", 4, previous=False) in infos(caplog)
    assert summary_plain("about", 0, previous=False) in infos(caplog)

    caplog.clear()
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest) == 0
    assert summary_plain("home", 4) in infos(caplog)
    assert not [m for m in warnings(caplog) if m.startswith("home:")]

    design(xml, CHANGES["renamed"]())
    caplog.clear()
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest) == 0
    assert new_callback("home", "ui_home_on_btn_okay_clicked") in warnings(caplog)
    assert no_longer_generated("home", OK) in infos(caplog)
    assert summary_plain("home", 4, new=1, gone=1) in infos(caplog)


# ── Exit code ────────────────────────────────────────────────────────────────

@on_0_9(NO_OPTION)
def test_warnings_never_change_the_exit_code(work, caplog):
    xml, dest, cb = work
    design(xml)
    stub_path(cb).write_text("", encoding="utf-8")
    (cb / "a.c").write_text(DEF.format(OK) + "static " + DEF.format(GO), encoding="utf-8")
    (cb / "b.c").write_text(DEF.format(OK) + DEF.format("ui_home_on_btn_gone_clicked"),
                            encoding="utf-8")
    with caplog.at_level(logging.INFO):
        assert generate(xml, dest, cb) == 0
    assert len(warnings(caplog)) >= 5
