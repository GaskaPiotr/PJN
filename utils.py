import csv
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from matplotlib.figure import Figure
from sklearn.metrics import accuracy_score, confusion_matrix, ConfusionMatrixDisplay, f1_score


RESULT_FIELDS = (
    "reprezentacja", "klasyfikator", "strojenie", "accuracy", "f1",
    "tn", "fp", "fn", "tp", "parametry", "sekundy_strojenia", "macierz_png",
)
TRIAL_FIELDS = (
    "reprezentacja", "klasyfikator", "proba", "f1_cv",
    "powtorzona_konfiguracja", "parametry",
)


def evaluate_model(model, X_test, y_test, output_dir, representation, classifier, method):
    """Liczy metryki testowe i zapisuje macierz z wierszami etykiet rzeczywistych."""
    predicted = model.predict(X_test)
    matrix = confusion_matrix(y_test, predicted, labels=[0, 1])
    tn, fp, fn, tp = matrix.ravel()

    filename = f"{representation}__{classifier}__{method}.png"
    relative_path = Path("macierze_pomylek") / filename
    target = output_dir / relative_path
    target.parent.mkdir(parents=True, exist_ok=True)

    figure = Figure(figsize=(5.4, 4.2), layout="constrained")
    axes = figure.subplots()
    ConfusionMatrixDisplay(matrix, display_labels=["negatywny", "pozytywny"]).plot(
        ax=axes, cmap="Blues", colorbar=False, values_format="d",
    )
    axes.set_title(f"{representation} · {classifier}\n{method}")
    axes.set_xlabel("Etykieta przewidziana")
    axes.set_ylabel("Etykieta rzeczywista")
    figure.savefig(target, dpi=120)
    figure.clear()

    return {
        "accuracy": accuracy_score(y_test, predicted),
        "f1": f1_score(y_test, predicted, pos_label=1, zero_division=0),
        "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp),
        "macierz_png": relative_path.as_posix(),
    }


def write_csv(path, rows, fields):
    """Zapisuje kompletny CSV w UTF-8 z BOM dla zgodności z arkuszami."""
    with NamedTemporaryFile(
        mode="w", encoding="utf-8-sig", newline="", dir=path.parent, delete=False,
    ) as temporary:
        temp_path = Path(temporary.name)
        writer = csv.DictWriter(temporary, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({**row, "parametry": json.dumps(row["parametry"], sort_keys=True)})
    temp_path.replace(path)
