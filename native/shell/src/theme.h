#ifndef YNIFED_SHELL_THEME_H
#define YNIFED_SHELL_THEME_H

#include <windows.h>
#include <stdbool.h>

/* IVHS Triad 22 semantic palette; shell chrome only. */
#define YN_C_OBSIDIAN       RGB(0x05, 0x05, 0x05)
#define YN_C_CARBON         RGB(0x14, 0x14, 0x14)
#define YN_C_ASPHALT        RGB(0x1F, 0x1F, 0x1F)
#define YN_C_GRAPHITE       RGB(0x2E, 0x2E, 0x2E)
#define YN_C_IRON           RGB(0x4A, 0x4A, 0x4A)
#define YN_C_STEEL          RGB(0x73, 0x73, 0x73)
#define YN_C_GOLD            RGB(0xFF, 0xE6, 0x00)
#define YN_C_GOLD_HOVER      RGB(0xFF, 0xE3, 0x6A)
#define YN_C_AMBER           RGB(0xFF, 0xC4, 0x00)
#define YN_C_OCHRE           RGB(0xE0, 0x9F, 0x00)
#define YN_C_SELECTION       RGB(0x33, 0x2A, 0x00)
#define YN_C_WHITE           RGB(0xF5, 0xF5, 0xF5)
#define YN_C_SECONDARY       RGB(0xD8, 0xDA, 0xDF)
#define YN_C_MUTED           RGB(0x97, 0x9B, 0xA4)
#define YN_C_BORDER          RGB(0x34, 0x37, 0x3D)
#define YN_C_ERROR           RGB(0xD8, 0x7A, 0x7A)

#define YN_C_BG              YN_C_OBSIDIAN
#define YN_C_PANEL           YN_C_CARBON
#define YN_C_CARD            YN_C_ASPHALT
#define YN_C_TEXT             YN_C_WHITE
#define YN_C_ACCENT           YN_C_GOLD

struct ShellTheme {
    HBRUSH bg;
    HBRUSH panel;
    HBRUSH card;
    HBRUSH input;
    HBRUSH accent;
    HPEN border_pen;
    HPEN accent_pen;
    HFONT ui_font;
    HFONT ui_bold_font;
    HFONT heading_font;
    HFONT mono_font;
};

typedef struct ShellTheme ShellTheme;

bool shell_theme_init(ShellTheme *theme);
void shell_theme_destroy(ShellTheme *theme);

#endif