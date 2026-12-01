import optuna
from sklearn.base import clone
from sklearn.model_selection import cross_val_score


def run_optuna_search(model, param_grid, X_train, y_train, n_trials=30, cv=3):
    """Stroi model na treningu według średniego F1 i zwraca przebieg prób."""
    scores = {}
    trials = []

    def objective(trial):
        params = {
            name: trial.suggest_categorical(name, choices)
            for name, choices in param_grid.items()
        }
        key = tuple(params.items())
        cached = key in scores
        if not cached:
            candidate = clone(model).set_params(**params)
            scores[key] = float(cross_val_score(
                candidate, X_train, y_train, scoring="f1", cv=cv, n_jobs=-1,
            ).mean())
        score = scores[key]
        trials.append({
            "proba": trial.number + 1,
            "f1_cv": score,
            "powtorzona_konfiguracja": cached,
            "parametry": params,
        })
        return score

    sampler = optuna.samplers.TPESampler(seed=42)
    study = optuna.create_study(direction="maximize", sampler=sampler)
    study.optimize(objective, n_trials=n_trials)
    best_model = clone(model).set_params(**study.best_params).fit(X_train, y_train)
    return best_model, study.best_params, trials
