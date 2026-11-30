import re
import nltk
from nltk.corpus import sentence_polarity, stopwords
from nltk.stem import WordNetLemmatizer
from sklearn.model_selection import train_test_split


def download_nltk_resources():
    resources = ["sentence_polarity", "stopwords", "wordnet", "omw-1.4"]
    for res in resources:
        nltk.download(res, quiet=True)


def clean_text(text: str, stop_words: set, lemmatizer: WordNetLemmatizer) -> str:
    # Zamiana na małe litery i usunięcie znaków niebędących literami
    text = text.lower()
    text = re.sub(r"[^a-z\s]", "", text)
    tokens = text.split()
    # Usunięcie stopwords i lematyzacja
    cleaned_tokens = [
        lemmatizer.lemmatize(tok) for tok in tokens if tok not in stop_words and len(tok) > 1
    ]
    return " ".join(cleaned_tokens)


def load_and_preprocess_data(test_size: float = 0.2, random_state: int = 42):
    download_nltk_resources()
    stop_words = set(stopwords.words("english"))
    lemmatizer = WordNetLemmatizer()

    # Wczytanie recenzji pozytywnych (1) i negatywnych (0)
    pos_sents = [" ".join(sent) for sent in sentence_polarity.sents(categories="pos")]
    neg_sents = [" ".join(sent) for sent in sentence_polarity.sents(categories="neg")]

    raw_texts = pos_sents + neg_sents
    labels = [1] * len(pos_sents) + [0] * len(neg_sents)

    cleaned_texts = [clean_text(t, stop_words, lemmatizer) for t in raw_texts]

    # Podział przed wektoryzacją (unikamy wycieku danych)
    X_train, X_test, y_train, y_test = train_test_split(
        cleaned_texts,
        labels,
        test_size=test_size,
        random_state=random_state,
        stratify=labels,
    )
    return X_train, X_test, y_train, y_test


if __name__ == "__main__":
    X_tr, X_te, y_tr, y_te = load_and_preprocess_data()
    print(f"Zbiór uczący: {len(X_tr)}, Zbiór testowy: {len(X_te)}")
    print("Przykład po preprocessingu:", X_tr[0])