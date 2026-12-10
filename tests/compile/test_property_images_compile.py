"""Compiled property test of the image step (design doc 14 rev 3, section 5).

Cases that the reference model accepts (image_strategies.valid_cases):
the generated output compiles (screens as C and C++, image files
as C with only LVGL's folder on the include path). Runs with the "full"
and "nightly" Hypothesis profiles, gcc only.
"""

import subprocess
import tempfile
from pathlib import Path

import pytest

pytest.importorskip("hypothesis")

from hypothesis import given, note  # noqa: E402

from tests.compile.test_compile import LV_CONF_DIR, _compiler, _lvgl_dir  # noqa: E402
from tests.compile.test_images_compile import compile_all  # noqa: E402
from tests.conftest import hypothesis_profile  # noqa: E402
from tests.image_strategies import expect, valid_cases  # noqa: E402
from tests.test_property_images import generate  # noqa: E402


@pytest.fixture(scope="module")
def toolchain():
    if hypothesis_profile() == "ci":
        pytest.skip("compiled property tests run with the full and nightly profiles")
    lvgl = _lvgl_dir()
    if _compiler() != "gcc":
        pytest.skip("compiled property tests use gcc only")
    return lvgl


@given(case=valid_cases())
def test_image_step_output_compiles(toolchain, case):
    # Drawn error-free rather than filtered: filtering most cases out made
    # the nightly profile fail its health check (2026-12-08, 2026-12-09).
    assert not expect(case).errors, case
    note(f"layers={case.layers} files={case.files}")
    with tempfile.TemporaryDirectory() as tmp:
        code, _records, _images = generate(case, Path(tmp))
        assert code == 0
        ui = Path(tmp) / "out" / "ui_src"
        compile_all(ui, toolchain)
        for image in sorted((ui / "priv_src").glob("*.c")):
            if image.name != "ui_style.c":
                result = subprocess.run(
                    ["gcc", "-std=c99", "-fsyntax-only", "-DLV_CONF_INCLUDE_SIMPLE",
                     f"-I{LV_CONF_DIR}", f"-I{toolchain}", str(image)],
                    capture_output=True, text=True)
                assert result.returncode == 0, result.stderr[-2000:]
