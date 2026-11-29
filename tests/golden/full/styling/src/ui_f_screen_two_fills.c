#include "ui_f_screen_two_fills.h"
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
        char        text[UI_TEXT_SIZE(24)];
    } note;
} s_f_screen_two_fills = {
    .note = {
        .style = {
            .text = { .has_color = true, .color = 0xFFFFFF, .has_size = true, .size = 12 }
        },
        .text = "red below, green on top",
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
void ui_f_screen_two_fills_note_set_text(const char *text)
{
    ui_copy_text(s_f_screen_two_fills.note.text, sizeof s_f_screen_two_fills.note.text, text);
    if (!s_f_screen_two_fills.note.lv_obj) {
        UI_LIFECYCLE_WARN("ui_f_screen_two_fills_note_set_text: screen not built; value stored");
        return;
    }
    lv_label_set_text(s_f_screen_two_fills.note.lv_obj, s_f_screen_two_fills.note.text);
}

// ------------------------------
// SCREEN LOAD
// ------------------------------
void ui_f_screen_two_fills_load(void)
{
    if (!s_f_screen_two_fills.lv_screen) {
        UI_LIFECYCLE_WARN("ui_f_screen_two_fills_load: screen not built");
        return;
    }
    lv_scr_load(s_f_screen_two_fills.lv_screen);
}

// ------------------------------
// SCREEN INIT (builds from the struct's values; no-op if built)
// ------------------------------
void ui_f_screen_two_fills_init(void)
{
    if (s_f_screen_two_fills.lv_screen)
        return;
    s_f_screen_two_fills.lv_screen = lv_obj_create(NULL);
    lv_obj_set_style_bg_color(s_f_screen_two_fills.lv_screen, lv_color_hex(0x43A047), LV_PART_MAIN);
    lv_obj_set_style_bg_opa(s_f_screen_two_fills.lv_screen, 255, LV_PART_MAIN);

    /* note (label) */
    s_f_screen_two_fills.note.lv_obj = lv_label_create(s_f_screen_two_fills.lv_screen);
    lv_obj_set_pos(s_f_screen_two_fills.note.lv_obj, 10, 10);
    lv_obj_set_width(s_f_screen_two_fills.note.lv_obj, 143);
    lv_label_set_long_mode(s_f_screen_two_fills.note.lv_obj, LV_LABEL_LONG_CLIP);
    lv_label_set_text(s_f_screen_two_fills.note.lv_obj, s_f_screen_two_fills.note.text);
    ui_apply_style(s_f_screen_two_fills.note.lv_obj, UI_CHILD_LABEL, &s_f_screen_two_fills.note.style);
}

// ------------------------------
// SCREEN DEINIT (refused for the active screen; values kept)
// ------------------------------
void ui_f_screen_two_fills_deinit(void)
{
    if (!s_f_screen_two_fills.lv_screen)
        return;
    if (lv_screen_active() == s_f_screen_two_fills.lv_screen) {
        UI_LIFECYCLE_WARN("ui_f_screen_two_fills_deinit: refused, it is the active screen; load another first");
        return;
    }
    lv_obj_delete(s_f_screen_two_fills.lv_screen);   /* frees every child, callback and animation */
    s_f_screen_two_fills.lv_screen = NULL;
    s_f_screen_two_fills.note.lv_obj = NULL;
}
