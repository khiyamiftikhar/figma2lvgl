"""Random cases and an independent reference model for the callback step
(design doc 15 rev 4, sections 3.3-3.5).

A case is one screen `home`, two designs (the second is the first after a
random change: a widget added, removed or renamed, or none) and a random
callbacks folder: up to two source files (`a.c`, `b.cpp`) and maybe an
existing `ui_home_callbacks.c` (empty, or some callbacks deleted and stale
ones added). The designs have buttons (some with `_press`, so two
callbacks), sliders, and buttons duplicated across two panels (qualified,
doc 10 4.6). Each callback, and some stale names, is per source file
absent, defined in one of 3.3's non-static forms, defined in one of its
static forms, or only mentioned in a form the scanner ignores. Creation
can fail on either run.

The model is written from the frozen text, not from figma2lvgl's code:
names from doc 10 4.5/4.6, the forms' states from 3.3's rules, the states
and creation from 3.4, the report from 3.5. A callback defined both in a
source file and in the stub file counts as "found in DIR/" (PR 1's
choice); file lists in warnings are in name order.
"""

from dataclasses import dataclass, field

from hypothesis import strategies as st

SCREEN = "home"
SOURCES = ("a.c", "b.cpp")
STUB = f"ui_{SCREEN}_callbacks.c"
PASTED = "pasted.c"
INCLUDE = f'#include "ui_{SCREEN}.h"\n'

# 3.3: forms and what the scanner makes of them.
_IRAM = "#ifndef IRAM_ATTR\n#define IRAM_ATTR\n#endif\n"
NON_STATIC = {      # found, non-static
    "plain": "void {n}(lv_event_t *e)\n{{\n    (void)e;\n}}\n",
    "extern": "extern void {n}(lv_event_t *e) {{ (void)e; }}\n",
    "inline": "inline void {n}(lv_event_t *e) {{ (void)e; }}\n",
    "extern_inline": "extern inline void {n}(lv_event_t *e) {{ (void)e; }}\n",
    "iram": _IRAM + "IRAM_ATTR void {n}(lv_event_t *e) {{ (void)e; }}\n",
    "star_on_type": "void {n}(lv_event_t* e) {{ (void)e; }}\n",
    "comment_between": "void /* x */ {n} (lv_event_t *e) // y\n{{ (void)e; }}\n",
    "extern_c": 'extern "C" {{\nvoid {n}(lv_event_t *e) {{ (void)e; }}\n}}\n',
    "if_0": "#if 0\nvoid {n}(lv_event_t *e) {{ (void)e; }}\n#endif\n",
    "names_only": "void {n}(void) {{ }}\n",
    "after_static_declaration": "static int x_{n};\nvoid {n}(lv_event_t *e) {{ (void)e; }}\n",
    "static_before_paren_attribute":
        "static __attribute__((used)) void {n}(lv_event_t *e) {{ (void)e; }}\n",
    "after_brace": "static void h_{n}(void) {{ }}\nvoid {n}(lv_event_t *e) {{ h_{n}(); }}\n",
}
STATIC = {          # found only as static
    "static": "static void {n}(lv_event_t *e) {{ (void)e; }}\n",
    "static_inline": "static inline void {n}(lv_event_t *e) {{ (void)e; }}\n",
    "inline_static": "inline static void {n}(lv_event_t *e) {{ (void)e; }}\n",
    "static_iram": _IRAM + "static IRAM_ATTR void {n}(lv_event_t *e) {{ (void)e; }}\n",
    "iram_static": _IRAM + "IRAM_ATTR static void {n}(lv_event_t *e) {{ (void)e; }}\n",
    "banana": "static banana void {n}(lv_event_t *e) {{ (void)e; }}\n",
}
IGNORED = {         # not a finding
    "declaration": "void {n}(lv_event_t *e);\n",
    "call": "void c_{n}(lv_event_t *e) {{ {n}(e); }}\n",
    "comment": "/* void {n}(lv_event_t *e) {{ }} */\n// void {n}(lv_event_t *e) {{ }}\n",
    "string": 'static const char *s_{n} = "void {n}(lv_event_t *e) {{ }}";\n',
    "macro": "#define M_{n}(f) void f(lv_event_t *e) {{ (void)e; }}\nM_{n}({n})\n",
}
DEF, STAT, IGN = "def", "static", "ignored"
KIND = {**{k: DEF for k in NON_STATIC}, **{k: STAT for k in STATIC},
        **{k: IGN for k in IGNORED}}
TEXT = {**NON_STATIC, **STATIC, **IGNORED}
STALE = [f"ui_{SCREEN}_on_btn_old{k}_clicked" for k in range(2)]


@dataclass(frozen=True)
class Widget:
    kind: str           # "button", "slider" or "dup" (a button in two panels)
    layer: str          # Figma layer name
    i: int              # unique index (panel names, x position)


