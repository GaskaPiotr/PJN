from sklearn.naive_bayes import MultinomialNB, GaussianNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC, SVC


def get_part1_models(is_sparse: bool = True):
    """
    Zwraca słownik: { 'nazwa_modelu': (instancja_modelu, siatka_parametrów) }
    """
    nb_model = MultinomialNB() if is_sparse else GaussianNB()
    nb_params = {"alpha": [0.1, 0.5, 1.0, 2.0]} if is_sparse else {"var_smoothing": [1e-9, 1e-8, 1e-7]}

    models = {
        "NaiveBayes": (nb_model, nb_params),
        "LogisticRegression": (
            LogisticRegression(max_iter=1000, random_state=42),
            {"C": [0.01, 0.1, 1.0, 10.0], "solver": ["lbfgs", "liblinear"]},
        ),
        "LinearSVC": (
            LinearSVC(max_iter=2000, random_state=42),
            {"C": [0.01, 0.1, 1.0, 10.0]},
        ),
        "SVC_RBF": (
            SVC(kernel="rbf", random_state=42),
            {"C": [0.1, 1.0, 10.0], "gamma": ["scale", "auto"]},
        ),
    }
    return models