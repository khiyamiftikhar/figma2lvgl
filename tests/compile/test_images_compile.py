"""The image step's output compiles (design doc 14 rev 3, section 5).

- N10 (Q27): an image file compiles with only LVGL's folder on the include
  path, with neither LV_LVGL_H_INCLUDE_SIMPLE nor ESP_PLATFORM defined, as
  the screens do.
- A design without images, next to unused PNGs with names that aren't C
  identifiers: every screen compiles as C and C++.
- The ladder's "name not a C identifier" case: the used `Wi-Fi Icon.png`
  and the unused `my icon.png` together; everything compiles.

Marked ON_0_8 where 0.8.0 fails (v0.9.0 PR 1).
"""

import subprocess

import pytest

from tests.compile.test_compile import LV_CONF_DIR, _compiler, _lvgl_dir
from tests.image_support import frame, icon, no_images, run, write_design, write_png


def on_0_8(reason):
    return pytest.mark.xfail(strict=True, reason=f"0.8.0: {reason}")


@pytest.fixture(scope="module")
def lvgl():
    lvgl = _lvgl_dir()
    if _compiler() != "gcc":
        pytest.skip("these compile checks use gcc")
    return lvgl


def _check(cmd):
    result = subprocess.run(cmd, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr[-3000:]


def compile_all(ui, lvgl, defines=("-DLV_CONF_INCLUDE_SIMPLE", "-DLV_LVGL_H_INCLUDE_SIMPLE")):
    """Every screen as C and C++, every image file as C."""
    inc = [f"-I{p}" for p in (LV_CONF_DIR, ui / "include", ui / "priv_include", lvgl)]
    for c in sorted((ui / "src").glob("*.c")):
        _check(["gcc", "-std=c99", "-fsyntax-only", "-Wall", *defines, *inc, str(c)])
        _check(["g++", "-x", "c++", "-std=c++20", "-fsyntax-only", *defines, *inc, str(c)])
    for c in sorted((ui / "priv_src").glob("*.c")):
        _check(["gcc", "-std=c99", "-fsyntax-only", "-Wall", *defines, *inc, str(c)])


@on_0_8("the image file falls back to #include \"lvgl/lvgl.h\"")
def test_image_file_compiles_without_include_defines(lvgl, tmp_path):
    xml = write_design(tmp_path / "d.xml", frame("home", icon("icon_heart")))
    write_png(tmp_path / "icon_heart.png")
    assert run("-x", xml, "-d", tmp_path / "out", "-y") == 0
    image = tmp_path / "out" / "ui_src" / "priv_src" / "icon_heart.c"
    # Only LV_CONF_INCLUDE_SIMPLE, for lv_conf.h; LVGL's folder on the path.
    _check(["gcc", "-std=c99", "-fsyntax-only", "-Wall", "-DLV_CONF_INCLUDE_SIMPLE",
            f"-I{LV_CONF_DIR}", f"-I{lvgl}", str(image)])


@on_0_8("assets.h declares the unused 'my icon', so no screen compiles")
def test_design_without_images_compiles_next_to_odd_pngs(lvgl, tmp_path):
    xml = write_design(tmp_path / "d.xml", no_images("home"))
    write_png(tmp_path / "my icon.png")
    write_png(tmp_path / "2x.png")
    assert run("-x", xml, "-d", tmp_path / "out", "-y") == 0
    compile_all(tmp_path / "out" / "ui_src", lvgl)


@on_0_8("'Wi-Fi Icon.png' is reported missing")
def test_ladder_used_and_unused_names_compile(lvgl, tmp_path):
    xml = write_design(tmp_path / "d.xml", frame("home", icon("Wi-Fi Icon")))
    write_png(tmp_path / "Wi-Fi Icon.png")
    write_png(tmp_path / "my icon.png")
    assert run("-x", xml, "-d", tmp_path / "out", "-y") == 0
    compile_all(tmp_path / "out" / "ui_src", lvgl)