def callbacks_of(w: Widget) -> list:
    """(callback, member, layer, event) in header order (doc 10 4.5, 4.6)."""
    if w.kind == "slider":
        return [(f"ui_{SCREEN}_on_{w.layer}", w.layer, w.layer, "value changed")]
    member = w.layer[: -len("_press")] if w.layer.endswith("_press") else w.layer
    events = ("clicked", "pressed") if w.layer.endswith("_press") else ("clicked",)
    members = [f"pa{w.i}_{member}", f"pb{w.i}_{member}"] if w.kind == "dup" else [member]
    return [(f"ui_{SCREEN}_on_{m}_{e}", m, w.layer, e) for m in members for e in events]


def names_of(widgets) -> list:
    """The header's callbacks: in creation order, breadth-first (doc 01,
    "_init() creates LVGL objects in breadth-first order"), so the
    top-level widgets' callbacks first, then those of the panels' buttons."""
    top = [w for w in widgets if w.kind != "dup"]
    nested = [w for w in widgets if w.kind == "dup"]
    return [c[0] for w in top + nested for c in callbacks_of(w)]


@dataclass
class Case:
    first: list                     # widgets of the first design
    second: list                    # after the change
    files: dict = field(default_factory=dict)   # file -> {callback: form}
    stub: dict | None = None        # existing stub file {callback: form}, or None
    fails: tuple = (False, False)   # creation fails on run 1, run 2


def _widget(draw, i):
    kind = draw(st.sampled_from(["button", "button", "slider", "dup"]))
    if kind == "slider":
        return Widget(kind, f"level{i}_slider", i)
    stem = "btn_" if kind == "button" else "btn_d"
    return Widget(kind, f"{stem}{i}" + ("_press" if draw(st.booleans()) else ""), i)


@st.composite
def cases(draw):
    n = draw(st.integers(1, 3))
    first = [_widget(draw, i) for i in range(n)]
    change = draw(st.sampled_from(["none", "add", "remove", "rename"]))
    second = list(first)
    if change == "add":
        second.insert(draw(st.integers(0, n)), _widget(draw, n))
    elif change == "remove" and n > 1:
        second.pop(draw(st.integers(0, n - 1)))
    elif change == "rename":
        k = draw(st.integers(0, n - 1))
        w = first[k]
        second[k] = Widget(w.kind, w.layer.replace(str(w.i), f"{w.i}r", 1), w.i)
    pool = sorted(set(names_of(first)) | set(names_of(second))) + STALE
    form = st.sampled_from(["absent"] * 6 + sorted(TEXT))
    files = {}
    for f in draw(st.lists(st.sampled_from(SOURCES), unique=True)):
        forms = {nm: draw(form) for nm in pool}
        files[f] = {nm: fm for nm, fm in forms.items() if fm != "absent"}
    stub = None
    if draw(st.booleans()):
        stub = {nm: "plain" for nm in pool if draw(st.booleans())}   # may be empty
    fails = (draw(st.integers(0, 4)) == 0, draw(st.integers(0, 4)) == 0)
    return Case(first, second, files, stub, fails)


def file_text(forms: dict) -> str:
    """A source file: the header, then each callback in its form. An empty
    stub file (no forms) is written empty."""
    if not forms:
        return ""
    return INCLUDE + "".join(TEXT[fm].format(n=n) for n, fm in forms.items())


@dataclass
class Expected:
    created: list               # the created stub file's callbacks, [] if none
    creation_failed: bool
    in_source: int
    in_stub: int
    static: int
    missing: int
    not_found: list
    only_static: dict           # callback -> files
    found_twice: dict           # callback -> files
    stale: dict                 # callback -> files (no longer called)


def findings(files: dict, kind: str) -> dict:
    """callback -> files (name order) with a finding of that kind."""
    out = {}
    for f in sorted(files):
        for n, fm in files[f].items():
            if KIND[fm] == kind:
                out.setdefault(n, []).append(f)
    return out


def expect(names: list, files: dict, fails: bool) -> Expected:
    """One run: `files` is every file in DIR (the stub file under STUB)."""
    defs = findings(files, DEF)
    stats = findings(files, STAT)
    in_source, in_stub, static_only, missing = [], [], [], []
    for n in names:
        where = defs.get(n, [])
        if [f for f in where if f != STUB]:
            in_source.append(n)
        elif STUB in where:
            in_stub.append(n)
        elif n in stats:
            static_only.append(n)
        else:
            missing.append(n)
    twice = {n: defs[n] for n in names if len(defs.get(n, [])) >= 2}
    stale = {n: fs for n, fs in defs.items() if n not in names}
    if STUB not in files and (static_only or missing) and not fails:
        created = [n for n in names if n in static_only or n in missing]   # header order
        return Expected(created, False, len(in_source), len(static_only) + len(missing),
                        0, 0, [], {}, twice, stale)
    failed = STUB not in files and bool(static_only or missing)
    return Expected([], failed, len(in_source), len(in_stub), len(static_only), len(missing),
                    missing, {n: stats[n] for n in static_only}, twice, stale)
