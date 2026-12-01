import gensim.downloader as api
import numpy as np
from gensim.models import Doc2Vec, Word2Vec
from gensim.models.doc2vec import TaggedDocument


VECTOR_SIZE = 50
GLOVE_MODEL = "glove-wiki-gigaword-50"


def mean_word_vectors(documents, word_vectors):
    """Liczy średnią znanych słów i wpisuje zera dla pustych wektorów."""
    matrix = np.zeros((len(documents), word_vectors.vector_size), dtype=np.float32)
    for row, tokens in enumerate(documents):
        vectors = [word_vectors[word] for word in tokens if word in word_vectors]
        if vectors:
            matrix[row] = np.mean(vectors, axis=0)
    return matrix


def word2vec_vectors(train_tokens, test_tokens):
    model = Word2Vec(
        sentences=train_tokens,
        vector_size=VECTOR_SIZE,
        window=5,
        min_count=2,
        sg=0,
        epochs=20,
        workers=1,
        seed=42,
    )
    return (
        mean_word_vectors(train_tokens, model.wv),
        mean_word_vectors(test_tokens, model.wv),
    )


def doc2vec_vectors(train_tokens, test_tokens):
    tagged = [TaggedDocument(tokens, [index]) for index, tokens in enumerate(train_tokens)]
    model = Doc2Vec(
        documents=tagged,
        vector_size=VECTOR_SIZE,
        window=5,
        min_count=2,
        dm=0,
        epochs=40,
        workers=1,
        seed=42,
    )

    def infer(documents):
        matrix = np.zeros((len(documents), model.vector_size), dtype=np.float32)
        for index, tokens in enumerate(documents):
            known_tokens = [token for token in tokens if token in model.wv]
            if known_tokens:
                matrix[index] = model.infer_vector(known_tokens, epochs=40)
        return matrix

    # Tej samej metody inferencji używamy dla treningu i testu.
    return infer(train_tokens), infer(test_tokens)


def glove_vectors(train_tokens, test_tokens):
    vectors = api.load(GLOVE_MODEL)
    return mean_word_vectors(train_tokens, vectors), mean_word_vectors(test_tokens, vectors)


DENSE_VECTORIZERS = {
    "Word2Vec": word2vec_vectors,
    "Doc2Vec": doc2vec_vectors,
    "GloVe": glove_vectors,
}


def get_dense_representations(X_train, X_test, names=None):
    """Zwraca macierze treningowe i testowe w formacie vec_sparse.py."""
    train_tokens = [text.split() for text in X_train]
    test_tokens = [text.split() for text in X_test]
    selected = DENSE_VECTORIZERS if names is None else names
    return {
        name: DENSE_VECTORIZERS[name](train_tokens, test_tokens)
        for name in selected
    }
