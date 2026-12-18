/* Callbacks of the screen "home", created by figma2lvgl 0.10.0.
 * figma2lvgl never changes this file: edit it freely. Callbacks the design
 * adds later are reported on each run, with a stub to paste here. */
#include "ui_home.h"

#include <stdio.h>

/* level_slider (Figma layer "level_slider"): value changed */
void ui_home_on_level_slider(lv_event_t *e)
{
    /* Filled in by hand: the slider drives the bar and shows its level. */
    int32_t level = lv_slider_get_value(lv_event_get_target_obj(e));
    char text[16];

    ui_home_bar_set_value((int)level, 0);
    snprintf(text, sizeof text, "Level %d%%", (int)level);
    ui_home_welcome_set_text(text);
}
