#include "ui_f_bars_a.h"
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
            int32_t value;
            int32_t min;
            int32_t max;
        } level_bar;
        struct {
            lv_obj_t   *lv_obj;
            ui_style_t  style;
            int32_t value;
            int32_t min;
            int32_t max;
        } dull_bar;
        struct {
            lv_obj_t   *lv_obj;
            ui_style_t  style;
            int32_t value;
            int32_t min;
            int32_t max;
        } offset_bar;
        struct {
            lv_obj_t   *lv_obj;
            ui_style_t  style;
            int32_t value;
            int32_t min;
            int32_t max;
        } neg_bar;
        struct {
            lv_obj_t   *lv_obj;
            ui_style_t  style;
            int32_t value;
            int32_t min;
            int32_t max;
        } rev_bar;
        struct {
            lv_obj_t   *lv_obj;
            ui_style_t  style;
            int32_t value;
            int32_t min;
            int32_t max;
        } slider_a;
        struct {
            lv_obj_t   *lv_obj;
            ui_style_t  style;
            int32_t value;
            int32_t min;
            int32_t max;
        } slider_av;
    } panel_light;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
        struct {
            lv_obj_t   *lv_obj;
            ui_style_t  style;
            int32_t value;
            int32_t min;
            int32_t max;
        } level_bar;
        struct {
            lv_obj_t   *lv_obj;
            ui_style_t  style;
            int32_t value;
            int32_t min;
            int32_t max;
        } dull_bar;
        struct {
            lv_obj_t   *lv_obj;
            ui_style_t  style;
            int32_t value;
            int32_t min;
            int32_t max;
        } offset_bar;
        struct {
            lv_obj_t   *lv_obj;
            ui_style_t  style;
            int32_t value;
            int32_t min;
            int32_t max;
        } neg_bar;
        struct {
            lv_obj_t   *lv_obj;
            ui_style_t  style;
            int32_t value;
            int32_t min;
            int32_t max;
        } rev_bar;
        struct {
            lv_obj_t   *lv_obj;
            ui_style_t  style;
            int32_t value;
            int32_t min;
            int32_t max;
        } slider_a;
        struct {
            lv_obj_t   *lv_obj;
            ui_style_t  style;
            int32_t value;
            int32_t min;
            int32_t max;
        } slider_av;
    } panel_dark;
} s_f_bars_a = {
    .panel_light = {
        .style = {
            .box = { .has_bg = true, .bg = 0xFFFFFF }
        },
        .level_bar = {
            .style = {
                .box = { .has_bg = true, .bg = 0xE53935 },
                .parts = { .has_track_opa = true, .track_opa = 64, .has_indic_bg = true, .indic_bg = 0xE53935, .has_indic_opa = true, .indic_opa = 255 }
            },
            .value = 0,
            .min   = 0,
            .max   = 100,
        },
        .dull_bar = {
            .style = {
                .box = { .has_bg = true, .bg = 0x8D8D8D },
                .parts = { .has_track_opa = true, .track_opa = 64, .has_indic_bg = true, .indic_bg = 0x8D8D8D, .has_indic_opa = true, .indic_opa = 255 }
            },
            .value = 0,
            .min   = 0,
            .max   = 100,
        },
        .offset_bar = {
            .style = {
                .box = { .has_bg = true, .bg = 0x1E88E5 },
                .parts = { .has_track_opa = true, .track_opa = 64, .has_indic_bg = true, .indic_bg = 0x1E88E5, .has_indic_opa = true, .indic_opa = 255 }
            },
            .value = 20,
            .min   = 20,
            .max   = 80,
        },
        .neg_bar = {
            .style = {
                .box = { .has_bg = true, .bg = 0x43A047 },
                .parts = { .has_track_opa = true, .track_opa = 64, .has_indic_bg = true, .indic_bg = 0x43A047, .has_indic_opa = true, .indic_opa = 255 }
            },
            .value = -50,
            .min   = -50,
            .max   = 50,
        },
        .rev_bar = {
            .style = {
                .box = { .has_bg = true, .bg = 0xFB8C00, .has_radius = true, .radius = 7 },
                .parts = { .has_track_opa = true, .track_opa = 64, .has_indic_bg = true, .indic_bg = 0xFB8C00, .has_indic_opa = true, .indic_opa = 255, .has_indic_radius = true, .indic_radius = 7 }
            },
            .value = 100,
            .min   = 100,
            .max   = 0,
        },
        .slider_a = {
            .style = {
                .box = { .has_bg = true, .bg = 0x8E24AA },
                .parts = { .has_track_opa = true, .track_opa = 64, .has_indic_bg = true, .indic_bg = 0x8E24AA, .has_indic_opa = true, .indic_opa = 255, .has_knob_bg = true, .knob_bg = 0x8E24AA, .has_knob_radius = true, .knob_radius = LV_RADIUS_CIRCLE, .has_knob_pad = true, .knob_pad = { 0, 0, 0, 0 } }
            },
            .value = 0,
            .min   = 0,
            .max   = 100,
        },
        .slider_av = {
            .style = {
                .box = { .has_bg = true, .bg = 0x00897B, .has_radius = true, .radius = 8 },
                .parts = { .has_track_opa = true, .track_opa = 64, .has_indic_bg = true, .indic_bg = 0x00897B, .has_indic_opa = true, .indic_opa = 255, .has_indic_radius = true, .indic_radius = 8, .has_knob_bg = true, .knob_bg = 0x00897B, .has_knob_radius = true, .knob_radius = LV_RADIUS_CIRCLE, .has_knob_pad = true, .knob_pad = { 0, 0, 0, 0 } }
            },
            .value = 0,
            .min   = 0,
            .max   = 100,
        },
    },
    .panel_dark = {
        .style = {
            .box = { .has_bg = true, .bg = 0x212121 }
        },
        .level_bar = {
            .style = {
                .box = { .has_bg = true, .bg = 0xE53935 },
                .parts = { .has_track_opa = true, .track_opa = 64, .has_indic_bg = true, .indic_bg = 0xE53935, .has_indic_opa = true, .indic_opa = 255 }
            },
            .value = 0,
            .min   = 0,
            .max   = 100,
        },
        .dull_bar = {
            .style = {
                .box = { .has_bg = true, .bg = 0x8D8D8D },
                .parts = { .has_track_opa = true, .track_opa = 64, .has_indic_bg = true, .indic_bg = 0x8D8D8D, .has_indic_opa = true, .indic_opa = 255 }
            },
            .value = 0,
            .min   = 0,
            .max   = 100,
        },
        .offset_bar = {
            .style = {
                .box = { .has_bg = true, .bg = 0x1E88E5 },
                .parts = { .has_track_opa = true, .track_opa = 64, .has_indic_bg = true, .indic_bg = 0x1E88E5, .has_indic_opa = true, .indic_opa = 255 }
            },
            .value = 20,
            .min   = 20,
            .max   = 80,
        },
        .neg_bar = {
            .style = {
                .box = { .has_bg = true, .bg = 0x43A047 },
                .parts = { .has_track_opa = true, .track_opa = 64, .has_indic_bg = true, .indic_bg = 0x43A047, .has_indic_opa = true, .indic_opa = 255 }
            },
            .value = -50,
            .min   = -50,
            .max   = 50,
        },
        .rev_bar = {
            .style = {
                .box = { .has_bg = true, .bg = 0xFB8C00, .has_radius = true, .radius = 7 },
                .parts = { .has_track_opa = true, .track_opa = 64, .has_indic_bg = true, .indic_bg = 0xFB8C00, .has_indic_opa = true, .indic_opa = 255, .has_indic_radius = true, .indic_radius = 7 }
            },
            .value = 100,
            .min   = 100,
            .max   = 0,
        },
        .slider_a = {
            .style = {
                .box = { .has_bg = true, .bg = 0x8E24AA },
                .parts = { .has_track_opa = true, .track_opa = 64, .has_indic_bg = true, .indic_bg = 0x8E24AA, .has_indic_opa = true, .indic_opa = 255, .has_knob_bg = true, .knob_bg = 0x8E24AA, .has_knob_radius = true, .knob_radius = LV_RADIUS_CIRCLE, .has_knob_pad = true, .knob_pad = { 0, 0, 0, 0 } }
            },
            .value = 0,
            .min   = 0,
            .max   = 100,
        },
        .slider_av = {
            .style = {
                .box = { .has_bg = true, .bg = 0x00897B, .has_radius = true, .radius = 8 },
                .parts = { .has_track_opa = true, .track_opa = 64, .has_indic_bg = true, .indic_bg = 0x00897B, .has_indic_opa = true, .indic_opa = 255, .has_indic_radius = true, .indic_radius = 8, .has_knob_bg = true, .knob_bg = 0x00897B, .has_knob_radius = true, .knob_radius = LV_RADIUS_CIRCLE, .has_knob_pad = true, .knob_pad = { 0, 0, 0, 0 } }
            },
            .value = 0,
            .min   = 0,
            .max   = 100,
        },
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
void ui_f_bars_a_panel_light_level_bar_set_value(int value, uint32_t duration_ms)
{
    s_f_bars_a.panel_light.level_bar.value = value;   /* the target: what a rebuild shows */
    if (!s_f_bars_a.panel_light.level_bar.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_bars_a_panel_light_level_bar_set_value: screen not built; value stored");
        return;
    }
    if (duration_ms == 0) {
        lv_bar_set_value(s_f_bars_a.panel_light.level_bar.lv_obj, value, LV_ANIM_OFF);
        return;
    }
    lv_anim_t anim;
    lv_anim_init(&anim);
    lv_anim_set_var(&anim, s_f_bars_a.panel_light.level_bar.lv_obj);
    lv_anim_set_exec_cb(&anim, bar_anim_exec_cb);
    lv_anim_set_values(&anim, lv_bar_get_value(s_f_bars_a.panel_light.level_bar.lv_obj), value);
    lv_anim_set_time(&anim, duration_ms);
    lv_anim_start(&anim);
}

void ui_f_bars_a_panel_light_dull_bar_set_value(int value, uint32_t duration_ms)
{
    s_f_bars_a.panel_light.dull_bar.value = value;   /* the target: what a rebuild shows */
    if (!s_f_bars_a.panel_light.dull_bar.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_bars_a_panel_light_dull_bar_set_value: screen not built; value stored");
        return;
    }
    if (duration_ms == 0) {
        lv_bar_set_value(s_f_bars_a.panel_light.dull_bar.lv_obj, value, LV_ANIM_OFF);
        return;
    }
    lv_anim_t anim;
    lv_anim_init(&anim);
    lv_anim_set_var(&anim, s_f_bars_a.panel_light.dull_bar.lv_obj);
    lv_anim_set_exec_cb(&anim, bar_anim_exec_cb);
    lv_anim_set_values(&anim, lv_bar_get_value(s_f_bars_a.panel_light.dull_bar.lv_obj), value);
    lv_anim_set_time(&anim, duration_ms);
    lv_anim_start(&anim);
}

void ui_f_bars_a_panel_light_offset_bar_set_value(int value, uint32_t duration_ms)
{
    s_f_bars_a.panel_light.offset_bar.value = value;   /* the target: what a rebuild shows */
    if (!s_f_bars_a.panel_light.offset_bar.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_bars_a_panel_light_offset_bar_set_value: screen not built; value stored");
        return;
    }
    if (duration_ms == 0) {
        lv_bar_set_value(s_f_bars_a.panel_light.offset_bar.lv_obj, value, LV_ANIM_OFF);
        return;
    }
    lv_anim_t anim;
    lv_anim_init(&anim);
    lv_anim_set_var(&anim, s_f_bars_a.panel_light.offset_bar.lv_obj);
    lv_anim_set_exec_cb(&anim, bar_anim_exec_cb);
    lv_anim_set_values(&anim, lv_bar_get_value(s_f_bars_a.panel_light.offset_bar.lv_obj), value);
    lv_anim_set_time(&anim, duration_ms);
    lv_anim_start(&anim);
}

void ui_f_bars_a_panel_light_neg_bar_set_value(int value, uint32_t duration_ms)
{
    s_f_bars_a.panel_light.neg_bar.value = value;   /* the target: what a rebuild shows */
    if (!s_f_bars_a.panel_light.neg_bar.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_bars_a_panel_light_neg_bar_set_value: screen not built; value stored");
        return;
    }
    if (duration_ms == 0) {
        lv_bar_set_value(s_f_bars_a.panel_light.neg_bar.lv_obj, value, LV_ANIM_OFF);
        return;
    }
    lv_anim_t anim;
    lv_anim_init(&anim);
    lv_anim_set_var(&anim, s_f_bars_a.panel_light.neg_bar.lv_obj);
    lv_anim_set_exec_cb(&anim, bar_anim_exec_cb);
    lv_anim_set_values(&anim, lv_bar_get_value(s_f_bars_a.panel_light.neg_bar.lv_obj), value);
    lv_anim_set_time(&anim, duration_ms);
    lv_anim_start(&anim);
}

void ui_f_bars_a_panel_light_rev_bar_set_value(int value, uint32_t duration_ms)
{
    s_f_bars_a.panel_light.rev_bar.value = value;   /* the target: what a rebuild shows */
    if (!s_f_bars_a.panel_light.rev_bar.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_bars_a_panel_light_rev_bar_set_value: screen not built; value stored");
        return;
    }
    if (duration_ms == 0) {
        lv_bar_set_value(s_f_bars_a.panel_light.rev_bar.lv_obj, value, LV_ANIM_OFF);
        return;
    }
    lv_anim_t anim;
    lv_anim_init(&anim);
    lv_anim_set_var(&anim, s_f_bars_a.panel_light.rev_bar.lv_obj);
    lv_anim_set_exec_cb(&anim, bar_anim_exec_cb);
    lv_anim_set_values(&anim, lv_bar_get_value(s_f_bars_a.panel_light.rev_bar.lv_obj), value);
    lv_anim_set_time(&anim, duration_ms);
    lv_anim_start(&anim);
}

void ui_f_bars_a_panel_light_slider_a_set_value(int32_t value)
{
    s_f_bars_a.panel_light.slider_a.value = value;
    if (!s_f_bars_a.panel_light.slider_a.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_bars_a_panel_light_slider_a_set_value: screen not built; value stored");
        return;
    }
    lv_slider_set_value(s_f_bars_a.panel_light.slider_a.lv_obj, value, LV_ANIM_OFF);
}

void ui_f_bars_a_panel_light_slider_av_set_value(int32_t value)
{
    s_f_bars_a.panel_light.slider_av.value = value;
    if (!s_f_bars_a.panel_light.slider_av.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_bars_a_panel_light_slider_av_set_value: screen not built; value stored");
        return;
    }
    lv_slider_set_value(s_f_bars_a.panel_light.slider_av.lv_obj, value, LV_ANIM_OFF);
}

void ui_f_bars_a_panel_dark_level_bar_set_value(int value, uint32_t duration_ms)
{
    s_f_bars_a.panel_dark.level_bar.value = value;   /* the target: what a rebuild shows */
    if (!s_f_bars_a.panel_dark.level_bar.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_bars_a_panel_dark_level_bar_set_value: screen not built; value stored");
        return;
    }
    if (duration_ms == 0) {
        lv_bar_set_value(s_f_bars_a.panel_dark.level_bar.lv_obj, value, LV_ANIM_OFF);
        return;
    }
    lv_anim_t anim;
    lv_anim_init(&anim);
    lv_anim_set_var(&anim, s_f_bars_a.panel_dark.level_bar.lv_obj);
    lv_anim_set_exec_cb(&anim, bar_anim_exec_cb);
    lv_anim_set_values(&anim, lv_bar_get_value(s_f_bars_a.panel_dark.level_bar.lv_obj), value);
    lv_anim_set_time(&anim, duration_ms);
    lv_anim_start(&anim);
}

void ui_f_bars_a_panel_dark_dull_bar_set_value(int value, uint32_t duration_ms)
{
    s_f_bars_a.panel_dark.dull_bar.value = value;   /* the target: what a rebuild shows */
    if (!s_f_bars_a.panel_dark.dull_bar.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_bars_a_panel_dark_dull_bar_set_value: screen not built; value stored");
        return;
    }
    if (duration_ms == 0) {
        lv_bar_set_value(s_f_bars_a.panel_dark.dull_bar.lv_obj, value, LV_ANIM_OFF);
        return;
    }
    lv_anim_t anim;
    lv_anim_init(&anim);
    lv_anim_set_var(&anim, s_f_bars_a.panel_dark.dull_bar.lv_obj);
    lv_anim_set_exec_cb(&anim, bar_anim_exec_cb);
    lv_anim_set_values(&anim, lv_bar_get_value(s_f_bars_a.panel_dark.dull_bar.lv_obj), value);
    lv_anim_set_time(&anim, duration_ms);
    lv_anim_start(&anim);
}

void ui_f_bars_a_panel_dark_offset_bar_set_value(int value, uint32_t duration_ms)
{
    s_f_bars_a.panel_dark.offset_bar.value = value;   /* the target: what a rebuild shows */
    if (!s_f_bars_a.panel_dark.offset_bar.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_bars_a_panel_dark_offset_bar_set_value: screen not built; value stored");
        return;
    }
    if (duration_ms == 0) {
        lv_bar_set_value(s_f_bars_a.panel_dark.offset_bar.lv_obj, value, LV_ANIM_OFF);
        return;
    }
    lv_anim_t anim;
    lv_anim_init(&anim);
    lv_anim_set_var(&anim, s_f_bars_a.panel_dark.offset_bar.lv_obj);
    lv_anim_set_exec_cb(&anim, bar_anim_exec_cb);
    lv_anim_set_values(&anim, lv_bar_get_value(s_f_bars_a.panel_dark.offset_bar.lv_obj), value);
    lv_anim_set_time(&anim, duration_ms);
    lv_anim_start(&anim);
}

void ui_f_bars_a_panel_dark_neg_bar_set_value(int value, uint32_t duration_ms)
{
    s_f_bars_a.panel_dark.neg_bar.value = value;   /* the target: what a rebuild shows */
    if (!s_f_bars_a.panel_dark.neg_bar.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_bars_a_panel_dark_neg_bar_set_value: screen not built; value stored");
        return;
    }
    if (duration_ms == 0) {
        lv_bar_set_value(s_f_bars_a.panel_dark.neg_bar.lv_obj, value, LV_ANIM_OFF);
        return;
    }
    lv_anim_t anim;
    lv_anim_init(&anim);
    lv_anim_set_var(&anim, s_f_bars_a.panel_dark.neg_bar.lv_obj);
    lv_anim_set_exec_cb(&anim, bar_anim_exec_cb);
    lv_anim_set_values(&anim, lv_bar_get_value(s_f_bars_a.panel_dark.neg_bar.lv_obj), value);
    lv_anim_set_time(&anim, duration_ms);
    lv_anim_start(&anim);
}

void ui_f_bars_a_panel_dark_rev_bar_set_value(int value, uint32_t duration_ms)
{
    s_f_bars_a.panel_dark.rev_bar.value = value;   /* the target: what a rebuild shows */
    if (!s_f_bars_a.panel_dark.rev_bar.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_bars_a_panel_dark_rev_bar_set_value: screen not built; value stored");
        return;
    }
    if (duration_ms == 0) {
        lv_bar_set_value(s_f_bars_a.panel_dark.rev_bar.lv_obj, value, LV_ANIM_OFF);
        return;
    }
    lv_anim_t anim;
    lv_anim_init(&anim);
    lv_anim_set_var(&anim, s_f_bars_a.panel_dark.rev_bar.lv_obj);
    lv_anim_set_exec_cb(&anim, bar_anim_exec_cb);
    lv_anim_set_values(&anim, lv_bar_get_value(s_f_bars_a.panel_dark.rev_bar.lv_obj), value);
    lv_anim_set_time(&anim, duration_ms);
    lv_anim_start(&anim);
}

void ui_f_bars_a_panel_dark_slider_a_set_value(int32_t value)
{
    s_f_bars_a.panel_dark.slider_a.value = value;
    if (!s_f_bars_a.panel_dark.slider_a.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_bars_a_panel_dark_slider_a_set_value: screen not built; value stored");
        return;
    }
    lv_slider_set_value(s_f_bars_a.panel_dark.slider_a.lv_obj, value, LV_ANIM_OFF);
}

void ui_f_bars_a_panel_dark_slider_av_set_value(int32_t value)
{
    s_f_bars_a.panel_dark.slider_av.value = value;
    if (!s_f_bars_a.panel_dark.slider_av.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_bars_a_panel_dark_slider_av_set_value: screen not built; value stored");
        return;
    }
    lv_slider_set_value(s_f_bars_a.panel_dark.slider_av.lv_obj, value, LV_ANIM_OFF);
}

// ------------------------------
// SCREEN LOAD
// ------------------------------
void ui_f_bars_a_load(void)
{
    if (!s_f_bars_a.lv_screen) {
        UI_LIFECYCLE_WARN("ui_f_bars_a_load: screen not built");
        return;
    }
    lv_scr_load(s_f_bars_a.lv_screen);
}

// ------------------------------
// SCREEN INIT (builds from the struct's values; no-op if built)
// ------------------------------
void ui_f_bars_a_init(void)
{
    if (s_f_bars_a.lv_screen)
        return;
    s_f_bars_a.lv_screen = lv_obj_create(NULL);
    lv_obj_set_style_bg_color(s_f_bars_a.lv_screen, lv_color_hex(0xFFFFFF), LV_PART_MAIN);
    lv_obj_set_style_bg_opa(s_f_bars_a.lv_screen, 255, LV_PART_MAIN);

    /* panel_light (panel) */
    s_f_bars_a.panel_light.lv_obj = lv_obj_create(s_f_bars_a.lv_screen);
    lv_obj_remove_style_all(s_f_bars_a.panel_light.lv_obj);
    lv_obj_set_pos(s_f_bars_a.panel_light.lv_obj, 0, 0);
    lv_obj_set_size(s_f_bars_a.panel_light.lv_obj, 160, 240);
    lv_obj_clear_flag(s_f_bars_a.panel_light.lv_obj, LV_OBJ_FLAG_CLICKABLE);
    lv_obj_set_scrollbar_mode(s_f_bars_a.panel_light.lv_obj, LV_SCROLLBAR_MODE_OFF);
    lv_obj_add_flag(s_f_bars_a.panel_light.lv_obj, LV_OBJ_FLAG_OVERFLOW_VISIBLE);
    lv_obj_set_style_bg_opa(s_f_bars_a.panel_light.lv_obj, LV_OPA_COVER, LV_PART_MAIN);
    ui_apply_style(s_f_bars_a.panel_light.lv_obj, UI_CHILD_PANEL, &s_f_bars_a.panel_light.style);

    /* panel_dark (panel) */
    s_f_bars_a.panel_dark.lv_obj = lv_obj_create(s_f_bars_a.lv_screen);
    lv_obj_remove_style_all(s_f_bars_a.panel_dark.lv_obj);
    lv_obj_set_pos(s_f_bars_a.panel_dark.lv_obj, 160, 0);
    lv_obj_set_size(s_f_bars_a.panel_dark.lv_obj, 160, 240);
    lv_obj_clear_flag(s_f_bars_a.panel_dark.lv_obj, LV_OBJ_FLAG_CLICKABLE);
    lv_obj_set_scrollbar_mode(s_f_bars_a.panel_dark.lv_obj, LV_SCROLLBAR_MODE_OFF);
    lv_obj_add_flag(s_f_bars_a.panel_dark.lv_obj, LV_OBJ_FLAG_OVERFLOW_VISIBLE);
    lv_obj_set_style_bg_opa(s_f_bars_a.panel_dark.lv_obj, LV_OPA_COVER, LV_PART_MAIN);
    ui_apply_style(s_f_bars_a.panel_dark.lv_obj, UI_CHILD_PANEL, &s_f_bars_a.panel_dark.style);

    /* level_bar (bar) */
    s_f_bars_a.panel_light.level_bar.lv_obj = lv_bar_create(s_f_bars_a.panel_light.lv_obj);
    lv_obj_set_pos(s_f_bars_a.panel_light.level_bar.lv_obj, 10, 10);
    lv_obj_set_size(s_f_bars_a.panel_light.level_bar.lv_obj, 140, 14);
    lv_bar_set_range(s_f_bars_a.panel_light.level_bar.lv_obj, s_f_bars_a.panel_light.level_bar.min, s_f_bars_a.panel_light.level_bar.max);
    lv_bar_set_value(s_f_bars_a.panel_light.level_bar.lv_obj, s_f_bars_a.panel_light.level_bar.value, LV_ANIM_OFF);
    ui_apply_style(s_f_bars_a.panel_light.level_bar.lv_obj, UI_CHILD_BAR, &s_f_bars_a.panel_light.level_bar.style);

    /* dull_bar (bar) */
    s_f_bars_a.panel_light.dull_bar.lv_obj = lv_bar_create(s_f_bars_a.panel_light.lv_obj);
    lv_obj_set_pos(s_f_bars_a.panel_light.dull_bar.lv_obj, 10, 34);
    lv_obj_set_size(s_f_bars_a.panel_light.dull_bar.lv_obj, 140, 14);
    lv_bar_set_range(s_f_bars_a.panel_light.dull_bar.lv_obj, s_f_bars_a.panel_light.dull_bar.min, s_f_bars_a.panel_light.dull_bar.max);
    lv_bar_set_value(s_f_bars_a.panel_light.dull_bar.lv_obj, s_f_bars_a.panel_light.dull_bar.value, LV_ANIM_OFF);
    ui_apply_style(s_f_bars_a.panel_light.dull_bar.lv_obj, UI_CHILD_BAR, &s_f_bars_a.panel_light.dull_bar.style);

    /* offset_bar (bar) */
    s_f_bars_a.panel_light.offset_bar.lv_obj = lv_bar_create(s_f_bars_a.panel_light.lv_obj);
    lv_obj_set_pos(s_f_bars_a.panel_light.offset_bar.lv_obj, 10, 58);
    lv_obj_set_size(s_f_bars_a.panel_light.offset_bar.lv_obj, 140, 14);
    lv_bar_set_range(s_f_bars_a.panel_light.offset_bar.lv_obj, s_f_bars_a.panel_light.offset_bar.min, s_f_bars_a.panel_light.offset_bar.max);
    lv_bar_set_value(s_f_bars_a.panel_light.offset_bar.lv_obj, s_f_bars_a.panel_light.offset_bar.value, LV_ANIM_OFF);
    ui_apply_style(s_f_bars_a.panel_light.offset_bar.lv_obj, UI_CHILD_BAR, &s_f_bars_a.panel_light.offset_bar.style);

    /* neg_bar (bar) */
    s_f_bars_a.panel_light.neg_bar.lv_obj = lv_bar_create(s_f_bars_a.panel_light.lv_obj);
    lv_obj_set_pos(s_f_bars_a.panel_light.neg_bar.lv_obj, 10, 82);
    lv_obj_set_size(s_f_bars_a.panel_light.neg_bar.lv_obj, 140, 14);
    lv_bar_set_range(s_f_bars_a.panel_light.neg_bar.lv_obj, s_f_bars_a.panel_light.neg_bar.min, s_f_bars_a.panel_light.neg_bar.max);
    lv_bar_set_value(s_f_bars_a.panel_light.neg_bar.lv_obj, s_f_bars_a.panel_light.neg_bar.value, LV_ANIM_OFF);
    ui_apply_style(s_f_bars_a.panel_light.neg_bar.lv_obj, UI_CHILD_BAR, &s_f_bars_a.panel_light.neg_bar.style);

    /* rev_bar (bar) */
    s_f_bars_a.panel_light.rev_bar.lv_obj = lv_bar_create(s_f_bars_a.panel_light.lv_obj);
    lv_obj_set_pos(s_f_bars_a.panel_light.rev_bar.lv_obj, 10, 106);
    lv_obj_set_size(s_f_bars_a.panel_light.rev_bar.lv_obj, 140, 14);
    lv_bar_set_range(s_f_bars_a.panel_light.rev_bar.lv_obj, s_f_bars_a.panel_light.rev_bar.min, s_f_bars_a.panel_light.rev_bar.max);
    lv_bar_set_value(s_f_bars_a.panel_light.rev_bar.lv_obj, s_f_bars_a.panel_light.rev_bar.value, LV_ANIM_OFF);
    ui_apply_style(s_f_bars_a.panel_light.rev_bar.lv_obj, UI_CHILD_BAR, &s_f_bars_a.panel_light.rev_bar.style);

    /* slider_a (slider) */
    s_f_bars_a.panel_light.slider_a.lv_obj = lv_slider_create(s_f_bars_a.panel_light.lv_obj);
    lv_obj_set_pos(s_f_bars_a.panel_light.slider_a.lv_obj, 10, 134);
    lv_obj_set_size(s_f_bars_a.panel_light.slider_a.lv_obj, 140, 16);
    lv_slider_set_range(s_f_bars_a.panel_light.slider_a.lv_obj, s_f_bars_a.panel_light.slider_a.min, s_f_bars_a.panel_light.slider_a.max);
    lv_slider_set_value(s_f_bars_a.panel_light.slider_a.lv_obj, s_f_bars_a.panel_light.slider_a.value, LV_ANIM_OFF);
    lv_obj_add_event_cb(s_f_bars_a.panel_light.slider_a.lv_obj, ui_f_bars_a_on_panel_light_slider_a,
                        LV_EVENT_VALUE_CHANGED, NULL);
    ui_apply_style(s_f_bars_a.panel_light.slider_a.lv_obj, UI_CHILD_SLIDER, &s_f_bars_a.panel_light.slider_a.style);

    /* slider_av (slider) */
    s_f_bars_a.panel_light.slider_av.lv_obj = lv_slider_create(s_f_bars_a.panel_light.lv_obj);
    lv_obj_set_pos(s_f_bars_a.panel_light.slider_av.lv_obj, 130, 160);
    lv_obj_set_size(s_f_bars_a.panel_light.slider_av.lv_obj, 16, 70);
    lv_slider_set_range(s_f_bars_a.panel_light.slider_av.lv_obj, s_f_bars_a.panel_light.slider_av.min, s_f_bars_a.panel_light.slider_av.max);
    lv_slider_set_value(s_f_bars_a.panel_light.slider_av.lv_obj, s_f_bars_a.panel_light.slider_av.value, LV_ANIM_OFF);
    lv_obj_add_event_cb(s_f_bars_a.panel_light.slider_av.lv_obj, ui_f_bars_a_on_panel_light_slider_av,
                        LV_EVENT_VALUE_CHANGED, NULL);
    ui_apply_style(s_f_bars_a.panel_light.slider_av.lv_obj, UI_CHILD_SLIDER, &s_f_bars_a.panel_light.slider_av.style);

    /* level_bar (bar) */
    s_f_bars_a.panel_dark.level_bar.lv_obj = lv_bar_create(s_f_bars_a.panel_dark.lv_obj);
    lv_obj_set_pos(s_f_bars_a.panel_dark.level_bar.lv_obj, 10, 10);
    lv_obj_set_size(s_f_bars_a.panel_dark.level_bar.lv_obj, 140, 14);
    lv_bar_set_range(s_f_bars_a.panel_dark.level_bar.lv_obj, s_f_bars_a.panel_dark.level_bar.min, s_f_bars_a.panel_dark.level_bar.max);
    lv_bar_set_value(s_f_bars_a.panel_dark.level_bar.lv_obj, s_f_bars_a.panel_dark.level_bar.value, LV_ANIM_OFF);
    ui_apply_style(s_f_bars_a.panel_dark.level_bar.lv_obj, UI_CHILD_BAR, &s_f_bars_a.panel_dark.level_bar.style);

    /* dull_bar (bar) */
    s_f_bars_a.panel_dark.dull_bar.lv_obj = lv_bar_create(s_f_bars_a.panel_dark.lv_obj);
    lv_obj_set_pos(s_f_bars_a.panel_dark.dull_bar.lv_obj, 10, 34);
    lv_obj_set_size(s_f_bars_a.panel_dark.dull_bar.lv_obj, 140, 14);
    lv_bar_set_range(s_f_bars_a.panel_dark.dull_bar.lv_obj, s_f_bars_a.panel_dark.dull_bar.min, s_f_bars_a.panel_dark.dull_bar.max);
    lv_bar_set_value(s_f_bars_a.panel_dark.dull_bar.lv_obj, s_f_bars_a.panel_dark.dull_bar.value, LV_ANIM_OFF);
    ui_apply_style(s_f_bars_a.panel_dark.dull_bar.lv_obj, UI_CHILD_BAR, &s_f_bars_a.panel_dark.dull_bar.style);

    /* offset_bar (bar) */
    s_f_bars_a.panel_dark.offset_bar.lv_obj = lv_bar_create(s_f_bars_a.panel_dark.lv_obj);
    lv_obj_set_pos(s_f_bars_a.panel_dark.offset_bar.lv_obj, 10, 58);
    lv_obj_set_size(s_f_bars_a.panel_dark.offset_bar.lv_obj, 140, 14);
    lv_bar_set_range(s_f_bars_a.panel_dark.offset_bar.lv_obj, s_f_bars_a.panel_dark.offset_bar.min, s_f_bars_a.panel_dark.offset_bar.max);
    lv_bar_set_value(s_f_bars_a.panel_dark.offset_bar.lv_obj, s_f_bars_a.panel_dark.offset_bar.value, LV_ANIM_OFF);
    ui_apply_style(s_f_bars_a.panel_dark.offset_bar.lv_obj, UI_CHILD_BAR, &s_f_bars_a.panel_dark.offset_bar.style);

    /* neg_bar (bar) */
    s_f_bars_a.panel_dark.neg_bar.lv_obj = lv_bar_create(s_f_bars_a.panel_dark.lv_obj);
    lv_obj_set_pos(s_f_bars_a.panel_dark.neg_bar.lv_obj, 10, 82);
    lv_obj_set_size(s_f_bars_a.panel_dark.neg_bar.lv_obj, 140, 14);
    lv_bar_set_range(s_f_bars_a.panel_dark.neg_bar.lv_obj, s_f_bars_a.panel_dark.neg_bar.min, s_f_bars_a.panel_dark.neg_bar.max);
    lv_bar_set_value(s_f_bars_a.panel_dark.neg_bar.lv_obj, s_f_bars_a.panel_dark.neg_bar.value, LV_ANIM_OFF);
    ui_apply_style(s_f_bars_a.panel_dark.neg_bar.lv_obj, UI_CHILD_BAR, &s_f_bars_a.panel_dark.neg_bar.style);

    /* rev_bar (bar) */
    s_f_bars_a.panel_dark.rev_bar.lv_obj = lv_bar_create(s_f_bars_a.panel_dark.lv_obj);
    lv_obj_set_pos(s_f_bars_a.panel_dark.rev_bar.lv_obj, 10, 106);
    lv_obj_set_size(s_f_bars_a.panel_dark.rev_bar.lv_obj, 140, 14);
    lv_bar_set_range(s_f_bars_a.panel_dark.rev_bar.lv_obj, s_f_bars_a.panel_dark.rev_bar.min, s_f_bars_a.panel_dark.rev_bar.max);
    lv_bar_set_value(s_f_bars_a.panel_dark.rev_bar.lv_obj, s_f_bars_a.panel_dark.rev_bar.value, LV_ANIM_OFF);
    ui_apply_style(s_f_bars_a.panel_dark.rev_bar.lv_obj, UI_CHILD_BAR, &s_f_bars_a.panel_dark.rev_bar.style);

    /* slider_a (slider) */
    s_f_bars_a.panel_dark.slider_a.lv_obj = lv_slider_create(s_f_bars_a.panel_dark.lv_obj);
    lv_obj_set_pos(s_f_bars_a.panel_dark.slider_a.lv_obj, 10, 134);
    lv_obj_set_size(s_f_bars_a.panel_dark.slider_a.lv_obj, 140, 16);
    lv_slider_set_range(s_f_bars_a.panel_dark.slider_a.lv_obj, s_f_bars_a.panel_dark.slider_a.min, s_f_bars_a.panel_dark.slider_a.max);
    lv_slider_set_value(s_f_bars_a.panel_dark.slider_a.lv_obj, s_f_bars_a.panel_dark.slider_a.value, LV_ANIM_OFF);
    lv_obj_add_event_cb(s_f_bars_a.panel_dark.slider_a.lv_obj, ui_f_bars_a_on_panel_dark_slider_a,
                        LV_EVENT_VALUE_CHANGED, NULL);
    ui_apply_style(s_f_bars_a.panel_dark.slider_a.lv_obj, UI_CHILD_SLIDER, &s_f_bars_a.panel_dark.slider_a.style);

    /* slider_av (slider) */
    s_f_bars_a.panel_dark.slider_av.lv_obj = lv_slider_create(s_f_bars_a.panel_dark.lv_obj);
    lv_obj_set_pos(s_f_bars_a.panel_dark.slider_av.lv_obj, 130, 160);
    lv_obj_set_size(s_f_bars_a.panel_dark.slider_av.lv_obj, 16, 70);
    lv_slider_set_range(s_f_bars_a.panel_dark.slider_av.lv_obj, s_f_bars_a.panel_dark.slider_av.min, s_f_bars_a.panel_dark.slider_av.max);
    lv_slider_set_value(s_f_bars_a.panel_dark.slider_av.lv_obj, s_f_bars_a.panel_dark.slider_av.value, LV_ANIM_OFF);
    lv_obj_add_event_cb(s_f_bars_a.panel_dark.slider_av.lv_obj, ui_f_bars_a_on_panel_dark_slider_av,
                        LV_EVENT_VALUE_CHANGED, NULL);
    ui_apply_style(s_f_bars_a.panel_dark.slider_av.lv_obj, UI_CHILD_SLIDER, &s_f_bars_a.panel_dark.slider_av.style);
}

// ------------------------------
// SCREEN DEINIT (refused for the active screen; values kept)
// ------------------------------
void ui_f_bars_a_deinit(void)
{
    if (!s_f_bars_a.lv_screen)
        return;
    if (lv_screen_active() == s_f_bars_a.lv_screen) {
        UI_LIFECYCLE_WARN("ui_f_bars_a_deinit: refused, it is the active screen; load another first");
        return;
    }
    s_f_bars_a.panel_light.slider_a.value = lv_slider_get_value(s_f_bars_a.panel_light.slider_a.lv_obj);
    s_f_bars_a.panel_light.slider_av.value = lv_slider_get_value(s_f_bars_a.panel_light.slider_av.lv_obj);
    s_f_bars_a.panel_dark.slider_a.value = lv_slider_get_value(s_f_bars_a.panel_dark.slider_a.lv_obj);
    s_f_bars_a.panel_dark.slider_av.value = lv_slider_get_value(s_f_bars_a.panel_dark.slider_av.lv_obj);
    lv_obj_delete(s_f_bars_a.lv_screen);   /* frees every child, callback and animation */
    s_f_bars_a.lv_screen = NULL;
    s_f_bars_a.panel_light.lv_obj = NULL;
    s_f_bars_a.panel_dark.lv_obj = NULL;
    s_f_bars_a.panel_light.level_bar.lv_obj = NULL;
    s_f_bars_a.panel_light.dull_bar.lv_obj = NULL;
    s_f_bars_a.panel_light.offset_bar.lv_obj = NULL;
    s_f_bars_a.panel_light.neg_bar.lv_obj = NULL;
    s_f_bars_a.panel_light.rev_bar.lv_obj = NULL;
    s_f_bars_a.panel_light.slider_a.lv_obj = NULL;
    s_f_bars_a.panel_light.slider_av.lv_obj = NULL;
    s_f_bars_a.panel_dark.level_bar.lv_obj = NULL;
    s_f_bars_a.panel_dark.dull_bar.lv_obj = NULL;
    s_f_bars_a.panel_dark.offset_bar.lv_obj = NULL;
    s_f_bars_a.panel_dark.neg_bar.lv_obj = NULL;
    s_f_bars_a.panel_dark.rev_bar.lv_obj = NULL;
    s_f_bars_a.panel_dark.slider_a.lv_obj = NULL;
    s_f_bars_a.panel_dark.slider_av.lv_obj = NULL;
}
