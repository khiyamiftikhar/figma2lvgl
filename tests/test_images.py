"""The image step: which images, which PNG, which errors (design doc 14 rev 3).

Tests first (v0.9.0 PR 1). Every test marked ON_0_8 fails on 0.8.0's code
at the check its reason names; PR 2 makes them pass and removes the marks.
The pixel test through LVGL is in tests/runtime/test_transparency.py and
the compile tests in tests/compile/test_images_compile.py.
"""

import logging
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

from tests.image_support import (ALPHA, OPAQUE, declared, expected_bytes, frame, icon,
                                 image_files, instance, messages, no_images, panel,
                                 parse_image, run, snapshot, write_design, write_png)

ROOT = Path(__file__).resolve().parents[1]


def on_0_8(reason, condition=True):
    """Fails on 0.8.0 at the named check (v0.9.0 PR 1's list)."""
    return pytest.mark.xfail(condition, strict=True, reason=f"0.8.0: {reason}")


def _case_sensitive_files() -> bool:
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "a.png").write_bytes(b"")
        return not (Path(tmp) / "A.PNG").exists()


# 0.8.0 found `<asset>.png` with Path.exists(): on Windows and macOS that
# ignores case (doc 14, section 2).
CASE_SENSITIVE = _case_sensitive_files()


INDENT = "\n       "


def missing(asset, folder, used_by, layer=None):
    last = f"add a PNG named '{asset}.png'"
    if layer is not None and f"{layer}.png" != f"{asset}.png":
        last += f", or named like the layer ('{layer}.png')"
    return INDENT.join([f"image '{asset}' has no PNG in {folder}",
                        "used by: " + ", ".join(used_by), last])


def missing_counter(asset, folder, used_by):
    return INDENT.join([f"image '{asset}' has no PNG in {folder}",
                        "used by: " + ", ".join(used_by),
                        f"add '{asset}.png'; this name comes from the layer's position, "
                        "rename the layer to give it a stable one"])


def several(asset, folder, files, used_by):
    return INDENT.join([f"image '{asset}' matches several PNGs in {folder}: "
                        + ", ".join(f"'{f}'" for f in files),
                        "used by: " + ", ".join(used_by), "keep one"])


@pytest.fixture
def work(tmp_path):
    """(design path, images folder, destination) in a fresh folder."""
    images = tmp_path / "images"
    images.mkdir()
    return tmp_path / "design" / "d.xml", images, tmp_path / "out"


def generate(xml, images, dest):
    return run("-x", xml, "-i", images, "-d", dest, "-y")


# ── 3.1 Which images ─────────────────────────────────────────────────────────

def test_used_images_converted_once_and_declared(work):
    xml, images, dest = work
    write_design(xml, frame("home", icon("icon_heart"), icon("icon_star", x=20)),
                 frame("settings", icon("icon_heart")))
    write_png(images / "icon_heart.png")
    write_png(images / "icon_star.png", ALPHA)
    assert generate(xml, images, dest) == 0
    ui = dest / "ui_src"
    assert image_files(ui) == ["icon_heart.c", "icon_star.c"]
    assert declared(ui) == ["icon_heart", "icon_star"]
    assert parse_image(ui / "priv_src" / "icon_heart.c")["symbol"] == "icon_heart"


UNUSED = ["my icon.png", "screenshot.png", "2x.png", "assets.png", "ui_style.png", "corrupt.png"]


def _unused_folder(images):
    for name in UNUSED:
        if name == "corrupt.png":
            (images / name).write_bytes(b"not a png")
        else:
            write_png(images / name)


@on_0_8("an unused 'assets.png' stops generation (name-space error)")
def test_unused_pngs_are_ignored(work):
    xml, images, dest = work
    write_design(xml, frame("home", icon("icon_heart")))
    write_png(images / "icon_heart.png")
    _unused_folder(images)
    assert generate(xml, images, dest) == 0
    ui = dest / "ui_src"
    assert image_files(ui) == ["icon_heart.c"]
    assert declared(ui) == ["icon_heart"]


@on_0_8("the empty unused 'corrupt.png' is read, and the run crashes (EOFError)")
def test_unused_pngs_counted_by_name_only(work, caplog):
    xml, images, dest = work
    write_design(xml, frame("home", icon("icon_heart")))
    write_png(images / "icon_heart.png")
    write_png(images / "my icon.png")
    write_png(images / "OTHER.PNG")                     # any case
    (images / "corrupt.png").write_bytes(b"")           # counted, never read
    (images / "notes.txt").write_text("x")              # not a PNG: not counted
    write_png(images / "sub" / "deep.png")              # subfolder: not counted
    with caplog.at_level(logging.DEBUG):
        assert generate(xml, images, dest) == 0
    assert f"3 PNGs in {images} aren't used by the design; ignored" in messages(caplog, logging.INFO)
    debug = "\n".join(messages(caplog, logging.DEBUG))
    assert all(name in debug for name in ("my icon.png", "OTHER.PNG", "corrupt.png"))


