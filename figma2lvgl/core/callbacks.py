"""Callback stub files and the callback report (design doc 15 rev 4).

- screen_callbacks: a screen's callbacks in header order (3.1).
- scan: the findings of the C/C++ files directly in a folder (3.3).
- report_with_folder: the states, the stub files and the report with
  --callbacks DIR (3.4, 3.5).
- previous_callbacks / report_without_folder: the report without it,
  against the previous ui_src/ (3.5).

The report only logs: it never changes the exit code.
"""

from __future__ import annotations

import importlib.metadata
import logging
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

from figma2lvgl.core.widget_type import WidgetType

logger = logging.getLogger(__name__)

SOURCE_SUFFIXES = (".c", ".cc", ".cpp")
STUB_FILE = re.compile(r"ui_(.+)_callbacks\.c")


# ── 3.1 The callbacks of a screen ────────────────────────────────────────────

@dataclass(frozen=True)
class Callback:
    name: str        # ui_<screen>_on_<member>[_<event>]
    member: str      # the qualified member in the name
    layer: str       # the Figma layer name
    event: str       # "clicked", "long pressed", "value changed", ...


def screen_callbacks(screen) -> list[Callback]:
    """The callbacks the screen's header declares, in its order: the widgets
    breadth-first (the order of setter_emitter's walk), a button's events in
    button_events order."""
    from figma2lvgl.core.figma_parser import button_events
    prefix = f"ui_{screen.snake}_on_"
    out = []
    queue = list(screen.children)
    while queue:
        node = queue.pop(0)
        if node.widget_type == WidgetType.BUTTON:
            for _lv, event in button_events(node):
                name = node.symbols[("cb", event)]
                member = name[len(prefix):-len(event) - 1]
                out.append(Callback(name, member, node.raw_name, event.replace("_", " ")))
        elif node.widget_type == WidgetType.SLIDER:
            name = node.symbols[("cb", None)]
            out.append(Callback(name, name[len(prefix):], node.raw_name, "value changed"))
        queue.extend(node.children)
    return out


def declaration(cb: Callback) -> str:
    return f"void {cb.name}(lv_event_t *e);"


# ── 3.3 The scanner ──────────────────────────────────────────────────────────

BOUNDARY = "\x01"           # stands for a removed directive line

_FINDING = re.compile(
    r"\bvoid[\s\x01]+(ui_\w*)[\s\x01]*"
    r"\((?:[^;{}()]|\([^;{}()]*\))*\)[\s\x01]*\{")
_WORD = re.compile(r"[A-Za-z_]\w*")


@dataclass
class Finding:
    name: str
    file: str            # file name in the folder
    static: bool


@dataclass
class SourceFile:
    name: str
    includes: set = field(default_factory=set)     # header names it #includes
    findings: list = field(default_factory=list)


def _without_comments(text: str) -> str:
    """Comments replaced by a space (line breaks kept); strings and
    character literals kept, so `#include "…"` can be read."""
    out, i, n = [], 0, len(text)
    while i < n:
        c = text[i]
        if c == "/" and text.startswith("//", i):
            j = text.find("\n", i)
            j = n if j < 0 else j
            out.append(" ")
            i = j
        elif c == "/" and text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append(" " + "\n" * text.count("\n", i, j))
            i = j
        elif c in "\"'":
            j = i + 1
            while j < n and text[j] != c and text[j] != "\n":
                j += 2 if text[j] == "\\" else 1
            j = min(j + 1, n)
            out.append(text[i:j])
            i = j
        else:
            out.append(c)
            i += 1
    return "".join(out)


_STRING = re.compile(r'"(?:\\.|[^"\\\n])*"?|\'(?:\\.|[^\'\\\n])*\'?')
_INCLUDE = re.compile(r'#\s*include\s*[<"]([^>"]+)[>"]')


def prepare(text: str) -> tuple[str, set]:
    """(the text the pattern runs on, the headers it includes): comments,
    strings, character literals and directive lines removed; each directive
    line replaced by BOUNDARY."""
    lines = _without_comments(text).split("\n")
    kept, includes = [], set()
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.lstrip().startswith("#"):
            directive = line
            while directive.endswith("\\") and i + 1 < len(lines):
                i += 1
                directive = directive[:-1] + lines[i]
            m = _INCLUDE.match(directive.strip())
            if m:
                includes.add(m.group(1).strip())
            kept.append(BOUNDARY)
        else:
            kept.append(_STRING.sub(" ", line))
        i += 1
    return "\n".join(kept), includes


