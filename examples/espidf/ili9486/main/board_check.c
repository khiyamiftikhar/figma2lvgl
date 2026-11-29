#include "board_check.h"

#include <stdio.h>

static int s_current = -1;
static lv_obj_t *s_title;
static lv_obj_t *s_event;

static lv_obj_t *add_button(lv_obj_t *parent, const char *text, int x, lv_event_cb_t cb)
{
    lv_obj_t *btn = lv_button_create(parent);
    lv_obj_set_pos(btn, x, 370);
    lv_obj_set_size(btn, 140, 90);
    lv_obj_add_event_cb(btn, cb, LV_EVENT_CLICKED, NULL);
    lv_obj_t *label = lv_label_create(btn);
    lv_label_set_text(label, text);
    lv_obj_center(label);
    return btn;
}

static void on_prev(lv_event_t *e) { (void)e; board_check_show(s_current - 1); }
static void on_next(lv_event_t *e) { (void)e; board_check_show(s_current + 1); }

void board_check_start(void)
{
    // The top layer stays above every screen; only its own children take
    // touches, so the frame above stays usable.
    lv_obj_t *top = lv_layer_top();
    lv_obj_t *band = lv_obj_create(top);
    lv_obj_remove_style_all(band);
    lv_obj_set_pos(band, 0, 240);
    lv_obj_set_size(band, 320, 240);
    lv_obj_set_style_bg_color(band, lv_color_hex(0x263238), 0);
    lv_obj_set_style_bg_opa(band, LV_OPA_COVER, 0);
    lv_obj_remove_flag(band, LV_OBJ_FLAG_CLICKABLE);

    s_title = lv_label_create(band);
    lv_obj_set_pos(s_title, 10, 10);
    lv_obj_set_style_text_color(s_title, lv_color_white(), 0);
    lv_obj_set_style_text_font(s_title, &lv_font_montserrat_20, 0);

    s_event = lv_label_create(band);
    lv_obj_set_pos(s_event, 10, 50);
    lv_obj_set_width(s_event, 300);
    lv_obj_set_style_text_color(s_event, lv_color_hex(0xB0BEC5), 0);
    lv_label_set_text(s_event, "Tap the frame's widgets; events show here.");

    add_button(top, LV_SYMBOL_LEFT " Prev", 10, on_prev);
    add_button(top, "Next " LV_SYMBOL_RIGHT, 170, on_next);

    board_check_show(0);
}

void board_check_show(int index)
{
    int n = board_check_screen_count;
    index = ((index % n) + n) % n;
    int previous = s_current;
    const board_check_screen_t *screen = &board_check_screens[index];

    screen->init();
    screen->load();
    if (previous >= 0 && previous != index)
        board_check_screens[previous].deinit();   // refused while active; not now
    s_current = index;

    lv_label_set_text_fmt(s_title, "%d/%d  %s", index + 1, n, screen->name);
    lv_label_set_text(s_event, "Tap the frame's widgets; events show here.");
}

void board_check_event(const char *what, lv_event_t *e)
{
    lv_obj_t *target = lv_event_get_target(e);
    if (lv_obj_check_type(target, &lv_slider_class))
        lv_label_set_text_fmt(s_event, "%s: %d", what, (int)lv_slider_get_value(target));
    else
        lv_label_set_text_fmt(s_event, "%s", what);
}
