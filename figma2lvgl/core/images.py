"""Which PNG each image of the design comes from (design doc 14 rev 3).

The used images are the asset names of the design's IMAGE layers (3.1).
A PNG directly in the images folder matches an asset when its name without
the extension is the asset name, or when that name, normalized as a layer
name is, gives the asset name (3.2). An asset named from the counter
(`image_1`) matches only the first way. Nothing else in the folder is
opened. All lookups happen before the output step, and every problem is
reported (3.3).
"""

from dataclasses import dataclass, field
from pathlib import Path

from figma2lvgl.core import naming
from figma2lvgl.core.widget_type import WidgetType

INDENT = "\n       "      # under "ERROR: "


@dataclass
class ImageNeed:
    """One used image: its asset name and the layers that show it."""
    asset: str
    from_counter: bool                       # the name came from the counter
    used_by: list = field(default_factory=list)   # "screen/parent/layer", sorted

    @property
    def layer(self) -> str:
        """The first layer's own name, for the "named like the layer" hint."""
        return self.used_by[0].rsplit("/", 1)[-1]


def image_needs(screens) -> dict:
    """{asset: ImageNeed} for every IMAGE layer of the design."""
    needs: dict[str, ImageNeed] = {}

    def walk(nodes, path):
        for node in nodes:
            where = f"{path}/{node.layer}"
            if node.widget_type == WidgetType.IMAGE:
                asset = node.asset_name or node.id
                need = needs.setdefault(asset, ImageNeed(asset, node.asset_from_counter))
                need.used_by.append(where)
            walk(node.children, where)

    for screen in screens:
        walk(screen.children, screen.name)
    for need in needs.values():
        need.used_by = sorted(set(need.used_by))
    return needs


def name_from_file(stem: str):
    """The asset name a file stem gives when normalized as a layer name
    (doc 10, 4.2 and 4.5), or None when nothing usable is left."""
    if not naming.normalize_id(stem.lower()):
        return None
    name, _diags = naming.asset_name(stem, naming.Counters())
    return name


def png_files(folder: Path) -> list:
    """The regular files directly in the folder named *.png (any case)."""
    return sorted((p for p in folder.iterdir()
                   if p.name.lower().endswith(".png") and p.is_file()),
                  key=lambda p: p.name)


@dataclass
class Lookup:
    found: dict      # {asset: Path}, every asset when there is no error
    errors: list     # messages, sorted by asset
    unused: list     # file names that match no asset


def find_pngs(needs: dict, folder: Path) -> Lookup:
    files = png_files(folder)
    stems = {p: p.name[:-4] for p in files}
    normalized = {p: name_from_file(s) for p, s in stems.items()}
    found, errors, matched = {}, [], set()
    for asset in sorted(needs):
        need = needs[asset]
        candidates = [p for p in files
                      if stems[p] == asset or (not need.from_counter and normalized[p] == asset)]
        matched.update(candidates)
        used_by = "used by: " + ", ".join(need.used_by)
        if not candidates:
            if need.from_counter:
                hint = (f"add '{asset}.png'; this name comes from the layer's position, "
                        "rename the layer to give it a stable one")
            else:
                hint = f"add a PNG named '{asset}.png'"
                if f"{need.layer}.png" != f"{asset}.png":
                    hint += f", or named like the layer ('{need.layer}.png')"
            errors.append(INDENT.join([f"image '{asset}' has no PNG in {folder}", used_by, hint]))
        elif len(candidates) > 1:
            names = ", ".join(f"'{p.name}'" for p in candidates)
            errors.append(INDENT.join([f"image '{asset}' matches several PNGs in {folder}: {names}",
                                       used_by, "keep one"]))
        else:
            found[asset] = candidates[0]
    unused = [p.name for p in files if p not in matched]
    return Lookup(found if not errors else {}, errors, unused)


def unused_line(count: int, folder: Path):
    """The INFO line for PNGs the design doesn't use (3.5), or None."""
    if count == 0:
        return None
    if count == 1:
        return f"1 PNG in {folder} isn't used by the design; ignored"
    return f"{count} PNGs in {folder} aren't used by the design; ignored"
