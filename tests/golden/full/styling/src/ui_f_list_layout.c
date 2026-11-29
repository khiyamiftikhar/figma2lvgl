#include "ui_f_list_layout.h"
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
    } list_padded;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
    } list_plain;
    struct {
        lv_obj_t   *lv_obj;
        ui_style_t  style;
    } grid_cells;
} s_f_list_layout = {
    .list_padded = {
        .style = {
            .box = { .has_bg = true, .bg = 0xECEFF1, .has_border_color = true, .border_color = 0x90A4AE, .has_border_width = true, .border_width = 1, .has_radius = true, .radius = 6 }
        },
    },
    .list_plain = {
        .style = {
            .box = { .has_bg = true, .bg = 0xFFF3E0 }
        },
    },
    .grid_cells = {
        .style = {
            .box = { .has_bg = true, .bg = 0xE8EAF6 }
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
lv_obj_t *ui_f_list_layout_get_list_padded(void)
{
    return s_f_list_layout.list_padded.lv_obj;
}

lv_obj_t *ui_f_list_layout_get_list_plain(void)
{
    return s_f_list_layout.list_plain.lv_obj;
}

lv_obj_t *ui_f_list_layout_get_grid_cells(void)
{
    return s_f_list_layout.grid_cells.lv_obj;
}

// ------------------------------
// SCREEN LOAD
// ------------------------------
void ui_f_list_layout_load(void)
{
    if (!s_f_list_layout.lv_screen) {
        UI_LIFECYCLE_WARN("ui_f_list_layout_load: screen not built");
        return;
    }
    lv_scr_load(s_f_list_layout.lv_screen);
}

// ------------------------------
// SCREEN INIT (builds from the struct's values; no-op if built)
// ------------------------------
void ui_f_list_layout_init(void)
{
    if (s_f_list_layout.lv_screen)
        return;
    s_f_list_layout.lv_screen = lv_obj_create(NULL);

    /* list_padded (dynamic container — firmware fills at runtime) */
    s_f_list_layout.list_padded.lv_obj = lv_obj_create(s_f_list_layout.lv_screen);
    lv_obj_set_pos(s_f_list_layout.list_padded.lv_obj, 10, 10);
    lv_obj_set_size(s_f_list_layout.list_padded.lv_obj, 140, 200);
    lv_obj_set_scrollbar_mode(s_f_list_layout.list_padded.lv_obj, LV_SCROLLBAR_MODE_AUTO);
    ui_apply_style(s_f_list_layout.list_padded.lv_obj, UI_CHILD_PANEL, &s_f_list_layout.list_padded.style);

    /* list_plain (dynamic container — firmware fills at runtime) */
    s_f_list_layout.list_plain.lv_obj = lv_obj_create(s_f_list_layout.lv_screen);
    lv_obj_set_pos(s_f_list_layout.list_plain.lv_obj, 160, 10);
    lv_obj_set_size(s_f_list_layout.list_plain.lv_obj, 70, 200);
    lv_obj_set_scrollbar_mode(s_f_list_layout.list_plain.lv_obj, LV_SCROLLBAR_MODE_AUTO);
    ui_apply_style(s_f_list_layout.list_plain.lv_obj, UI_CHILD_PANEL, &s_f_list_layout.list_plain.style);

    /* grid_cells (dynamic container — firmware fills at runtime) */
    s_f_list_layout.grid_cells.lv_obj = lv_obj_create(s_f_list_layout.lv_screen);
    lv_obj_set_pos(s_f_list_layout.grid_cells.lv_obj, 240, 10);
    lv_obj_set_size(s_f_list_layout.grid_cells.lv_obj, 70, 200);
    lv_obj_set_scrollbar_mode(s_f_list_layout.grid_cells.lv_obj, LV_SCROLLBAR_MODE_AUTO);
    ui_apply_style(s_f_list_layout.grid_cells.lv_obj, UI_CHILD_PANEL, &s_f_list_layout.grid_cells.style);
}

// ------------------------------
// SCREEN DEINIT (refused for the active screen; values kept)
// ------------------------------
void ui_f_list_layout_deinit(void)
{
    if (!s_f_list_layout.lv_screen)
        return;
    if (lv_screen_active() == s_f_list_layout.lv_screen) {
        UI_LIFECYCLE_WARN("ui_f_list_layout_deinit: refused, it is the active screen; load another first");
        return;
    }
    lv_obj_delete(s_f_list_layout.lv_screen);   /* frees every child, callback and animation */
    s_f_list_layout.lv_screen = NULL;
    s_f_list_layout.list_padded.lv_obj = NULL;
    s_f_list_layout.list_plain.lv_obj = NULL;
    s_f_list_layout.grid_cells.lv_obj = NULL;
}
