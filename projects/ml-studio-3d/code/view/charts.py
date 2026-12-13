"""
Charts
------
Petits graphiques 2D rendus directement avec des primitives Panda3D
(rectangles, lignes) — pas des images statiques — avec une animation
de croissance des barres, pour donner de la vie aux résultats.
"""

from direct.gui.DirectGui import DirectFrame, DirectLabel
from direct.interval.LerpInterval import LerpScaleInterval
from direct.interval.MetaInterval import Sequence
from direct.interval.FunctionInterval import Wait
from panda3d.core import TextNode, LineSegs, NodePath
from view import theme
from view.fonts import get_font


def bar_chart(parent, app, data, pos, width, height, title=None, value_fmt="{:.2f}", stagger=0.06):
    """data: liste de tuples (label, valeur). Les barres poussent depuis
    zéro avec un léger décalage temporel entre elles (effet 'vivant')."""
    font_regular = get_font(app, "regular")
    font_bold = get_font(app, "semibold")

    container = DirectFrame(parent=parent, frameColor=(0, 0, 0, 0), pos=pos)

    if not data:
        DirectLabel(
            parent=container, text="Pas de données à représenter.",
            text_scale=0.035, text_fg=theme.TEXT_MUTED, text_font=font_regular,
            frameColor=(0, 0, 0, 0), pos=(0, 0, 0),
        )
        return container

    if title:
        DirectLabel(
            parent=container, text=title, text_scale=0.04, text_fg=theme.TEXT_TITLE,
            text_font=font_bold, frameColor=(0, 0, 0, 0),
            pos=(-width / 2, 0, height / 2 + 0.05), text_align=TextNode.ALeft,
        )

    values = [v for _, v in data]
    max_val = max(values) if values else 1
    max_val = max_val if max_val > 0 else 1

    n = len(data)
    gap = 0.03
    bar_width = (width - gap * (n - 1)) / n
    baseline_y = -height / 2

    DirectFrame(
        parent=container, frameColor=theme.CHART_GRID,
        frameSize=(-width / 2, width / 2, -0.002, 0.002), pos=(0, 0, baseline_y),
    )

    for i, (label, value) in enumerate(data):
        x = -width / 2 + bar_width / 2 + i * (bar_width + gap)
        bar_height = (value / max_val) * (height - 0.25)
        bar_height = max(bar_height, 0.005)

        bar = DirectFrame(
            parent=container,
            frameColor=theme.CHART_BAR if i % 2 == 0 else theme.CHART_BAR_ALT,
            frameSize=(-bar_width / 2, bar_width / 2, 0, 1),
            pos=(x, 0, baseline_y),
        )
        bar.setScale(1, 1, bar_height)

        anim = Sequence(Wait(i * stagger), LerpScaleInterval(bar, 0.45, (1, 1, bar_height), startScale=(1, 1, 0.001)))
        anim.start()

        DirectLabel(
            parent=container, text=value_fmt.format(value), text_scale=0.03,
            text_fg=theme.TEXT_TITLE, text_font=font_bold, frameColor=(0, 0, 0, 0),
            pos=(x, 0, baseline_y + bar_height + 0.04),
        )
        DirectLabel(
            parent=container, text=str(label), text_scale=0.028,
            text_fg=theme.TEXT_BODY, text_font=font_regular, frameColor=(0, 0, 0, 0),
            pos=(x, 0, baseline_y - 0.05), text_wordwrap=8,
        )

    return container


