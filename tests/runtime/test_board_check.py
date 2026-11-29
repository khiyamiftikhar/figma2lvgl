"""The board check's expected pictures match what LVGL draws now.

examples/espidf/ili9486/board_check/expected/ holds, per test frame, the
picture the maintainer compares the board with. When the generated code or
the board check's own code changes how a frame looks, this test fails until
the pictures are rendered again (render_expected.py) and reviewed.
"""

import importlib.util

from tests.runtime.lvgl_lib import ROOT
from tests.runtime.snapshots import read_png

BOARD_CHECK = ROOT / "examples" / "espidf" / "ili9486" / "board_check"


def _renderer():
    spec = importlib.util.spec_from_file_location("render_expected", BOARD_CHECK / "render_expected.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_expected_pictures_are_current(lvgl, tmp_path):
    renderer = _renderer()
    renderer.render(lvgl, tmp_path)
    committed = sorted(p.name for p in (BOARD_CHECK / "expected").glob("*.png"))
    assert sorted(p.name for p in tmp_path.glob("*.png")) == committed
    stale = [name for name in committed
             if read_png(tmp_path / name) != read_png(BOARD_CHECK / "expected" / name)]
    assert stale == [], (
        f"board check pictures out of date: {stale}. Run "
        "`LVGL_DIR=... python examples/espidf/ili9486/board_check/render_expected.py` "
        "and review them.")
