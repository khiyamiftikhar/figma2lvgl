# ili9486_board

The display and touch driver shared by the ESP-IDF examples: an ILI9486
320 × 480 SPI display with an XPT2046 resistive touch controller on the same
bus, registered with LVGL through `esp_lvgl_port`.

- `ili9486_display_init(&disp)`: SPI bus, panel, LVGL display.
- `touch_init(disp)`: XPT2046 on the display's bus, LVGL input device.

Pins and panel settings: `sdkconfig.defaults` (shared) and
`sdkconfig.defaults.<target>` (pins per target). Touch chip-select and axis
mirroring: menuconfig → "ILI9486 board (figma2lvgl examples)". Component
versions: `idf_component.yml`. Wiring: [../../ili9486/README.md](../../ili9486/README.md).

A project uses it with, before `project()` in its top-level CMakeLists.txt:

```cmake
set(EXTRA_COMPONENT_DIRS "${CMAKE_CURRENT_LIST_DIR}/../common/ili9486_board")
set(SDKCONFIG_DEFAULTS "${CMAKE_CURRENT_LIST_DIR}/../common/ili9486_board/sdkconfig.defaults")
```

ESP-IDF then also applies `sdkconfig.defaults.<target>` from the same folder.
