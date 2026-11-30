cmake_minimum_required(VERSION 3.16)

# The display and touch driver shared with the ili9486 example, its
# settings, then this project's own (fonts). ESP-IDF also applies
# sdkconfig.defaults.<target> next to each listed file, so the target's pins
# come along.
set(EXTRA_COMPONENT_DIRS "${CMAKE_CURRENT_LIST_DIR}/../common/ili9486_board")
set(SDKCONFIG_DEFAULTS
    "${CMAKE_CURRENT_LIST_DIR}/../common/ili9486_board/sdkconfig.defaults"
    "${CMAKE_CURRENT_LIST_DIR}/sdkconfig.defaults")

include($ENV{IDF_PATH}/tools/cmake/project.cmake)
project(figma2lvgl_board_check)