@on_0_8("the line is missing; 0.8.0 logs only conversions")
def test_one_unused_png_is_singular(work, caplog):
    xml, images, dest = work
    write_design(xml, frame("home", icon("icon_heart")))
    write_png(images / "icon_heart.png")
    write_png(images / "screenshot.png")
    with caplog.at_level(logging.INFO):
        assert generate(xml, images, dest) == 0
    assert f"1 PNG in {images} isn't used by the design; ignored" in messages(caplog, logging.INFO)


def test_no_unused_png_no_line(work, caplog):
    xml, images, dest = work
    write_design(xml, frame("home", icon("icon_heart")))
    write_png(images / "icon_heart.png")
    with caplog.at_level(logging.INFO):
        assert generate(xml, images, dest) == 0
    assert not [m for m in messages(caplog, logging.INFO) if "aren't used" in m or "isn't used" in m]


# ── 3.2 Finding the PNG ──────────────────────────────────────────────────────

@pytest.mark.parametrize("file", [
    "icon_heart.png",
    pytest.param("Icon_Heart.png", marks=on_0_8("reported missing")),
    pytest.param("icon heart.png", marks=on_0_8("reported missing")),
    pytest.param("Icon-Heart.png", marks=on_0_8("reported missing")),
    pytest.param("ICON_HEART.PNG", marks=on_0_8("reported missing")),
    pytest.param("icon_heart.PNG", marks=on_0_8(
        "reported missing (on a case-sensitive file system; elsewhere 0.8.0 finds it)",
        CASE_SENSITIVE)),
])
def test_spellings_match_and_the_symbol_is_the_asset(work, file):
    xml, images, dest = work
    write_design(xml, frame("home", icon("icon_heart")))
    write_png(images / file)
    assert generate(xml, images, dest) == 0
    ui = dest / "ui_src"
    assert image_files(ui) == ["icon_heart.c"]
    assert parse_image(ui / "priv_src" / "icon_heart.c")["symbol"] == "icon_heart"


@pytest.mark.parametrize("layer,file,asset", [
    ("wi_fi_icon", "wi_fi_icon.png", "wi_fi_icon"),
    pytest.param("Wi-Fi Icon", "Wi-Fi Icon.png", "wi_fi_icon", marks=on_0_8("reported missing")),
    ("2x icon", "image_2x_icon.png", "image_2x_icon"),
    pytest.param("2x icon", "2x icon.png", "image_2x_icon", marks=on_0_8("reported missing")),
])
def test_layer_names_and_file_names(work, layer, file, asset):
    xml, images, dest = work
    write_design(xml, frame("home", icon(layer)))
    write_png(images / file)
    assert generate(xml, images, dest) == 0
    ui = dest / "ui_src"
    assert image_files(ui) == [f"{asset}.c"]
    assert parse_image(ui / "priv_src" / f"{asset}.c")["symbol"] == asset


@pytest.mark.parametrize("file", [
    "image_ui_style.png",
    pytest.param("ui_style.png", marks=on_0_8("'ui_style.png' is refused as a reserved name")),
])
def test_reserved_stem(work, file):
    xml, images, dest = work
    write_design(xml, frame("home", instance("ui_style")))
    write_png(images / file)
    assert generate(xml, images, dest) == 0
    assert image_files(dest / "ui_src") == ["image_ui_style.c"]


@on_0_8("'Wi-Fi Icon.png' reported missing; 'my icon.png' converted to an invalid symbol")
def test_ladder_name_not_a_c_identifier(work):
    """Ladder case, reinterpreted (plan): the used path and the unused path."""
    xml, images, dest = work
    write_design(xml, frame("home", icon("Wi-Fi Icon")))
    write_png(images / "Wi-Fi Icon.png")
    write_png(images / "my icon.png")
    assert generate(xml, images, dest) == 0
    ui = dest / "ui_src"
    assert image_files(ui) == ["wi_fi_icon.c"]
    assert parse_image(ui / "priv_src" / "wi_fi_icon.c")["symbol"] == "wi_fi_icon"
    assert declared(ui) == ["wi_fi_icon"]
    assert not any("my icon" in p.read_text(encoding="utf-8", errors="replace") or "my icon" in p.name
                   for p in ui.rglob("*") if p.is_file())


