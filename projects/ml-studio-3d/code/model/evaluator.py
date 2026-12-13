"""
Evaluator
---------
Couche MODEL : calcule les métriques de performance (accuracy, etc.)
pour les tâches de régression et de classification.
"""

import numpy as np
from sklearn.metrics import (
    mean_squared_error,
    mean_absolute_error,
    r2_score,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)


class Evaluator:
    @staticmethod
    def evaluate_regression(y_true, y_pred):
        mse = mean_squared_error(y_true, y_pred)
        return {
            "MSE": mse,
            "RMSE": float(np.sqrt(mse)),
            "MAE": mean_absolute_error(y_true, y_pred),
            "R2": r2_score(y_true, y_pred),
        }

    @staticmethod
    def evaluate_classification(y_true, y_pred):
        avg = "weighted"
        return {
            "Accuracy": accuracy_score(y_true, y_pred),
            "Precision": precision_score(y_true, y_pred, average=avg, zero_division=0),
            "Recall": recall_score(y_true, y_pred, average=avg, zero_division=0),
            "F1": f1_score(y_true, y_pred, average=avg, zero_division=0),
            "ConfusionMatrix": confusion_matrix(y_true, y_pred).tolist(),
        }
