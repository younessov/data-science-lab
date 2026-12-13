"""
Widgets
-------
Composants réutilisables avec un rendu 2026 : coins arrondis (textures
procédurales), typographie Poppins, et micro-animations Panda3D au
survol (fondu + léger agrandissement), plutôt que de simples aplats de
couleur.
"""

from direct.gui.DirectGui import DirectFrame, DirectButton, DGG
from direct.interval.LerpInterval import LerpScaleInterval, LerpColorScaleInterval
from panda3d.core import TextNode, TransparencyAttrib
from view import theme, textures
from view.fonts import get_font

_measurer = TextNode("button_text_measurer")

_active_intervals = {}


def _fit_button_text(text, available_width, base_scale, min_scale=0.024):
    """Renvoie (texte, échelle) qui tient dans available_width, en
    mesurant réellement la largeur avec TextNode.calcWidth()."""
    candidate = text.upper()
    _measurer.setText(candidate)
    raw_width = _measurer.calcWidth(candidate)
    width_at_base = raw_width * base_scale
    if width_at_base <= available_width or raw_width == 0:
        return candidate, base_scale

    scale = available_width / raw_width if raw_width > 0 else base_scale
    scale = max(min_scale, min(base_scale, scale))
    return candidate, scale


def make_button(
    parent,
    text,
    pos,
    command,
    app=None,
    extra_args=None,
    kind="primary",
    width=0.7,
    height=0.13,
    text_scale=0.042,
):
    """Bouton à coins arrondis (texture procédurale) avec micro-animation
    de survol (fondu de couleur + léger agrandissement).

    kind: 'primary' (bordure Pearl Aqua) ou 'secondary' (bordure Ash Grey).
    """
    border_color = theme.PEARL_AQUA if kind == "primary" else theme.ASH_GREY
    hover_fill = theme.PEARL_AQUA if kind == "primary" else theme.LIGHT_CYAN
    text_color = theme.CHARCOAL

    tex_size = 160
    normal_tex = textures.make_rounded_rect_texture(
        size=tex_size, fill=theme.WHITE, border=border_color, border_px=5
    )
    hover_tex = textures.make_rounded_rect_texture(
        size=tex_size, fill=hover_fill, border=border_color, border_px=5
    )

    inner_padding = 0.06
    available_width = width - 2 * inner_padding
    final_text, final_scale = _fit_button_text(text, available_width, text_scale)

    font = get_font(app, "semibold") if app else None

    btn = DirectButton(
        parent=parent,
        text=final_text,
        text_scale=final_scale,
        text_fg=text_color,
        text_font=font,
        frameColor=(1, 1, 1, 1),
        frameTexture=normal_tex,
        frameSize=(-width / 2, width / 2, -height / 2, height / 2),
        pos=pos,
        relief=DGG.FLAT,
        pressEffect=1,
        command=command,
        extraArgs=extra_args or [],
    )
    btn.setTransparency(TransparencyAttrib.MAlpha)

    key = id(btn)

    def on_enter(_event):
        old = _active_intervals.get(key)
        if old:
            old.finish()
        btn["frameTexture"] = hover_tex
        ival = LerpScaleInterval(btn, 0.12, (1.045, 1.045, 1.045), startScale=(1, 1, 1))
        _active_intervals[key] = ival
        ival.start()

    def on_exit(_event):
        old = _active_intervals.get(key)
        if old:
            old.finish()
        btn["frameTexture"] = normal_tex
        ival = LerpScaleInterval(btn, 0.12, (1, 1, 1), startScale=(1.045, 1.045, 1.045))
        _active_intervals[key] = ival
        ival.start()

    btn.bind(DGG.ENTER, on_enter)
    btn.bind(DGG.EXIT, on_exit)

    return btn


def make_dropdown(parent, items, pos, app=None, scale=0.05, initialitem=0, width=1.0):
    """DirectOptionMenu stylé : fond arrondi, police Poppins, item survolé
    en Pearl Aqua clair."""
    from direct.gui.DirectGui import DirectOptionMenu

    tex = textures.make_rounded_rect_texture(
        size=160, fill=theme.WHITE, border=theme.ASH_GREY, border_px=5
    )
    font = get_font(app, "regular") if app else None

    menu = DirectOptionMenu(
        parent=parent,
        items=items,
        initialitem=initialitem,
        scale=scale,
        pos=pos,
        text_fg=theme.CHARCOAL,
        text_font=font,
        frameColor=(1, 1, 1, 1),
        frameTexture=tex,
        popupMarker_frameColor=theme.ASH_GREY,
        item_frameColor=theme.WHITE,
        item_text_fg=theme.CHARCOAL,
        highlightColor=theme.LIGHT_CYAN,
        relief=DGG.FLAT,
    )
    menu.setTransparency(TransparencyAttrib.MAlpha)
    return menu


