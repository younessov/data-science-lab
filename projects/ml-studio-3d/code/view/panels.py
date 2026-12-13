"""
Panels
------
Couche VIEW : un panel par écran. Chaque panel n'appelle QUE
self.app.controller (jamais le Model directement).
"""

import webbrowser

from direct.gui.DirectGui import DirectLabel, DirectFrame, DGG
from panda3d.core import TextNode, TransparencyAttrib

from view.base_panel import BasePanel, CONTENT_TOP
from view import theme, textures
from view.widgets import make_button, make_dropdown, make_slider, make_stat_card, SegmentedControl, _fit_button_text
from view.data_table import DataTable, HEADER_H, ROW_H, HEADER_TO_ROWS_GAP, ROWS_TO_FOOTER_GAP, FOOTER_H
from view.charts import bar_chart, confusion_matrix_heatmap, LiveLineChart
from view.fonts import get_font


def _table_height(rows_per_page):
    """Calcule la hauteur totale exacte qu'occupera une DataTable, sans
    avoir à la construire d'abord — permet de positionner les éléments
    suivants avec certitude plutôt que par estimation."""
    return HEADER_H + HEADER_TO_ROWS_GAP + rows_per_page * ROW_H + ROWS_TO_FOOTER_GAP + FOOTER_H


def _section_title(parent, app, text, pos, scale=0.055):
    """Titre de section avec un fin trait d'accent Pearl Aqua en dessous,
    police Poppins semi-gras — rendu plus soigné qu'un simple label."""
    lbl = DirectLabel(
        parent=parent, text=text, text_scale=scale, text_fg=theme.TEXT_TITLE,
        text_font=get_font(app, "bold"), frameColor=(0, 0, 0, 0), pos=pos,
    )
    x, _, z = pos
    DirectFrame(
        parent=parent, frameColor=theme.PEARL_AQUA,
        frameSize=(-0.12, 0.12, -0.003, 0.003), pos=(x, 0, z - scale * 1.3),
    )
    return lbl


# ------------------------------------------------------------------
# 0) HOME / ACCUEIL
# ------------------------------------------------------------------
class HomePanel(BasePanel):
    def build(self):
        self.nav_bar(active="home")

        DirectLabel(
            parent=self.frame, text="ML Studio 3D", text_scale=0.11,
            text_fg=theme.TEXT_TITLE, text_font=get_font(self.app, "bold"),
            frameColor=(0, 0, 0, 0), pos=(0, 0, CONTENT_TOP - 0.06),
        )
        DirectFrame(
            parent=self.frame, frameColor=theme.PEARL_AQUA,
            frameSize=(-0.35, 0.35, -0.004, 0.004), pos=(0, 0, CONTENT_TOP - 0.14),
        )
        DirectLabel(
            parent=self.frame,
            text="Une application 3D pour rendre le Machine Learning\naccessible à tous les niveaux",
            text_scale=0.04, text_fg=theme.TEXT_SUBTITLE, text_font=get_font(self.app, "regular"),
            frameColor=(0, 0, 0, 0), pos=(0, 0, CONTENT_TOP - 0.23), text_align=TextNode.ACenter,
        )

        _section_title(self.frame, self.app, "Comment ça marche ?", (-1.35, 0, CONTENT_TOP - 0.38), scale=0.048)

        steps = [
            ("1. Upload", "Chargez votre dataset au format CSV."),
            ("2. Dashboard", "Explorez les statistiques descriptives de vos données."),
            ("3. Prétraitement", "Nettoyez les valeurs manquantes et choisissez votre cible."),
            ("4. Entraînement", "Sélectionnez un algorithme et ajustez ses hyperparamètres."),
            ("5. Résultats", "Consultez les performances du modèle entraîné."),
        ]

        y = CONTENT_TOP - 0.5
        for title, desc in steps:
            DirectLabel(
                parent=self.frame, text=title, text_scale=0.04,
                text_fg=theme.TEXT_TITLE, text_font=get_font(self.app, "semibold"),
                frameColor=(0, 0, 0, 0), pos=(-1.35, 0, y), text_align=TextNode.ALeft,
            )
            DirectLabel(
                parent=self.frame, text=desc, text_scale=0.034,
                text_fg=theme.TEXT_BODY, text_font=get_font(self.app, "regular"),
                frameColor=(0, 0, 0, 0), pos=(-0.72, 0, y), text_align=TextNode.ALeft,
            )
            y -= 0.1

        # ---- Pied de page : 3 boutons alignés horizontalement ----
        footer_y = y - 0.14
        btn_width = 0.62
        gap = 0.06
        total = btn_width * 3 + gap * 2
        x0 = -total / 2 + btn_width / 2

        make_button(
            self.frame, "Doc Panda3D", (x0, 0, footer_y),
            command=lambda: webbrowser.open("https://docs.panda3d.org/"),
            app=self.app, kind="secondary", width=btn_width, height=0.13, text_scale=0.032,
        )
        make_button(
            self.frame, "Doc scikit-learn", (x0 + btn_width + gap, 0, footer_y),
            command=lambda: webbrowser.open("https://scikit-learn.org/stable/"),
            app=self.app, kind="secondary", width=btn_width, height=0.13, text_scale=0.032,
        )
        make_button(
            self.frame, "Commencer", (x0 + 2 * (btn_width + gap), 0, footer_y),
            command=self.app.show_panel, extra_args=["upload"],
            app=self.app, kind="primary", width=btn_width, height=0.13, text_scale=0.038,
        )


