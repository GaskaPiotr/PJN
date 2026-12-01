# Laboratorium 4 — analiza sentymentu recenzji filmowych

## 1. Zbiór danych i przygotowanie tekstu

Wykorzystaliśmy zbiór **Sentence Polarity v1.0**, dostępny w bibliotece NLTK. Zawiera 10 662 fragmenty angielskich recenzji filmowych, w tym 5331 pozytywnych i 5331 negatywnych. Opinia pozytywna ma etykietę `1`, a negatywna `0`.

Tekst zamieniliśmy na małe litery, usunęliśmy znaki inne niż litery i białe znaki oraz pominęliśmy bardzo krótkie słowa i angielskie stop words, np. `the`. Pozostałe słowa sprowadziliśmy do form podstawowych za pomocą WordNet. Dane podzieliliśmy w proporcji 80/20, zachowując proporcje klas. Do treningu trafiło **8529 zdań**, a do testu **2133 zdania**.

## 2. Reprezentacje tekstu

Każde zdanie zamieniliśmy na wektor liczb, który mógł przyjąć klasyfikator. Reprezentacje rzadkie opisują wystąpienia słów lub fragmentów słów. Reprezentacje gęste opisują zdanie za pomocą 50 liczb.

| Reprezentacja | Jak działa i jakie ma parametry |
|---|---|
| Bag-of-Words (`BoW`) | Liczy wystąpienia słów w zdaniu. Uwzględnia słowa występujące w co najmniej dwóch zdaniach treningowych (`min_df=2`). |
| TF-IDF słowny (`TFIDF_word`) | Uwzględnia pojedyncze słowa i pary sąsiednich słów (`ngram_range=(1, 2)`). Większą wagę nadaje tym, które występują w danym zdaniu i są rzadsze w całym zbiorze. Ustawiliśmy `min_df=2`. |
| TF-IDF znakowy (`TFIDF_char`) | W podobny sposób waży fragmenty słów o długości od 3 do 5 znaków (`analyzer="char_wb"`, `ngram_range=(3, 5)`, `min_df=2`). |
| Word2Vec | Uczy się wektorów słów na zbiorze treningowym. Wektor zdania jest średnią wektorów jego znanych słów. Ustawiliśmy 50 wymiarów, wariant CBOW, okno 5, minimalną częstość słowa 2 i 20 epok treningu. |
| Doc2Vec | Wyznacza jeden wektor dla całego zdania na podstawie jego słów. Użyliśmy wariantu PV-DBOW (`dm=0`), 50 wymiarów, minimalnej częstości słowa 2, 40 epok treningu i 40 epok wyznaczania wektora zdania. |
| GloVe | Uśrednia gotowe 50-wymiarowe wektory słów z modelu `glove-wiki-gigaword-50`, wyuczonego na Wikipedii i Gigaword. |

Słowniki BoW i TF-IDF oraz modele Word2Vec i Doc2Vec dopasowaliśmy na zbiorze treningowym. Tych samych reprezentacji użyliśmy później do przetworzenia zdań testowych.

## 3. Klasyfikatory i strojenie

Hiperparametry to ustawienia modelu, np. liczba drzew w Random Forest. Dla każdej pary reprezentacji i klasyfikatora sprawdzaliśmy ustawienia na trzech częściach zbioru treningowego. Najlepszy zestaw wybieraliśmy według średniego F1 z walidacji. Potem trenowaliśmy model z tymi ustawieniami na pełnym zbiorze treningowym i ocenialiśmy go na zbiorze testowym.

| Klasyfikator | Sprawdzane ustawienia |
|---|---|
| Naive Bayes | Dla wektorów rzadkich MultinomialNB z `alpha` równym 0,1, 0,5, 1 lub 2. Dla gęstych GaussianNB z `var_smoothing` równym `1e-9`, `1e-8` lub `1e-7`. |
| Regresja logistyczna | `C` równe 0,01, 0,1, 1 lub 10. Solver `lbfgs` lub `liblinear`. |
| LinearSVC | `C` równe 0,01, 0,1, 1 lub 10. |
| SVC z jądrem RBF | `C` równe 0,1, 1 lub 10. `gamma` ustawione na `scale` lub `auto`. |
| Random Forest | 40 lub 80 drzew o maksymalnej głębokości 12 lub 24. |
| Extra Trees | 40 lub 80 drzew o maksymalnej głębokości 12 lub 24. |
| Ridge | `alpha` równe 0,1, 1, 10 lub 100. Solver `lsqr`. |

