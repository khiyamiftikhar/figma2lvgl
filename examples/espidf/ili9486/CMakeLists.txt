cmake_minimum_required(VERSION 3.16)

# The display and touch driver shared with the board check, and its
# settings. ESP-IDF also applies sdkconfig.defaults.<target> next to the
# listed file, so the target's pins come along.
set(EXTRA_COMPONENT_DIRS "${CMAKE_CURRENT_LIST_DIR}/../common/ili9486_board")
set(SDKCONFIG_DEFAULTS "${CMAKE_CURRENT_LIST_DIR}/../common/ili9486_board/sdkconfig.defaults")

include($ENV{IDF_PATH}/tools/cmake/project.cmake)
project(figma2lvgl_ili9486)
