"""Helpers for the image-step tests (design doc 14, v0.9.0).

Designs are built in code: a page of frames, each holding image layers.
An image layer is either a rectangle whose name has the token `icon` or
`image` (doc 10, rule R6) or a component instance with a vector child
(rule R8), which may have any name (`★`, `ui_style`). PNGs are written with
pypng; the CLI runs in-process so log records can be checked.
"""

import logging
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import png

import figma2lvgl.main as cli

LVGL_TOOL = Path(cli.__file__).resolve().parent / "tools" / "LVGLImage.py"


# ── Designs ──────────────────────────────────────────────────────────────────

def icon(name, x=0, y=0, w=8, h=8):
    """An image layer by rule R6: its name must contain `icon` or `image`."""
    return ET.Element("Rectangle", {"name": name, "type": "RECTANGLE", "x": str(x), "y": str(y),
                                    "width": str(w), "height": str(h)})


def instance(name, component="1:1", x=0, y=0, w=8, h=8):
    """An image layer by rule R8: an instance with a vector child, any name."""
    el = ET.Element("Instance", {"name": name, "type": "INSTANCE", "x": str(x), "y": str(y),
                                 "width": str(w), "height": str(h)})
    kids = ET.SubElement(el, "children")
    ET.SubElement(kids, "Vector", {"name": "shape", "type": "VECTOR", "x": "0", "y": "0",
                                   "width": str(w), "height": str(h)})
    ET.SubElement(el, "mainComponent", {"id": component})
    return el


def panel(name, *children, x=0, y=0, w=100, h=100):
    """A panel (rule R11: children and a fill) holding layers."""
    el = ET.Element("Frame", {"name": name, "type": "FRAME", "x": str(x), "y": str(y),
                              "width": str(w), "height": str(h)})
    fills = ET.SubElement(el, "fills")
    ET.SubElement(fills, "fill", {"blendMode": "NORMAL", "color": "#EEEEEE"})
    ET.SubElement(el, "children").extend(children)
    return el


def frame(name, *children):
    el = ET.Element("Frame", {"name": name, "type": "FRAME", "x": "0", "y": "0",
                              "width": "320", "height": "240"})
    ET.SubElement(el, "children").extend(children)
    return el


def label(name="title", text="Hi"):
    return ET.Element("Text", {"name": name, "type": "TEXT", "x": "0", "y": "0",
                               "width": "50", "height": "10", "characters": text})


def no_images(name):
    """A screen without any image layer."""
    return frame(name, panel("card", label()))


def write_design(path: Path, *frames) -> Path:
    page = ET.Element("page", {"name": "Page 1", "type": "PAGE"})
    ET.SubElement(page, "children").extend(frames)
    path.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(page).write(path, encoding="utf-8", xml_declaration=True)
    return path


# ── PNGs ─────────────────────────────────────────────────────────────────────

OPAQUE = [[(255, 0, 0, 255), (0, 255, 0, 255), (0, 0, 255, 255)],
          [(17, 34, 51, 255), (255, 255, 255, 255), (7, 3, 249, 255)]]
ALPHA = [[(255, 0, 0, 0), (0, 0, 255, 128), (0, 255, 0, 255)],
         [(255, 255, 255, 64), (12, 200, 99, 1), (90, 80, 70, 254)]]


def write_png(path: Path, rows=OPAQUE) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        png.Writer(len(rows[0]), len(rows), greyscale=False, alpha=True).write(
            f, [[c for px in row for c in px] for row in rows])
    return path


# ── Running ──────────────────────────────────────────────────────────────────

def run(*args) -> int:
    """main() in-process; the exit code (0 when it returns)."""
    try:
        cli.main([str(a) for a in args])
    except SystemExit as e:
        return e.code or 0
    return 0


def messages(caplog, level=logging.ERROR):
    return [r.getMessage() for r in caplog.records if r.levelno == level]


def snapshot(folder: Path) -> dict:
    return {p.relative_to(folder).as_posix(): p.read_bytes()
            for p in sorted(folder.rglob("*")) if p.is_file()}


def image_files(ui_src: Path) -> list:
    """The image sources in priv_src, without the bundled ui_style.c."""
    return sorted(p.name for p in (ui_src / "priv_src").glob("*.c") if p.name != "ui_style.c")


def declared(ui_src: Path) -> list:
    text = (ui_src / "priv_include" / "assets.h").read_text(encoding="utf-8")
    return re.findall(r"LV_IMG_DECLARE\((.*?)\);", text)


# ── Converted image files ────────────────────────────────────────────────────

def parse_image(c_file: Path) -> dict:
    """The descriptor and data of an LVGLImage.py C file."""
    text = c_file.read_text(encoding="utf-8")
    m = re.search(r"const lv_image_dsc_t (\w+) = \{(.*?)\n\};", text, re.S)
    head = m.group(2)
    field = lambda name: re.search(rf"\.{name} = (\w+)", head).group(1)  # noqa: E731
    data = re.search(r"uint8_t \w+_map\[\] = \{(.*?)\};", text, re.S).group(1)
    return {
        "symbol": m.group(1),
        "cf": field("cf"),
        "w": int(field("w")), "h": int(field("h")), "stride": int(field("stride")),
        "data": bytes(int(b, 16) for b in re.findall(r"0x[0-9a-fA-F]{2}", data)),
    }


def expected_bytes(rows) -> tuple:
    """Doc 14 section 5's oracle: (format, bytes) for these RGBA pixels.

    Written from the doc, not from figma2lvgl's or LVGLImage.py's code:
    RGB565 is ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3), 2 bytes
    little-endian, row by row; RGB565A8 adds the alpha plane after the
    colour plane; colours aren't premultiplied or zeroed.
    """
    pixels = [px for row in rows for px in row]
    colour = b"".join((((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)).to_bytes(2, "little")
                      for r, g, b, _a in pixels)
    if all(a == 255 for *_rgb, a in pixels):
        return "LV_COLOR_FORMAT_RGB565", colour
    return "LV_COLOR_FORMAT_RGB565A8", colour + bytes(a for *_rgb, a in pixels)
