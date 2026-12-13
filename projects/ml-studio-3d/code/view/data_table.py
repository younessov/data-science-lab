"""
DataTable
---------
Tableau de données paginé, avec en-tête coloré, lignes zébrées et
navigation Précédent/Suivant. Accepte soit un DataFrame pandas (aperçu
du dataset uploadé), soit une liste de colonnes/lignes brute (tableaux
de synthèse construits par la View, ex. Dashboard).

CONVENTION DE COORDONNÉES (important pour éviter les chevauchements) :
`pos` désigne le HAUT du tableau (bord supérieur de l'en-tête), et tout
le contenu se déploie vers le BAS à partir de ce point. `self.total_height`
est calculé et exposé après construction : les appelants doivent
positionner tout élément suivant à `pos.z - table.total_height` ou plus
bas, jamais deviner une valeur.
"""

from direct.gui.DirectGui import DirectFrame, DirectLabel, DirectButton, DGG
from panda3d.core import TextNode
from view import theme, textures
from view.fonts import get_font

MAX_DISPLAY_COLUMNS = 6
CELL_TEXT_SCALE = 0.03
HEADER_TEXT_SCALE = 0.032

HEADER_H = 0.09
ROW_H = 0.082
HEADER_TO_ROWS_GAP = 0.05
ROWS_TO_FOOTER_GAP = 0.08
FOOTER_H = 0.09


def _format_cell(value):
    if isinstance(value, float):
        return f"{value:.3f}" if abs(value) < 1e6 else f"{value:.2e}"
    text = str(value)
    return text if len(text) <= 14 else text[:12] + "…"


