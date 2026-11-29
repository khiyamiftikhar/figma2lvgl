#include "ui_f_button_events.h"
#include "assets.h"
#include "ui_defs.h"
#include "ui_style.h"
#include <stdio.h>

// ------------------------------
// SCREEN STRUCT (file-static)
// ------------------------------
static struct {
    lv_obj_t *lv_screen;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
        char        label_text[UI_TEXT_SIZE(4)];
    } btn_tap;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
        char        label_text[UI_TEXT_SIZE(5)];
    } btn_hold;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
        char        label_text[UI_TEXT_SIZE(7)];
    } btn_repeat;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
        char        label_text[UI_TEXT_SIZE(5)];
    } btn_down;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
        char        label_text[UI_TEXT_SIZE(3)];
    } btn_up;
} s_f_button_events = {
    .btn_tap = {
        .style = {
            .box = { .has_bg = true, .bg = 0x2196F3 },
            .text = { .has_color = true, .color = 0xFFFFFF, .has_size = true, .size = 14 }
        },
        .label_text = "Tap",
    },
    .btn_hold = {
        .style = {
            .box = { .has_bg = true, .bg = 0x2196F3 },
            .text = { .has_color = true, .color = 0xFFFFFF, .has_size = true, .size = 14 }
        },
        .label_text = "Hold",
    },
    .btn_repeat = {
        .style = {
            .box = { .has_bg = true, .bg = 0x2196F3 },
            .text = { .has_color = true, .color = 0xFFFFFF, .has_size = true, .size = 14 }
        },
        .label_text = "Repeat",
    },
    .btn_down = {
        .style = {
            .box = { .has_bg = true, .bg = 0x2196F3 },
            .text = { .has_color = true, .color = 0xFFFFFF, .has_size = true, .size = 14 }
        },
        .label_text = "Down",
    },
    .btn_up = {
        .style = {
            .box = { .has_bg = true, .bg = 0x2196F3 },
            .text = { .has_color = true, .color = 0xFFFFFF, .has_size = true, .size = 14 }
        },
        .label_text = "Up",
    },
};

// ------------------------------
// BAR ANIMATION HELPER
// ------------------------------


// ------------------------------
// EVENT CALLBACKS
// Implement these in your application .c file.
// Linker will report undefined reference if not implemented.
// ------------------------------


// ------------------------------
// SETTERS
// ------------------------------
void ui_f_button_events_btn_tap_set_label(const char *text)
{
    ui_copy_text(s_f_button_events.btn_tap.label_text, sizeof s_f_button_events.btn_tap.label_text, text);
    if (!s_f_button_events.btn_tap.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_button_events_btn_tap_set_label: screen not built; value stored");
        return;
    }
    lv_obj_t *lbl = lv_obj_get_child(s_f_button_events.btn_tap.lv_obj, 0);
    if (lbl) lv_label_set_text(lbl, s_f_button_events.btn_tap.label_text);
}

void ui_f_button_events_btn_hold_set_label(const char *text)
{
    ui_copy_text(s_f_button_events.btn_hold.label_text, sizeof s_f_button_events.btn_hold.label_text, text);
    if (!s_f_button_events.btn_hold.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_button_events_btn_hold_set_label: screen not built; value stored");
        return;
    }
    lv_obj_t *lbl = lv_obj_get_child(s_f_button_events.btn_hold.lv_obj, 0);
    if (lbl) lv_label_set_text(lbl, s_f_button_events.btn_hold.label_text);
}

void ui_f_button_events_btn_repeat_set_label(const char *text)
{
    ui_copy_text(s_f_button_events.btn_repeat.label_text, sizeof s_f_button_events.btn_repeat.label_text, text);
    if (!s_f_button_events.btn_repeat.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_button_events_btn_repeat_set_label: screen not built; value stored");
        return;
    }
    lv_obj_t *lbl = lv_obj_get_child(s_f_button_events.btn_repeat.lv_obj, 0);
    if (lbl) lv_label_set_text(lbl, s_f_button_events.btn_repeat.label_text);
}

void ui_f_button_events_btn_down_set_label(const char *text)
{
    ui_copy_text(s_f_button_events.btn_down.label_text, sizeof s_f_button_events.btn_down.label_text, text);
    if (!s_f_button_events.btn_down.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_button_events_btn_down_set_label: screen not built; value stored");
        return;
    }
    lv_obj_t *lbl = lv_obj_get_child(s_f_button_events.btn_down.lv_obj, 0);
    if (lbl) lv_label_set_text(lbl, s_f_button_events.btn_down.label_text);
}

void ui_f_button_events_btn_up_set_label(const char *text)
{
    ui_copy_text(s_f_button_events.btn_up.label_text, sizeof s_f_button_events.btn_up.label_text, text);
    if (!s_f_button_events.btn_up.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_button_events_btn_up_set_label: screen not built; value stored");
        return;
    }
    lv_obj_t *lbl = lv_obj_get_child(s_f_button_events.btn_up.lv_obj, 0);
    if (lbl) lv_label_set_text(lbl, s_f_button_events.btn_up.label_text);
}

