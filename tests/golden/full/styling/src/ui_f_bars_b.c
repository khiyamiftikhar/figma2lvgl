#include "ui_f_bars_b.h"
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
    } empty_bar;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
        int32_t value;
        int32_t min;
        int32_t max;
    } third_bar;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
        int32_t value;
        int32_t min;
        int32_t max;
    } full_bar;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
        int32_t value;
        int32_t min;
        int32_t max;
    } round_bar;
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
    } tall_bar;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
        int32_t value;
        int32_t min;
        int32_t max;
    } tall_round_bar;
} s_f_bars_b = {
    .empty_bar = {
        .style = {
            .box = { .has_bg = true, .bg = 0xE0E0E0 },
            .parts = { .has_track_opa = true, .track_opa = 255, .has_indic_bg = true, .indic_bg = 0x43A047, .has_indic_opa = true, .indic_opa = 255 }
        },
        .value = 0,
        .min   = 0,
        .max   = 100,
    },
    .third_bar = {
        .style = {
            .box = { .has_bg = true, .bg = 0xE0E0E0 },
            .parts = { .has_track_opa = true, .track_opa = 255, .has_indic_bg = true, .indic_bg = 0x43A047, .has_indic_opa = true, .indic_opa = 255 }
        },
        .value = 30,
        .min   = 0,
        .max   = 100,
    },
    .full_bar = {
        .style = {
            .box = { .has_bg = true, .bg = 0xE0E0E0 },
            .parts = { .has_track_opa = true, .track_opa = 255, .has_indic_bg = true, .indic_bg = 0x43A047, .has_indic_opa = true, .indic_opa = 255 }
        },
        .value = 100,
        .min   = 0,
        .max   = 100,
    },
    .round_bar = {
        .style = {
            .box = { .has_bg = true, .bg = 0xFFE0B2, .has_radius = true, .radius = 8 },
            .parts = { .has_track_opa = true, .track_opa = 255, .has_indic_bg = true, .indic_bg = 0xFB8C00, .has_indic_opa = true, .indic_opa = 255, .has_indic_radius = true, .indic_radius = 8 }
        },
        .value = 30,
        .min   = 0,
        .max   = 100,
    },
    .rev_bar = {
        .style = {
            .box = { .has_bg = true, .bg = 0xE3F2FD },
            .parts = { .has_track_opa = true, .track_opa = 255, .has_indic_bg = true, .indic_bg = 0x1E88E5, .has_indic_opa = true, .indic_opa = 255 }
        },
        .value = 30,
        .min   = 100,
        .max   = 0,
    },
    .tall_bar = {
        .style = {
            .box = { .has_bg = true, .bg = 0xE0E0E0 },
            .parts = { .has_track_opa = true, .track_opa = 255, .has_indic_bg = true, .indic_bg = 0x8E24AA, .has_indic_opa = true, .indic_opa = 255 }
        },
        .value = 30,
        .min   = 0,
        .max   = 100,
    },
    .tall_round_bar = {
        .style = {
            .box = { .has_bg = true, .bg = 0xE0E0E0, .has_radius = true, .radius = 10 },
            .parts = { .has_track_opa = true, .track_opa = 255, .has_indic_bg = true, .indic_bg = 0x8E24AA, .has_indic_opa = true, .indic_opa = 255, .has_indic_radius = true, .indic_radius = 10 }
        },
        .value = 100,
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
void ui_f_bars_b_empty_bar_set_value(int value, uint32_t duration_ms)
{
    s_f_bars_b.empty_bar.value = value;   /* the target: what a rebuild shows */
    if (!s_f_bars_b.empty_bar.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_bars_b_empty_bar_set_value: screen not built; value stored");
        return;
    }
    if (duration_ms == 0) {
        lv_bar_set_value(s_f_bars_b.empty_bar.lv_obj, value, LV_ANIM_OFF);
        return;
    }
    lv_anim_t anim;
    lv_anim_init(&anim);
    lv_anim_set_var(&anim, s_f_bars_b.empty_bar.lv_obj);
    lv_anim_set_exec_cb(&anim, bar_anim_exec_cb);
    lv_anim_set_values(&anim, lv_bar_get_value(s_f_bars_b.empty_bar.lv_obj), value);
    lv_anim_set_time(&anim, duration_ms);
    lv_anim_start(&anim);
}

void ui_f_bars_b_third_bar_set_value(int value, uint32_t duration_ms)
{
    s_f_bars_b.third_bar.value = value;   /* the target: what a rebuild shows */
    if (!s_f_bars_b.third_bar.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_bars_b_third_bar_set_value: screen not built; value stored");
        return;
    }
    if (duration_ms == 0) {
        lv_bar_set_value(s_f_bars_b.third_bar.lv_obj, value, LV_ANIM_OFF);
        return;
    }
    lv_anim_t anim;
    lv_anim_init(&anim);
    lv_anim_set_var(&anim, s_f_bars_b.third_bar.lv_obj);
    lv_anim_set_exec_cb(&anim, bar_anim_exec_cb);
    lv_anim_set_values(&anim, lv_bar_get_value(s_f_bars_b.third_bar.lv_obj), value);
    lv_anim_set_time(&anim, duration_ms);
    lv_anim_start(&anim);
}

void ui_f_bars_b_full_bar_set_value(int value, uint32_t duration_ms)
{
    s_f_bars_b.full_bar.value = value;   /* the target: what a rebuild shows */
    if (!s_f_bars_b.full_bar.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_bars_b_full_bar_set_value: screen not built; value stored");
        return;
    }
    if (duration_ms == 0) {
        lv_bar_set_value(s_f_bars_b.full_bar.lv_obj, value, LV_ANIM_OFF);
        return;
    }
    lv_anim_t anim;
    lv_anim_init(&anim);
    lv_anim_set_var(&anim, s_f_bars_b.full_bar.lv_obj);
    lv_anim_set_exec_cb(&anim, bar_anim_exec_cb);
    lv_anim_set_values(&anim, lv_bar_get_value(s_f_bars_b.full_bar.lv_obj), value);
    lv_anim_set_time(&anim, duration_ms);
    lv_anim_start(&anim);
}

void ui_f_bars_b_round_bar_set_value(int value, uint32_t duration_ms)
{
    s_f_bars_b.round_bar.value = value;   /* the target: what a rebuild shows */
    if (!s_f_bars_b.round_bar.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_bars_b_round_bar_set_value: screen not built; value stored");
        return;
    }
    if (duration_ms == 0) {
        lv_bar_set_value(s_f_bars_b.round_bar.lv_obj, value, LV_ANIM_OFF);
        return;
    }
    lv_anim_t anim;
    lv_anim_init(&anim);
    lv_anim_set_var(&anim, s_f_bars_b.round_bar.lv_obj);
    lv_anim_set_exec_cb(&anim, bar_anim_exec_cb);
    lv_anim_set_values(&anim, lv_bar_get_value(s_f_bars_b.round_bar.lv_obj), value);
    lv_anim_set_time(&anim, duration_ms);
    lv_anim_start(&anim);
}

void ui_f_bars_b_rev_bar_set_value(int value, uint32_t duration_ms)
{
    s_f_bars_b.rev_bar.value = value;   /* the target: what a rebuild shows */
    if (!s_f_bars_b.rev_bar.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_bars_b_rev_bar_set_value: screen not built; value stored");
        return;
    }
    if (duration_ms == 0) {
        lv_bar_set_value(s_f_bars_b.rev_bar.lv_obj, value, LV_ANIM_OFF);
        return;
    }
    lv_anim_t anim;
    lv_anim_init(&anim);
    lv_anim_set_var(&anim, s_f_bars_b.rev_bar.lv_obj);
    lv_anim_set_exec_cb(&anim, bar_anim_exec_cb);
    lv_anim_set_values(&anim, lv_bar_get_value(s_f_bars_b.rev_bar.lv_obj), value);
    lv_anim_set_time(&anim, duration_ms);
    lv_anim_start(&anim);
}

void ui_f_bars_b_tall_bar_set_value(int value, uint32_t duration_ms)
{
    s_f_bars_b.tall_bar.value = value;   /* the target: what a rebuild shows */
    if (!s_f_bars_b.tall_bar.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_bars_b_tall_bar_set_value: screen not built; value stored");
        return;
    }
    if (duration_ms == 0) {
        lv_bar_set_value(s_f_bars_b.tall_bar.lv_obj, value, LV_ANIM_OFF);
        return;
    }
    lv_anim_t anim;
    lv_anim_init(&anim);
    lv_anim_set_var(&anim, s_f_bars_b.tall_bar.lv_obj);
    lv_anim_set_exec_cb(&anim, bar_anim_exec_cb);
    lv_anim_set_values(&anim, lv_bar_get_value(s_f_bars_b.tall_bar.lv_obj), value);
    lv_anim_set_time(&anim, duration_ms);
    lv_anim_start(&anim);
}

void ui_f_bars_b_tall_round_bar_set_value(int value, uint32_t duration_ms)
{
    s_f_bars_b.tall_round_bar.value = value;   /* the target: what a rebuild shows */
    if (!s_f_bars_b.tall_round_bar.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_bars_b_tall_round_bar_set_value: screen not built; value stored");
        return;
    }
    if (duration_ms == 0) {
        lv_bar_set_value(s_f_bars_b.tall_round_bar.lv_obj, value, LV_ANIM_OFF);
        return;
    }
    lv_anim_t anim;
    lv_anim_init(&anim);
    lv_anim_set_var(&anim, s_f_bars_b.tall_round_bar.lv_obj);
    lv_anim_set_exec_cb(&anim, bar_anim_exec_cb);
    lv_anim_set_values(&anim, lv_bar_get_value(s_f_bars_b.tall_round_bar.lv_obj), value);
    lv_anim_set_time(&anim, duration_ms);
    lv_anim_start(&anim);
}

// ------------------------------
// SCREEN LOAD
// ------------------------------
void ui_f_bars_b_load(void)
{
    if (!s_f_bars_b.lv_screen) {
        UI_LIFECYCLE_WARN("ui_f_bars_b_load: screen not built");
        return;
    }
    lv_scr_load(s_f_bars_b.lv_screen);
}

// ------------------------------
// SCREEN INIT (builds from the struct's values; no-op if built)
// ------------------------------
void ui_f_bars_b_init(void)
{
    if (s_f_bars_b.lv_screen)
        return;
    s_f_bars_b.lv_screen = lv_obj_create(NULL);
    lv_obj_set_style_bg_color(s_f_bars_b.lv_screen, lv_color_hex(0xFFFFFF), LV_PART_MAIN);
    lv_obj_set_style_bg_opa(s_f_bars_b.lv_screen, 255, LV_PART_MAIN);

    /* empty_bar (bar) */
    s_f_bars_b.empty_bar.lv_obj = lv_bar_create(s_f_bars_b.lv_screen);
    lv_obj_set_pos(s_f_bars_b.empty_bar.lv_obj, 10, 10);
    lv_obj_set_size(s_f_bars_b.empty_bar.lv_obj, 200, 16);
    lv_bar_set_range(s_f_bars_b.empty_bar.lv_obj, s_f_bars_b.empty_bar.min, s_f_bars_b.empty_bar.max);
    lv_bar_set_value(s_f_bars_b.empty_bar.lv_obj, s_f_bars_b.empty_bar.value, LV_ANIM_OFF);
    ui_apply_style(s_f_bars_b.empty_bar.lv_obj, UI_CHILD_BAR, &s_f_bars_b.empty_bar.style);

    /* third_bar (bar) */
    s_f_bars_b.third_bar.lv_obj = lv_bar_create(s_f_bars_b.lv_screen);
    lv_obj_set_pos(s_f_bars_b.third_bar.lv_obj, 10, 36);
    lv_obj_set_size(s_f_bars_b.third_bar.lv_obj, 200, 16);
    lv_bar_set_range(s_f_bars_b.third_bar.lv_obj, s_f_bars_b.third_bar.min, s_f_bars_b.third_bar.max);
    lv_bar_set_value(s_f_bars_b.third_bar.lv_obj, s_f_bars_b.third_bar.value, LV_ANIM_OFF);
    ui_apply_style(s_f_bars_b.third_bar.lv_obj, UI_CHILD_BAR, &s_f_bars_b.third_bar.style);

    /* full_bar (bar) */
    s_f_bars_b.full_bar.lv_obj = lv_bar_create(s_f_bars_b.lv_screen);
    lv_obj_set_pos(s_f_bars_b.full_bar.lv_obj, 10, 62);
    lv_obj_set_size(s_f_bars_b.full_bar.lv_obj, 200, 16);
    lv_bar_set_range(s_f_bars_b.full_bar.lv_obj, s_f_bars_b.full_bar.min, s_f_bars_b.full_bar.max);
    lv_bar_set_value(s_f_bars_b.full_bar.lv_obj, s_f_bars_b.full_bar.value, LV_ANIM_OFF);
    ui_apply_style(s_f_bars_b.full_bar.lv_obj, UI_CHILD_BAR, &s_f_bars_b.full_bar.style);

    /* round_bar (bar) */
    s_f_bars_b.round_bar.lv_obj = lv_bar_create(s_f_bars_b.lv_screen);
    lv_obj_set_pos(s_f_bars_b.round_bar.lv_obj, 10, 88);
    lv_obj_set_size(s_f_bars_b.round_bar.lv_obj, 200, 16);
    lv_bar_set_range(s_f_bars_b.round_bar.lv_obj, s_f_bars_b.round_bar.min, s_f_bars_b.round_bar.max);
    lv_bar_set_value(s_f_bars_b.round_bar.lv_obj, s_f_bars_b.round_bar.value, LV_ANIM_OFF);
    ui_apply_style(s_f_bars_b.round_bar.lv_obj, UI_CHILD_BAR, &s_f_bars_b.round_bar.style);

    /* rev_bar (bar) */
    s_f_bars_b.rev_bar.lv_obj = lv_bar_create(s_f_bars_b.lv_screen);
    lv_obj_set_pos(s_f_bars_b.rev_bar.lv_obj, 10, 114);
    lv_obj_set_size(s_f_bars_b.rev_bar.lv_obj, 200, 16);
    lv_bar_set_range(s_f_bars_b.rev_bar.lv_obj, s_f_bars_b.rev_bar.min, s_f_bars_b.rev_bar.max);
    lv_bar_set_value(s_f_bars_b.rev_bar.lv_obj, s_f_bars_b.rev_bar.value, LV_ANIM_OFF);
    ui_apply_style(s_f_bars_b.rev_bar.lv_obj, UI_CHILD_BAR, &s_f_bars_b.rev_bar.style);

    /* tall_bar (bar) */
    s_f_bars_b.tall_bar.lv_obj = lv_bar_create(s_f_bars_b.lv_screen);
    lv_obj_set_pos(s_f_bars_b.tall_bar.lv_obj, 240, 10);
    lv_obj_set_size(s_f_bars_b.tall_bar.lv_obj, 20, 160);
    lv_bar_set_range(s_f_bars_b.tall_bar.lv_obj, s_f_bars_b.tall_bar.min, s_f_bars_b.tall_bar.max);
    lv_bar_set_value(s_f_bars_b.tall_bar.lv_obj, s_f_bars_b.tall_bar.value, LV_ANIM_OFF);
    ui_apply_style(s_f_bars_b.tall_bar.lv_obj, UI_CHILD_BAR, &s_f_bars_b.tall_bar.style);

    /* tall_round_bar (bar) */
    s_f_bars_b.tall_round_bar.lv_obj = lv_bar_create(s_f_bars_b.lv_screen);
    lv_obj_set_pos(s_f_bars_b.tall_round_bar.lv_obj, 280, 10);
    lv_obj_set_size(s_f_bars_b.tall_round_bar.lv_obj, 20, 160);
    lv_bar_set_range(s_f_bars_b.tall_round_bar.lv_obj, s_f_bars_b.tall_round_bar.min, s_f_bars_b.tall_round_bar.max);
    lv_bar_set_value(s_f_bars_b.tall_round_bar.lv_obj, s_f_bars_b.tall_round_bar.value, LV_ANIM_OFF);
    ui_apply_style(s_f_bars_b.tall_round_bar.lv_obj, UI_CHILD_BAR, &s_f_bars_b.tall_round_bar.style);
}

// ------------------------------
// SCREEN DEINIT (refused for the active screen; values kept)
// ------------------------------
void ui_f_bars_b_deinit(void)
{
    if (!s_f_bars_b.lv_screen)
        return;
    if (lv_screen_active() == s_f_bars_b.lv_screen) {
        UI_LIFECYCLE_WARN("ui_f_bars_b_deinit: refused, it is the active screen; load another first");
        return;
    }
    lv_obj_delete(s_f_bars_b.lv_screen);   /* frees every child, callback and animation */
    s_f_bars_b.lv_screen = NULL;
    s_f_bars_b.empty_bar.lv_obj = NULL;
    s_f_bars_b.third_bar.lv_obj = NULL;
    s_f_bars_b.full_bar.lv_obj = NULL;
    s_f_bars_b.round_bar.lv_obj = NULL;
    s_f_bars_b.rev_bar.lv_obj = NULL;
    s_f_bars_b.tall_bar.lv_obj = NULL;
    s_f_bars_b.tall_round_bar.lv_obj = NULL;
}
