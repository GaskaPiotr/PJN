from sklearn.model_selection import RandomizedSearchCV, GridSearchCV


def run_random_search(model, param_grid, X_train, y_train, n_iter: int = 8, cv: int = 3):
    search = RandomizedSearchCV(
        estimator=model,
        param_distributions=param_grid,
        n_iter=min(n_iter, _grid_size(param_grid)),
        scoring="f1",
        cv=cv,
        n_jobs=-1,
        random_state=42,
    )
    search.fit(X_train, y_train)
    return search.best_estimator_, search.best_params_


def run_grid_search(model, param_grid, X_train, y_train, cv: int = 3):
    search = GridSearchCV(
        estimator=model,
        param_grid=param_grid,
        scoring="f1",
        cv=cv,
        n_jobs=-1,
    )
    search.fit(X_train, y_train)
    return search.best_estimator_, search.best_params_


def _grid_size(param_grid: dict) -> int:
    size = 1
    for values in param_grid.values():
        size *= len(values)
    return size