# ------------------------------------------------------------------
# 1) UPLOAD  (10 pts)
# ------------------------------------------------------------------
class UploadPanel(BasePanel):
    def build(self):
        self.nav_bar(active="upload")

        title_z = CONTENT_TOP - 0.05
        DirectLabel(
            parent=self.frame, text="Charger un Dataset", text_scale=0.06,
            text_fg=theme.TEXT_TITLE, text_font=get_font(self.app, "bold"),
            frameColor=(0, 0, 0, 0), pos=(0, 0, title_z),
        )

        format_z = title_z - 0.13
        DirectLabel(
            parent=self.frame,
            text="Formats acceptés : .csv, séparateur virgule ou point-virgule,\n"
                 "en-têtes en première ligne, encodage UTF-8 ou Latin-1.",
            text_scale=0.028, text_fg=theme.TEXT_SUBTITLE, text_font=get_font(self.app, "regular"),
            frameColor=(0, 0, 0, 0), pos=(0, 0, format_z), text_align=TextNode.ACenter,
        )

        # Le texte ci-dessus tient sur 2 lignes (≈ 0.09 de haut à cette
        # échelle) : le bouton est placé nettement en dessous, avec marge.
        button_z = format_z - 0.19
        make_button(
            self.frame, "Uploader un CSV", (0, 0, button_z),
            command=self.on_upload, app=self.app, kind="primary", width=0.55, height=0.11,
        )

        status_z = button_z - 0.14
        self.status_label = DirectLabel(
            parent=self.frame, text="Aucun dataset chargé.", text_scale=0.032,
            text_fg=theme.ERROR_TEXT, text_font=get_font(self.app, "regular"),
            frameColor=(0, 0, 0, 0), pos=(0, 0, status_z), text_wordwrap=48,
        )

        # Le tableau démarre nettement sous le statut (2 lignes possibles).
        table_top_z = status_z - 0.14
        self.table = DataTable(
            self.frame, self.app, pos=(0, 0, table_top_z),
            width=3.2, rows_per_page=5,
        )

    def on_upload(self):
        try:
            df = self.app.controller.upload_dataset()
        except Exception as e:
            self.status_label["text"] = (
                f"Impossible de lire ce fichier ({e}). "
                f"Vérifiez qu'il s'agit bien d'un CSV valide."
            )
            self.status_label["text_fg"] = theme.ERROR_TEXT
            return

        if df is not None:
            dm = self.app.controller.dataset_manager
            name = dm.filepath.split("/")[-1]
            self.status_label["text"] = (
                f"Dataset chargé : {name}  |  {df.shape[0]} lignes, {df.shape[1]} colonnes "
                f"(séparateur « {dm.detected_separator} »)"
            )
            self.status_label["text_fg"] = theme.SUCCESS_TEXT
            self.table.set_dataframe(df)
            self.app.panels["dashboard"].refresh()
            self.app.panels["preprocessing"].refresh()
        else:
            self.status_label["text"] = "Aucun fichier sélectionné."
            self.status_label["text_fg"] = theme.ERROR_TEXT


