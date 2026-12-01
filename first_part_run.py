from sklearn.metrics import accuracy_score, f1_score
from preprocessing import load_and_preprocess_data
from vec_sparse import get_sparse_representations
from models_part1 import get_part1_models
from tuning_sklearn import run_random_search, run_grid_search

# 1. Wczytanie i podział danych
X_train, X_test, y_train, y_test = load_and_preprocess_data()

# 2. Wektoryzacja (Twoje 3 reprezentacje rzadkie)
reps = get_sparse_representations(X_train, X_test)

# 3. Pobranie Twoich 4 klasyfikatorów (is_sparse=True dobiera MultinomialNB)
models = get_part1_models(is_sparse=True)

# 4. Szybki test pętli na wszystkich kombinacjach
for rep_name, (X_tr_vec, X_te_vec) in reps.items():
    print(f"\n=== Reprezentacja: {rep_name} (wymiar: {X_tr_vec.shape}) ===")
    for model_name, (model, params) in models.items():
        # Test Random Search
        best_rs, _ = run_random_search(model, params, X_tr_vec, y_train)
        preds_rs = best_rs.predict(X_te_vec)
        print(f"  {model_name} [RandomSearch] -> Acc: {accuracy_score(y_test, preds_rs):.4f}, F1: {f1_score(y_test, preds_rs):.4f}")

        # Test Grid Search
        best_gs, _ = run_grid_search(model, params, X_tr_vec, y_train)
        preds_gs = best_gs.predict(X_te_vec)
        print(f"  {model_name} [GridSearch]   -> Acc: {accuracy_score(y_test, preds_gs):.4f}, F1: {f1_score(y_test, preds_gs):.4f}")