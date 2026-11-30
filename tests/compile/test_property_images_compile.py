"""Compiled property test of the image step (design doc 14 rev 3, section 5).

The cases of tests/test_property_images.py that the reference model says
succeed: the generated output compiles (screens as C and C++, image files
as C with only LVGL's folder on the include path). Runs with the "full"
and "nightly" Hypothesis profiles, gcc only.
"""

import subprocess
import tempfile
from pathlib import Path

import pytest

pytest.importorskip("hypothesis")

from hypothesis import assume, given, note  # noqa: E402

from tests.compile.test_compile import LV_CONF_DIR, _compiler, _lvgl_dir  # noqa: E402
from tests.compile.test_images_compile import compile_all  # noqa: E402
from tests.conftest import hypothesis_profile  # noqa: E402
from tests.image_strategies import cases, expect  # noqa: E402
from tests.test_property_images import generate  # noqa: E402


@pytest.fixture(scope="module")
def toolchain():
    if hypothesis_profile() == "ci":
        pytest.skip("compiled property tests run with the full and nightly profiles")
    lvgl = _lvgl_dir()
    if _compiler() != "gcc":
        pytest.skip("compiled property tests use gcc only")
    return lvgl


@pytest.mark.xfail(strict=True, reason="0.8.0: rule 2 names are reported missing, and "
                   "unused PNGs with spaces in their names break assets.h")
@given(case=cases())
def test_image_step_output_compiles(toolchain, case):
    assume(not expect(case).errors)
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