def make_stat_card(parent, app, pos, width, height, value_text, label_text, accent=True):
    """Petite carte statistique (grand chiffre + libellé), coins arrondis.
    Retourne (card, value_label, caption_label) pour permettre les mises
    à jour ultérieures sans avoir à retraverser l'arbre de scène."""
    tex = textures.make_rounded_rect_texture(
        size=160, fill=theme.WHITE, border=theme.PEARL_AQUA if accent else theme.ASH_GREY, border_px=5
    )
    card = DirectFrame(
        parent=parent, frameColor=(1, 1, 1, 1), frameTexture=tex,
        frameSize=(-width / 2, width / 2, -height / 2, height / 2), pos=pos,
    )
    card.setTransparency(TransparencyAttrib.MAlpha)
    from direct.gui.DirectGui import DirectLabel
    value_label = DirectLabel(
        parent=card, text=value_text, text_scale=0.06, text_fg=theme.TEXT_TITLE,
        text_font=get_font(app, "bold"), frameColor=(0, 0, 0, 0), pos=(0, 0, 0.03),
    )
    caption_label = DirectLabel(
        parent=card, text=label_text, text_scale=0.03, text_fg=theme.TEXT_MUTED,
        text_font=get_font(app, "regular"), frameColor=(0, 0, 0, 0), pos=(0, 0, -0.05),
    )
    return card, value_label, caption_label


class SegmentedControl:
    """Sélecteur en 'pilules' (segmented control) : remplace les menus
    déroulants pour les choix à peu d'options, avec un rendu 2026 plutôt
    que la liste système classique."""

    def __init__(self, parent, app, options, pos, width=1.0, height=0.1, on_change=None, initial_index=0):
        self.parent = parent
        self.app = app
        self.options = options
        self.pos = pos
        self.width = width
        self.height = height
        self.on_change = on_change
        self.selected_index = initial_index

        self.container = DirectFrame(parent=parent, frameColor=(0, 0, 0, 0), pos=pos)
        self._buttons = []
        self._build()

    def _build(self):
        for b in self._buttons:
            b.destroy()
        self._buttons = []

        n = len(self.options)
        seg_w = self.width / n
        font = get_font(self.app, "semibold")

        for i, opt in enumerate(self.options):
            is_sel = i == self.selected_index
            fill = theme.PEARL_AQUA if is_sel else theme.WHITE
            border = theme.PEARL_AQUA if is_sel else theme.ASH_GREY
            tex = textures.make_rounded_rect_texture(size=128, fill=fill, border=border, border_px=4)
            x = -self.width / 2 + seg_w / 2 + i * seg_w

            final_text, final_scale = _fit_button_text(str(opt), seg_w - 0.05, 0.032)

            btn = DirectButton(
                parent=self.container, text=final_text, text_scale=final_scale,
                text_fg=theme.CHARCOAL, text_font=font,
                frameColor=(1, 1, 1, 1), frameTexture=tex,
                frameSize=(-seg_w / 2 + 0.01, seg_w / 2 - 0.01, -self.height / 2, self.height / 2),
                pos=(x, 0, 0), relief=DGG.FLAT, pressEffect=1,
                command=self._select, extraArgs=[i],
            )
            btn.setTransparency(TransparencyAttrib.MAlpha)
            self._buttons.append(btn)

    def _select(self, index):
        if index == self.selected_index:
            return
        self.selected_index = index
        self._build()
        if self.on_change:
            self.on_change(self.options[index])

    def get(self):
        return self.options[self.selected_index]

    def set_options(self, options, initial_index=0):
        self.options = options
        self.selected_index = min(initial_index, len(options) - 1) if options else 0
        self._build()

    def destroy(self):
        for b in self._buttons:
            b.destroy()
        self.container.destroy()


def make_slider(parent, range_, value, pos, scale=0.42, page_size=1):
    from direct.gui.DirectGui import DirectSlider

    return DirectSlider(
        parent=parent,
        range=range_,
        value=value,
        pageSize=page_size,
        pos=pos,
        scale=scale,
        frameColor=theme.ASH_GREY,
        thumb_frameColor=theme.PEARL_AQUA,
        thumb_relief=DGG.FLAT,
    )
