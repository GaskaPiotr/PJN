from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer


def get_sparse_representations(X_train, X_test):
    """
    Zwraca słownik z 3 reprezentacjami rzadkimi w formacie:
    { 'nazwa': (X_train_vec, X_test_vec) }
    """
    vectorizers = {
        "BoW": CountVectorizer(min_df=2),
        "TFIDF_word": TfidfVectorizer(ngram_range=(1, 2), min_df=2),
        "TFIDF_char": TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=2),
    }

    representations = {}
    for name, vec in vectorizers.items():
        X_tr_vec = vec.fit_transform(X_train)
        X_te_vec = vec.transform(X_test)
        representations[name] = (X_tr_vec, X_te_vec)

    return representations