#include "ui_testscreen.h"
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
        struct {
            lv_obj_t   *lv_obj;
            ui_style_t  style;
            char        text[UI_TEXT_SIZE(6)];
        } time;
    } panel_top;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
        char        label_text[UI_TEXT_SIZE(3)];
    } btn_ok;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
        int32_t value;
        int32_t min;
        int32_t max;
    } battery_bar;
} s_testscreen = {
    .panel_top = {
        .style = {
            .box = { .has_bg = true, .bg = 0x222222 }
        },
        .time = {
            .style = {
                .text = { .has_color = true, .color = 0xFFFFFF, .has_size = true, .size = 14 }
            },
            .text = "16:30",
        },
    },
    .btn_ok = {
        .style = {
            .box = { .has_bg = true, .bg = 0x2196F3, .has_radius = true, .radius = 8 },
            .text = { .has_color = true, .color = 0xFFFFFF }
        },
        .label_text = "Ok",
    },
    .battery_bar = {
        .style = {
            .box = { .has_bg = true, .bg = 0x4CAF50 },
            .parts = { .has_track_opa = true, .track_opa = 64, .has_indic_bg = true, .indic_bg = 0x4CAF50, .has_indic_opa = true, .indic_opa = 255 }
        },
        .value = 0,
        .min   = 0,
        .max   = 100,
    },
};

// ------------------------------
// BAR ANIMATION HELPER
// ------------------------------
static void bar_anim_exec_cb(void *obj, int32_t v)
{
    lv_bar_set_value((lv_obj_t *)obj, v, LV_ANIM_OFF);
}

// ------------------------------
// EVENT CALLBACKS
// Implement these in your application .c file.
// Linker will report undefined reference if not implemented.
// ------------------------------


// ------------------------------
// SETTERS
// ------------------------------
void ui_testscreen_btn_ok_set_label(const char *text)
{
    ui_copy_text(s_testscreen.btn_ok.label_text, sizeof s_testscreen.btn_ok.label_text, text);
    if (!s_testscreen.btn_ok.lv_obj) {
        UI_LIFECYCLE_WARN("ui_testscreen_btn_ok_set_label: screen not built; value stored");
        return;
    }
    lv_obj_t *lbl = lv_obj_get_child(s_testscreen.btn_ok.lv_obj, 0);
    if (lbl) lv_label_set_text(lbl, s_testscreen.btn_ok.label_text);
}

void ui_testscreen_battery_bar_set_value(int value, uint32_t duration_ms)
{
    s_testscreen.battery_bar.value = value;   /* the target: what a rebuild shows */
    if (!s_testscreen.battery_bar.lv_obj) {
        UI_LIFECYCLE_WARN("ui_testscreen_battery_bar_set_value: screen not built; value stored");
        return;
    }
    if (duration_ms == 0) {
        lv_bar_set_value(s_testscreen.battery_bar.lv_obj, value, LV_ANIM_OFF);
        return;
    }
    lv_anim_t anim;
    lv_anim_init(&anim);
    lv_anim_set_var(&anim, s_testscreen.battery_bar.lv_obj);
    lv_anim_set_exec_cb(&anim, bar_anim_exec_cb);
    lv_anim_set_values(&anim, lv_bar_get_value(s_testscreen.battery_bar.lv_obj), value);
    lv_anim_set_time(&anim, duration_ms);
    lv_anim_start(&anim);
}

void ui_testscreen_panel_top_time_set_text(const char *text)
{
    ui_copy_text(s_testscreen.panel_top.time.text, sizeof s_testscreen.panel_top.time.text, text);
    if (!s_testscreen.panel_top.time.lv_obj) {
        UI_LIFECYCLE_WARN("ui_testscreen_panel_top_time_set_text: screen not built; value stored");
        return;
    }
    lv_label_set_text(s_testscreen.panel_top.time.lv_obj, s_testscreen.panel_top.time.text);
}

// ------------------------------
// SCREEN LOAD
// ------------------------------
void ui_testscreen_load(void)
{
    if (!s_testscreen.lv_screen) {
        UI_LIFECYCLE_WARN("ui_testscreen_load: screen not built");
        return;
    }
    lv_scr_load(s_testscreen.lv_screen);
}

