#include "ui_f_strokes.h"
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
        char        label_text[UI_TEXT_SIZE(7)];
    } btn_inside;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
        char        label_text[UI_TEXT_SIZE(7)];
    } btn_center;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
        char        label_text[UI_TEXT_SIZE(8)];
    } btn_outside;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
    } panel_outside;
} s_f_strokes = {
    .btn_inside = {
        .style = {
            .box = { .has_bg = true, .bg = 0x1E88E5, .has_border_color = true, .border_color = 0x0D47A1, .has_border_width = true, .border_width = 4 },
            .text = { .has_color = true, .color = 0xFFFFFF, .has_size = true, .size = 14 }
        },
        .label_text = "Inside",
    },
    .btn_center = {
        .style = {
            .box = { .has_bg = true, .bg = 0x1E88E5, .has_border_color = true, .border_color = 0x0D47A1, .has_border_width = true, .border_width = 4 },
            .text = { .has_color = true, .color = 0xFFFFFF, .has_size = true, .size = 14 }
        },
        .label_text = "Center",
    },
    .btn_outside = {
        .style = {
            .box = { .has_bg = true, .bg = 0x1E88E5, .has_border_color = true, .border_color = 0x0D47A1, .has_border_width = true, .border_width = 4 },
            .text = { .has_color = true, .color = 0xFFFFFF, .has_size = true, .size = 14 }
        },
        .label_text = "Outside",
    },
    .panel_outside = {
        .style = {
            .box = { .has_bg = true, .bg = 0xFFE0B2, .has_border_color = true, .border_color = 0xE65100, .has_border_width = true, .border_width = 4 }
        },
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
void ui_f_strokes_btn_inside_set_label(const char *text)
{
    ui_copy_text(s_f_strokes.btn_inside.label_text, sizeof s_f_strokes.btn_inside.label_text, text);
    if (!s_f_strokes.btn_inside.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_strokes_btn_inside_set_label: screen not built; value stored");
        return;
    }
    lv_obj_t *lbl = lv_obj_get_child(s_f_strokes.btn_inside.lv_obj, 0);
    if (lbl) lv_label_set_text(lbl, s_f_strokes.btn_inside.label_text);
}

void ui_f_strokes_btn_center_set_label(const char *text)
{
    ui_copy_text(s_f_strokes.btn_center.label_text, sizeof s_f_strokes.btn_center.label_text, text);
    if (!s_f_strokes.btn_center.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_strokes_btn_center_set_label: screen not built; value stored");
        return;
    }
    lv_obj_t *lbl = lv_obj_get_child(s_f_strokes.btn_center.lv_obj, 0);
    if (lbl) lv_label_set_text(lbl, s_f_strokes.btn_center.label_text);
}

void ui_f_strokes_btn_outside_set_label(const char *text)
{
    ui_copy_text(s_f_strokes.btn_outside.label_text, sizeof s_f_strokes.btn_outside.label_text, text);
    if (!s_f_strokes.btn_outside.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_strokes_btn_outside_set_label: screen not built; value stored");
        return;
    }
    lv_obj_t *lbl = lv_obj_get_child(s_f_strokes.btn_outside.lv_obj, 0);
    if (lbl) lv_label_set_text(lbl, s_f_strokes.btn_outside.label_text);
}

// ------------------------------
// SCREEN LOAD
// ------------------------------
void ui_f_strokes_load(void)
{
    if (!s_f_strokes.lv_screen) {
        UI_LIFECYCLE_WARN("ui_f_strokes_load: screen not built");
        return;
    }
    lv_scr_load(s_f_strokes.lv_screen);
}

// ------------------------------
// SCREEN INIT (builds from the struct's values; no-op if built)
// ------------------------------
void ui_f_strokes_init(void)
{
    if (s_f_strokes.lv_screen)
        return;
    s_f_strokes.lv_screen = lv_obj_create(NULL);
    lv_obj_set_style_bg_color(s_f_strokes.lv_screen, lv_color_hex(0xFFFFFF), LV_PART_MAIN);
    lv_obj_set_style_bg_opa(s_f_strokes.lv_screen, 255, LV_PART_MAIN);

    /* btn_inside (button) */
    s_f_strokes.btn_inside.lv_obj = lv_button_create(s_f_strokes.lv_screen);
    lv_obj_set_pos(s_f_strokes.btn_inside.lv_obj, 20, 30);
    lv_obj_set_size(s_f_strokes.btn_inside.lv_obj, 120, 40);
    lv_obj_set_style_radius(s_f_strokes.btn_inside.lv_obj, 0, LV_PART_MAIN);
    lv_obj_set_style_shadow_width(s_f_strokes.btn_inside.lv_obj, 0, LV_PART_MAIN);
    lv_obj_set_style_pad_all(s_f_strokes.btn_inside.lv_obj, 0, LV_PART_MAIN);
    {
        lv_obj_t *lbl = lv_label_create(s_f_strokes.btn_inside.lv_obj);
        lv_label_set_text(lbl, s_f_strokes.btn_inside.label_text);
        lv_obj_center(lbl);
        /* the Figma Text layer's colour/font/alignment; not the button's box */
        ui_apply_text_style(lbl, &s_f_strokes.btn_inside.style);
    }
    lv_obj_add_event_cb(s_f_strokes.btn_inside.lv_obj, ui_f_strokes_on_btn_inside_clicked,
                        LV_EVENT_CLICKED, NULL);
    ui_apply_style(s_f_strokes.btn_inside.lv_obj, UI_CHILD_BUTTON, &s_f_strokes.btn_inside.style);

    /* btn_center (button) */
    s_f_strokes.btn_center.lv_obj = lv_button_create(s_f_strokes.lv_screen);
    lv_obj_set_pos(s_f_strokes.btn_center.lv_obj, 20, 100);
    lv_obj_set_size(s_f_strokes.btn_center.lv_obj, 120, 40);
    lv_obj_set_style_radius(s_f_strokes.btn_center.lv_obj, 0, LV_PART_MAIN);
    lv_obj_set_style_shadow_width(s_f_strokes.btn_center.lv_obj, 0, LV_PART_MAIN);
    lv_obj_set_style_pad_all(s_f_strokes.btn_center.lv_obj, 0, LV_PART_MAIN);
    {
        lv_obj_t *lbl = lv_label_create(s_f_strokes.btn_center.lv_obj);
        lv_label_set_text(lbl, s_f_strokes.btn_center.label_text);
        lv_obj_center(lbl);
        /* the Figma Text layer's colour/font/alignment; not the button's box */
        ui_apply_text_style(lbl, &s_f_strokes.btn_center.style);
    }
    lv_obj_add_event_cb(s_f_strokes.btn_center.lv_obj, ui_f_strokes_on_btn_center_clicked,
                        LV_EVENT_CLICKED, NULL);
    ui_apply_style(s_f_strokes.btn_center.lv_obj, UI_CHILD_BUTTON, &s_f_strokes.btn_center.style);

    /* btn_outside (button) */
    s_f_strokes.btn_outside.lv_obj = lv_button_create(s_f_strokes.lv_screen);
    lv_obj_set_pos(s_f_strokes.btn_outside.lv_obj, 20, 170);
    lv_obj_set_size(s_f_strokes.btn_outside.lv_obj, 120, 40);
    lv_obj_set_style_radius(s_f_strokes.btn_outside.lv_obj, 0, LV_PART_MAIN);
    lv_obj_set_style_shadow_width(s_f_strokes.btn_outside.lv_obj, 0, LV_PART_MAIN);
    lv_obj_set_style_pad_all(s_f_strokes.btn_outside.lv_obj, 0, LV_PART_MAIN);
    {
        lv_obj_t *lbl = lv_label_create(s_f_strokes.btn_outside.lv_obj);
        lv_label_set_text(lbl, s_f_strokes.btn_outside.label_text);
        lv_obj_center(lbl);
        /* the Figma Text layer's colour/font/alignment; not the button's box */
        ui_apply_text_style(lbl, &s_f_strokes.btn_outside.style);
    }
    lv_obj_add_event_cb(s_f_strokes.btn_outside.lv_obj, ui_f_strokes_on_btn_outside_clicked,
                        LV_EVENT_CLICKED, NULL);
    ui_apply_style(s_f_strokes.btn_outside.lv_obj, UI_CHILD_BUTTON, &s_f_strokes.btn_outside.style);

    /* panel_outside (panel) */
    s_f_strokes.panel_outside.lv_obj = lv_obj_create(s_f_strokes.lv_screen);
    lv_obj_remove_style_all(s_f_strokes.panel_outside.lv_obj);
    lv_obj_set_pos(s_f_strokes.panel_outside.lv_obj, 180, 30);
    lv_obj_set_size(s_f_strokes.panel_outside.lv_obj, 120, 60);
    lv_obj_clear_flag(s_f_strokes.panel_outside.lv_obj, LV_OBJ_FLAG_CLICKABLE);
    lv_obj_set_scrollbar_mode(s_f_strokes.panel_outside.lv_obj, LV_SCROLLBAR_MODE_OFF);
    lv_obj_add_flag(s_f_strokes.panel_outside.lv_obj, LV_OBJ_FLAG_OVERFLOW_VISIBLE);
    lv_obj_set_style_bg_opa(s_f_strokes.panel_outside.lv_obj, LV_OPA_COVER, LV_PART_MAIN);
    ui_apply_style(s_f_strokes.panel_outside.lv_obj, UI_CHILD_PANEL, &s_f_strokes.panel_outside.style);
}

// ------------------------------
// SCREEN DEINIT (refused for the active screen; values kept)
// ------------------------------
void ui_f_strokes_deinit(void)
{
    if (!s_f_strokes.lv_screen)
        return;
    if (lv_screen_active() == s_f_strokes.lv_screen) {
        UI_LIFECYCLE_WARN("ui_f_strokes_deinit: refused, it is the active screen; load another first");
        return;
    }
    lv_obj_delete(s_f_strokes.lv_screen);   /* frees every child, callback and animation */
    s_f_strokes.lv_screen = NULL;
    s_f_strokes.btn_inside.lv_obj = NULL;
    s_f_strokes.btn_center.lv_obj = NULL;
    s_f_strokes.btn_outside.lv_obj = NULL;
    s_f_strokes.panel_outside.lv_obj = NULL;
}
