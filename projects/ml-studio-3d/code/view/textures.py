"""
Textures
--------
Génère des textures procédurales (PNMImage -> Texture) pour donner à
l'interface DirectGUI un rendu 2026 : coins arrondis, et un effet de
survol inspiré du bouton Uiverse fourni par l'utilisateur (dégradé
radial + grille de points), recréé avec la palette de l'application au
lieu du vert d'origine.

Toutes les textures sont mises en cache (un seul calcul par taille /
couleur), car leur génération pixel-par-pixel a un coût.
"""

from panda3d.core import PNMImage, Texture, SamplerState
import math

_cache = {}


def _to_pnm_color(rgba):
    r, g, b, a = rgba
    return r, g, b, a


def make_rounded_rect_texture(size=128, radius_ratio=0.22, fill=(1, 1, 1, 1), border=None, border_px=3):
    """Rectangle aux coins arrondis, avec bordure optionnelle. Retourne une Texture RGBA."""
    key = ("rounded", size, round(radius_ratio, 3), fill, border, border_px)
    if key in _cache:
        return _cache[key]

    img = PNMImage(size, size, 4)
    img.alphaFill(0.0)
    radius = size * radius_ratio
    cx0, cy0 = radius, radius
    cx1, cy1 = size - radius, radius
    cx2, cy2 = radius, size - radius
    cx3, cy3 = size - radius, size - radius

    for y in range(size):
        for x in range(size):
            inside = True
            # Zones de coin : distance au centre du cercle correspondant
            if x < radius and y < radius:
                inside = (x - cx0) ** 2 + (y - cy0) ** 2 <= radius ** 2
            elif x > size - radius and y < radius:
                inside = (x - cx1) ** 2 + (y - cy1) ** 2 <= radius ** 2
            elif x < radius and y > size - radius:
                inside = (x - cx2) ** 2 + (y - cy2) ** 2 <= radius ** 2
            elif x > size - radius and y > size - radius:
                inside = (x - cx3) ** 2 + (y - cy3) ** 2 <= radius ** 2

            if not inside:
                continue

            is_border = False
            if border is not None:
                d = border_px
                if x < d or y < d or x >= size - d or y >= size - d:
                    is_border = True
                # bord arrondi aussi dans les coins (verification rayon-d)
                if x < radius and y < radius and (x - cx0) ** 2 + (y - cy0) ** 2 > (radius - d) ** 2:
                    is_border = True
                elif x > size - radius and y < radius and (x - cx1) ** 2 + (y - cy1) ** 2 > (radius - d) ** 2:
                    is_border = True
                elif x < radius and y > size - radius and (x - cx2) ** 2 + (y - cy2) ** 2 > (radius - d) ** 2:
                    is_border = True
                elif x > size - radius and y > size - radius and (x - cx3) ** 2 + (y - cy3) ** 2 > (radius - d) ** 2:
                    is_border = True

            color = border if is_border else fill
            img.setXelA(x, y, color[0], color[1], color[2], color[3])

    tex = Texture()
    tex.load(img)
    tex.setMagfilter(SamplerState.FT_linear)
    tex.setMinfilter(SamplerState.FT_linear)
    _cache[key] = tex
    return tex


def make_hover_glow_texture(size=128, color=(0.580, 0.820, 0.745), grid_color=(0.580, 0.820, 0.745)):
    """Reproduit l'effet du bouton Uiverse : dégradé radial doux au centre
    + grille de points fine, colorés avec la palette du projet."""
    key = ("hover_glow", size, color, grid_color)
    if key in _cache:
        return _cache[key]

    img = PNMImage(size, size, 4)
    img.alphaFill(0.0)
    center = size / 2
    max_dist = size / 2
    cell = max(6, size // 9)  # taille de cellule ~ equivalent "15px" du CSS a l'echelle du bouton

    for y in range(size):
        for x in range(size):
            dist = math.hypot(x - center, y - center)
            radial_alpha = max(0.0, 1.0 - (dist / max_dist)) ** 1.6 * 0.55

            grid_alpha = 0.0
            if x % cell == 0 or y % cell == 0:
                grid_alpha = 0.16 * (1.0 - dist / (max_dist * 1.3))
                grid_alpha = max(0.0, grid_alpha)

            alpha = min(1.0, radial_alpha + grid_alpha)
            if alpha <= 0.001:
                continue
            img.setXelA(x, y, color[0], color[1], color[2], alpha)

    tex = Texture()
    tex.load(img)
    tex.setMagfilter(SamplerState.FT_linear)
    tex.setMinfilter(SamplerState.FT_linear)
    tex.setWrapU(SamplerState.WM_clamp)
    tex.setWrapV(SamplerState.WM_clamp)
    _cache[key] = tex
    return tex


def make_gradient_texture(size=256, top=(1, 1, 1, 1), bottom=(0.855, 0.941, 0.933, 1)):
    """Dégradé vertical simple, utilisé pour des fonds de carte élégants."""
    key = ("gradient", size, top, bottom)
    if key in _cache:
        return _cache[key]

    img = PNMImage(4, size, 4)
    for y in range(size):
        t = y / (size - 1)
        r = top[0] * (1 - t) + bottom[0] * t
        g = top[1] * (1 - t) + bottom[1] * t
        b = top[2] * (1 - t) + bottom[2] * t
        a = top[3] * (1 - t) + bottom[3] * t
        for x in range(4):
            img.setXelA(x, y, r, g, b, a)

    tex = Texture()
    tex.load(img)
    tex.setMagfilter(SamplerState.FT_linear)
    tex.setMinfilter(SamplerState.FT_linear)
    _cache[key] = tex
    return tex