def find(text: str, file: str = "") -> list[Finding]:
    """The findings of one file's prepared text (3.3)."""
    out = []
    for m in _FINDING.finditer(text):
        start = m.start()
        k = max(text.rfind(ch, 0, start) for ch in ";{})" + BOUNDARY)
        words = _WORD.findall(text[k + 1:start])
        out.append(Finding(m.group(1), file, "static" in words))
    return out


def scan(folder: Path) -> list[SourceFile]:
    """Every regular .c/.cc/.cpp file directly in `folder`, in name order."""
    files = []
    for path in sorted(folder.iterdir(), key=lambda p: p.name):
        if path.suffix not in SOURCE_SUFFIXES or not path.is_file():
            continue
        try:
            raw = path.read_bytes().decode("utf-8", errors="replace")
        except OSError as e:
            logger.warning("couldn't read %s (%s); not scanned", path, e.strerror or e)
            continue
        text, includes = prepare(raw)
        files.append(SourceFile(path.name, includes, find(text, path.name)))
    return files


# ── 3.4 Stub files ───────────────────────────────────────────────────────────

def version() -> str:
    try:
        return importlib.metadata.version("figma2lvgl")
    except importlib.metadata.PackageNotFoundError:
        return "(unknown version)"


def stub(cb: Callback) -> str:
    return (f'/* {cb.member} (Figma layer "{cb.layer}"): {cb.event} */\n'
            f"void {cb.name}(lv_event_t *e)\n"
            "{\n"
            "    (void)e;\n"
            "}\n")


def stub_file_text(screen: str, callbacks: list[Callback]) -> str:
    return (f'/* Callbacks of the screen "{screen}", created by figma2lvgl {version()}.\n'
            " * figma2lvgl never changes this file: edit it freely. Callbacks the design\n"
            " * adds later are reported on each run, with a stub to paste here. */\n"
            f'#include "ui_{screen}.h"\n'
            + "".join("\n" + stub(cb) for cb in callbacks))


def _create_exclusive(path: Path, text: str) -> None:
    """Create `path` with `text`; fail (FileExistsError) rather than replace
    a file that exists. A file this call created and couldn't finish is
    removed. The seam the tests replace to simulate a failure."""
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o666)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(text.encode("utf-8"))
    except BaseException:
        try:
            os.unlink(path)
        except OSError:
            pass
        raise


# ── 3.5 The report ───────────────────────────────────────────────────────────

def _n(count: int) -> str:
    return f"{count} callback" + ("" if count == 1 else "s")


