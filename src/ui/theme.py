import customtkinter as ctk

APP_TITLE = "Mason Vault"
WINDOW_SIZE = "1850x1000"
MIN_WIDTH = 1280
MIN_HEIGHT = 760

FONT_FAMILY = "Arial"
RADIUS_LG = 18
RADIUS_MD = 12
BTN_HEIGHT = 44
ENTRY_HEIGHT = 44
OUTER_PAD = 26
INNER_PAD = 18

_THEME_PALETTES = {
    "Dark": {
        "PRIMARY_BLUE": "#0D6EFD",
        "PRIMARY_BLUE_HOVER": "#0B5ED7",
        "DARK_BLUE": "#084298",
        "NAVY": "#0A192F",
        "DARK_BG": "#0F172A",
        "PANEL_BG": "#0B1220",
        "CARD_BG": "#111C2E",
        "CARD_BG_ALT": "#162235",
        "FIELD_BG": "#0B1220",
        "BORDER": "#263548",
        "BORDER_SOFT": "#1E293B",
        "TEXT_LIGHT": "#E2E8F0",
        "TEXT_MUTED": "#94A3B8",
        "TEXT_FAINT": "#64748B",
        "SUCCESS": "#22C55E",
        "WARNING": "#F59E0B",
        "DANGER": "#EF4444",
    },
    "Light": {
        "PRIMARY_BLUE": "#0D6EFD",
        "PRIMARY_BLUE_HOVER": "#0B5ED7",
        "DARK_BLUE": "#E0ECFF",
        "NAVY": "#DCEBFF",
        "DARK_BG": "#F4F7FB",
        "PANEL_BG": "#FFFFFF",
        "CARD_BG": "#FFFFFF",
        "CARD_BG_ALT": "#EAF1FB",
        "FIELD_BG": "#F8FAFC",
        "BORDER": "#CBD5E1",
        "BORDER_SOFT": "#E2E8F0",
        "TEXT_LIGHT": "#0F172A",
        "TEXT_MUTED": "#475569",
        "TEXT_FAINT": "#64748B",
        "SUCCESS": "#16A34A",
        "WARNING": "#D97706",
        "DANGER": "#DC2626",
    },
}

_THEME_NAMES = set(_THEME_PALETTES.keys()) | {"System"}
_CURRENT_THEME = "Dark"


def normalize_theme_name(theme_name: str | None) -> str:
    if theme_name in _THEME_NAMES:
        return str(theme_name)
    return "Dark"


def get_palette(theme_name: str | None = None) -> dict[str, str]:
    theme_name = normalize_theme_name(theme_name or _CURRENT_THEME)
    if theme_name == "System":
        return _THEME_PALETTES["Dark"]
    return _THEME_PALETTES[theme_name]


def apply_app_theme(theme_name: str | None = None) -> dict[str, str]:
    """Apply Mason Vault's custom theme colors and CustomTkinter appearance mode."""
    global _CURRENT_THEME
    _CURRENT_THEME = normalize_theme_name(theme_name)

    if _CURRENT_THEME == "Light":
        ctk.set_appearance_mode("light")
    elif _CURRENT_THEME == "System":
        ctk.set_appearance_mode("system")
    else:
        ctk.set_appearance_mode("dark")

    ctk.set_default_color_theme("blue")
    palette = get_palette(_CURRENT_THEME)
    globals().update(palette)
    return palette


def setup_theme(theme_name: str | None = None) -> None:
    apply_app_theme(theme_name or "Dark")


# Initialize exported constants for modules that import names directly.
apply_app_theme("Dark")
