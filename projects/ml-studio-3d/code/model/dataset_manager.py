"""
DatasetManager
--------------
Couche MODEL : responsable uniquement du chargement du dataset
et du calcul des statistiques descriptives. Ne dépend d'aucune
bibliothèque graphique (Panda3D) -> réutilisable et testable seule.
"""

import pandas as pd


class DatasetManager:
    def __init__(self):
        self.df = None
        self.filepath = None
        self.detected_separator = None
        self.detected_encoding = None

    def load_csv(self, filepath):
        """Charge un fichier CSV dans un DataFrame pandas.

        Gère automatiquement :
        - l'encodage (utf-8, latin-1, cp1252...) pour les accents,
        - le séparateur (virgule, point-virgule, tabulation) car les
          exports Excel en français utilisent ';' comme séparateur de
          colonnes et ',' comme séparateur décimal,
        - la conversion des nombres à virgule française ("12,5") en
          nombres décimaux standards.
        """
        encodings_to_try = ["utf-8", "utf-8-sig", "latin-1", "cp1252"]
        separators_to_try = [",", ";", "\t"]

        best_df = None
        used_sep = None
        used_enc = None
        last_error = None

        for enc in encodings_to_try:
            for sep in separators_to_try:
                try:
                    df = pd.read_csv(filepath, encoding=enc, sep=sep)
                except UnicodeDecodeError as e:
                    last_error = e
                    continue
                except Exception as e:
                    last_error = e
                    continue
                # Un vrai bon découpage donne plus d'une colonne
                if df.shape[1] > 1:
                    best_df, used_sep, used_enc = df, sep, enc
                    break
            if best_df is not None:
                break

        if best_df is None:
            # Dernier recours : laisser pandas détecter automatiquement
            for enc in encodings_to_try:
                try:
                    best_df = pd.read_csv(filepath, encoding=enc, sep=None, engine="python")
                    used_sep, used_enc = "auto", enc
                    break
                except Exception as e:
                    last_error = e

        if best_df is None:
            raise last_error or ValueError("Impossible de lire ce fichier CSV.")

        if used_sep == ";":
            best_df = self._fix_french_decimals(best_df)

        self.df = best_df
        self.filepath = filepath
        self.detected_separator = used_sep
        self.detected_encoding = used_enc
        return self.df

    @staticmethod
    def _fix_french_decimals(df):
        """Convertit les colonnes texte de type '12,5' en nombres décimaux."""
        df = df.copy()
        for col in df.select_dtypes(include="object").columns:
            sample = df[col].dropna().astype(str)
            if sample.empty:
                continue
            looks_like_french_number = sample.str.match(r"^-?\d+,\d+$").mean() > 0.7
            if looks_like_french_number:
                converted = df[col].astype(str).str.replace(",", ".", regex=False)
                df[col] = pd.to_numeric(converted, errors="coerce")
        return df

    def get_shape(self):
        return self.df.shape if self.df is not None else (0, 0)

    def get_columns(self):
        return list(self.df.columns) if self.df is not None else []

    def get_head(self, n=10):
        return self.df.head(n) if self.df is not None else None

    def get_stats(self):
        """Retourne un dictionnaire de statistiques utilisées par le Dashboard."""
        if self.df is None:
            return {}

        numeric_df = self.df.select_dtypes(include=["number"])

        stats = {
            "shape": self.df.shape,
            "columns": list(self.df.columns),
            "dtypes": self.df.dtypes.astype(str).to_dict(),
            "missing": self.df.isnull().sum().to_dict(),
            "numeric_summary": {},
        }

        if not numeric_df.empty:
            desc = numeric_df.describe().to_dict()
            for col, values in desc.items():
                stats["numeric_summary"][col] = {
                    "mean": round(values.get("mean", 0), 3),
                    "std": round(values.get("std", 0), 3),
                    "min": round(values.get("min", 0), 3),
                    "max": round(values.get("max", 0), 3),
                }

        return stats

    def detect_column_roles(self, id_uniqueness_threshold=0.95, text_avg_len_threshold=25, constant_threshold=1):
        """Détection heuristique, générique et automatique, du rôle probable
        de chaque colonne — valable pour N'IMPORTE QUEL fichier CSV, quel
        que soit le nombre ou le nom des colonnes.

        Ne se base que sur la FORME statistique des données (pas sur des
        noms de colonnes connus à l'avance comme 'PassengerId' ou 'Name') :

        - 'id_like'    : quasi toutes les valeurs sont uniques (ex. un
                         identifiant, un numéro de ligne). Peu prédictif.
        - 'free_text'  : colonne texte avec une longueur moyenne élevée
                         (ex. un nom, une adresse, un commentaire libre).
        - 'constant'   : une seule valeur unique sur tout le dataset.
                         Aucune information, ne peut rien prédire.
        - 'numeric'    : colonne numérique normale, utilisable telle quelle.
        - 'categorical': colonne texte avec un nombre raisonnable de
                         catégories distinctes. Encodable automatiquement.

        Renvoie un dict {colonne: {"role": ..., "reason": ...}}. Les rôles
        'id_like', 'free_text' et 'constant' sont ceux suggérés à l'exclusion
        avant l'entraînement (mais le choix final reste à l'utilisateur).
        """
        if self.df is None:
            return {}

        n_rows = len(self.df)
        roles = {}

        for col in self.df.columns:
            series = self.df[col]
            non_null = series.dropna()
            n_unique = non_null.nunique()
            uniqueness_ratio = (n_unique / len(non_null)) if len(non_null) > 0 else 0

            if n_unique <= constant_threshold:
                roles[col] = {
                    "role": "constant",
                    "reason": "Une seule valeur distincte : n'apporte aucune information au modèle.",
                }
                continue

            is_numeric = series.dtype.kind in "if"

            if not is_numeric:
                avg_len = non_null.astype(str).str.len().mean() if len(non_null) else 0
                if avg_len >= text_avg_len_threshold:
                    roles[col] = {
                        "role": "free_text",
                        "reason": f"Texte libre (longueur moyenne ≈ {round(avg_len)} caractères) : "
                                  f"difficilement exploitable sans traitement NLP dédié.",
                    }
                elif uniqueness_ratio >= id_uniqueness_threshold:
                    roles[col] = {
                        "role": "id_like",
                        "reason": f"{round(uniqueness_ratio * 100)}% de valeurs uniques : "
                                  f"probablement un identifiant, pas une variable prédictive.",
                    }
                else:
                    roles[col] = {"role": "categorical", "reason": f"{n_unique} catégories distinctes."}
            else:
                # Seuls les entiers très uniques ressemblent à un identifiant :
                # une mesure continue (float) est naturellement quasi unique
                # (ex. un âge ou un prix avec décimales) sans être un ID.
                is_integer_like = series.dtype.kind == "i"
                if is_integer_like and uniqueness_ratio >= id_uniqueness_threshold and n_rows > 20:
                    roles[col] = {
                        "role": "id_like",
                        "reason": f"{round(uniqueness_ratio * 100)}% de valeurs entières uniques : "
                                  f"ressemble à un identifiant plutôt qu'à une mesure.",
                    }
                else:
                    roles[col] = {"role": "numeric", "reason": "Colonne numérique standard."}

        return roles

    def suggest_columns_to_exclude(self):
        """Raccourci : liste des colonnes suggérées à l'exclusion
        (id_like, free_text, constant), quel que soit le dataset fourni."""
        roles = self.detect_column_roles()
        return [col for col, info in roles.items() if info["role"] in ("id_like", "free_text", "constant")]