# ------------------------------------------------------------------
# 2) DASHBOARD  (10 pts) — cartes + tableau + graphique
# ------------------------------------------------------------------
class DashboardPanel(BasePanel):
    ROWS_PER_PAGE = 3

    def build(self):
        self.nav_bar(active="dashboard")

        title_z = CONTENT_TOP - 0.02
        DirectLabel(
            parent=self.frame, text="Dashboard", text_scale=0.058,
            text_fg=theme.TEXT_TITLE, text_font=get_font(self.app, "bold"),
            frameColor=(0, 0, 0, 0), pos=(-1.35, 0, title_z), text_align=TextNode.ALeft,
        )

        # ---- Rangée de cartes statistiques ----
        card_y = CONTENT_TOP - 0.19
        card_w = 0.95
        card_h = 0.18
        self.card_rows, self.card_rows_value, _ = make_stat_card(
            self.frame, self.app, (-1.05, 0, card_y), card_w, card_h, "—", "Lignes"
        )
        self.card_cols, self.card_cols_value, _ = make_stat_card(
            self.frame, self.app, (0, 0, card_y), card_w, card_h, "—", "Colonnes"
        )
        self.card_missing, self.card_missing_value, _ = make_stat_card(
            self.frame, self.app, (1.05, 0, card_y), card_w, card_h, "—", "Valeurs manquantes"
        )

        # ---- Tableau colonnes / types / manquantes ----
        section_title_z = card_y - 0.2
        _section_title(self.frame, self.app, "Détail des colonnes", (-1.35, 0, section_title_z), scale=0.04)

        table_top_z = section_title_z - 0.14
        self.table = DataTable(
            self.frame, self.app, pos=(0, 0, table_top_z),
            width=3.1, rows_per_page=self.ROWS_PER_PAGE,
        )
        table_bottom_z = table_top_z - self.table.total_height

        # ---- Graphique des valeurs manquantes : position calculée à
        # partir du bas RÉEL du tableau ci-dessus (jamais deviné). ----
        chart_height = 0.32
        chart_gap = 0.09
        # bar_chart utilise un ancrage AU CENTRE ; le haut visible (titre)
        # dépasse d'environ height/2 + 0.09 au-dessus de ce centre.
        self.chart_z = table_bottom_z - chart_gap - chart_height / 2 - 0.09
        self.chart_height = chart_height
        self.chart_container = None

    def refresh(self):
        stats = self.app.controller.get_stats()
        if not stats:
            self.card_rows_value["text"] = "0"
            self.card_cols_value["text"] = "0"
            self.card_missing_value["text"] = "0"
            self.table.set_rows([], [])
            return

        n_rows, n_cols = stats["shape"]
        total_missing = sum(stats["missing"].values())
        total_cells = n_rows * n_cols if n_rows and n_cols else 1
        missing_pct = 100 * total_missing / total_cells

        self.card_rows_value["text"] = str(n_rows)
        self.card_cols_value["text"] = str(n_cols)
        self.card_missing_value["text"] = f"{total_missing} ({missing_pct:.1f}%)"

        numeric_summary = stats["numeric_summary"]
        columns = ["Colonne", "Type", "Manquantes", "Moyenne", "Écart-type", "Min", "Max"]
        rows = []
        for col, dtype in stats["dtypes"].items():
            missing = stats["missing"].get(col, 0)
            if col in numeric_summary:
                s = numeric_summary[col]
                rows.append([col, dtype, missing, s["mean"], s["std"], s["min"], s["max"]])
            else:
                rows.append([col, dtype, missing, "-", "-", "-", "-"])
        self.table.set_rows(columns, rows)

        if self.chart_container is not None:
            self.chart_container.destroy()
            self.chart_container = None

        missing_data = [(col, count) for col, count in stats["missing"].items() if count > 0][:6]
        if missing_data:
            self.chart_container = bar_chart(
                self.frame, self.app, missing_data,
                pos=(0, 0, self.chart_z), width=2.9, height=self.chart_height,
                title="Valeurs manquantes par colonne", value_fmt="{:.0f}",
            )


