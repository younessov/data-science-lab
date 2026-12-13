"""
Preprocessor
------------
Couche MODEL : centralise toutes les opérations de prétraitement
(valeurs manquantes, encodage catégoriel, mise à l'échelle, split).
"""

from sklearn.preprocessing import StandardScaler, MinMaxScaler, LabelEncoder
from sklearn.model_selection import train_test_split


class Preprocessor:
    def __init__(self):
        self.scaler = None
        self.encoders = {}

    def handle_missing(self, df, strategy="mean"):
        """strategy : 'mean', 'median' ou 'drop'."""
        df = df.copy()
        for col in df.columns:
            if df[col].isnull().sum() == 0:
                continue
            if df[col].dtype.kind in "if":  # int / float
                if strategy == "mean":
                    df[col] = df[col].fillna(df[col].mean())
                elif strategy == "median":
                    df[col] = df[col].fillna(df[col].median())
                elif strategy == "drop":
                    df = df.dropna(subset=[col])
            else:
                mode = df[col].mode()
                df[col] = df[col].fillna(mode[0] if not mode.empty else "unknown")
        return df

    def encode_categorical(self, df):
        """Encode toutes les colonnes non-numériques avec LabelEncoder."""
        df = df.copy()
        for col in df.select_dtypes(include=["object", "category"]).columns:
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col].astype(str))
            self.encoders[col] = le
        return df

    def scale_features(self, X, method="standard"):
        self.scaler = StandardScaler() if method == "standard" else MinMaxScaler()
        return self.scaler.fit_transform(X)

    def split(self, X, y, test_size=0.2, random_state=42):
        return train_test_split(X, y, test_size=test_size, random_state=random_state)
