"""Property test of the callback step (design doc 15 rev 4, section 5).

Each case (tests/callback_strategies.py) runs figma2lvgl three times on one
callbacks folder:

1. the first design; creation may fail (the seam raises);
2. the second design (a widget added, removed or renamed, or no change);
   creation may fail;
3. after pasting every stub the second run reported into `pasted.c`.

After each run: the header's callbacks are the model's; a created stub file
is the model's, byte for byte; a stub file, once there, never changes; the
summary line and every warning of the screen equal the model's. After run 3
every generated callback has exactly one non-static finding in the folder,
except those the case itself defined twice (reported as such).

Reproducible: the "ci" and "full" profiles use a fixed seed; a failure
prints the case and the expected and actual results of the failing run.
"""

import logging
import tempfile
from pathlib import Path

import pytest

pytest.importorskip("hypothesis")

from hypothesis import given, note  # noqa: E402

from tests.callback_strategies import (  # noqa: E402
    DEF, INCLUDE, PASTED, SCREEN, STUB, callbacks_of, cases, expect, file_text, findings,
    names_of)
from tests.callback_support import (  # noqa: E402
    button, creation_failed, found_twice, frame, generate, header_callbacks, no_longer_called,
    not_found, only_static, panel, shown, slider, stub, stub_file, summary, write_design)


class Records(logging.Handler):
    def __init__(self):
        super().__init__(logging.DEBUG)
        self.records = []

    def emit(self, record):
        self.records.append(record)


def design(widgets, xml: Path):
    children = []
    for w in widgets:
        x = 40 * w.i
        if w.kind == "slider":
            children.append(slider(w.layer, x=x))
        elif w.kind == "button":
            children.append(button(w.layer, x=x))
        else:
            children += [panel(f"pa{w.i}", button(w.layer)), panel(f"pb{w.i}", button(w.layer))]
    write_design(xml, frame(SCREEN, *children))


def run(callbacks, xml, dest, cb, fails):
    """One run; returns (exit code, warnings, infos)."""
    original = callbacks._create_exclusive

    def fail(path, text):
        raise PermissionError(13, "Permission denied")
    handler = Records()
    root = logging.getLogger()
    root.addHandler(handler)
    old = root.level
    root.setLevel(logging.DEBUG)
    if fails:
        callbacks._create_exclusive = fail
    try:
        code = generate(xml, dest, cb)
    finally:
        callbacks._create_exclusive = original
        root.removeHandler(handler)
        root.setLevel(old)
    by = {lvl: [r.getMessage() for r in handler.records if r.levelno == lvl]
          for lvl in (logging.WARNING, logging.INFO)}
    return code, by[logging.WARNING], by[logging.INFO]


def expected_warnings(want, cb, stubs):
    files = lambda fs: [f"{shown(cb)}{f}" for f in fs]          # noqa: E731
    return sorted(
        ([creation_failed(SCREEN, cb, "Permission denied")] if want.creation_failed else [])
        + [not_found(SCREEN, n, cb, stubs[n]) for n in want.not_found]
        + [only_static(SCREEN, n, files(fs), stubs[n]) for n, fs in want.only_static.items()]
        + [found_twice(SCREEN, n, files(fs)) for n, fs in want.found_twice.items()]
        + [no_longer_called(SCREEN, n, files(fs)) for n, fs in want.stale.items()])


@pytest.mark.xfail(strict=True, reason="0.9.0: figma2lvgl.core.callbacks doesn't exist")
@given(case=cases())
def test_callback_step_matches_the_model(case):
    import figma2lvgl.core.callbacks as callbacks

    note(f"case: {case}")
    stubs = {n: stub(n, member, layer, event)
             for w in case.first + case.second for n, member, layer, event in callbacks_of(w)}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        cb = tmp / "main"
        cb.mkdir()
        state = {f: dict(forms) for f, forms in case.files.items()}
        if case.stub is not None:
            state[STUB] = dict(case.stub)
        for f, forms in state.items():
            (cb / f).write_text(file_text(forms), encoding="utf-8")
        stub_bytes = (cb / STUB).read_bytes() if case.stub is not None else None

        def check_run(k, widgets, fails):
            nonlocal stub_bytes
            names = names_of(widgets)
            want = expect(names, state, fails)
            xml = tmp / "d.xml"
            design(widgets, xml)
            code, warns, infos = run(callbacks, xml, tmp / "out", cb, fails)
            note(f"run {k}: expected {want}; actual warnings {warns}")
            assert code == 0
            assert header_callbacks(tmp / "out" / "ui_src", SCREEN) == names
            if stub_bytes is not None:
                assert (cb / STUB).read_bytes() == stub_bytes
            elif want.created:
                text = stub_file(SCREEN, [stubs[n] for n in want.created])
                assert (cb / STUB).read_text(encoding="utf-8") == text
                stub_bytes = (cb / STUB).read_bytes()
                state[STUB] = {n: "plain" for n in want.created}
            else:
                assert not (cb / STUB).exists()
            line = summary(SCREEN, len(names), cb, in_source=want.in_source, in_stub=want.in_stub,
                           created=bool(want.created), static=want.static, missing=want.missing)
            assert line in infos, infos
            assert sorted(w for w in warns if w.startswith(f"{SCREEN}:")) == \
                expected_warnings(want, cb, stubs)
            return want

        check_run(1, case.first, case.fails[0])
        second = check_run(2, case.second, case.fails[1])

        paste = second.not_found + list(second.only_static)
        if paste:
            (cb / PASTED).write_text(INCLUDE + "".join("\n" + stubs[n] for n in paste),
                                     encoding="utf-8")
            state[PASTED] = {n: "plain" for n in paste}
        third = check_run(3, case.second, False)
        assert third.missing == third.static == 0 and not third.created
        defs = findings(state, DEF)
        for n in names_of(case.second):
            assert len(defs[n]) == 1 or n in second.found_twice, (n, defs[n])