# ------------------------------------------------------------------
# 3) PRÉTRAITEMENT  (10 pts) — segmented controls modernes
# ------------------------------------------------------------------
class PreprocessingPanel(BasePanel):
    MAX_CHIPS_DISPLAYED = 8
    LEFT_X = -0.85    # centre de la colonne gauche (contrôles)
    RIGHT_X = 0.85    # centre de la colonne droite (colonnes à exclure)
    COL_WIDTH = 1.55  # largeur utile de chaque colonne

    def build(self):
        self.nav_bar(active="preprocessing")
        title_z = CONTENT_TOP - 0.03
        DirectLabel(
            parent=self.frame, text="Prétraitement des Données", text_scale=0.05,
            text_fg=theme.TEXT_TITLE, text_font=get_font(self.app, "bold"),
            frameColor=(0, 0, 0, 0), pos=(0, 0, title_z),
        )

        col_top = title_z - 0.14

        # ---- Colonne gauche : contrôles ----
        self._row_label("Stratégie valeurs manquantes", (self.LEFT_X, 0, col_top))
        self.missing_control = SegmentedControl(
            self.frame, self.app, ["mean", "median", "drop"],
            pos=(self.LEFT_X, 0, col_top - 0.11), width=self.COL_WIDTH - 0.1, height=0.1,
        )

        target_label_z = col_top - 0.32
        self._row_label("Colonne cible (target)", (self.LEFT_X, 0, target_label_z))
        self.target_menu = make_dropdown(
            self.frame, ["-"], (self.LEFT_X, 0, target_label_z - 0.11), app=self.app, scale=0.048,
        )

        task_label_z = target_label_z - 0.32
        self._row_label("Type de tâche", (self.LEFT_X, 0, task_label_z))
        self.task_control = SegmentedControl(
            self.frame, self.app, ["classification", "regression"],
            pos=(self.LEFT_X, 0, task_label_z - 0.11), width=self.COL_WIDTH - 0.15, height=0.1,
        )

        status_z = task_label_z - 0.34
        self.status_label = DirectLabel(
            parent=self.frame, text="", text_scale=0.032, text_fg=theme.SUCCESS_TEXT,
            text_font=get_font(self.app, "regular"),
            frameColor=(0, 0, 0, 0), pos=(self.LEFT_X, 0, status_z),
            text_wordwrap=26, text_align=TextNode.ACenter,
        )

        make_button(
            self.frame, "Appliquer", (self.LEFT_X, 0, status_z - 0.22),
            command=self.apply, app=self.app, kind="primary", width=0.85, height=0.13,
        )

        # ---- Colonne droite : colonnes suggérées à l'exclusion ----
        self._row_label("Colonnes suggérées à exclure", (self.RIGHT_X, 0, col_top))
        self.exclusion_note = DirectLabel(
            parent=self.frame, text="Uploadez un dataset pour voir les suggestions.",
            text_scale=0.026, text_fg=theme.TEXT_MUTED, text_font=get_font(self.app, "regular"),
            frameColor=(0, 0, 0, 0), pos=(self.RIGHT_X, 0, col_top - 0.09),
            text_wordwrap=30, text_align=TextNode.ACenter,
        )
        self._chip_buttons = {}  # colonne -> (bouton, exclu: bool)
        self._excluded_set = set()
        self._chips_top_z = col_top - 0.22

    def _row_label(self, text, pos):
        DirectLabel(
            parent=self.frame, text=text, text_scale=0.036, text_fg=theme.TEXT_BODY,
            text_font=get_font(self.app, "semibold"),
            frameColor=(0, 0, 0, 0), pos=pos, text_align=TextNode.ACenter,
        )

    def _clear_chips(self):
        for btn, _ in self._chip_buttons.values():
            btn.destroy()
        self._chip_buttons = {}

    def refresh(self):
        cols = self.app.controller.dataset_manager.get_columns()
        if cols:
            self.target_menu["items"] = cols
            self.target_menu.set(0)

        self._clear_chips()
        roles = self.app.controller.get_column_roles()
        suggested = set(self.app.controller.get_suggested_exclusions())
        self._excluded_set = set(suggested)

        if not roles:
            self.exclusion_note["text"] = "Uploadez un dataset pour voir les suggestions."
            return

        displayed = list(roles.keys())[: self.MAX_CHIPS_DISPLAYED]
        extra = len(roles) - len(displayed)
        note = "Cliquez pour inclure/exclure une colonne (surlignée = exclue)."
        if extra > 0:
            note += f"  +{extra} non affichées."
        self.exclusion_note["text"] = note

        # Liste verticale à une seule colonne, dans la colonne droite :
        # aucune chance de chevaucher les contrôles de la colonne gauche.
        chip_w = self.COL_WIDTH - 0.1
        row_h = 0.1

        for i, col in enumerate(displayed):
            z = self._chips_top_z - i * row_h
            is_excluded = col in suggested
            btn = self._make_chip(col, roles[col]["role"], self.RIGHT_X, z, chip_w, is_excluded)
            self._chip_buttons[col] = (btn, is_excluded)

    def _make_chip(self, col_name, role, x, z, width, excluded):
        fill = theme.PEARL_AQUA if excluded else theme.WHITE
        border = theme.PEARL_AQUA if excluded else theme.ASH_GREY
        tex = textures.make_rounded_rect_texture(size=96, fill=fill, border=border, border_px=4)

        role_label = {
            "id_like": "identifiant", "free_text": "texte libre",
            "constant": "constante", "numeric": "numérique", "categorical": "catégorielle",
        }.get(role, role)
        display_text = f"{col_name}  ·  {role_label}"
        label_text, scale = _fit_button_text(display_text, width - 0.06, 0.028)

        from direct.gui.DirectGui import DirectButton
        btn = DirectButton(
            parent=self.frame, text=label_text, text_scale=scale,
            text_fg=theme.CHARCOAL, text_font=get_font(self.app, "regular"),
            frameColor=(1, 1, 1, 1), frameTexture=tex,
            frameSize=(-width / 2, width / 2, -0.042, 0.042),
            pos=(x, 0, z), relief=DGG.FLAT, pressEffect=1,
            command=self._toggle_chip, extraArgs=[col_name],
        )
        btn.setTransparency(TransparencyAttrib.MAlpha)
        return btn

    def _toggle_chip(self, col_name):
        btn, was_excluded = self._chip_buttons[col_name]
        now_excluded = not was_excluded
        fill = theme.PEARL_AQUA if now_excluded else theme.WHITE
        border = theme.PEARL_AQUA if now_excluded else theme.ASH_GREY
        tex = textures.make_rounded_rect_texture(size=96, fill=fill, border=border, border_px=4)
        btn["frameTexture"] = tex
        self._chip_buttons[col_name] = (btn, now_excluded)
        if now_excluded:
            self._excluded_set.add(col_name)
        else:
            self._excluded_set.discard(col_name)

    def apply(self):
        missing_strategy = self.missing_control.get()
        target = self.target_menu.get()
        task = self.task_control.get()

        if target == "-":
            self.status_label["text"] = "Veuillez d'abord uploader un dataset."
            self.status_label["text_fg"] = theme.ERROR_TEXT
            return

        if target in self._excluded_set:
            self.status_label["text"] = "La colonne cible ne peut pas être exclue."
            self.status_label["text_fg"] = theme.ERROR_TEXT
            return

        self.app.controller.set_excluded_columns(self._excluded_set)
        self.app.controller.apply_preprocessing(missing_strategy=missing_strategy)
        self.app.controller.set_target(target, task)

        excl_note = f"  |  {len(self._excluded_set)} exclue(s)" if self._excluded_set else ""
        self.status_label["text"] = f"Appliqué.  Cible : {target}  |  {task}{excl_note}"
        self.status_label["text_fg"] = theme.SUCCESS_TEXT
        self.app.panels["training"].refresh()