def test_counter_name_matches_its_exact_file(work):
    xml, images, dest = work
    write_design(xml, frame("home", instance("★")))
    write_png(images / "image_1.png")
    assert generate(xml, images, dest) == 0
    assert image_files(dest / "ui_src") == ["image_1.c"]


@on_0_8("the missing file is printed, not logged, without the layers")
def test_counter_name_doesnt_match_the_layer_name(work, caplog):
    xml, images, dest = work
    write_design(xml, frame("home", instance("★")))
    write_png(images / "★.png")
    assert generate(xml, images, dest) == 1
    assert messages(caplog) == [missing_counter("image_1", images, ["home/★"])]


def test_subfolder_isnt_searched(work):
    xml, images, dest = work
    write_design(xml, frame("home", icon("icon_heart")))
    write_png(images / "sub" / "icon_heart.png")
    assert generate(xml, images, dest) == 1
    assert not (dest / "ui_src").exists()


# ── 3.3 Errors ───────────────────────────────────────────────────────────────

@on_0_8("the missing file is printed, not logged, without the layers")
def test_missing_message(work, caplog):
    xml, images, dest = work
    write_design(xml, frame("home", panel("header", icon("Wi-Fi Icon"))),
                 frame("settings", icon("Wi-Fi Icon")))
    assert generate(xml, images, dest) == 1
    assert messages(caplog) == [missing("wi_fi_icon", images,
                                        ["home/header/Wi-Fi Icon", "settings/Wi-Fi Icon"],
                                        layer="Wi-Fi Icon")]


@on_0_8("the missing file is printed, not logged, without the layers")
def test_missing_message_layer_named_as_asset(work, caplog):
    xml, images, dest = work
    write_design(xml, frame("f_images", icon("icon_heart")))
    assert generate(xml, images, dest) == 1
    assert messages(caplog) == [missing("icon_heart", images, ["f_images/icon_heart"],
                                        layer="icon_heart")]


@on_0_8("two matching files aren't an error; 'Icon Heart.png' is converted on its own")
def test_several_candidates_even_with_an_exact_match(work, caplog):
    xml, images, dest = work
    write_design(xml, frame("f_images", icon("icon_heart")))
    write_png(images / "icon_heart.png")
    write_png(images / "Icon Heart.png", ALPHA)
    assert generate(xml, images, dest) == 1
    assert messages(caplog) == [several("icon_heart", images,
                                        ["Icon Heart.png", "icon_heart.png"],
                                        ["f_images/icon_heart"])]


@on_0_8("the missing files are printed, not logged; several candidates aren't an error")
def test_every_error_listed_sorted_by_asset(work, caplog):
    xml, images, dest = work
    write_design(xml, frame("home", icon("zeta icon"), icon("alpha icon"), icon("mid icon")))
    write_png(images / "mid icon.png")
    write_png(images / "MID_ICON.png")
    assert generate(xml, images, dest) == 1
    assert messages(caplog) == [
        missing("alpha_icon", images, ["home/alpha icon"], layer="alpha icon"),
        several("mid_icon", images, ["MID_ICON.png", "mid icon.png"], ["home/mid icon"]),
        missing("zeta_icon", images, ["home/zeta icon"], layer="zeta icon"),
    ]


def _previous_output(xml, images, dest):
    write_png(images / "icon_heart.png")
    assert generate(xml, images, dest) == 0
    (dest / "ui_src" / "CMakeLists.txt").write_text("user file")
    return snapshot(dest / "ui_src")


def test_missing_leaves_the_output_unchanged(work):
    xml, images, dest = work
    write_design(xml, frame("home", icon("icon_heart")))
    before = _previous_output(xml, images, dest)
    (images / "icon_heart.png").unlink()
    assert generate(xml, images, dest) == 1
    assert snapshot(dest / "ui_src") == before


@on_0_8("several candidates aren't an error, so the output is replaced")
def test_several_leaves_the_output_unchanged(work):
    xml, images, dest = work
    write_design(xml, frame("home", icon("icon_heart")))
    before = _previous_output(xml, images, dest)
    write_png(images / "Icon Heart.png")
    assert generate(xml, images, dest) == 1
    assert snapshot(dest / "ui_src") == before


@on_0_8("the corrupt PNG raises an uncaught exception instead of an error naming it")
def test_corrupt_matching_png(work, caplog):
    xml, images, dest = work
    write_design(xml, frame("home", icon("icon_heart")))
    before = _previous_output(xml, images, dest)
    (images / "icon_heart.png").write_bytes(b"not a png")
    assert generate(xml, images, dest) == 1
    assert any("icon_heart.png" in m for m in messages(caplog))
    assert snapshot(dest / "ui_src") == before
    assert not list(dest.glob("ui_src.staging")) and not list(dest.glob("ui_src.backup"))