class DataTable:
    def __init__(self, parent, app, pos, width, rows_per_page=6):
        """pos : (x, y, z) où z est le bord SUPÉRIEUR du tableau.
        width : largeur totale du tableau.
        rows_per_page : nombre de lignes visibles par page (détermine la
        hauteur totale, exposée ensuite via self.total_height)."""
        self.parent = parent
        self.app = app
        self.pos = pos
        self.width = width
        self.rows_per_page = rows_per_page

        self.total_height = (
            HEADER_H + HEADER_TO_ROWS_GAP + rows_per_page * ROW_H + ROWS_TO_FOOTER_GAP + FOOTER_H
        )

        self._columns = []
        self._rows = []
        self.page = 0
        self.total_pages = 1

        self.container = DirectFrame(parent=parent, frameColor=(0, 0, 0, 0), pos=pos)
        self._row_widgets = []
        self._header_widgets = []
        self.font_regular = get_font(app, "regular")
        self.font_bold = get_font(app, "semibold")

        footer_z = -(HEADER_H + HEADER_TO_ROWS_GAP + rows_per_page * ROW_H + ROWS_TO_FOOTER_GAP + FOOTER_H / 2)

        self.page_label = DirectLabel(
            parent=self.container, text="", text_scale=0.03,
            text_fg=theme.TEXT_MUTED, text_font=self.font_regular,
            frameColor=(0, 0, 0, 0), pos=(0, 0, footer_z),
        )
        nav_tex = textures.make_rounded_rect_texture(
            size=96, fill=theme.WHITE, border=theme.ASH_GREY, border_px=4
        )
        self.prev_btn = DirectButton(
            parent=self.container, text="< Préc.", text_scale=0.028,
            text_fg=theme.CHARCOAL, text_font=self.font_regular,
            frameColor=theme.WHITE, frameTexture=nav_tex,
            frameSize=(-0.2, 0.2, -0.04, 0.04),
            pos=(-width / 2 + 0.26, 0, footer_z),
            relief=DGG.FLAT, pressEffect=1, command=self.prev_page,
        )
        self.next_btn = DirectButton(
            parent=self.container, text="Suiv. >", text_scale=0.028,
            text_fg=theme.CHARCOAL, text_font=self.font_regular,
            frameColor=theme.WHITE, frameTexture=nav_tex,
            frameSize=(-0.2, 0.2, -0.04, 0.04),
            pos=(width / 2 - 0.26, 0, footer_z),
            relief=DGG.FLAT, pressEffect=1, command=self.next_page,
        )

    # ---- Sources de données ----
    def set_dataframe(self, df):
        """Aperçu direct d'un DataFrame pandas (ex. dataset uploadé)."""
        if df is None:
            self.set_rows([], [])
            return
        columns = list(df.columns)
        rows = [[row[col] for col in columns] for _, row in df.iterrows()]
        self.set_rows(columns, rows)

    def set_rows(self, columns, rows):
        """Données tabulaires génériques (colonnes + lignes), utilisées
        pour les tableaux de synthèse construits par la View elle-même."""
        self._columns = list(columns)
        self._rows = list(rows)
        self.page = 0
        n_rows = len(self._rows)
        self.total_pages = max(1, (n_rows + self.rows_per_page - 1) // self.rows_per_page)
        self._render()

    def next_page(self):
        if self.page < self.total_pages - 1:
            self.page += 1
            self._render()

    def prev_page(self):
        if self.page > 0:
            self.page -= 1
            self._render()

    def _clear(self):
        for w in self._row_widgets + self._header_widgets:
            w.destroy()
        self._row_widgets = []
        self._header_widgets = []

    def _render(self):
        self._clear()

        if not self._columns or not self._rows:
            self.page_label["text"] = "Aucune donnée à afficher."
            return

        columns = self._columns[:MAX_DISPLAY_COLUMNS]
        extra_cols = len(self._columns) - len(columns)
        col_width = (self.width - 0.1) / max(1, len(columns))

        header_z = -HEADER_H / 2
        header_bg = DirectFrame(
            parent=self.container,
            frameColor=theme.TABLE_HEADER_BG,
            frameSize=(-self.width / 2 + 0.03, self.width / 2 - 0.03, -HEADER_H / 2, HEADER_H / 2),
            pos=(0, 0, header_z),
        )
        self._header_widgets.append(header_bg)

        for i, col in enumerate(columns):
            x = -self.width / 2 + 0.06 + i * col_width
            lbl = DirectLabel(
                parent=self.container, text=str(col), text_scale=HEADER_TEXT_SCALE,
                text_fg=theme.TABLE_HEADER_TEXT, text_font=self.font_bold,
                frameColor=(0, 0, 0, 0), pos=(x, 0, header_z - 0.01),
                text_align=TextNode.ALeft,
            )
            self._header_widgets.append(lbl)

        if extra_cols > 0:
            note = DirectLabel(
                parent=self.container,
                text=f"(+{extra_cols} autres colonnes non affichées)",
                text_scale=0.024, text_fg=theme.TEXT_MUTED, text_font=self.font_regular,
                frameColor=(0, 0, 0, 0), pos=(0, 0, -HEADER_H - 0.03),
            )
            self._header_widgets.append(note)

        start = self.page * self.rows_per_page
        end = min(start + self.rows_per_page, len(self._rows))
        top_row_z = -(HEADER_H + HEADER_TO_ROWS_GAP + ROW_H / 2)

        for r_idx, row_i in enumerate(range(start, end)):
            row = self._rows[row_i]
            z = top_row_z - r_idx * ROW_H
            bg_color = theme.TABLE_ROW_BG_A if r_idx % 2 == 0 else theme.TABLE_ROW_BG_B
            row_bg = DirectFrame(
                parent=self.container, frameColor=bg_color,
                frameSize=(-self.width / 2 + 0.03, self.width / 2 - 0.03, -ROW_H / 2 + 0.008, ROW_H / 2 - 0.008),
                pos=(0, 0, z),
            )
            self._row_widgets.append(row_bg)

            for i in range(len(columns)):
                x = -self.width / 2 + 0.06 + i * col_width
                value = row[i] if i < len(row) else ""
                cell = DirectLabel(
                    parent=self.container, text=_format_cell(value),
                    text_scale=CELL_TEXT_SCALE, text_fg=theme.TEXT_BODY,
                    text_font=self.font_regular, frameColor=(0, 0, 0, 0),
                    pos=(x, 0, z - 0.008), text_align=TextNode.ALeft,
                )
                self._row_widgets.append(cell)

        self.page_label["text"] = f"Page {self.page + 1} / {self.total_pages}  ·  {len(self._rows)} lignes au total"

    def destroy(self):
        self._clear()
        self.container.destroy()
