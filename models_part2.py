from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.linear_model import RidgeClassifier


def get_part2_models():
    """Zwraca klasyfikatory obsługujące macierze rzadkie i gęste."""
    return {
        "RandomForest": (
            RandomForestClassifier(random_state=42),
            {"n_estimators": [40, 80], "max_depth": [12, 24]},
        ),
        "ExtraTrees": (
            ExtraTreesClassifier(random_state=42),
            {"n_estimators": [40, 80], "max_depth": [12, 24]},
        ),
        "RidgeClassifier": (
            RidgeClassifier(solver="lsqr"),
            {"alpha": [0.1, 1.0, 10.0, 100.0]},
        ),
    }
