"""Random designs with images and random images folders, and a reference
model of design doc 14 rev 3, sections 3.2–3.5 (v0.9.0).

The model is written from the doc's text, not with figma2lvgl's functions,
so it can't share their bugs. It covers the names the strategy draws:
lower-casing, every run of other characters to one `_`, no `_` at either
end; then `image_` before a name that starts with a digit or `lv_`, is a
C/C++ keyword, or is a reserved file stem; a name with nothing left gets
the counter name `image_1` (one such layer at most per design).
"""

import re
from dataclasses import dataclass

from hypothesis import strategies as st

from tests.image_support import frame, instance

KEYWORDS = {"default", "int", "static", "class"}
RESERVED = {"ui_style", "ui_defs", "ui_config", "assets"}

# Layer names: instances (rule R8), so any name is an image.
LAYER_NAMES = ["icon_heart", "Icon Heart", "Wi-Fi Icon", "star", "Star", "2x", "lv_logo",
               "default", "ui_style", "assets", "back arrow", "Back-Arrow"]
COUNTER_LAYER = "★"
UNUSED_STEMS = ["my icon", "screenshot", "2x shot", "notes", "★", "photo (1)", "Image_1"]


def model_name(raw: str):
    """The asset name of a layer or file stem, or None if nothing is left."""
    s = re.sub(r"[^a-z0-9]+", "_", raw.lower()).strip("_")
    if not s:
        return None
    if s[0].isdigit() or s.startswith("lv_") or s in KEYWORDS:
        s = "image_" + s
    if s in RESERVED:
        s = "image_" + s
    return s


def spellings(raw: str) -> list:
    """File stems a designer might use for a layer."""
    asset = model_name(raw)
    out = {raw, asset, raw.upper(), raw.replace(" ", "-"), raw.replace("_", " ")}
    return sorted(s for s in out if s)


@dataclass
class Case:
    layers: list            # raw layer names, design order (one screen)
    files: list             # file names directly in the folder
    sub_files: list         # file names in a subfolder (never matched)
    other_files: list       # non-PNG files

    def xml_frames(self):
        kids = [instance(name, component=f"c:{model_name(name) or 'counter'}", x=10 * i)
                for i, name in enumerate(self.layers)]
        return [frame("home", *kids)]


@st.composite
def cases(draw):
    layers = draw(st.lists(st.sampled_from(LAYER_NAMES), min_size=1, max_size=4))
    if draw(st.integers(0, 4)) == 0:
        layers.append(COUNTER_LAYER)
    stems = []
    for raw in dict.fromkeys(layers):
        if raw == COUNTER_LAYER:
            pool = ["image_1", "★", "Image_1"]
        else:
            pool = spellings(raw)
        # 0 files (missing), 1 (found), or 2 (several, maybe).
        stems += draw(st.lists(st.sampled_from(pool), max_size=2, unique=True))
    stems += draw(st.lists(st.sampled_from(UNUSED_STEMS), max_size=3, unique=True))
    files, seen = [], set()
    for stem in stems:
        name = stem + draw(st.sampled_from([".png", ".png", ".PNG"]))
        if name.casefold() not in seen:         # one folder on every file system
            seen.add(name.casefold())
            files.append(name)
    sub = draw(st.lists(st.sampled_from(["icon_heart.png", "star.png"]), max_size=1))
    other = draw(st.lists(st.sampled_from(["notes.txt", "icon_heart.jpg"]), max_size=1))
    return Case(layers, files, sub, other)


@st.composite
def valid_cases(draw):
    """Cases the model accepts, drawn directly (not filtered): every used
    image has exactly one matching PNG, unused names match nothing."""
    layers = draw(st.lists(st.sampled_from(LAYER_NAMES), min_size=1, max_size=4))
    if draw(st.integers(0, 4)) == 0:
        layers.append(COUNTER_LAYER)
    by_asset = {}                       # one layer per image (several may share it)
    for raw in layers:
        by_asset.setdefault(model_name(raw) or "image_1", raw)
    assets = set(by_asset)
    stems = []
    for asset, raw in by_asset.items():
        pool = ["image_1"] if raw == COUNTER_LAYER else spellings(raw)
        stems.append(draw(st.sampled_from(pool)))
    unused = [u for u in UNUSED_STEMS if u not in assets and model_name(u) not in assets]
    stems += draw(st.lists(st.sampled_from(unused), max_size=3, unique=True))
    files, seen = [], set()
    for stem in stems:
        name = stem + draw(st.sampled_from([".png", ".png", ".PNG"]))
        if name.casefold() not in seen:
            seen.add(name.casefold())
            files.append(name)
    return Case(layers, files, [], [])


@dataclass
class Expected:
    errors: list            # [("missing" | "several", asset)], sorted by asset
    converted: list         # asset names, sorted, when there is no error
    unused: int             # PNGs directly in the folder that match nothing


def expect(case: Case) -> Expected:
    assets = {}
    for raw in case.layers:
        name = model_name(raw)
        assets[name or "image_1"] = name is None        # True: counter name
    pngs = [f for f in case.files if f.lower().endswith(".png")]
    matched = set()
    errors = []
    for asset in sorted(assets):
        found = []
        for f in pngs:
            stem = f[:-4]
            if stem == asset or (not assets[asset] and model_name(stem) == asset):
                found.append(f)
        matched.update(found)
        if not found:
            errors.append(("missing", asset))
        elif len(found) > 1:
            errors.append(("several", asset))
    return Expected(errors, [] if errors else sorted(assets),
                    len([f for f in pngs if f not in matched]))