// ------------------------------
// SCREEN INIT (builds from the struct's values; no-op if built)
// ------------------------------
void ui_testscreen_init(void)
{
    if (s_testscreen.lv_screen)
        return;
    s_testscreen.lv_screen = lv_obj_create(NULL);

    /* panel_top (panel) */
    s_testscreen.panel_top.lv_obj = lv_obj_create(s_testscreen.lv_screen);
    lv_obj_remove_style_all(s_testscreen.panel_top.lv_obj);
    lv_obj_set_pos(s_testscreen.panel_top.lv_obj, 0, 0);
    lv_obj_set_size(s_testscreen.panel_top.lv_obj, 320, 80);
    lv_obj_clear_flag(s_testscreen.panel_top.lv_obj, LV_OBJ_FLAG_CLICKABLE);
    lv_obj_set_scrollbar_mode(s_testscreen.panel_top.lv_obj, LV_SCROLLBAR_MODE_OFF);
    lv_obj_add_flag(s_testscreen.panel_top.lv_obj, LV_OBJ_FLAG_OVERFLOW_VISIBLE);
    lv_obj_set_style_bg_opa(s_testscreen.panel_top.lv_obj, LV_OPA_COVER, LV_PART_MAIN);
    ui_apply_style(s_testscreen.panel_top.lv_obj, UI_CHILD_PANEL, &s_testscreen.panel_top.style);

    /* btn_ok (button) */
    s_testscreen.btn_ok.lv_obj = lv_button_create(s_testscreen.lv_screen);
    lv_obj_set_pos(s_testscreen.btn_ok.lv_obj, 100, 380);
    lv_obj_set_size(s_testscreen.btn_ok.lv_obj, 120, 44);
    lv_obj_set_style_radius(s_testscreen.btn_ok.lv_obj, 0, LV_PART_MAIN);
    lv_obj_set_style_shadow_width(s_testscreen.btn_ok.lv_obj, 0, LV_PART_MAIN);
    lv_obj_set_style_pad_all(s_testscreen.btn_ok.lv_obj, 0, LV_PART_MAIN);
    {
        lv_obj_t *lbl = lv_label_create(s_testscreen.btn_ok.lv_obj);
        lv_label_set_text(lbl, s_testscreen.btn_ok.label_text);
        lv_obj_center(lbl);
        /* the Figma Text layer's colour/font/alignment; not the button's box */
        ui_apply_text_style(lbl, &s_testscreen.btn_ok.style);
    }
    lv_obj_add_event_cb(s_testscreen.btn_ok.lv_obj, ui_testscreen_on_btn_ok_clicked,
                        LV_EVENT_CLICKED, NULL);
    ui_apply_style(s_testscreen.btn_ok.lv_obj, UI_CHILD_BUTTON, &s_testscreen.btn_ok.style);

    /* battery_bar (bar) */
    s_testscreen.battery_bar.lv_obj = lv_bar_create(s_testscreen.lv_screen);
    lv_obj_set_pos(s_testscreen.battery_bar.lv_obj, 10, 300);
    lv_obj_set_size(s_testscreen.battery_bar.lv_obj, 200, 20);
    lv_bar_set_range(s_testscreen.battery_bar.lv_obj, s_testscreen.battery_bar.min, s_testscreen.battery_bar.max);
    lv_bar_set_value(s_testscreen.battery_bar.lv_obj, s_testscreen.battery_bar.value, LV_ANIM_OFF);
    ui_apply_style(s_testscreen.battery_bar.lv_obj, UI_CHILD_BAR, &s_testscreen.battery_bar.style);

    /* time (label) */
    s_testscreen.panel_top.time.lv_obj = lv_label_create(s_testscreen.panel_top.lv_obj);
    lv_obj_set_pos(s_testscreen.panel_top.time.lv_obj, 10, 20);
    lv_obj_set_width(s_testscreen.panel_top.time.lv_obj, 100);
    lv_label_set_long_mode(s_testscreen.panel_top.time.lv_obj, LV_LABEL_LONG_CLIP);
    lv_label_set_text(s_testscreen.panel_top.time.lv_obj, s_testscreen.panel_top.time.text);
    ui_apply_style(s_testscreen.panel_top.time.lv_obj, UI_CHILD_LABEL, &s_testscreen.panel_top.time.style);
}

// ------------------------------
// SCREEN DEINIT (refused for the active screen; values kept)
// ------------------------------
void ui_testscreen_deinit(void)
{
    if (!s_testscreen.lv_screen)
        return;
    if (lv_screen_active() == s_testscreen.lv_screen) {
        UI_LIFECYCLE_WARN("ui_testscreen_deinit: refused, it is the active screen; load another first");
        return;
    }
    lv_obj_delete(s_testscreen.lv_screen);   /* frees every child, callback and animation */
    s_testscreen.lv_screen = NULL;
    s_testscreen.panel_top.lv_obj = NULL;
    s_testscreen.btn_ok.lv_obj = NULL;
    s_testscreen.battery_bar.lv_obj = NULL;
    s_testscreen.panel_top.time.lv_obj = NULL;
}