def confusion_matrix_heatmap(parent, app, matrix, pos, size=0.9, labels=None):
    """Matrice de confusion affichée comme une grille colorée (heatmap),
    plus lisible qu'une liste de nombres bruts."""
    font_regular = get_font(app, "regular")
    font_bold = get_font(app, "semibold")

    container = DirectFrame(parent=parent, frameColor=(0, 0, 0, 0), pos=pos)

    n = len(matrix)
    if n == 0:
        return container

    flat_max = max(max(row) for row in matrix) or 1
    cell = size / n

    DirectLabel(
        parent=container, text="Matrice de confusion", text_scale=0.038,
        text_fg=theme.TEXT_TITLE, text_font=font_bold, frameColor=(0, 0, 0, 0),
        pos=(0, 0, size / 2 + 0.06),
    )

    for r in range(n):
        for c in range(n):
            value = matrix[r][c]
            t = value / flat_max if flat_max else 0
            color = theme.heatmap_color(t)
            x = -size / 2 + cell / 2 + c * cell
            y = size / 2 - cell / 2 - r * cell

            DirectFrame(
                parent=container, frameColor=color,
                frameSize=(-cell / 2 + 0.004, cell / 2 - 0.004, -cell / 2 + 0.004, cell / 2 - 0.004),
                pos=(x, 0, y),
            )
            text_color = theme.WHITE if t > 0.55 else theme.CHARCOAL
            DirectLabel(
                parent=container, text=str(value), text_scale=min(0.05, cell * 0.4),
                text_fg=text_color, text_font=font_bold, frameColor=(0, 0, 0, 0),
                pos=(x, 0, y - 0.012),
            )

    DirectLabel(
        parent=container, text="Lignes = classes réelles   |   Colonnes = classes prédites",
        text_scale=0.026, text_fg=theme.TEXT_MUTED, text_font=font_regular,
        frameColor=(0, 0, 0, 0), pos=(0, 0, -size / 2 - 0.07),
    )

    return container


class LiveLineChart:
    """Courbe qui se met à jour en direct pendant l'entraînement (une
    valeur par époque). Redessine la polyligne à chaque nouveau point ;
    peu coûteux car le nombre de points reste faible (quelques dizaines)."""

    def __init__(self, parent, app, pos, width, height, title="", y_label=""):
        self.parent = parent
        self.width = width
        self.height = height
        self.points = []
        self.font_regular = get_font(app, "regular")
        self.font_bold = get_font(app, "semibold")

        self.container = DirectFrame(parent=parent, frameColor=(0, 0, 0, 0), pos=pos)
        self.title_label = DirectLabel(
            parent=self.container, text=title, text_scale=0.036,
            text_fg=theme.TEXT_TITLE, text_font=self.font_bold,
            frameColor=(0, 0, 0, 0), pos=(-width / 2, 0, height / 2 + 0.05),
            text_align=TextNode.ALeft,
        )
        self.value_label = DirectLabel(
            parent=self.container, text="", text_scale=0.034,
            text_fg=theme.SUCCESS_TEXT, text_font=self.font_bold,
            frameColor=(0, 0, 0, 0), pos=(width / 2, 0, height / 2 + 0.05),
            text_align=TextNode.ARight,
        )
        DirectFrame(
            parent=self.container, frameColor=theme.CHART_GRID,
            frameSize=(-width / 2, width / 2, -0.002, 0.002), pos=(0, 0, -height / 2),
        )
        self._line_np = NodePath("empty")
        self.y_label = y_label

    def reset(self):
        self.points = []
        self._line_np.removeNode()
        self._line_np = NodePath("empty")
        self.value_label["text"] = ""

    def add_point(self, value):
        self.points.append(value)
        self._redraw()
        self.value_label["text"] = f"{self.y_label} {value:.4f}" if self.y_label else f"{value:.4f}"

    def _redraw(self):
        self._line_np.removeNode()
        if len(self.points) < 2:
            return

        vmin, vmax = min(self.points), max(self.points)
        span = (vmax - vmin) or 1.0

        ls = LineSegs()
        ls.setThickness(2.5)
        ls.setColor(*theme.CHART_BAR)

        n = len(self.points)
        for i, val in enumerate(self.points):
            x = -self.width / 2 + (i / max(1, n - 1)) * self.width
            y = -self.height / 2 + ((val - vmin) / span) * self.height
            if i == 0:
                ls.moveTo(x, 0, y)
            else:
                ls.drawTo(x, 0, y)

        self._line_np = self.container.attachNewNode(ls.create())

    def destroy(self):
        self._line_np.removeNode()
        self.container.destroy()