# ------------------------------------------------------------------
# 4) ENTRAÎNEMENT + HYPERPARAMÈTRES + PROGRESSION EN DIRECT (20 pts)
# ------------------------------------------------------------------
class TrainingPanel(BasePanel):
    def build(self):
        self.nav_bar(active="training")
        title_z = CONTENT_TOP - 0.03
        DirectLabel(
            parent=self.frame, text="Entraînement & Hyperparamètres",
            text_scale=0.048, text_fg=theme.TEXT_TITLE, text_font=get_font(self.app, "bold"),
            frameColor=(0, 0, 0, 0), pos=(0, 0, title_z),
        )

        algo_z = title_z - 0.13
        self._label("Algorithme :", algo_z)
        self.algo_menu = make_dropdown(
            self.frame, ["-"], (0.45, 0, algo_z), app=self.app, scale=0.05, width=1.2,
        )

        row_gap = 0.14
        slider_start_z = algo_z - 0.16
        self.n_slider, self.n_value = self._slider_row(
            "n_estimators / n_neighbors :", slider_start_z, (1, 300), 100
        )
        self.depth_slider, self.depth_value = self._slider_row(
            "max_depth (0 = illimité) :", slider_start_z - row_gap, (0, 30), 0
        )
        self.c_slider, self.c_value = self._slider_row(
            "C / alpha :", slider_start_z - 2 * row_gap, (0.01, 10), 1.0
        )
        self.test_slider, self.test_value = self._slider_row(
            "Taille de test (%) :", slider_start_z - 3 * row_gap, (10, 50), 20
        )

        last_slider_z = slider_start_z - 3 * row_gap

        # ---- Zone de progression en direct (statut + courbe) ----
        status_z = last_slider_z - 0.16
        self.status_label = DirectLabel(
            parent=self.frame, text="", text_scale=0.032, text_fg=theme.SUCCESS_TEXT,
            text_font=get_font(self.app, "regular"),
            frameColor=(0, 0, 0, 0), pos=(0, 0, status_z), text_wordwrap=48,
        )

        chart_center_z = status_z - 0.28
        self.live_chart = LiveLineChart(
            self.frame, self.app, pos=(0, 0, chart_center_z), width=2.6, height=0.2,
            title="", y_label="",
        )
        self.live_chart.container.hide()

        # Bouton positionné avec une marge confortable au-dessus du bord
        # inférieur du panel (-1.0) : jamais coupé ou hors champ.
        button_z = -0.82
        make_button(
            self.frame, "Entraîner", (0, 0, button_z),
            command=self.train, app=self.app, kind="primary", width=0.5, height=0.12,
        )

    def _label(self, text, z):
        DirectLabel(
            parent=self.frame, text=text, text_scale=0.036, text_fg=theme.TEXT_BODY,
            text_font=get_font(self.app, "regular"),
            frameColor=(0, 0, 0, 0), pos=(-0.95, 0, z), text_align=TextNode.ALeft,
        )

    def _slider_row(self, label_text, z, value_range, initial):
        self._label(label_text, z)
        value_label = DirectLabel(
            parent=self.frame, text=f"{initial}", text_scale=0.036, text_fg=theme.TEXT_TITLE,
            text_font=get_font(self.app, "semibold"),
            frameColor=(0, 0, 0, 0), pos=(1.15, 0, z), text_align=TextNode.ALeft,
        )
        slider = make_slider(self.frame, value_range, initial, (0.35, 0, z), scale=0.36)

        def update_label(s=slider, lbl=value_label):
            val = s["value"]
            lbl["text"] = f"{val:.0f}" if val == int(val) else f"{val:.2f}"

        slider["command"] = update_label
        return slider, value_label

    def refresh(self):
        algos = self.app.controller.get_available_algorithms()
        if algos:
            self.algo_menu["items"] = algos
            self.algo_menu.set(0)

    def train(self):
        algo = self.algo_menu.get()
        depth_val = int(self.depth_slider["value"])
        params = {
            "n_estimators": int(self.n_slider["value"]),
            "n_neighbors": max(1, int(self.n_slider["value"])),
            "max_depth": depth_val if depth_val > 0 else None,
            "C": float(self.c_slider["value"]),
            "alpha": float(self.c_slider["value"]),
        }
        test_size = self.test_slider["value"] / 100.0

        is_live = self.app.controller.supports_live_progress(algo)
        self.live_chart.reset()
        if is_live:
            self.live_chart.container.show()
            metric_name = "MSE (entraînement)" if self.app.controller.task_type == "regression" else "Accuracy (entraînement)"
            self.live_chart.title_label["text"] = metric_name
            self.live_chart.y_label = metric_name
        else:
            self.live_chart.container.hide()

        self.status_label["text"] = "Démarrage de l'entraînement…"
        self.status_label["text_fg"] = theme.TEXT_BODY

        if self.app.indicator3d:
            self.app.indicator3d.set_active(True)

        progress_queue = self.app.controller.train_model_async(algo, params, test_size=test_size)
        self._poll_queue(progress_queue)

    def _poll_queue(self, progress_queue):
        task_name = f"training_poll_{id(progress_queue)}"

        def poll_task(task):
            try:
                while True:
                    item = progress_queue.get_nowait()
                    self._handle_event(item)
                    if item[0] in ("done", "error"):
                        return task.done
            except Exception:
                pass
            return task.cont

        self.app.taskMgr.add(poll_task, task_name)

    def _handle_event(self, item):
        kind = item[0]
        if kind == "epoch":
            _, epoch, total, value = item
            self.live_chart.add_point(value)
            self.status_label["text"] = f"Époque {epoch} / {total}…"
            self.status_label["text_fg"] = theme.TEXT_BODY
        elif kind == "status":
            self.status_label["text"] = item[1]
            self.status_label["text_fg"] = theme.TEXT_BODY
        elif kind == "done":
            self.status_label["text"] = "Entraînement terminé avec succès."
            self.status_label["text_fg"] = theme.SUCCESS_TEXT
            if self.app.indicator3d:
                self.app.indicator3d.set_active(False)
            self.app.panels["results"].refresh()
            self.app.show_panel("results")
        elif kind == "error":
            self.status_label["text"] = f"Erreur : {item[1]}"
            self.status_label["text_fg"] = theme.ERROR_TEXT
            if self.app.indicator3d:
                self.app.indicator3d.set_active(False)


