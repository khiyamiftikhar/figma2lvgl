// The board check's application: display, touch, then board_check_start().
// Selected by "figma2lvgl example" -> "Board check" (board_check/README.md).
#include "ili9486.h"
#include "touch.h"
#include "board_check.h"
#include "esp_lvgl_port.h"
#include "esp_log.h"

static const char *TAG = "board_check";

void app_main(void)
{
    lv_display_t *disp = NULL;
    if (ili9486_display_init(&disp) != ESP_OK) {
        ESP_LOGE(TAG, "Display init failed");
        return;
    }
    if (touch_init(disp) != ESP_OK) {
        ESP_LOGE(TAG, "Touch init failed");
        return;
    }
    lvgl_port_lock(portMAX_DELAY);
    board_check_start();
    lvgl_port_unlock();
    // From here, LVGL's task handles everything: Prev, Next and the frames'
    // own widgets.
}
