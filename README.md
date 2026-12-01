# PJN
Przetwarzanie języka naturalnego

Każdy lab jest na osobnym branchu


Instrukcja obsługi:

python -m venv venv

.\venv\Scripts\Activate.ps1

pip install -r requirements.txt

## Laboratorium 4 — analiza sentymentu, poziom 5.0

Wybraliśmy zadanie B i zbiór **Sentence Polarity v1.0**. Zdanie z pozytywnej recenzji ma etykietę `1`, a z negatywnej `0`. Skrypt korzysta z istniejącego preprocessingu i podziału 80/20.

### Uruchomienie eksperymentów Michała

Pomiar wykonaliśmy na Pythonie 3.12. Poniższe polecenia uruchom w PowerShellu z katalogu `project4`, po utworzeniu środowiska i instalacji zależności.

```powershell
$env:PYTHONHASHSEED = '42'
python run_michal.py
```

Przy pierwszym uruchomieniu NLTK pobiera korpus i słowniki, a Gensim pobiera około 66 MiB wektorów GloVe. Pliki trafiają do pamięci podręcznej bibliotek. Czas pełnego strojenia zależy od komputera. Poniższe polecenie uruchamia tylko Word2Vec i zapisuje wyniki w osobnym katalogu.

```powershell
python run_michal.py --reprezentacja Word2Vec --output wyniki/word2vec
```

### Zakres i procedura

| Reprezentacja | Sposób tworzenia wektora zdania |
| --- | --- |
| Word2Vec | Średnia znanych słów, CBOW, 50 wymiarów, okno 5, `min_count=2`, 20 epok |
| Doc2Vec | PV-DBOW (`dm=0`), 50 wymiarów, `min_count=2`, 40 epok treningu i 40 epok inferencji |
| GloVe | Średnia znanych słów z gotowego `glove-wiki-gigaword-50`, 50 wymiarów |

Skrypt uruchamia wszystkie trzy metody strojenia dla siedmiu klasyfikatorów na reprezentacjach gęstych oraz dla Random Forest, Extra Trees i Ridge na reprezentacjach rzadkich. Dla pozostałych czterech klasyfikatorów na reprezentacjach rzadkich skrypt uruchamia Optunę. Razem są 102 konfiguracje objęte tym uruchomieniem.

Word2Vec i Doc2Vec są uczone na zbiorze treningowym. Do strojenia służy F1 z tych samych trzech stratyfikowanych foldów na wektorach treningowych. Każda metoda używa tej samej siatki parametrów dla danego klasyfikatora. Optuna korzysta z TPE i wykonuje 30 prób, a przy powtórzeniu parametrów używa już obliczonego F1. Po wyborze parametrów skrypt oblicza accuracy, binarne F1 dla klasy pozytywnej i macierz pomyłek na zbiorze testowym.

### Pliki z wynikami

- [Tabela wyników](wyniki/wyniki_michal.csv) zawiera metryki testowe, parametry, czasy strojenia z ponownym dopasowaniem i ścieżki do macierzy.
- [Próby Optuny](wyniki/optuna_proby.csv) zawierają parametry i średnie F1 z walidacji dla każdej próby.
- [Macierze pomyłek](wyniki/macierze_pomylek/) mają etykiety rzeczywiste w wierszach i przewidziane w kolumnach.
- [Sprawozdanie](Sprawozdanie.md) opisują reprezentacje gęste, strojenie i wnioski z pomiarów.

Najwyższy wynik w tej serii dały znakowy TF-IDF i SVC z jądrem RBF strojony Optuną (F1 0,7804, accuracy 0,7797). Wśród reprezentacji gęstych najlepszy był GloVe z SVC RBF (F1 0,7178, accuracy 0,7206). Dla 30 par sprawdzonych wszystkimi trzema metodami metryki testowe były identyczne.
