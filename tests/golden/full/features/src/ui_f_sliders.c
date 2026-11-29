#include "ui_f_sliders.h"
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
        int32_t value;
        int32_t min;
        int32_t max;
    } slider_h;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
        int32_t value;
        int32_t min;
        int32_t max;
    } slider_h_2;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
        int32_t value;
        int32_t min;
        int32_t max;
    } slider_v;
} s_f_sliders = {
    .slider_h = {
        .style = {
            .box = { .has_bg = true, .bg = 0x9E9E9E },
            .parts = { .has_track_opa = true, .track_opa = 64, .has_indic_bg = true, .indic_bg = 0x9E9E9E, .has_indic_opa = true, .indic_opa = 255, .has_knob_bg = true, .knob_bg = 0x9E9E9E, .has_knob_radius = true, .knob_radius = LV_RADIUS_CIRCLE, .has_knob_pad = true, .knob_pad = { 0, 0, 0, 0 } }
        },
        .value = 0,
        .min   = 0,
        .max   = 100,
    },
    .slider_h_2 = {
        .style = {
            .box = { .has_bg = true, .bg = 0x9E9E9E },
            .parts = { .has_track_opa = true, .track_opa = 64, .has_indic_bg = true, .indic_bg = 0x9E9E9E, .has_indic_opa = true, .indic_opa = 255, .has_knob_bg = true, .knob_bg = 0x9E9E9E, .has_knob_radius = true, .knob_radius = LV_RADIUS_CIRCLE, .has_knob_pad = true, .knob_pad = { 0, 0, 0, 0 } }
        },
        .value = 0,
        .min   = 0,
        .max   = 10,
    },
    .slider_v = {
        .style = {
            .box = { .has_bg = true, .bg = 0x9E9E9E },
            .parts = { .has_track_opa = true, .track_opa = 64, .has_indic_bg = true, .indic_bg = 0x9E9E9E, .has_indic_opa = true, .indic_opa = 255, .has_knob_bg = true, .knob_bg = 0x9E9E9E, .has_knob_radius = true, .knob_radius = LV_RADIUS_CIRCLE, .has_knob_pad = true, .knob_pad = { 0, 0, 0, 0 } }
        },
        .value = 0,
        .min   = 0,
        .max   = 100,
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
void ui_f_sliders_slider_h_set_value(int32_t value)
{
    s_f_sliders.slider_h.value = value;
    if (!s_f_sliders.slider_h.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_sliders_slider_h_set_value: screen not built; value stored");
        return;
    }
    lv_slider_set_value(s_f_sliders.slider_h.lv_obj, value, LV_ANIM_OFF);
}

void ui_f_sliders_slider_h_2_set_value(int32_t value)
{
    s_f_sliders.slider_h_2.value = value;
    if (!s_f_sliders.slider_h_2.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_sliders_slider_h_2_set_value: screen not built; value stored");
        return;
    }
    lv_slider_set_value(s_f_sliders.slider_h_2.lv_obj, value, LV_ANIM_OFF);
}

void ui_f_sliders_slider_v_set_value(int32_t value)
{
    s_f_sliders.slider_v.value = value;
    if (!s_f_sliders.slider_v.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_sliders_slider_v_set_value: screen not built; value stored");
        return;
    }
    lv_slider_set_value(s_f_sliders.slider_v.lv_obj, value, LV_ANIM_OFF);
}

// ------------------------------
// SCREEN LOAD
// ------------------------------
void ui_f_sliders_load(void)
{
    if (!s_f_sliders.lv_screen) {
        UI_LIFECYCLE_WARN("ui_f_sliders_load: screen not built");
        return;
    }
    lv_scr_load(s_f_sliders.lv_screen);
}

// ------------------------------
// SCREEN INIT (builds from the struct's values; no-op if built)
// ------------------------------
void ui_f_sliders_init(void)
{
    if (s_f_sliders.lv_screen)
        return;
    s_f_sliders.lv_screen = lv_obj_create(NULL);
    lv_obj_set_style_bg_color(s_f_sliders.lv_screen, lv_color_hex(0xFFFFFF), LV_PART_MAIN);
    lv_obj_set_style_bg_opa(s_f_sliders.lv_screen, 255, LV_PART_MAIN);

    /* slider_h (slider) */
    s_f_sliders.slider_h.lv_obj = lv_slider_create(s_f_sliders.lv_screen);
    lv_obj_set_pos(s_f_sliders.slider_h.lv_obj, 20, 30);
    lv_obj_set_size(s_f_sliders.slider_h.lv_obj, 220, 16);
    lv_slider_set_range(s_f_sliders.slider_h.lv_obj, s_f_sliders.slider_h.min, s_f_sliders.slider_h.max);
    lv_slider_set_value(s_f_sliders.slider_h.lv_obj, s_f_sliders.slider_h.value, LV_ANIM_OFF);
    lv_obj_add_event_cb(s_f_sliders.slider_h.lv_obj, ui_f_sliders_on_slider_h,
                        LV_EVENT_VALUE_CHANGED, NULL);
    ui_apply_style(s_f_sliders.slider_h.lv_obj, UI_CHILD_SLIDER, &s_f_sliders.slider_h.style);

    /* slider_h_2 (slider) */
    s_f_sliders.slider_h_2.lv_obj = lv_slider_create(s_f_sliders.lv_screen);
    lv_obj_set_pos(s_f_sliders.slider_h_2.lv_obj, 20, 80);
    lv_obj_set_size(s_f_sliders.slider_h_2.lv_obj, 220, 16);
    lv_slider_set_range(s_f_sliders.slider_h_2.lv_obj, s_f_sliders.slider_h_2.min, s_f_sliders.slider_h_2.max);
    lv_slider_set_value(s_f_sliders.slider_h_2.lv_obj, s_f_sliders.slider_h_2.value, LV_ANIM_OFF);
    lv_obj_add_event_cb(s_f_sliders.slider_h_2.lv_obj, ui_f_sliders_on_slider_h_2,
                        LV_EVENT_VALUE_CHANGED, NULL);
    ui_apply_style(s_f_sliders.slider_h_2.lv_obj, UI_CHILD_SLIDER, &s_f_sliders.slider_h_2.style);

    /* slider_v (slider) */
    s_f_sliders.slider_v.lv_obj = lv_slider_create(s_f_sliders.lv_screen);
    lv_obj_set_pos(s_f_sliders.slider_v.lv_obj, 270, 20);
    lv_obj_set_size(s_f_sliders.slider_v.lv_obj, 16, 200);
    lv_slider_set_range(s_f_sliders.slider_v.lv_obj, s_f_sliders.slider_v.min, s_f_sliders.slider_v.max);
    lv_slider_set_value(s_f_sliders.slider_v.lv_obj, s_f_sliders.slider_v.value, LV_ANIM_OFF);
    lv_obj_add_event_cb(s_f_sliders.slider_v.lv_obj, ui_f_sliders_on_slider_v,
                        LV_EVENT_VALUE_CHANGED, NULL);
    ui_apply_style(s_f_sliders.slider_v.lv_obj, UI_CHILD_SLIDER, &s_f_sliders.slider_v.style);
}

// ------------------------------
// SCREEN DEINIT (refused for the active screen; values kept)
// ------------------------------
void ui_f_sliders_deinit(void)
{
    if (!s_f_sliders.lv_screen)
        return;
    if (lv_screen_active() == s_f_sliders.lv_screen) {
        UI_LIFECYCLE_WARN("ui_f_sliders_deinit: refused, it is the active screen; load another first");
        return;
    }
    s_f_sliders.slider_h.value = lv_slider_get_value(s_f_sliders.slider_h.lv_obj);
    s_f_sliders.slider_h_2.value = lv_slider_get_value(s_f_sliders.slider_h_2.lv_obj);
    s_f_sliders.slider_v.value = lv_slider_get_value(s_f_sliders.slider_v.lv_obj);
    lv_obj_delete(s_f_sliders.lv_screen);   /* frees every child, callback and animation */
    s_f_sliders.lv_screen = NULL;
    s_f_sliders.slider_h.lv_obj = NULL;
    s_f_sliders.slider_h_2.lv_obj = NULL;
    s_f_sliders.slider_v.lv_obj = NULL;
}