# ------------------------------------------------------------------
# 5) RÉSULTATS / PERFORMANCES  (10 pts) — rapport structuré + graphiques
# ------------------------------------------------------------------
class ResultsPanel(BasePanel):
    def build(self):
        self.nav_bar(active="results")
        DirectLabel(
            parent=self.frame, text="Résultats & Performances", text_scale=0.058,
            text_fg=theme.TEXT_TITLE, text_font=get_font(self.app, "bold"),
            frameColor=(0, 0, 0, 0), pos=(0, 0, CONTENT_TOP - 0.05),
        )

        self.summary_label = DirectLabel(
            parent=self.frame, text="Aucun résultat pour le moment.",
            text_scale=0.04, text_fg=theme.TEXT_BODY, text_font=get_font(self.app, "regular"),
            frameColor=(0, 0, 0, 0), pos=(0, 0, CONTENT_TOP - 0.2),
        )

        self.chart_container = None
        self.heatmap_container = None
        self.chart_z = CONTENT_TOP - 0.6

    def refresh(self):
        ctrl = self.app.controller
        metrics = ctrl.last_metrics

        if self.chart_container is not None:
            self.chart_container.destroy()
            self.chart_container = None
        if self.heatmap_container is not None:
            self.heatmap_container.destroy()
            self.heatmap_container = None

        if not metrics:
            self.summary_label["text"] = "Aucun résultat pour le moment."
            return

        self.summary_label["text"] = (
            f"Algorithme : {ctrl.selected_algo}   |   Tâche : {ctrl.task_type}"
        )

        if "ConfusionMatrix" in metrics:
            scalar_metrics = [(k, v) for k, v in metrics.items() if k != "ConfusionMatrix"]
            self.chart_container = bar_chart(
                self.frame, self.app, scalar_metrics, pos=(-0.85, 0, self.chart_z),
                width=1.5, height=0.55, title="Métriques", value_fmt="{:.3f}",
            )
            self.heatmap_container = confusion_matrix_heatmap(
                self.frame, self.app, metrics["ConfusionMatrix"],
                pos=(0.85, 0, self.chart_z - 0.05), size=0.75,
            )
        else:
            scalar_metrics = list(metrics.items())
            self.chart_container = bar_chart(
                self.frame, self.app, scalar_metrics, pos=(0, 0, self.chart_z),
                width=2.6, height=0.6, title="Métriques de régression", value_fmt="{:.3f}",
            )
