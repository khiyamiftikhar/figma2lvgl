#include "ui_f_sliders_b.h"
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
    } round_slider;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
        int32_t value;
        int32_t min;
        int32_t max;
    } square_slider;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
        int32_t value;
        int32_t min;
        int32_t max;
    } empty_slider;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
        int32_t value;
        int32_t min;
        int32_t max;
    } tall_slider;
} s_f_sliders_b = {
    .round_slider = {
        .style = {
            .box = { .has_bg = true, .bg = 0xE0E0E0, .has_radius = true, .radius = 6 },
            .parts = { .has_track_opa = true, .track_opa = 255, .has_indic_bg = true, .indic_bg = 0x1E88E5, .has_indic_opa = true, .indic_opa = 255, .has_indic_radius = true, .indic_radius = 6, .has_knob_bg = true, .knob_bg = 0x0D47A1, .has_knob_radius = true, .knob_radius = LV_RADIUS_CIRCLE, .has_knob_pad = true, .knob_pad = { 6, 6, 6, 6 } }
        },
        .value = 30,
        .min   = 0,
        .max   = 100,
    },
    .square_slider = {
        .style = {
            .box = { .has_bg = true, .bg = 0xE0E0E0 },
            .parts = { .has_track_opa = true, .track_opa = 255, .has_indic_bg = true, .indic_bg = 0xE53935, .has_indic_opa = true, .indic_opa = 255, .has_knob_bg = true, .knob_bg = 0xB71C1C, .has_knob_radius = true, .knob_radius = 2, .has_knob_pad = true, .knob_pad = { 4, 4, 4, 4 } }
        },
        .value = 70,
        .min   = 0,
        .max   = 100,
    },
    .empty_slider = {
        .style = {
            .box = { .has_bg = true, .bg = 0xE0E0E0, .has_radius = true, .radius = 6 },
            .parts = { .has_track_opa = true, .track_opa = 255, .has_indic_bg = true, .indic_bg = 0x43A047, .has_indic_opa = true, .indic_opa = 255, .has_indic_radius = true, .indic_radius = 6, .has_knob_bg = true, .knob_bg = 0x1B5E20, .has_knob_radius = true, .knob_radius = LV_RADIUS_CIRCLE, .has_knob_pad = true, .knob_pad = { 6, 6, 6, 6 } }
        },
        .value = 0,
        .min   = 0,
        .max   = 100,
    },
    .tall_slider = {
        .style = {
            .box = { .has_bg = true, .bg = 0xE0E0E0, .has_radius = true, .radius = 6 },
            .parts = { .has_track_opa = true, .track_opa = 255, .has_indic_bg = true, .indic_bg = 0x8E24AA, .has_indic_opa = true, .indic_opa = 255, .has_indic_radius = true, .indic_radius = 6, .has_knob_bg = true, .knob_bg = 0x4A148C, .has_knob_radius = true, .knob_radius = LV_RADIUS_CIRCLE, .has_knob_pad = true, .knob_pad = { 6, 6, 6, 6 } }
        },
        .value = 30,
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
void ui_f_sliders_b_round_slider_set_value(int32_t value)
{
    s_f_sliders_b.round_slider.value = value;
    if (!s_f_sliders_b.round_slider.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_sliders_b_round_slider_set_value: screen not built; value stored");
        return;
    }
    lv_slider_set_value(s_f_sliders_b.round_slider.lv_obj, value, LV_ANIM_OFF);
}

void ui_f_sliders_b_square_slider_set_value(int32_t value)
{
    s_f_sliders_b.square_slider.value = value;
    if (!s_f_sliders_b.square_slider.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_sliders_b_square_slider_set_value: screen not built; value stored");
        return;
    }
    lv_slider_set_value(s_f_sliders_b.square_slider.lv_obj, value, LV_ANIM_OFF);
}

void ui_f_sliders_b_empty_slider_set_value(int32_t value)
{
    s_f_sliders_b.empty_slider.value = value;
    if (!s_f_sliders_b.empty_slider.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_sliders_b_empty_slider_set_value: screen not built; value stored");
        return;
    }
    lv_slider_set_value(s_f_sliders_b.empty_slider.lv_obj, value, LV_ANIM_OFF);
}

void ui_f_sliders_b_tall_slider_set_value(int32_t value)
{
    s_f_sliders_b.tall_slider.value = value;
    if (!s_f_sliders_b.tall_slider.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_sliders_b_tall_slider_set_value: screen not built; value stored");
        return;
    }
    lv_slider_set_value(s_f_sliders_b.tall_slider.lv_obj, value, LV_ANIM_OFF);
}

// ------------------------------
// SCREEN LOAD
// ------------------------------
void ui_f_sliders_b_load(void)
{
    if (!s_f_sliders_b.lv_screen) {
        UI_LIFECYCLE_WARN("ui_f_sliders_b_load: screen not built");
        return;
    }
    lv_scr_load(s_f_sliders_b.lv_screen);
}

// ------------------------------
// SCREEN INIT (builds from the struct's values; no-op if built)
// ------------------------------
void ui_f_sliders_b_init(void)
{
    if (s_f_sliders_b.lv_screen)
        return;
    s_f_sliders_b.lv_screen = lv_obj_create(NULL);
    lv_obj_set_style_bg_color(s_f_sliders_b.lv_screen, lv_color_hex(0xFFFFFF), LV_PART_MAIN);
    lv_obj_set_style_bg_opa(s_f_sliders_b.lv_screen, 255, LV_PART_MAIN);

    /* round_slider (slider) */
    s_f_sliders_b.round_slider.lv_obj = lv_slider_create(s_f_sliders_b.lv_screen);
    lv_obj_set_pos(s_f_sliders_b.round_slider.lv_obj, 20, 20);
    lv_obj_set_size(s_f_sliders_b.round_slider.lv_obj, 200, 12);
    lv_slider_set_range(s_f_sliders_b.round_slider.lv_obj, s_f_sliders_b.round_slider.min, s_f_sliders_b.round_slider.max);
    lv_slider_set_value(s_f_sliders_b.round_slider.lv_obj, s_f_sliders_b.round_slider.value, LV_ANIM_OFF);
    lv_obj_add_event_cb(s_f_sliders_b.round_slider.lv_obj, ui_f_sliders_b_on_round_slider,
                        LV_EVENT_VALUE_CHANGED, NULL);
    ui_apply_style(s_f_sliders_b.round_slider.lv_obj, UI_CHILD_SLIDER, &s_f_sliders_b.round_slider.style);

    /* square_slider (slider) */
    s_f_sliders_b.square_slider.lv_obj = lv_slider_create(s_f_sliders_b.lv_screen);
    lv_obj_set_pos(s_f_sliders_b.square_slider.lv_obj, 20, 70);
    lv_obj_set_size(s_f_sliders_b.square_slider.lv_obj, 200, 12);
    lv_slider_set_range(s_f_sliders_b.square_slider.lv_obj, s_f_sliders_b.square_slider.min, s_f_sliders_b.square_slider.max);
    lv_slider_set_value(s_f_sliders_b.square_slider.lv_obj, s_f_sliders_b.square_slider.value, LV_ANIM_OFF);
    lv_obj_add_event_cb(s_f_sliders_b.square_slider.lv_obj, ui_f_sliders_b_on_square_slider,
                        LV_EVENT_VALUE_CHANGED, NULL);
    ui_apply_style(s_f_sliders_b.square_slider.lv_obj, UI_CHILD_SLIDER, &s_f_sliders_b.square_slider.style);

    /* empty_slider (slider) */
    s_f_sliders_b.empty_slider.lv_obj = lv_slider_create(s_f_sliders_b.lv_screen);
    lv_obj_set_pos(s_f_sliders_b.empty_slider.lv_obj, 20, 120);
    lv_obj_set_size(s_f_sliders_b.empty_slider.lv_obj, 200, 12);
    lv_slider_set_range(s_f_sliders_b.empty_slider.lv_obj, s_f_sliders_b.empty_slider.min, s_f_sliders_b.empty_slider.max);
    lv_slider_set_value(s_f_sliders_b.empty_slider.lv_obj, s_f_sliders_b.empty_slider.value, LV_ANIM_OFF);
    lv_obj_add_event_cb(s_f_sliders_b.empty_slider.lv_obj, ui_f_sliders_b_on_empty_slider,
                        LV_EVENT_VALUE_CHANGED, NULL);
    ui_apply_style(s_f_sliders_b.empty_slider.lv_obj, UI_CHILD_SLIDER, &s_f_sliders_b.empty_slider.style);

    /* tall_slider (slider) */
    s_f_sliders_b.tall_slider.lv_obj = lv_slider_create(s_f_sliders_b.lv_screen);
    lv_obj_set_pos(s_f_sliders_b.tall_slider.lv_obj, 270, 20);
    lv_obj_set_size(s_f_sliders_b.tall_slider.lv_obj, 12, 180);
    lv_slider_set_range(s_f_sliders_b.tall_slider.lv_obj, s_f_sliders_b.tall_slider.min, s_f_sliders_b.tall_slider.max);
    lv_slider_set_value(s_f_sliders_b.tall_slider.lv_obj, s_f_sliders_b.tall_slider.value, LV_ANIM_OFF);
    lv_obj_add_event_cb(s_f_sliders_b.tall_slider.lv_obj, ui_f_sliders_b_on_tall_slider,
                        LV_EVENT_VALUE_CHANGED, NULL);
    ui_apply_style(s_f_sliders_b.tall_slider.lv_obj, UI_CHILD_SLIDER, &s_f_sliders_b.tall_slider.style);
}

// ------------------------------
// SCREEN DEINIT (refused for the active screen; values kept)
// ------------------------------
void ui_f_sliders_b_deinit(void)
{
    if (!s_f_sliders_b.lv_screen)
        return;
    if (lv_screen_active() == s_f_sliders_b.lv_screen) {
        UI_LIFECYCLE_WARN("ui_f_sliders_b_deinit: refused, it is the active screen; load another first");
        return;
    }
    s_f_sliders_b.round_slider.value = lv_slider_get_value(s_f_sliders_b.round_slider.lv_obj);
    s_f_sliders_b.square_slider.value = lv_slider_get_value(s_f_sliders_b.square_slider.lv_obj);
    s_f_sliders_b.empty_slider.value = lv_slider_get_value(s_f_sliders_b.empty_slider.lv_obj);
    s_f_sliders_b.tall_slider.value = lv_slider_get_value(s_f_sliders_b.tall_slider.lv_obj);
    lv_obj_delete(s_f_sliders_b.lv_screen);   /* frees every child, callback and animation */
    s_f_sliders_b.lv_screen = NULL;
    s_f_sliders_b.round_slider.lv_obj = NULL;
    s_f_sliders_b.square_slider.lv_obj = NULL;
    s_f_sliders_b.empty_slider.lv_obj = NULL;
    s_f_sliders_b.tall_slider.lv_obj = NULL;
}
