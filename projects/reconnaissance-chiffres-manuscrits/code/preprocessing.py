"""
Prétraitement des données pour le projet de reconnaissance de chiffres manuscrits.
Dataset: Kaggle Digit Recognizer (dérivé de MNIST, format CSV aplati 28x28).
"""
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split


def load_raw_data(train_path, test_path=None):
    """Charge les fichiers CSV bruts du Digit Recognizer Kaggle."""
    train_df = pd.read_csv(train_path)
    test_df = pd.read_csv(test_path) if test_path else None
    return train_df, test_df


def check_missing_values(df):
    """Vérifie l'absence de valeurs manquantes (attendu: aucune sur ce dataset)."""
    n_missing = df.isnull().sum().sum()
    return n_missing


def split_features_labels(train_df):
    """Sépare les pixels (features) du label pour le jeu d'entraînement."""
    y = train_df["label"].values
    X = train_df.drop(columns=["label"]).values
    return X, y


def normalize_pixels(X):
    """Normalise les valeurs de pixels de [0, 255] vers [0, 1]."""
    return X.astype(np.float32) / 255.0


def reshape_for_cnn(X, img_size=28):
    """Reshape un tableau (N, 784) en (N, 1, 28, 28) pour un CNN PyTorch (canal, H, W)."""
    return X.reshape(-1, 1, img_size, img_size)


def prepare_datasets(train_path, test_size=0.1, random_state=42):
    """
    Pipeline complet de préparation des données :
    1. Chargement
    2. Vérification des valeurs manquantes
    3. Séparation features/labels
    4. Normalisation
    5. Split train/validation stratifié

    Retourne un dict avec les tableaux prêts à l'emploi pour KNN/MLP (2D aplati)
    et CNN (4D avec canal).
    """
    train_df, _ = load_raw_data(train_path)

    n_missing = check_missing_values(train_df)
    print(f"Valeurs manquantes détectées : {n_missing}")

    X, y = split_features_labels(train_df)
    X = normalize_pixels(X)

    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )

    print(f"Train : {X_train.shape[0]} échantillons")
    print(f"Validation : {X_val.shape[0]} échantillons")
    print(f"Distribution des classes (train) :\n{pd.Series(y_train).value_counts().sort_index()}")

    return {
        "X_train_flat": X_train,
        "X_val_flat": X_val,
        "X_train_img": reshape_for_cnn(X_train),
        "X_val_img": reshape_for_cnn(X_val),
        "y_train": y_train,
        "y_val": y_val,
    }


def prepare_test_set(test_path):
    """Prépare le jeu de test Kaggle (sans labels) pour la soumission finale."""
    test_df = pd.read_csv(test_path)
    X_test = normalize_pixels(test_df.values)
    return {
        "X_test_flat": X_test,
        "X_test_img": reshape_for_cnn(X_test),
    }


if __name__ == "__main__":
    data = prepare_datasets("../data/train.csv")
    print("Prétraitement terminé.")
    print("Shapes :", {k: v.shape for k, v in data.items()})
