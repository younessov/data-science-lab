"""
MLModelFactory
--------------
Couche MODEL : fabrique d'algorithmes de Machine Learning.
Un seul point d'entrée pour créer un modèle de régression ou de
classification, quels que soient ses hyperparamètres.

SGD_ALGO_NAME est un algorithme supplémentaire qui supporte
`partial_fit` : il permet d'afficher une courbe de progression EN
DIRECT, epoch par epoch (contrairement aux autres algorithmes dont
`fit()` est une opération bloquante et atomique côté scikit-learn).
"""

from sklearn.linear_model import LinearRegression, LogisticRegression, Ridge, Lasso, SGDRegressor, SGDClassifier
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.svm import SVR, SVC
from sklearn.neighbors import KNeighborsRegressor, KNeighborsClassifier

SGD_ALGO_NAME = "SGD (progression en direct)"

REGRESSION_MODELS = {
    "Linear Regression": lambda p: LinearRegression(),
    "Ridge": lambda p: Ridge(alpha=p.get("alpha", 1.0)),
    "Lasso": lambda p: Lasso(alpha=p.get("alpha", 1.0)),
    "Decision Tree": lambda p: DecisionTreeRegressor(max_depth=p.get("max_depth")),
    "Random Forest": lambda p: RandomForestRegressor(
        n_estimators=int(p.get("n_estimators", 100)), max_depth=p.get("max_depth")
    ),
    "SVR": lambda p: SVR(C=p.get("C", 1.0)),
    "KNN": lambda p: KNeighborsRegressor(n_neighbors=int(p.get("n_neighbors", 5))),
    SGD_ALGO_NAME: lambda p: SGDRegressor(
        alpha=p.get("alpha", 0.0001) / 1000, max_iter=1, warm_start=True,
        learning_rate="constant", eta0=0.01,
    ),
}

CLASSIFICATION_MODELS = {
    "Logistic Regression": lambda p: LogisticRegression(C=p.get("C", 1.0), max_iter=1000),
    "Decision Tree": lambda p: DecisionTreeClassifier(max_depth=p.get("max_depth")),
    "Random Forest": lambda p: RandomForestClassifier(
        n_estimators=int(p.get("n_estimators", 100)), max_depth=p.get("max_depth")
    ),
    "SVM": lambda p: SVC(C=p.get("C", 1.0), probability=True),
    "KNN": lambda p: KNeighborsClassifier(n_neighbors=int(p.get("n_neighbors", 5))),
    SGD_ALGO_NAME: lambda p: SGDClassifier(
        alpha=p.get("alpha", 0.0001) / 1000, max_iter=1, warm_start=True,
        learning_rate="constant", eta0=0.01,
    ),
}


class MLModelFactory:
    @staticmethod
    def create(task_type, algo_name, params=None):
        params = params or {}
        registry = REGRESSION_MODELS if task_type == "regression" else CLASSIFICATION_MODELS
        if algo_name not in registry:
            raise ValueError(f"Algorithme inconnu : {algo_name}")
        return registry[algo_name](params)

    @staticmethod
    def get_available(task_type):
        registry = REGRESSION_MODELS if task_type == "regression" else CLASSIFICATION_MODELS
        return list(registry.keys())

    @staticmethod
    def supports_live_progress(algo_name):
        return algo_name == SGD_ALGO_NAME
