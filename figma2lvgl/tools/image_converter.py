"""Convert the design's images with LVGL's LVGLImage.py (design doc 14 rev 3).

Only the images the design uses reach this step, each with the PNG found
for it (figma2lvgl.core.images). Each is converted under its asset name
(`--name`), whatever its file is called, and its include block is replaced
by `#include "lvgl.h"`, as in every other generated file (N10). assets.h
declares exactly these images. A design without images converts nothing
and needs neither LVGLImage.py's packages (pypng, lz4) nor the tool.
"""

import logging
import shutil
import subprocess
import sys
from pathlib import Path

logger = logging.getLogger(__name__)

DEFAULT_COLOR_FORMAT = "RGB565"
# With the default format, a PNG with transparency keeps it: RGB565 colour
# plus an 8-bit alpha plane (3 bytes a pixel instead of 2). Opaque PNGs stay
# RGB565. Design doc 11 rev 5, Q16b (finding N35).
ALPHA_FORMAT = "RGB565A8"

# LVGLImage.py's include block (LVGL v9.3), replaced by INCLUDE (doc 14, Q27).
INCLUDE_BLOCK = (
    '#if defined(LV_LVGL_H_INCLUDE_SIMPLE)\n'
    '#include "lvgl.h"\n'
    '#elif defined(LV_LVGL_H_INCLUDE_SYSTEM)\n'
    '#include <lvgl.h>\n'
    '#elif defined(LV_BUILD_TEST)\n'
    '#include "../lvgl.h"\n'
    '#else\n'
    '#include "lvgl/lvgl.h"\n'
    '#endif'
)
INCLUDE = '#include "lvgl.h"'


def has_transparency(png_path: Path) -> bool:
    """True if any pixel of the PNG is not fully opaque (alpha channel,
    or a tRNS chunk on a palette or grey image)."""
    import png as pypng
    _w, _h, rows, info = pypng.Reader(filename=str(png_path)).asRGBA8()
    if not info.get("alpha"):
        return False
    return any(row[i] != 255 for row in rows for i in range(3, len(row), 4))


def color_format_for(png_path: Path, color_format: str) -> str:
    """The format one PNG is converted to."""
    if color_format == DEFAULT_COLOR_FORMAT and has_transparency(png_path):
        return ALPHA_FORMAT
    return color_format


def convert_images(
    images: dict,
    src_dir: Path,
    inc_dir: Path,
    lvgl_tool: Path,
    color_format: str = DEFAULT_COLOR_FORMAT,
) -> bool:
    """Convert {asset: PNG path} into src_dir/<asset>.c and write
    inc_dir/assets.h. Returns False (after logging why) on any failure."""
    src_dir.mkdir(parents=True, exist_ok=True)
    inc_dir.mkdir(parents=True, exist_ok=True)

    if images and not lvgl_tool.is_file():
        logger.error("LVGLImage.py not found at: %s", lvgl_tool)
        return False

    staging_dir = src_dir.parent / "_lvgl_staging"
    for asset in sorted(images):
        png = images[asset]
        try:
            cf = color_format_for(png, color_format)
        except Exception as e:  # pypng: not a PNG, truncated, unreadable
            logger.error("cannot read %s: %s", png, e)
            return False
        logger.info("Converting %s -> %s.c (%s) ...", png.name, asset, cf)
        staging_dir.mkdir(parents=True, exist_ok=True)
        result = subprocess.run(
            [sys.executable, str(lvgl_tool), "--ofmt", "C", "--cf", cf,
             "--name", asset, "-o", str(staging_dir), str(png)],
            capture_output=True, text=True)
        if result.returncode != 0:
            logger.error("LVGLImage.py failed on %s:\n%s", png, result.stderr or result.stdout)
            return False
        c_file = staging_dir / f"{asset}.c"
        if not c_file.is_file():
            logger.error("LVGLImage.py wrote no %s.c for %s", asset, png)
            return False
        if not _replace_include(c_file):
            return False
        shutil.move(str(c_file), str(src_dir / c_file.name))
        for other in staging_dir.iterdir():     # anything else the tool wrote
            other.unlink()
    if staging_dir.exists():
        staging_dir.rmdir()

    _write_assets_header(sorted(images), inc_dir)
    logger.info("Image conversion done: %d image(s) converted.", len(images))
    return True


def _replace_include(c_file: Path) -> bool:
    """LVGLImage.py's include block becomes `#include "lvgl.h"` (N10, Q27).
    Another converter's output, without the block, is an error."""
    text = c_file.read_text(encoding="utf-8")
    if INCLUDE_BLOCK not in text:
        logger.error(
            "%s: the converter's include block isn't the one LVGLImage.py (LVGL 9.3) "
            "writes, so the file can't be made to include \"lvgl.h\"; use the bundled "
            "LVGLImage.py or one from LVGL 9.3", c_file.name)
        return False
    c_file.write_text(text.replace(INCLUDE_BLOCK, INCLUDE, 1), encoding="utf-8")
    return True


def _write_assets_header(names, inc_dir: Path):
    with open(inc_dir / "assets.h", "w", encoding="utf-8") as f:
        f.write("#pragma once\n\n")
        f.write('#include "lvgl.h"\n\n')
        for name in names:
            f.write(f"LV_IMG_DECLARE({name});\n")
    logger.info("Generated assets.h with %d image(s).", len(names))


# Standalone use / debugging: every PNG of a folder, named after its file.
def main():
    if len(sys.argv) < 5:
        print("Usage: image_converter.py <images_dir> <priv_src_dir> "
              "<priv_include_dir> <lvgl_tool_path> [color_format]")
        sys.exit(1)
    folder = Path(sys.argv[1]).resolve()
    ok = convert_images(
        images={p.stem: p for p in sorted(folder.glob("*.png"))},
        src_dir=Path(sys.argv[2]).resolve(),
        inc_dir=Path(sys.argv[3]).resolve(),
        lvgl_tool=Path(sys.argv[4]).resolve(),
        color_format=sys.argv[5] if len(sys.argv) > 5 else DEFAULT_COLOR_FORMAT,
    )
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
