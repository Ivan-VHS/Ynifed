#include "theme.h"

#include <string.h>

static HFONT make_font(int height, int weight, const wchar_t *face)
{
    return CreateFontW(height, 0, 0, 0, weight, FALSE, FALSE, FALSE,
                       DEFAULT_CHARSET, OUT_DEFAULT_PRECIS, CLIP_DEFAULT_PRECIS,
                       CLEARTYPE_QUALITY, DEFAULT_PITCH | FF_DONTCARE, face);
}

bool shell_theme_init(ShellTheme *theme)
{
    if (theme == NULL) return false;
    memset(theme, 0, sizeof(*theme));

    theme->bg = CreateSolidBrush(YN_C_BG);
    theme->panel = CreateSolidBrush(YN_C_PANEL);
    theme->card = CreateSolidBrush(YN_C_CARD);
    theme->input = CreateSolidBrush(YN_C_GRAPHITE);
    theme->accent = CreateSolidBrush(YN_C_ACCENT);
    theme->border_pen = CreatePen(PS_SOLID, 1, YN_C_BORDER);
    theme->accent_pen = CreatePen(PS_SOLID, 2, YN_C_ACCENT);

    theme->ui_font = make_font(-15, FW_NORMAL, L"Segoe UI");
    theme->ui_bold_font = make_font(-15, FW_SEMIBOLD, L"Segoe UI");
    theme->heading_font = make_font(-20, FW_BOLD, L"Segoe UI");
    theme->mono_font = make_font(-14, FW_NORMAL, L"Consolas");

    if (theme->ui_font == NULL) theme->ui_font = (HFONT)GetStockObject(DEFAULT_GUI_FONT);
    if (theme->ui_bold_font == NULL) theme->ui_bold_font = theme->ui_font;
    if (theme->heading_font == NULL) theme->heading_font = theme->ui_bold_font;
    if (theme->mono_font == NULL) theme->mono_font = theme->ui_font;

    if (theme->bg == NULL || theme->panel == NULL || theme->card == NULL ||
        theme->input == NULL || theme->accent == NULL ||
        theme->border_pen == NULL || theme->accent_pen == NULL) {
        shell_theme_destroy(theme);
        return false;
    }
    return true;
}

void shell_theme_destroy(ShellTheme *theme)
{
    HFONT stock_font;
    if (theme == NULL) return;
    stock_font = (HFONT)GetStockObject(DEFAULT_GUI_FONT);

    if (theme->bg != NULL) DeleteObject(theme->bg);
    if (theme->panel != NULL) DeleteObject(theme->panel);
    if (theme->card != NULL) DeleteObject(theme->card);
    if (theme->input != NULL) DeleteObject(theme->input);
    if (theme->accent != NULL) DeleteObject(theme->accent);
    if (theme->border_pen != NULL) DeleteObject(theme->border_pen);
    if (theme->accent_pen != NULL) DeleteObject(theme->accent_pen);

    if (theme->ui_font != NULL && theme->ui_font != stock_font) DeleteObject(theme->ui_font);
    if (theme->ui_bold_font != NULL && theme->ui_bold_font != stock_font &&
        theme->ui_bold_font != theme->ui_font) DeleteObject(theme->ui_bold_font);
    if (theme->heading_font != NULL && theme->heading_font != stock_font &&
        theme->heading_font != theme->ui_font && theme->heading_font != theme->ui_bold_font)
        DeleteObject(theme->heading_font);
    if (theme->mono_font != NULL && theme->mono_font != stock_font &&
        theme->mono_font != theme->ui_font && theme->mono_font != theme->ui_bold_font &&
        theme->mono_font != theme->heading_font) DeleteObject(theme->mono_font);

    memset(theme, 0, sizeof(*theme));
}