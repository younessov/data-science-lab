"""
BasePanel
---------
Classe de base pour tous les écrans. La barre de navigation n'a plus
de fond permanent : au survol, un halo radial + une grille de points
(recréant l'effet du bouton Uiverse fourni, avec la palette du projet)
apparaissent en fondu grâce à un intervalle Panda3D. La page active est
signalée par un fin trait d'accent sous son libellé.
"""

from direct.gui.DirectGui import DirectFrame, DirectButton, DGG
from direct.interval.LerpInterval import LerpColorScaleInterval
from panda3d.core import TransparencyAttrib
from view import theme, textures
from view.fonts import get_font

NAV_ITEMS = [
    ("Accueil", "home"),
    ("Upload", "upload"),
    ("Dashboard", "dashboard"),
    ("Prétraitement", "preprocessing"),
    ("Entraînement", "training"),
    ("Résultats", "results"),
]

TOPBAR_TOP = 0.96
TOPBAR_BOTTOM = 0.85
BUTTON_HEIGHT = 0.11
BUTTON_WIDTH = 0.5

CONTENT_TOP = TOPBAR_BOTTOM - 0.06


class BasePanel:
    def __init__(self, app):
        self.app = app
        self.frame = DirectFrame(
            frameColor=theme.PANEL_BG,
            frameSize=(-1.7, 1.7, -1.0, 1.0),
            pos=(0, 0, 0),
        )
        self.frame.setTransparency(TransparencyAttrib.MAlpha)
        self.frame.hide()
        self._hover_intervals = {}
        self._fade_interval = None
        self.build()

    def build(self):
        """A redefinir dans chaque sous-classe."""
        pass

    def show(self):
        self.frame.show()
        if self._fade_interval:
            self._fade_interval.finish()
        self.frame.setColorScale(1, 1, 1, 0)
        self._fade_interval = LerpColorScaleInterval(self.frame, 0.28, (1, 1, 1, 1), startColorScale=(1, 1, 1, 0))
        self._fade_interval.start()

    def hide(self):
        self.frame.hide()

    def nav_bar(self, active=None):
        n = len(NAV_ITEMS)
        spacing = 3.1 / (n - 1)
        start_x = -((n - 1) / 2) * spacing
        z = (TOPBAR_TOP + TOPBAR_BOTTOM) / 2

        hover_tex = textures.make_hover_glow_texture(size=160)
        font = get_font(self.app, "semibold")

        for i, (text, key) in enumerate(NAV_ITEMS):
            is_active = key == active
            x = start_x + i * spacing

            # Fond de survol : SÉPARÉ du bouton, pour que l'animation de
            # fondu ne touche jamais le texte (qui doit rester lisible en
            # permanence, ce n'était pas le cas avant : le texte était un
            # enfant du bouton et héritait de son colorScale à 0).
            glow = DirectFrame(
                parent=self.frame,
                frameColor=(1, 1, 1, 1),
                frameTexture=hover_tex,
                frameSize=(-BUTTON_WIDTH / 2, BUTTON_WIDTH / 2, -BUTTON_HEIGHT / 2, BUTTON_HEIGHT / 2),
                pos=(x, 0, z),
            )
            glow.setTransparency(TransparencyAttrib.MAlpha)
            glow.setColorScale(1, 1, 1, 0)  # halo invisible au repos, révélé au survol

            btn = DirectButton(
                parent=self.frame,
                text=text,
                text_scale=0.033,
                text_fg=theme.CHARCOAL,
                text_font=font,
                frameColor=(1, 1, 1, 0),  # zone cliquable transparente, toujours au-dessus du halo
                frameSize=(-BUTTON_WIDTH / 2, BUTTON_WIDTH / 2, -BUTTON_HEIGHT / 2, BUTTON_HEIGHT / 2),
                pos=(x, 0, z),
                relief=DGG.FLAT,
                pressEffect=1,
                command=self.app.show_panel,
                extraArgs=[key],
            )
            btn.setTransparency(TransparencyAttrib.MAlpha)
            # Le texte du bouton reste à alpha 1 en permanence : pas de
            # setColorScale ici.

            self._bind_hover(btn, glow, key)

            if is_active:
                # Indicateur persistant de la page active : fin trait d'accent
                DirectFrame(
                    parent=self.frame,
                    frameColor=theme.NAV_ACCENT_LINE,
                    frameSize=(-BUTTON_WIDTH / 2 + 0.06, BUTTON_WIDTH / 2 - 0.06, -0.004, 0.004),
                    pos=(x, 0, z - BUTTON_HEIGHT / 2 + 0.01),
                )

    def _bind_hover(self, btn, glow, key):
        def on_enter(_event):
            self._stop_hover_interval(key)
            ival = LerpColorScaleInterval(glow, 0.18, (1, 1, 1, 1), startColorScale=(1, 1, 1, 0))
            self._hover_intervals[key] = ival
            ival.start()

        def on_exit(_event):
            self._stop_hover_interval(key)
            ival = LerpColorScaleInterval(glow, 0.22, (1, 1, 1, 0), startColorScale=(1, 1, 1, 1))
            self._hover_intervals[key] = ival
            ival.start()

        btn.bind(DGG.ENTER, on_enter)
        btn.bind(DGG.EXIT, on_exit)

    def _stop_hover_interval(self, key):
        old = self._hover_intervals.get(key)
        if old is not None:
            old.finish()