**Grid Search** sprawdza każdą kombinację z tabeli. **Random Search** losuje najwyżej osiem kombinacji bez powtórzeń. W tym eksperymencie każda siatka miała najwyżej osiem kombinacji, więc Random Search również sprawdził je wszystkie. **Optuna** wykonała 30 prób dla każdej pary reprezentacji i klasyfikatora. Przy wyborze kolejnych ustawień korzystała z wyników wcześniejszych prób, a przy powtórzeniu ustawień używała wcześniej policzonego F1.

### Dodatkowe porównanie na większym zakresie ustawień

W pierwszej serii siatki miały najwyżej osiem kombinacji. Żeby lepiej zobaczyć, jak poszczególne metody szukają dobrych ustawień, przeprowadziliśmy dodatkowy eksperyment dla Ridge i Extra Trees na słownym TF-IDF. Zachowaliśmy ten sam podział danych i wybieraliśmy ustawienia według średniego F1 z trzech części walidacyjnych.

- **Ridge** — sprawdzaliśmy `alpha` od 0,0001 do 10 000. Grid użył 41 wartości rozłożonych na skali logarytmicznej.
- **Extra Trees** — sprawdzaliśmy od 30 do 90 drzew, maksymalną głębokość od 8 do 40 oraz od 1 do 8 przykładów wymaganych w liściu. Grid użył odpowiednio wartości 30, 60 i 90, głębokości 8, 16, 24 i 40 oraz wartości 1, 2, 4 i 8 w liściu. Dało to 48 kombinacji.

Random Search i Optuna oceniły po **30 różnych ustawień na model**. Mogły wybierać także wartości pomiędzy punktami siatki. Grid Search sprawdził wszystkie punkty swojej siatki.

## 4. Wyniki na zbiorze testowym

### Wyniki Optuny

Tabela pokazuje **accuracy / F1** na zbiorze testowym dla 42 par reprezentacji i klasyfikatorów z pierwszej serii. Accuracy to odsetek poprawnych odpowiedzi, a F1 uwzględnia, ile pozytywnych opinii model znalazł i ile z odpowiedzi oznaczonych jako pozytywne było poprawnych.

| Reprezentacja | Klasyfikator | Optuna — accuracy / F1 |
|---|---|---:|
| BoW | Extra Trees | 0,6925 / 0,6473 |
| BoW | LinearSVC | 0,7604 / 0,7604 |
| BoW | Regresja logistyczna | 0,7665 / 0,7658 |
| BoW | Naive Bayes | 0,7642 / 0,7637 |
| BoW | Random Forest | 0,7056 / 0,6919 |
| BoW | Ridge | 0,7632 / 0,7628 |
| BoW | SVC RBF | 0,7557 / 0,7567 |
| TF-IDF słowny | Extra Trees | 0,7000 / 0,7075 |
| TF-IDF słowny | LinearSVC | 0,7600 / 0,7594 |
| TF-IDF słowny | Regresja logistyczna | 0,7609 / 0,7610 |
| TF-IDF słowny | Naive Bayes | 0,7750 / 0,7742 |
| TF-IDF słowny | Random Forest | 0,6896 / 0,6755 |
| TF-IDF słowny | Ridge | 0,7628 / 0,7631 |
| TF-IDF słowny | SVC RBF | 0,7656 / 0,7637 |
| TF-IDF znakowy | Extra Trees | 0,7018 / 0,6781 |
| TF-IDF znakowy | LinearSVC | 0,7647 / 0,7663 |
| TF-IDF znakowy | Regresja logistyczna | 0,7600 / 0,7605 |
| TF-IDF znakowy | Naive Bayes | 0,7632 / 0,7635 |
| TF-IDF znakowy | Random Forest | 0,6887 / 0,6835 |
| TF-IDF znakowy | Ridge | 0,7717 / 0,7723 |
| TF-IDF znakowy | SVC RBF | **0,7797 / 0,7804** |
| Word2Vec | Extra Trees | 0,6048 / 0,5841 |
| Word2Vec | LinearSVC | 0,6414 / 0,6380 |
| Word2Vec | Regresja logistyczna | 0,6432 / 0,6419 |
| Word2Vec | Naive Bayes | 0,5804 / 0,6059 |
| Word2Vec | Random Forest | 0,6029 / 0,5906 |
| Word2Vec | Ridge | 0,6399 / 0,6350 |
| Word2Vec | SVC RBF | 0,5738 / 0,6282 |
| Doc2Vec | Extra Trees | 0,6006 / 0,5908 |
| Doc2Vec | LinearSVC | 0,6146 / 0,6014 |
| Doc2Vec | Regresja logistyczna | 0,6142 / 0,6003 |
| Doc2Vec | Naive Bayes | 0,5846 / 0,6038 |
| Doc2Vec | Random Forest | 0,6287 / 0,6218 |
| Doc2Vec | Ridge | 0,6146 / 0,6025 |
| Doc2Vec | SVC RBF | 0,6409 / 0,6282 |
| GloVe | Extra Trees | 0,6845 / 0,6778 |
| GloVe | LinearSVC | 0,7060 / 0,7074 |
| GloVe | Regresja logistyczna | 0,7056 / 0,7076 |
| GloVe | Naive Bayes | 0,6714 / 0,6682 |
| GloVe | Random Forest | 0,6817 / 0,6765 |
| GloVe | Ridge | 0,7079 / 0,7090 |
| GloVe | SVC RBF | **0,7206 / 0,7178** |