@pytest.mark.parametrize("with_images", [True, False])
def test_missing_images_folder_named_on_the_command_line(work, with_images):
    xml, images, dest = work
    write_design(xml, frame("home", icon("icon_heart")) if with_images else no_images("home"))
    assert generate(xml, images / "nope", dest) == 1


# ── 3.4 Conversion fidelity ──────────────────────────────────────────────────

@pytest.mark.parametrize("layer,file,rows", [
    ("opaque_box", "opaque_box.png", OPAQUE),
    ("half_alpha", "half_alpha.png", ALPHA),
    pytest.param("Opaque Box", "Opaque Box.png", OPAQUE, marks=on_0_8("reported missing")),
    pytest.param("Half Alpha", "Half Alpha.png", ALPHA, marks=on_0_8("reported missing")),
])
def test_conversion_fidelity(work, layer, file, rows):
    xml, images, dest = work
    write_design(xml, frame("home", instance(layer)))
    write_png(images / file, rows)
    assert generate(xml, images, dest) == 0
    asset = layer.lower().replace(" ", "_")
    got = parse_image(dest / "ui_src" / "priv_src" / f"{asset}.c")
    cf, data = expected_bytes(rows)
    assert (got["symbol"], got["cf"], got["w"], got["h"], got["stride"]) == \
        (asset, cf, len(rows[0]), len(rows), len(rows[0]) * 2)
    assert got["data"] == data


# ── 3.4 Include (N10, Q27) ───────────────────────────────────────────────────

@on_0_8("the image file keeps LVGLImage.py's include block")
def test_image_file_includes_lvgl_h_only(work):
    xml, images, dest = work
    write_design(xml, frame("home", icon("icon_heart")))
    write_png(images / "icon_heart.png")
    assert generate(xml, images, dest) == 0
    text = (dest / "ui_src" / "priv_src" / "icon_heart.c").read_text(encoding="utf-8")
    includes = [line for line in text.splitlines() if line.lstrip().startswith("#include")]
    assert includes == ['#include "lvgl.h"']
    assert "LV_LVGL_H_INCLUDE_SIMPLE" not in text and "ESP_PLATFORM" not in text


FAKE_TOOL = '''import argparse, pathlib
p = argparse.ArgumentParser()
p.add_argument("--ofmt"); p.add_argument("--cf"); p.add_argument("-o"); p.add_argument("--name")
p.add_argument("input")
a, _ = p.parse_known_args()
name = a.name or pathlib.Path(a.input).stem
pathlib.Path(a.o, name + ".c").write_text(
    '#include <something_else.h>\\nconst int ' + name + ' = 0;\\n')
'''


@on_0_8("an unexpected include block is kept silently")
def test_unexpected_converter_output_is_an_error(work, caplog):
    xml, images, dest = work
    write_design(xml, frame("home", icon("icon_heart")))
    write_png(images / "icon_heart.png")
    tool = xml.parent / "fake_tool.py"
    tool.parent.mkdir(parents=True, exist_ok=True)
    tool.write_text(FAKE_TOOL, encoding="utf-8")
    assert run("-x", xml, "-i", images, "-d", dest, "-y", "--lvgl-tool", tool) == 1
    assert any("icon_heart.c" in m for m in messages(caplog))
    assert not (dest / "ui_src").exists()


# ── 3.6 A design without images ──────────────────────────────────────────────

@on_0_8("the unused 'assets.png' and 'ui_style.png' stop generation (name-space errors)")
def test_design_without_images_needs_no_converter(work, tmp_path):
    """pypng and lz4 made unimportable for figma2lvgl and the converter."""
    xml, images, dest = work
    write_design(xml, no_images("home"))
    _unused_folder(images)
    block = tmp_path / "block"
    (block / "lz4").mkdir(parents=True)
    (block / "png.py").write_text("raise ImportError('pypng blocked by the test')\n")
    (block / "lz4" / "__init__.py").write_text("raise ImportError('lz4 blocked by the test')\n")
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(block), str(ROOT)]))
    result = subprocess.run([sys.executable, "-m", "figma2lvgl.main", "-x", str(xml),
                             "-i", str(images), "-d", str(dest), "-y"],
                            capture_output=True, text=True, env=env, cwd=ROOT)
    assert result.returncode == 0, result.stdout + result.stderr
    ui = dest / "ui_src"
    assert image_files(ui) == []
    assert declared(ui) == []
    assert (ui / "priv_include" / "assets.h").is_file()

