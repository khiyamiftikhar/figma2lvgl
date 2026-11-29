// Board check: shows figma2lvgl's test frames one by one, with a status
// area below them (the frames are 320 x 240, the display 320 x 480).
// Plain LVGL: the same code renders the expected pictures on a PC
// (board_check/render_expected.py).
#pragma once

#include "lvgl.h"

typedef struct {
    const char *name;
    void (*init)(void);
    void (*load)(void);
    void (*deinit)(void);
} board_check_screen_t;

extern const board_check_screen_t board_check_screens[];
extern const int board_check_screen_count;

// Builds the status area on LVGL's top layer and shows the first screen.
void board_check_start(void);

// Shows screen `index` (wrapping around): builds and loads it, then frees
// the previous one with its deinit.
void board_check_show(int index);

// Called by every generated callback: shows the event on the status line.
void board_check_event(const char *what, lv_event_t *e);