// ------------------------------
// SCREEN LOAD
// ------------------------------
void ui_f_button_events_load(void)
{
    if (!s_f_button_events.lv_screen) {
        UI_LIFECYCLE_WARN("ui_f_button_events_load: screen not built");
        return;
    }
    lv_scr_load(s_f_button_events.lv_screen);
}

// ------------------------------
// SCREEN INIT (builds from the struct's values; no-op if built)
// ------------------------------
void ui_f_button_events_init(void)
{
    if (s_f_button_events.lv_screen)
        return;
    s_f_button_events.lv_screen = lv_obj_create(NULL);
    lv_obj_set_style_bg_color(s_f_button_events.lv_screen, lv_color_hex(0xFFFFFF), LV_PART_MAIN);
    lv_obj_set_style_bg_opa(s_f_button_events.lv_screen, 255, LV_PART_MAIN);

    /* btn_tap (button) */
    s_f_button_events.btn_tap.lv_obj = lv_button_create(s_f_button_events.lv_screen);
    lv_obj_set_pos(s_f_button_events.btn_tap.lv_obj, 10, 10);
    lv_obj_set_size(s_f_button_events.btn_tap.lv_obj, 140, 40);
    lv_obj_set_style_radius(s_f_button_events.btn_tap.lv_obj, 0, LV_PART_MAIN);
    lv_obj_set_style_shadow_width(s_f_button_events.btn_tap.lv_obj, 0, LV_PART_MAIN);
    lv_obj_set_style_pad_all(s_f_button_events.btn_tap.lv_obj, 0, LV_PART_MAIN);
    {
        lv_obj_t *lbl = lv_label_create(s_f_button_events.btn_tap.lv_obj);
        lv_label_set_text(lbl, s_f_button_events.btn_tap.label_text);
        lv_obj_center(lbl);
        /* the Figma Text layer's colour/font/alignment; not the button's box */
        ui_apply_text_style(lbl, &s_f_button_events.btn_tap.style);
    }
    lv_obj_add_event_cb(s_f_button_events.btn_tap.lv_obj, ui_f_button_events_on_btn_tap_clicked,
                        LV_EVENT_CLICKED, NULL);
    ui_apply_style(s_f_button_events.btn_tap.lv_obj, UI_CHILD_BUTTON, &s_f_button_events.btn_tap.style);

    /* btn_hold (button) */
    s_f_button_events.btn_hold.lv_obj = lv_button_create(s_f_button_events.lv_screen);
    lv_obj_set_pos(s_f_button_events.btn_hold.lv_obj, 170, 10);
    lv_obj_set_size(s_f_button_events.btn_hold.lv_obj, 140, 40);
    lv_obj_set_style_radius(s_f_button_events.btn_hold.lv_obj, 0, LV_PART_MAIN);
    lv_obj_set_style_shadow_width(s_f_button_events.btn_hold.lv_obj, 0, LV_PART_MAIN);
    lv_obj_set_style_pad_all(s_f_button_events.btn_hold.lv_obj, 0, LV_PART_MAIN);
    {
        lv_obj_t *lbl = lv_label_create(s_f_button_events.btn_hold.lv_obj);
        lv_label_set_text(lbl, s_f_button_events.btn_hold.label_text);
        lv_obj_center(lbl);
        /* the Figma Text layer's colour/font/alignment; not the button's box */
        ui_apply_text_style(lbl, &s_f_button_events.btn_hold.style);
    }
    lv_obj_add_event_cb(s_f_button_events.btn_hold.lv_obj, ui_f_button_events_on_btn_hold_clicked,
                        LV_EVENT_SHORT_CLICKED, NULL);
    lv_obj_add_event_cb(s_f_button_events.btn_hold.lv_obj, ui_f_button_events_on_btn_hold_long_pressed,
                        LV_EVENT_LONG_PRESSED, NULL);
    ui_apply_style(s_f_button_events.btn_hold.lv_obj, UI_CHILD_BUTTON, &s_f_button_events.btn_hold.style);

    /* btn_repeat (button) */
    s_f_button_events.btn_repeat.lv_obj = lv_button_create(s_f_button_events.lv_screen);
    lv_obj_set_pos(s_f_button_events.btn_repeat.lv_obj, 10, 70);
    lv_obj_set_size(s_f_button_events.btn_repeat.lv_obj, 140, 40);
    lv_obj_set_style_radius(s_f_button_events.btn_repeat.lv_obj, 0, LV_PART_MAIN);
    lv_obj_set_style_shadow_width(s_f_button_events.btn_repeat.lv_obj, 0, LV_PART_MAIN);
    lv_obj_set_style_pad_all(s_f_button_events.btn_repeat.lv_obj, 0, LV_PART_MAIN);
    {
        lv_obj_t *lbl = lv_label_create(s_f_button_events.btn_repeat.lv_obj);
        lv_label_set_text(lbl, s_f_button_events.btn_repeat.label_text);
        lv_obj_center(lbl);
        /* the Figma Text layer's colour/font/alignment; not the button's box */
        ui_apply_text_style(lbl, &s_f_button_events.btn_repeat.style);
    }
    lv_obj_add_event_cb(s_f_button_events.btn_repeat.lv_obj, ui_f_button_events_on_btn_repeat_clicked,
                        LV_EVENT_SHORT_CLICKED, NULL);
    lv_obj_add_event_cb(s_f_button_events.btn_repeat.lv_obj, ui_f_button_events_on_btn_repeat_long_pressed_repeat,
                        LV_EVENT_LONG_PRESSED_REPEAT, NULL);
    ui_apply_style(s_f_button_events.btn_repeat.lv_obj, UI_CHILD_BUTTON, &s_f_button_events.btn_repeat.style);

    /* btn_down (button) */
    s_f_button_events.btn_down.lv_obj = lv_button_create(s_f_button_events.lv_screen);
    lv_obj_set_pos(s_f_button_events.btn_down.lv_obj, 170, 70);
    lv_obj_set_size(s_f_button_events.btn_down.lv_obj, 140, 40);
    lv_obj_set_style_radius(s_f_button_events.btn_down.lv_obj, 0, LV_PART_MAIN);
    lv_obj_set_style_shadow_width(s_f_button_events.btn_down.lv_obj, 0, LV_PART_MAIN);
    lv_obj_set_style_pad_all(s_f_button_events.btn_down.lv_obj, 0, LV_PART_MAIN);
    {
        lv_obj_t *lbl = lv_label_create(s_f_button_events.btn_down.lv_obj);
        lv_label_set_text(lbl, s_f_button_events.btn_down.label_text);
        lv_obj_center(lbl);
        /* the Figma Text layer's colour/font/alignment; not the button's box */
        ui_apply_text_style(lbl, &s_f_button_events.btn_down.style);
    }
    lv_obj_add_event_cb(s_f_button_events.btn_down.lv_obj, ui_f_button_events_on_btn_down_clicked,
                        LV_EVENT_CLICKED, NULL);
    lv_obj_add_event_cb(s_f_button_events.btn_down.lv_obj, ui_f_button_events_on_btn_down_pressed,
                        LV_EVENT_PRESSED, NULL);
    ui_apply_style(s_f_button_events.btn_down.lv_obj, UI_CHILD_BUTTON, &s_f_button_events.btn_down.style);

    /* btn_up (button) */
    s_f_button_events.btn_up.lv_obj = lv_button_create(s_f_button_events.lv_screen);
    lv_obj_set_pos(s_f_button_events.btn_up.lv_obj, 10, 130);
    lv_obj_set_size(s_f_button_events.btn_up.lv_obj, 140, 40);
    lv_obj_set_style_radius(s_f_button_events.btn_up.lv_obj, 0, LV_PART_MAIN);
    lv_obj_set_style_shadow_width(s_f_button_events.btn_up.lv_obj, 0, LV_PART_MAIN);
    lv_obj_set_style_pad_all(s_f_button_events.btn_up.lv_obj, 0, LV_PART_MAIN);
    {
        lv_obj_t *lbl = lv_label_create(s_f_button_events.btn_up.lv_obj);
        lv_label_set_text(lbl, s_f_button_events.btn_up.label_text);
        lv_obj_center(lbl);
        /* the Figma Text layer's colour/font/alignment; not the button's box */
        ui_apply_text_style(lbl, &s_f_button_events.btn_up.style);
    }
    lv_obj_add_event_cb(s_f_button_events.btn_up.lv_obj, ui_f_button_events_on_btn_up_clicked,
                        LV_EVENT_CLICKED, NULL);
    lv_obj_add_event_cb(s_f_button_events.btn_up.lv_obj, ui_f_button_events_on_btn_up_released,
                        LV_EVENT_RELEASED, NULL);
    ui_apply_style(s_f_button_events.btn_up.lv_obj, UI_CHILD_BUTTON, &s_f_button_events.btn_up.style);
}

// ------------------------------
// SCREEN DEINIT (refused for the active screen; values kept)
// ------------------------------
void ui_f_button_events_deinit(void)
{
    if (!s_f_button_events.lv_screen)
        return;
    if (lv_screen_active() == s_f_button_events.lv_screen) {
        UI_LIFECYCLE_WARN("ui_f_button_events_deinit: refused, it is the active screen; load another first");
        return;
    }
    lv_obj_delete(s_f_button_events.lv_screen);   /* frees every child, callback and animation */
    s_f_button_events.lv_screen = NULL;
    s_f_button_events.btn_tap.lv_obj = NULL;
    s_f_button_events.btn_hold.lv_obj = NULL;
    s_f_button_events.btn_repeat.lv_obj = NULL;
    s_f_button_events.btn_down.lv_obj = NULL;
    s_f_button_events.btn_up.lv_obj = NULL;
}
