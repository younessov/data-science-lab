"""
Fonts
-----
Charge la famille Poppins (Google Fonts, licence OFL) pour donner à
l'application une typographie moderne, au lieu de la police par défaut
de Panda3D. Mise en cache pour n'être chargée qu'une seule fois.
"""

import os

_FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts")

_loaded = {}


def get_font(app, weight="regular"):
    """weight: 'regular', 'semibold' ou 'bold'."""
    if weight in _loaded:
        return _loaded[weight]

    filenames = {
        "regular": "Poppins-Regular.ttf",
        "semibold": "Poppins-SemiBold.ttf",
        "bold": "Poppins-Bold.ttf",
    }
    path = os.path.join(_FONT_DIR, filenames.get(weight, filenames["regular"]))

    font = None
    if os.path.exists(path):
        font = app.loader.loadFont(path)
        if font is not None:
            font.setPixelsPerUnit(64)

    _loaded[weight] = font
    return font
