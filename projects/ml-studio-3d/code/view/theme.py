"""
Theme
-----
Palette de couleurs partagee par toute la View.
Source : https://coolors.co/ffffff-3b413c-9db5b2-daf0ee-94d1be

    White        #ffffff
    Charcoal     #3b413c
    Ash Grey     #9db5b2
    Light Cyan   #daf0ee
    Pearl Aqua   #94d1be
"""

def _rgb(hex_str, alpha=1.0):
    hex_str = hex_str.lstrip("#")
    r = int(hex_str[0:2], 16) / 255
    g = int(hex_str[2:4], 16) / 255
    b = int(hex_str[4:6], 16) / 255
    return (r, g, b, alpha)


# ---- Couleurs brutes de la palette ----
WHITE = _rgb("ffffff")
CHARCOAL = _rgb("3b413c")
ASH_GREY = _rgb("9db5b2")
LIGHT_CYAN = _rgb("daf0ee")
PEARL_AQUA = _rgb("94d1be")

# ---- Fond général ----
WINDOW_BG = LIGHT_CYAN
PANEL_BG = _rgb("ffffff", 0.96)

# ---- Topbar : plus de fond plein, seulement un survol (demande utilisateur) ----
TOPBAR_BG = _rgb("ffffff", 0.0)          # transparent
TOPBAR_TEXT = CHARCOAL
TOPBAR_TEXT_ACTIVE = CHARCOAL
NAV_ACCENT_LINE = PEARL_AQUA

TEXT_TITLE = CHARCOAL
TEXT_SUBTITLE = _rgb("3b413c", 0.68)
TEXT_BODY = _rgb("3b413c", 0.88)
TEXT_MUTED = _rgb("3b413c", 0.55)

BUTTON_PRIMARY_BG = PEARL_AQUA
BUTTON_PRIMARY_TEXT = CHARCOAL
BUTTON_SECONDARY_BG = ASH_GREY
BUTTON_SECONDARY_TEXT = CHARCOAL

# Vert reussite = version assombrie de Pearl Aqua (meilleur contraste sur fond blanc)
SUCCESS_TEXT = _rgb("2f6e58")
# Une seule couleur hors palette, volontairement discrete, pour signaler une
# erreur (la palette fournie ne contient aucune teinte d'alerte)
ERROR_TEXT = _rgb("8a4a3d")

SCROLL_BG = _rgb("daf0ee", 0.5)

# ---- Cartes (Dashboard, Résultats) ----
CARD_BG = WHITE
CARD_BORDER = ASH_GREY
CARD_ACCENT = PEARL_AQUA

# ---- Table ----
TABLE_HEADER_BG = PEARL_AQUA
TABLE_HEADER_TEXT = CHARCOAL
TABLE_ROW_BG_A = WHITE
TABLE_ROW_BG_B = _rgb("daf0ee", 0.55)
TABLE_BORDER = _rgb("9db5b2", 0.6)

# ---- Graphiques ----
CHART_BAR = PEARL_AQUA
CHART_BAR_ALT = ASH_GREY
CHART_GRID = _rgb("9db5b2", 0.35)
CHART_AXIS_TEXT = CHARCOAL

# Échelle de couleurs pour heatmap (matrice de confusion) : du clair (peu)
# au foncé (beaucoup), en restant dans la famille Pearl Aqua / Charcoal.
HEATMAP_LOW = _rgb("daf0ee")
HEATMAP_HIGH = _rgb("3b413c")


def heatmap_color(t):
    """t dans [0,1] -> couleur interpolée HEATMAP_LOW -> HEATMAP_HIGH."""
    t = max(0.0, min(1.0, t))
    r = HEATMAP_LOW[0] * (1 - t) + HEATMAP_HIGH[0] * t
    g = HEATMAP_LOW[1] * (1 - t) + HEATMAP_HIGH[1] * t
    b = HEATMAP_LOW[2] * (1 - t) + HEATMAP_HIGH[2] * t
    return (r, g, b, 1)
