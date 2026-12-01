import argparse
from pathlib import Path
from time import perf_counter

import optuna
from joblib import parallel_config
from sklearn.model_selection import StratifiedKFold
from threadpoolctl import threadpool_limits

from models_part1 import get_part1_models
from models_part2 import get_part2_models
from preprocessing import load_and_preprocess_data
from tuning_optuna import run_optuna_search
from tuning_sklearn import run_grid_search, run_random_search
from utils import RESULT_FIELDS, TRIAL_FIELDS, evaluate_model, write_csv
from vec_dense import DENSE_VECTORIZERS, get_dense_representations
from vec_sparse import get_sparse_representations


SPARSE_NAMES = ("BoW", "TFIDF_word", "TFIDF_char")
SKLEARN_SEARCHES = {"Random": run_random_search, "Grid": run_grid_search}


def run_experiments(representations, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    X_train, X_test, y_train, y_test = load_and_preprocess_data()
    print(f"Dane: {len(X_train)} trening, {len(X_test)} test.", flush=True)
    cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
    part2 = get_part2_models()
    results = []
    trial_rows = []
    sparse = {}

    for representation in representations:
        is_sparse = representation in SPARSE_NAMES
        print(f"Wektoryzacja: {representation}", flush=True)
        if is_sparse:
            if not sparse:
                sparse = get_sparse_representations(X_train, X_test)
            X_train_vec, X_test_vec = sparse[representation]
        else:
            dense = get_dense_representations(X_train, X_test, [representation])
            X_train_vec, X_test_vec = dense[representation]

        part1 = get_part1_models(is_sparse=is_sparse)
        for classifier, (model, grid) in (part1 | part2).items():
            searches = {"Optuna": run_optuna_search}
            if not is_sparse or classifier in part2:
                searches = SKLEARN_SEARCHES | searches
            for method, search in searches.items():
                label = f"{representation} / {classifier} / {method}"
                print(label, flush=True)
                start = perf_counter()
                best, params, *trial_data = search(model, grid, X_train_vec, y_train, cv=cv)
                duration = perf_counter() - start
                metrics = evaluate_model(
                    best, X_test_vec, y_test, output_dir, representation, classifier, method,
                )
                identity = {"reprezentacja": representation, "klasyfikator": classifier}
                results.append({
                    **identity,
                    "strojenie": method,
                    **metrics,
                    "parametry": params,
                    "sekundy_strojenia": round(duration, 3),
                })
                if trial_data:
                    trial_rows.extend({**identity, **trial} for trial in trial_data[0])
                    write_csv(output_dir / "optuna_proby.csv", trial_rows, TRIAL_FIELDS)
                write_csv(output_dir / "wyniki_michal.csv", results, RESULT_FIELDS)
                print(f"  F1={metrics['f1']:.4f}, accuracy={metrics['accuracy']:.4f}", flush=True)


def main():
    parser = argparse.ArgumentParser(description="Eksperymenty LAB4 przypisane Michałowi.")
    parser.add_argument(
        "--reprezentacja", action="append", choices=(*SPARSE_NAMES, *DENSE_VECTORIZERS),
        help="Uruchamia wskazaną reprezentację. Argument można podać wielokrotnie.",
    )
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "wyniki")
    args = parser.parse_args()
    selected = args.reprezentacja or [*DENSE_VECTORIZERS, *SPARSE_NAMES]
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    with parallel_config(backend="loky", inner_max_num_threads=1), threadpool_limits(limits=1):
        run_experiments(dict.fromkeys(selected), args.output)


if __name__ == "__main__":
    main()
