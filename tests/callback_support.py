"""Helpers for the callback tests (design doc 15 rev 4, v0.10.0).

Designs are built in code: a page of frames holding buttons (rectangles
whose names end in `_btn`-style words: rule R2, with event suffixes such as
`_press`, `_lp`) and sliders. The CLI runs in-process so log records can be
read; `--callbacks DIR` points at a folder the test fills with user files.

Report messages are written here exactly as doc 15, 3.5 gives them, so the
tests check the text, not only the behaviour.
"""

import importlib.metadata
import logging
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from tests.image_support import frame, messages, panel, run, write_design  # noqa: F401

VERSION = importlib.metadata.version("figma2lvgl")


# ── Designs ──────────────────────────────────────────────────────────────────

def button(name, x=0, y=0):
    """A button by name (rule R2): `btn_ok`, `btn_ok_press`, `btn_ok_lp`."""
    el = ET.Element("Rectangle", {"name": name, "type": "RECTANGLE", "x": str(x), "y": str(y),
                                  "width": "40", "height": "20"})
    fills = ET.SubElement(el, "fills")
    ET.SubElement(fills, "fill", {"blendMode": "NORMAL", "color": "#1E88E5"})
    return el


def slider(name, x=0, y=60):
    el = ET.Element("Rectangle", {"name": name, "type": "RECTANGLE", "x": str(x), "y": str(y),
                                  "width": "100", "height": "10"})
    fills = ET.SubElement(el, "fills")
    ET.SubElement(fills, "fill", {"blendMode": "NORMAL", "color": "#43A047"})
    return el


def generate(xml: Path, dest: Path, callbacks: Path | None = None) -> int:
    args = ["-x", xml, "-d", dest, "-y"]
    if callbacks is not None:
        args += ["--callbacks", callbacks]
    return run(*args)


def header_callbacks(ui_src: Path, screen: str) -> list:
    """The callbacks the screen's header declares, in order."""
    text = (ui_src / "include" / f"ui_{screen}.h").read_text(encoding="utf-8")
    return re.findall(r"^void (ui_\w+)\(lv_event_t \*e\);", text, re.M)


# ── Expected texts (doc 15, 3.4 and 3.5) ─────────────────────────────────────

def shown(folder: Path) -> str:
    """How the report names the callbacks folder: as given, ending in '/'."""
    return str(folder).rstrip("/\\") + "/"


def stub(name: str, member: str, layer: str, event: str) -> str:
    """One callback's stub, as in the stub file and the report (3.4)."""
    return (f'/* {member} (Figma layer "{layer}"): {event} */\n'
            f"void {name}(lv_event_t *e)\n"
            "{\n"
            "    (void)e;\n"
            "}\n")


def stub_file(screen: str, stubs: list) -> str:
    """The whole stub file (3.4)."""
    return (f'/* Callbacks of the screen "{screen}", created by figma2lvgl {VERSION}.\n'
            " * figma2lvgl never changes this file: edit it freely. Callbacks the design\n"
            " * adds later are reported on each run, with a stub to paste here. */\n"
            f'#include "ui_{screen}.h"\n'
            + "".join("\n" + s for s in stubs))


def n_callbacks(n: int) -> str:
    return f"{n} callback" + ("" if n == 1 else "s")


def summary(screen, total, folder=None, in_source=0, in_stub=0, created=False, static=0,
            missing=0):
    """The per-screen summary with --callbacks (3.5). Zero counts left out."""
    parts = []
    if in_source:
        parts.append(f"{in_source} found in {shown(folder)}")
    if in_stub:
        parts.append(f"{in_stub} in ui_{screen}_callbacks.c" + (" (created now)" if created else ""))
    if static:
        parts.append(f"{static} found only as static")
    if missing:
        parts.append(f"{missing} not found")
    return f"{screen}: {n_callbacks(total)}" + (": " + ", ".join(parts) if parts else "")


def not_found(screen, name, folder, stub_text):
    return (f"{screen}: {name}: no definition found in {shown(folder)}; add it, or the build "
            f"fails to link:\n{stub_text}")


def only_static(screen, name, files, stub_text):
    return (f"{screen}: {name}: found only as static ({', '.join(files)}), which the generated "
            f"code can't call; add a non-static definition, or the build fails to link:\n"
            f"{stub_text}")


def creation_failed(screen, folder, reason):
    return (f"{screen}: couldn't create {shown(folder)}ui_{screen}_callbacks.c ({reason}); "
            "the callbacks below are not in any stub file")


def found_twice(screen, name, files):
    listed = ", ".join(files[:-1]) + " and " + files[-1]
    return f"{screen}: {name} is found in {listed}; if both are compiled, the build fails to link"


def no_longer_called(screen, name, files):
    return f"{screen}: {name} ({', '.join(files)}) is no longer called by the generated code"


def no_header(file, name, screen):
    return (f"{file} has {name} without including ui_{screen}.h; the compiler can't check its "
            "signature")


def orphan(file, screen):
    return f'{file}: no screen "{screen}" in the design; left as is'


# Without --callbacks (3.5, second table).

def new_callback(screen, name):
    return f"{screen}: new callback {name}; define it, or the build fails to link"


def no_longer_generated(screen, name):
    return f"{screen}: {name} is no longer generated; its definition, if any, is unused"


def summary_plain(screen, total, new=0, gone=0, previous=True):
    if not previous:
        return f"{screen}: {n_callbacks(total)}"
    if not new and not gone:
        return f"{screen}: {n_callbacks(total)}, unchanged"
    parts = ([f"{new} new"] if new else []) + ([f"{gone} no longer generated"] if gone else [])
    return f"{screen}: {n_callbacks(total)}, " + ", ".join(parts)


def warnings(caplog):
    return messages(caplog, logging.WARNING)


def infos(caplog):
    return messages(caplog, logging.INFO)
