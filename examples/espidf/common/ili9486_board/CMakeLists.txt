# The ILI9486 display and XPT2046 touch driver shared by the ESP-IDF
# examples (ili9486/ and board_check/). Each project adds this folder with
# EXTRA_COMPONENT_DIRS; its settings are in this folder's sdkconfig.defaults
# files and its Kconfig ("ILI9486 board" in menuconfig).
idf_component_register(
    SRCS ili9486.c touch.c
    INCLUDE_DIRS "."
    REQUIRES esp_lcd esp_driver_spi esp_driver_gpio
             esp-lcd-ili9486 esp_lcd_touch_xpt2046 lvgl esp_lvgl_port
)