Najlepszy wynik uzyskał znakowy TF-IDF z SVC RBF. Optuna wybrała dla niego `C=10` i `gamma="scale"`. Wśród reprezentacji gęstych najwyższy wynik dał GloVe z SVC RBF.

### Dodatkowe porównanie strojenia dla słownego TF-IDF

Pierwsza kolumna z F1 z walidacji pokazuje najlepszy wynik przy wspólnym limicie 30 sprawdzonych ustawień. Druga pokazuje najlepszy wynik po zakończeniu danej metody. Accuracy i F1 na teście dotyczą modelu wybranego na podstawie walidacji po zakończeniu strojenia.

| Klasyfikator | Metoda | Ocenione ustawienia | F1 w walidacji po 30 | Najlepszy F1 w walidacji | Accuracy na teście | F1 na teście |
|---|---|---:|---:|---:|---:|---:|
| Ridge | Grid Search | 41 | 0,7528 | 0,7528 | 0,7689 | 0,7682 |
| Ridge | Random Search | 30 | 0,7526 | 0,7526 | 0,7684 | 0,7679 |
| Ridge | Optuna | 30 | 0,7527 | 0,7527 | 0,7693 | 0,7686 |
| Extra Trees | Grid Search | 48 | 0,6901 | 0,7019 | 0,7060 | 0,6937 |
| Extra Trees | Random Search | 30 | 0,7058 | 0,7058 | 0,7056 | 0,7098 |
| Extra Trees | Optuna | 30 | 0,7054 | 0,7054 | 0,7060 | 0,7120 |

[Wykres F1 po kolejnych próbach](wyniki/porownanie_strojenia/przebieg_f1.png) · [Wyniki porównania w CSV](wyniki/porownanie_strojenia/porownanie.csv)

![alt text](image.png)

## 5. Macierze pomyłek

Macierz pomyłek pokazuje w wierszach prawdziwą etykietę, a w kolumnach etykietę przewidzianą przez model. Poniżej znajduje się macierz dla najlepszego wyniku, czyli znakowego TF-IDF z SVC RBF strojonym przez Optunę.

| Prawdziwa etykieta | Przewidziana negatywna | Przewidziana pozytywna |
|---|---:|---:|
| Negatywna | 828 | 239 |
| Pozytywna | 231 | 835 |

Model poprawnie ocenił 1663 z 2133 zdań. Pomyłki rozłożyły się podobnie w obie strony. Model uznał 239 negatywnych opinii za pozytywne, a 231 pozytywnych za negatywne.

![Macierz pomyłek — znakowy TF-IDF, SVC RBF, Optuna](wyniki/macierze_pomylek/TFIDF_char__SVC_RBF__Optuna.png)

Wszystkie 102 wykresy PNG są w katalogu macierze pomyłek.

## 6. Wnioski

W przeprowadzonych pomiarach najlepiej sprawdził się **znakowy TF-IDF z SVC RBF**, który osiągnął **77,97% accuracy i F1 równe 0,7804**. Blisko był słowny TF-IDF z Naive Bayes, z F1 równym 0,7742.

Wśród metod gęstych najlepszy był **GloVe z SVC RBF**, z F1 równym 0,7178. Na tym zbiorze gotowe wektory GloVe dały wyższy wynik niż Word2Vec i Doc2Vec uczone na naszych zdaniach treningowych.

W pierwszej serii wyniki testowe były identyczne dla 30 par sprawdzonych wszystkimi trzema metodami. W dodatkowym porównaniu **Ridge** nadal dawał bardzo zbliżone wyniki. Różnica między najwyższym i najniższym F1 na teście wyniosła mniej niż 0,001.

Dla **Extra Trees** różnice były wyraźniejsze. Random Search uzyskał najwyższy wynik w walidacji (F1 0,7058) i trafił na swoje najlepsze ustawienie już w pierwszej próbie. Optuna wybrała swoje ustawienie w 11. próbie i uzyskała najwyższy F1 na teście (0,7120). Random Search i Optuna mogły wybierać ustawienia pomiędzy punktami badanej siatki, co mogło pomóc im znaleźć lepsze kombinacje. To porównanie dotyczy jednego przebiegu na tym podziale danych.