def _and(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def shown(folder: str | Path) -> str:
    """The folder as the user gave it, ending in '/'."""
    return str(folder).rstrip("/\\") + "/"


def report_with_folder(screens, folder: Path, given: str | Path) -> None:
    """3.4 and 3.5 with --callbacks: per screen the summary, then its
    warnings; stub files of screens not in the design last."""
    where = shown(given)
    files = scan(folder)
    snakes = [s.snake for s in screens]
    for screen in screens:
        _report_screen(screen, folder, where, files)
    for path in sorted(folder.iterdir(), key=lambda p: p.name):
        m = STUB_FILE.fullmatch(path.name)
        if m and m.group(1) not in snakes:
            logger.info('%s%s: no screen "%s" in the design; left as is', where, path.name,
                        m.group(1))


def _report_screen(screen, folder: Path, where: str, files: list[SourceFile]) -> None:
    s = screen.snake
    cbs = screen_callbacks(screen)
    names = {cb.name for cb in cbs}
    stub_name = f"ui_{s}_callbacks.c"
    header = f"ui_{s}.h"

    defs, statics = {}, {}           # name -> files, in name order
    for f in files:
        for fd in f.findings:
            target = statics if fd.static else defs
            if f.name not in target.setdefault(fd.name, []):
                target[fd.name].append(f.name)

    state = {}
    for cb in cbs:
        where_def = defs.get(cb.name, [])
        if [x for x in where_def if x != stub_name]:
            state[cb.name] = "source"
        elif where_def:
            state[cb.name] = "stub"
        elif cb.name in statics:
            state[cb.name] = "static"
        else:
            state[cb.name] = "missing"

    warnings = []
    created = False
    pending = [cb for cb in cbs if state[cb.name] in ("static", "missing")]
    path = folder / stub_name
    if pending and not os.path.lexists(path):
        try:
            _create_exclusive(path, stub_file_text(s, pending))
        except OSError as e:
            warnings.append(f"{s}: couldn't create {where}{stub_name} "
                            f"({e.strerror or e}); the callbacks below are not in any stub file")
        else:
            created = True
            for cb in pending:
                state[cb.name] = "stub"

    for cb in cbs:
        if state[cb.name] == "missing":
            warnings.append(f"{s}: {cb.name}: no definition found in {where}; add it, or the "
                            f"build fails to link:\n{stub(cb)}")
        elif state[cb.name] == "static":
            listed = ", ".join(where + x for x in statics[cb.name])
            warnings.append(f"{s}: {cb.name}: found only as static ({listed}), which the "
                            "generated code can't call; add a non-static definition, or the "
                            f"build fails to link:\n{stub(cb)}")
    for cb in cbs:
        if len(defs.get(cb.name, [])) >= 2:
            warnings.append(f"{s}: {cb.name} is found in "
                            f"{_and([where + x for x in defs[cb.name]])}; if both are compiled, "
                            "the build fails to link")
    for name, in_files in defs.items():
        if name.startswith(f"ui_{s}_on_") and name not in names:
            warnings.append(f"{s}: {name} ({', '.join(where + x for x in in_files)}) is no "
                            "longer called by the generated code")
    for f in files:
        if header in f.includes:
            continue
        seen = []
        for fd in f.findings:
            if fd.name in names and fd.name not in seen:
                seen.append(fd.name)
                warnings.append(f"{where}{f.name} has {fd.name} without including {header}; "
                                "the compiler can't check its signature")

    counts = {k: sum(1 for v in state.values() if v == k)
              for k in ("source", "stub", "static", "missing")}
    parts = []
    if counts["source"]:
        parts.append(f"{counts['source']} found in {where}")
    if counts["stub"]:
        parts.append(f"{counts['stub']} in {stub_name}" + (" (created now)" if created else ""))
    if counts["static"]:
        parts.append(f"{counts['static']} found only as static")
    if counts["missing"]:
        parts.append(f"{counts['missing']} not found")
    logger.info("%s", f"{s}: {_n(len(cbs))}" + (": " + ", ".join(parts) if parts else ""))
    for w in warnings:
        logger.warning("%s", w)


_DECLARED = re.compile(r"^void (ui_\w+)\(lv_event_t \*e\);", re.MULTILINE)


def previous_callbacks(screens, ui_src: Path) -> dict | None:
    """Per screen, the callbacks its header in the previous ui_src/ declares
    ([] for a header that isn't there); None when there's no previous
    output. Read before the output step replaces it."""
    include = ui_src / "include"
    if not include.is_dir():
        return None
    out = {}
    for screen in screens:
        try:
            text = (include / f"ui_{screen.snake}.h").read_text(encoding="utf-8", errors="replace")
        except OSError:
            text = ""
        out[screen.snake] = _DECLARED.findall(text)
    return out


def report_without_folder(screens, previous: dict | None) -> None:
    """3.5 without --callbacks: against the previous header."""
    for screen in screens:
        s = screen.snake
        names = [cb.name for cb in screen_callbacks(screen)]
        if previous is None:
            logger.info("%s: %s", s, _n(len(names)))
            continue
        before = previous.get(s, [])
        new = [n for n in names if n not in before]
        gone = [n for n in before if n not in names]
        parts = ([f"{len(new)} new"] if new else []) + \
                ([f"{len(gone)} no longer generated"] if gone else [])
        logger.info("%s: %s, %s", s, _n(len(names)), ", ".join(parts) if parts else "unchanged")
        for n in new:
            logger.warning("%s: new callback %s; define it, or the build fails to link", s, n)
        for n in gone:
            logger.info("%s: %s is no longer generated; its definition, if any, is unused", s, n)
