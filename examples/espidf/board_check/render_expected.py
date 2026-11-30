"""Render what the board check must show, on a PC, with LVGL 9.3.

Runs main/board_check.c and the generated screens on a 320 x 480 RGB565
display (as the ILI9486) with the test suite's lv_conf.h, and writes, per
screen, expected/<nn>_<frame>.png: Figma's export of the frame on the left,
the expected display on the right. Run from the repository root:

    LVGL_DIR=<LVGL v9.3.0 checkout> python examples/espidf/board_check/render_expected.py
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from tests.runtime.harness import DEFINES, LV_CONF_DIR  # noqa: E402
from tests.runtime.lvgl_lib import build_library        # noqa: E402
from tests.runtime.snapshots import read_png, rgb565_to_rows, write_png  # noqa: E402

sys.path.insert(0, str(HERE))
from make_design import FRAMES                          # noqa: E402

W, H = 320, 480

HOST_MAIN = r"""
#include <stdio.h>
#include "lvgl.h"
#include "board_check.h"
static uint16_t fb[%(w)d * %(h)d];
static uint32_t now;
static uint32_t tick(void) { return now; }
static void flush(lv_display_t *d, const lv_area_t *a, uint8_t *p) { (void)a; (void)p; lv_display_flush_ready(d); }
int main(void)
{
    lv_init(); lv_tick_set_cb(tick);
    lv_display_t *d = lv_display_create(%(w)d, %(h)d);
    lv_display_set_buffers(d, fb, NULL, sizeof fb, LV_DISPLAY_RENDER_MODE_FULL);
    lv_display_set_flush_cb(d, flush);
    board_check_start();
    for (int i = 0; i < board_check_screen_count; i++) {
        board_check_show(i);
        now += 1000; lv_timer_handler();     /* finish screen-load work */
        lv_refr_now(d);
        char path[96]; snprintf(path, sizeof path, "%%02d.raw", i + 1);
        FILE *f = fopen(path, "wb"); fwrite(fb, sizeof fb, 1, f); fclose(f);
    }
    return 0;
}
"""


GAP = 20
GREY = bytes((120, 120, 120))


def sheet_rows(figma: Path, board_raw: bytes) -> list:
    """Figma's frame on the left (grey below it), the display on the right."""
    figma_rows, fw, fh = read_png(figma)
    board = rgb565_to_rows(board_raw, W, H)
    rows = []
    for y in range(H):
        left = figma_rows[y][:W * 3] + GREY * (W - min(fw, W)) if y < fh else GREY * W
        rows.append(left + GREY * GAP + board[y])
    return rows


def render(lvgl: Path, out: Path):
    """Write the expected pictures into `out`."""
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        subprocess.run([sys.executable, "-m", "figma2lvgl.main", "-x", str(HERE / "design" / "board_check.xml"),
                        "-i", str(HERE / "design"), "-d", str(tmp), "-y"], check=True, cwd=ROOT,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ui = tmp / "ui_src"
        (tmp / "host_main.c").write_text(HOST_MAIN % {"w": W, "h": H}, encoding="utf-8")
        main_dir = HERE / "main"
        sources = [tmp / "host_main.c", main_dir / "board_check.c", main_dir / "board_check_screens.c",
                   *sorted((ui / "src").glob("*.c")), *sorted((ui / "priv_src").glob("*.c"))]
        exe = tmp / "render"
        subprocess.run(["gcc", *DEFINES, "-std=gnu99", "-O1", f"-I{LV_CONF_DIR}", f"-I{lvgl}",
                        f"-I{main_dir}", f"-I{ui / 'include'}", f"-I{ui / 'priv_include'}",
                        *map(str, sources), str(build_library(lvgl)), "-lm",
                        "-fsanitize=address,undefined", "-o", str(exe)], check=True)
        subprocess.run([str(exe)], check=True, cwd=tmp)
        for i, (fixture, frame) in enumerate(FRAMES, 1):
            figma = ROOT / "tests" / "fixtures" / fixture / "figma" / f"{frame}.png"
            rows = sheet_rows(figma, (tmp / f"{i:02d}.raw").read_bytes())
            write_png(out / f"{i:02d}_{frame}.png", rows, W * 2 + GAP, H)

def main():
    out = HERE / "expected"
    render(Path(os.environ["LVGL_DIR"]), out)
    print(f"{len(FRAMES)} pictures -> {out}")


if __name__ == "__main__":
    main()
