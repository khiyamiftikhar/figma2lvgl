"""Property test of the image step (design doc 14 rev 3, section 5).

Random designs with image layers and random images folders (used names in
several spellings, duplicates, unused names, `.PNG`, a subfolder, non-PNG
files), checked against tests/image_strategies.py's reference model: the
exact errors, or exactly the used images converted, and the count of
unused PNGs. The compiled variant is in tests/compile/.

Reproducible: the "ci" and "full" profiles use a fixed seed; a failure
prints the case (design layers and folder contents), the expected and the
actual result, and Hypothesis's @reproduce_failure blob.
"""

import logging
import re
import tempfile
from pathlib import Path

import pytest

pytest.importorskip("hypothesis")

from hypothesis import given, note  # noqa: E402

from tests.image_strategies import cases, expect  # noqa: E402
from tests.image_support import declared, image_files, run, write_design, write_png  # noqa: E402


class Records(logging.Handler):
    def __init__(self):
        super().__init__(logging.DEBUG)
        self.records = []

    def emit(self, record):
        self.records.append(record)


def generate(case, tmp: Path):
    images = tmp / "images"
    images.mkdir()
    for name in case.files:
        write_png(images / name)
    for name in case.sub_files:
        write_png(images / "sub" / name)
    for name in case.other_files:
        (images / name).write_bytes(b"not an image")
    xml = write_design(tmp / "d.xml", *case.xml_frames())
    handler = Records()
    root = logging.getLogger()
    root.addHandler(handler)
    old = root.level
    root.setLevel(logging.DEBUG)
    try:
        code = run("-x", xml, "-i", images, "-d", tmp / "out", "-y")
    finally:
        root.removeHandler(handler)
        root.setLevel(old)
    return code, handler.records, images


def outcome(code, records, images, ui: Path):
    errors = []
    for r in records:
        if r.levelno != logging.ERROR:
            continue
        m = re.match(r"image '([^']*)' (has no PNG|matches several PNGs)", r.getMessage())
        errors.append(("missing" if m and m.group(2) == "has no PNG" else "several", m.group(1))
                      if m else ("other", r.getMessage()))
    unused = 0
    for r in records:
        m = re.match(rf"(\d+) PNGs? in {re.escape(str(images))} (aren't|isn't) used", r.getMessage())
        if m:
            unused = int(m.group(1))
    converted = [f[:-2] for f in image_files(ui)] if code == 0 else []
    return code, errors, converted, unused


@pytest.mark.xfail(strict=True, reason="0.8.0: rule 2 names are reported missing; "
                   "several candidates aren't an error; errors are printed, not logged")
@given(case=cases())
def test_image_step_matches_the_model(case):
    want = expect(case)
    note(f"layers={case.layers} files={case.files} sub={case.sub_files} other={case.other_files}")
    note(f"expected: {want}")
    with tempfile.TemporaryDirectory() as tmp:
        code, records, images = generate(case, Path(tmp))
        ui = Path(tmp) / "out" / "ui_src"
        got = outcome(code, records, images, ui)
        note(f"actual: code={got[0]} errors={got[1]} converted={got[2]} unused={got[3]}")
        if want.errors:
            assert got[0] == 1 and got[1] == want.errors
            assert not ui.exists()
        else:
            assert got[0] == 0 and got[1] == []
            assert got[2] == want.converted and declared(ui) == want.converted
            assert got[3] == want.unused
