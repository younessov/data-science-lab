"""
AppController
--------------
Couche CONTROLLER : unique point d'entrée entre la View (Panda3D)
et le Model (dataset, prétraitement, ML, évaluation). Aucune classe
de la View ne doit appeler directement le Model : tout passe ici.
"""

import threading
import queue
import time

import numpy as np
from sklearn.metrics import accuracy_score, mean_squared_error

from model.dataset_manager import DatasetManager
from model.preprocessing import Preprocessor
from model.ml_models import MLModelFactory
from model.evaluator import Evaluator


class AppController:
    def __init__(self):
        self.dataset_manager = DatasetManager()
        self.preprocessor = Preprocessor()
        self.evaluator = Evaluator()

        self.processed_df = None
        self.target_column = None
        self.task_type = "classification"
        self.excluded_columns = []

        self.trained_model = None
        self.selected_algo = None
        self.X_train = self.X_test = self.y_train = self.y_test = None
        self.last_metrics = None

        self.view = None  # assigné par MLStudioApp

    # ---------------- Dataset (10 pts) ----------------
    def upload_dataset(self):
        """Ouvre une boîte de dialogue système pour choisir un fichier CSV."""
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        filepath = filedialog.askopenfilename(
            title="Sélectionner un dataset (CSV)",
            filetypes=[("Fichiers CSV", "*.csv"), ("Tous les fichiers", "*.*")],
        )
        root.destroy()
        if not filepath:
            return None
        df = self.dataset_manager.load_csv(filepath)
        self.processed_df = df.copy()
        self.excluded_columns = []
        return df

    # ---------------- Dashboard (10 pts) ----------------
    def get_stats(self):
        return self.dataset_manager.get_stats()

    # ---------------- Prétraitement (10 pts) ----------------
    def get_column_roles(self):
        """Détection automatique et générique (valable pour n'importe quel
        fichier) du rôle probable de chaque colonne : identifiant, texte
        libre, constante, numérique ou catégorielle."""
        return self.dataset_manager.detect_column_roles()

    def get_suggested_exclusions(self):
        return self.dataset_manager.suggest_columns_to_exclude()

    def set_excluded_columns(self, columns):
        self.excluded_columns = list(columns)

    def apply_preprocessing(self, missing_strategy="mean", encode=True):
        df = self.dataset_manager.df
        if df is None:
            return None

        if self.excluded_columns:
            keep_cols = [c for c in df.columns if c not in self.excluded_columns]
            df = df[keep_cols]

        df = self.preprocessor.handle_missing(df, strategy=missing_strategy)
        if encode:
            df = self.preprocessor.encode_categorical(df)
        self.processed_df = df
        return df

    def set_target(self, column_name, task_type):
        self.target_column = column_name
        self.task_type = task_type

    # ---------------- Entraînement + Hyperparamètres (20 pts) ----------------
    def get_available_algorithms(self):
        return MLModelFactory.get_available(self.task_type)

    def supports_live_progress(self, algo_name):
        return MLModelFactory.supports_live_progress(algo_name)

    def _prepare_split(self, test_size, scale_method="standard"):
        df = self.processed_df
        if df is None or not self.target_column:
            raise ValueError("Veuillez charger un dataset et choisir une colonne cible.")

        X = df.drop(columns=[self.target_column]).values
        y = df[self.target_column].values

        X_scaled = self.preprocessor.scale_features(X, method=scale_method)
        return self.preprocessor.split(X_scaled, y, test_size=test_size)

    def train_model(self, algo_name, params, test_size=0.2, scale_method="standard"):
        """Entraînement synchrone (bloquant). Conservé pour usage simple /
        tests ; l'interface utilise train_model_async pour ne pas geler
        l'affichage pendant l'entraînement."""
        X_train, X_test, y_train, y_test = self._prepare_split(test_size, scale_method)

        model = MLModelFactory.create(self.task_type, algo_name, params)
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        metrics = (
            self.evaluator.evaluate_regression(y_test, y_pred)
            if self.task_type == "regression"
            else self.evaluator.evaluate_classification(y_test, y_pred)
        )

        self.trained_model = model
        self.selected_algo = algo_name
        self.X_train, self.X_test, self.y_train, self.y_test = X_train, X_test, y_train, y_test
        self.last_metrics = metrics
        return metrics

    def train_model_async(self, algo_name, params, test_size=0.2, scale_method="standard", n_epochs=25):
        """Lance l'entraînement dans un thread séparé et renvoie une
        queue.Queue sur laquelle la View doit "poller" (via une tâche
        Panda3D) pour recevoir les mises à jour, sans jamais toucher aux
        objets Panda3D depuis ce thread.

        Messages poussés dans la queue (tuples) :
            ("epoch", epoch_index, total_epochs, metric_value)  -> uniquement pour l'algo SGD
            ("status", message)                                 -> algos classiques (pas de progression fine)
            ("done", metrics_dict)
            ("error", message)
        """
        progress_queue = queue.Queue()

        def worker():
            try:
                X_train, X_test, y_train, y_test = self._prepare_split(test_size, scale_method)

                if self.supports_live_progress(algo_name):
                    model = MLModelFactory.create(self.task_type, algo_name, params)
                    classes = np.unique(y_train) if self.task_type == "classification" else None

                    for epoch in range(1, n_epochs + 1):
                        if self.task_type == "classification":
                            model.partial_fit(X_train, y_train, classes=classes)
                            train_pred = model.predict(X_train)
                            metric_value = accuracy_score(y_train, train_pred)
                        else:
                            model.partial_fit(X_train, y_train)
                            train_pred = model.predict(X_train)
                            metric_value = mean_squared_error(y_train, train_pred)

                        progress_queue.put(("epoch", epoch, n_epochs, metric_value))
                        time.sleep(0.03)  # laisse le temps a l'UI de visualiser chaque etape
                else:
                    progress_queue.put(("status", f"Entraînement de « {algo_name} » en cours…"))
                    model = MLModelFactory.create(self.task_type, algo_name, params)
                    model.fit(X_train, y_train)

                y_pred = model.predict(X_test)
                metrics = (
                    self.evaluator.evaluate_regression(y_test, y_pred)
                    if self.task_type == "regression"
                    else self.evaluator.evaluate_classification(y_test, y_pred)
                )

                self.trained_model = model
                self.selected_algo = algo_name
                self.X_train, self.X_test, self.y_train, self.y_test = X_train, X_test, y_train, y_test
                self.last_metrics = metrics

                progress_queue.put(("done", metrics))
            except Exception as e:
                progress_queue.put(("error", str(e)))

        thread = threading.Thread(target=worker, daemon=True)
        thread.start()
        return progress_queue
