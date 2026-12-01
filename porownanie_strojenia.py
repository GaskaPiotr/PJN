import argparse
from pathlib import Path
from time import perf_counter

import numpy as np
import optuna
from joblib import parallel_config
from matplotlib.figure import Figure
from scipy.stats import loguniform, randint
from sklearn.base import clone
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import RidgeClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import ParameterGrid, ParameterSampler, StratifiedKFold, cross_val_score
from threadpoolctl import threadpool_limits

from preprocessing import load_and_preprocess_data
from utils import write_csv
from vec_sparse import get_sparse_representations


SEED = 42
BUDGET = 30
SUMMARY_FIELDS = (
    "model", "metoda", "ocenione_kombinacje", "propozycje", "f1_cv_po_30",
    "najlepsze_f1_cv", "najlepsza_proba", "accuracy_test", "f1_test",
    "sekundy_strojenia", "parametry",
)
TRIAL_FIELDS = ("model", "metoda", "numer", "f1_cv", "najlepsze_f1_cv", "sekundy", "parametry")


def suggest_ridge(trial):
    return {"alpha": trial.suggest_float("alpha", 1e-4, 1e4, log=True)}


def suggest_extra_trees(trial):
    return {
        "n_estimators": trial.suggest_int("n_estimators", 30, 90),
        "max_depth": trial.suggest_int("max_depth", 8, 40),
        "min_samples_leaf": trial.suggest_int("min_samples_leaf", 1, 8),
    }


def compare(model_name, estimator, grid, distributions, suggest, X_train, y_train, X_test, y_test):
    cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=SEED)
    summaries = []
    all_trials = []

    for method in ("Grid", "Random", "Optuna"):
        print(f"{model_name} / {method}", flush=True)
        history = []
        seen = {}
        start = perf_counter()

        def score(params):
            params = {name: value.item() if isinstance(value, np.generic) else value for name, value in params.items()}
            key = tuple(sorted(params.items()))
            if key in seen:
                return seen[key]

            model = clone(estimator).set_params(**params)
            f1 = float(cross_val_score(
                model, X_train, y_train, cv=cv, scoring="f1", n_jobs=3, error_score="raise",
            ).mean())
            seen[key] = f1
            previous_best = history[-1]["najlepsze_f1_cv"] if history else 0.0
            history.append({
                "model": model_name,
                "metoda": method,
                "numer": len(history) + 1,
                "f1_cv": f1,
                "najlepsze_f1_cv": max(f1, previous_best),
                "sekundy": round(perf_counter() - start, 3),
                "parametry": params,
            })
            if len(history) % 10 == 0:
                print(f"  {len(history)} konfiguracji, najlepsze F1 CV = {max(f1, previous_best):.4f}", flush=True)
            return f1

        if method == "Grid":
            proposals = 0
            for params in ParameterGrid(grid):
                score(params)
                proposals += 1
        elif method == "Random":
            for proposals, params in enumerate(ParameterSampler(distributions, n_iter=90, random_state=SEED), 1):
                score(params)
                if len(history) == BUDGET:
                    break
        else:
            def stop_at_budget(study, _trial):
                if len(history) == BUDGET:
                    study.stop()

            study = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=SEED))
            study.optimize(lambda trial: score(suggest(trial)), n_trials=90, callbacks=[stop_at_budget])
            proposals = len(study.trials)

        if len(history) < BUDGET:
            raise RuntimeError(f"Tylko {len(history)} unikatowych konfiguracji dla {model_name} / {method}")
        elapsed = perf_counter() - start
        best = max(history, key=lambda row: row["f1_cv"])
        trained = clone(estimator).set_params(**best["parametry"]).fit(X_train, y_train)
        predictions = trained.predict(X_test)
        summaries.append({
            "model": model_name,
            "metoda": method,
            "ocenione_kombinacje": len(history),
            "propozycje": proposals,
            "f1_cv_po_30": history[BUDGET - 1]["najlepsze_f1_cv"],
            "najlepsze_f1_cv": best["f1_cv"],
            "najlepsza_proba": best["numer"],
            "accuracy_test": accuracy_score(y_test, predictions),
            "f1_test": f1_score(y_test, predictions),
            "sekundy_strojenia": round(elapsed, 3),
            "parametry": best["parametry"],
        })
        all_trials.extend(history)
    return summaries, all_trials


def plot_progress(output_dir, trials):
    figure = Figure(figsize=(10.5, 4), layout="constrained")
    for name, axes in zip(("Ridge", "Extra Trees"), figure.subplots(1, 2)):
        for method, color in [("Grid", "#48566a"), ("Random", "#be532a"), ("Optuna", "#007a72")]:
            rows = [row for row in trials if row["model"] == name and row["metoda"] == method]
            axes.step([row["numer"] for row in rows], [row["najlepsze_f1_cv"] for row in rows],
                      where="post", label=method, color=color, linewidth=1.8)
        axes.axvline(BUDGET, color="#7b8087", linestyle=":", linewidth=1)
        axes.set(title=name, xlabel="Liczba ocenionych ustawień", ylabel="Najlepsze średnie F1 w walidacji")
        axes.legend(loc="lower right")
        axes.grid(axis="y", alpha=0.25)
    figure.suptitle("Strojenie na słownym TF-IDF")
    figure.savefig(output_dir / "przebieg_f1.png", dpi=160)


def main():
    parser = argparse.ArgumentParser(description="Krótkie porównanie strojenia dla Ridge i Extra Trees.")
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "wyniki" / "porownanie_strojenia")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    optuna.logging.set_verbosity(optuna.logging.WARNING)

    X_train, X_test, y_train, y_test = load_and_preprocess_data()
    train, test = get_sparse_representations(X_train, X_test)["TFIDF_word"]
    print(f"TF-IDF słowny: {len(y_train)} zdań treningowych i {len(y_test)} testowych.", flush=True)

    experiments = [
        ("Ridge", RidgeClassifier(solver="lsqr"),
         {"alpha": np.logspace(-4, 4, 41)}, {"alpha": loguniform(1e-4, 1e4)}, suggest_ridge),
        ("Extra Trees", ExtraTreesClassifier(random_state=SEED),
         {"n_estimators": [30, 60, 90], "max_depth": [8, 16, 24, 40], "min_samples_leaf": [1, 2, 4, 8]},
         {"n_estimators": randint(30, 91), "max_depth": randint(8, 41), "min_samples_leaf": randint(1, 9)},
         suggest_extra_trees),
    ]
    summaries = []
    trials = []
    with parallel_config(backend="loky", inner_max_num_threads=1), threadpool_limits(limits=1):
        for experiment in experiments:
            results, history = compare(*experiment, train, y_train, test, y_test)
            summaries.extend(results)
            trials.extend(history)
            write_csv(args.output / "porownanie.csv", summaries, SUMMARY_FIELDS)
            write_csv(args.output / "proby.csv", trials, TRIAL_FIELDS)
    plot_progress(args.output, trials)


if __name__ == "__main__":
    main()
