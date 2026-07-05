"""
Hava Kalitesi Tahmini - Pekin PM2.5 verisi uzerinde AQI siniflandirmasi.

Iki algoritma karsilastirmasi:
  - Random Forest (ensemble, agac tabanli)
  - KNN (mesafe tabanli)

Calistirma:
    pip install -r requirements.txt
    python main.py          # 8 sinifli (varsayilan)
    python main.py 4        # 4 sinifli
"""

from datetime import datetime
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import requests

import matplotlib
matplotlib.use("Agg")  # GUI gerektirmeden PNG'ye yaz
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix,
)


PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"
OUTPUT_DIR = PROJECT_DIR / "outputs"
DATA_PATH = DATA_DIR / "PRSA_data.csv"
DATA_URL = (
    "https://archive.ics.uci.edu/ml/machine-learning-databases/00381/"
    "PRSA_data_2010.1.1-2014.12.31.csv"
)
RESULTS_PATH = OUTPUT_DIR / "results.txt"

# PM2.5 -> AQI kategorisi (sinif sayisina gore)
CLASS_CONFIGS = {
    8: {
        "bins": [0, 12, 25, 35, 55, 90, 150, 250, np.inf],
        "labels": [
            "Cok Iyi",
            "Iyi",
            "Orta-Dusuk",
            "Orta-Yuksek",
            "Hassas Saglik.",
            "Saglikiz",
            "Cok Saglikiz",
            "Tehlikeli",
        ],
    },
    4: {
        # Klasik 4-kademeli olcek: temiz / orta / kotu / tehlikeli
        "bins": [0, 35, 90, 250, np.inf],
        "labels": ["Iyi", "Orta", "Kotu", "Tehlikeli"],
    },
}


def download_data() -> None:
    """UCI'dan PRSA_data.csv indirir, yoksa."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if DATA_PATH.exists():
        print(f"[veri] {DATA_PATH.name} zaten mevcut, indirmeye gerek yok.")
        return

    print(f"[veri] Indiriliyor: {DATA_URL}")
    try:
        resp = requests.get(DATA_URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"[HATA] Veri indirilemedi: {e}")
        print(f"       Lutfen elle indirip su konuma kaydedin: {DATA_PATH}")
        sys.exit(1)

    DATA_PATH.write_bytes(resp.content)
    print(f"[veri] Kaydedildi -> {DATA_PATH}  ({DATA_PATH.stat().st_size // 1024} KB)")


def load_and_preprocess() -> tuple[pd.DataFrame, pd.Series]:
    """CSV'yi okur, temizler, 8 sinifli hedefi uretir, X ve y dondurur."""
    print("\n[onisleme] CSV okunuyor...")
    df = pd.read_csv(DATA_PATH)
    print(f"[onisleme] Ham veri sekli: {df.shape}")

    # 1) PM2.5 NaN olan satirlari at (target turetiyoruz, dolduramayiz)
    before = len(df)
    df = df.dropna(subset=["pm2.5"]).copy()
    print(f"[onisleme] NaN PM2.5 atildi: {before - len(df)} satir silindi, kalan {len(df)}")

    # 2) Hedefi (8 sinif) uret
    df["aqi_class"] = pd.cut(
        df["pm2.5"],
        bins=AQI_BINS,
        labels=range(N_CLASSES),
        include_lowest=True,
        right=False,
    ).astype(int)

    # 3) Sinif dagilimi
    print("\n[onisleme] Sinif dagilimi:")
    dist = df["aqi_class"].value_counts().sort_index()
    for cls, count in dist.items():
        pct = 100 * count / len(df)
        print(f"  Sinif {cls} ({AQI_LABELS[cls]:>15s}): {count:>6d}  ({pct:5.2f}%)")

    # 4) Ozellik secimi -- pm2.5 ASLA X'te olmamali (data leakage)!
    feature_cols = ["month", "hour", "DEWP", "TEMP", "PRES", "Iws", "Is", "Ir", "cbwd"]
    X = df[feature_cols].copy()
    y = df["aqi_class"].copy()

    # 5) Kategorik sutunu (ruzgar yonu) one-hot encode et
    X = pd.get_dummies(X, columns=["cbwd"], drop_first=True)
    print(f"[onisleme] Ozellik matrisi sekli: {X.shape}")
    print(f"[onisleme] Sutunlar: {list(X.columns)}")

    return X, y


def make_pipelines() -> dict[str, Pipeline]:
    """RF ve KNN icin scaler+model pipeline'lari."""
    rf = RandomForestClassifier(
        n_estimators=200,
        max_depth=None,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )
    knn = KNeighborsClassifier(
        n_neighbors=15,
        weights="distance",
        n_jobs=-1,
    )
    return {
        "Random Forest": Pipeline([("scaler", StandardScaler()), ("clf", rf)]),
        "KNN": Pipeline([("scaler", StandardScaler()), ("clf", knn)]),
    }


def evaluate_and_plot(
    name: str, y_true: pd.Series, y_pred: np.ndarray
) -> tuple[float, float]:
    """Metrikleri yazdirir, confusion matrix PNG'sini kaydeder."""
    acc = accuracy_score(y_true, y_pred)
    f1m = f1_score(y_true, y_pred, average="macro", zero_division=0)

    print(f"\n=== {name} ===")
    print(f"Accuracy : {acc:.4f}")
    print(f"Macro-F1 : {f1m:.4f}")
    print("\nclassification_report:")
    print(classification_report(y_true, y_pred, target_names=AQI_LABELS, zero_division=0))

    cm = confusion_matrix(y_true, y_pred, labels=list(range(N_CLASSES)))
    fig, ax = plt.subplots(figsize=(9, 7))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=AQI_LABELS,
        yticklabels=AQI_LABELS,
        ax=ax,
        cbar=False,
    )
    ax.set_xlabel("Tahmin")
    ax.set_ylabel("Gercek")
    ax.set_title(f"Confusion Matrix - {name}\nAccuracy={acc:.3f}, Macro-F1={f1m:.3f}")
    plt.xticks(rotation=30, ha="right")
    plt.yticks(rotation=0)
    plt.tight_layout()

    safe = name.lower().replace(" ", "_")
    out_path = OUTPUT_DIR / f"confusion_matrix_{safe}_{N_CLASSES}class.png"
    fig.savefig(out_path, dpi=120)
    plt.close(fig)
    print(f"[grafik] Kaydedildi: {out_path}")

    return acc, f1m


def plot_comparison(results: dict[str, tuple[float, float]]) -> None:
    """Iki modelin Accuracy ve Macro-F1 degerlerini bar chart olarak ciz."""
    names = list(results.keys())
    accs = [results[n][0] for n in names]
    f1s = [results[n][1] for n in names]

    x = np.arange(len(names))
    width = 0.35
    fig, ax = plt.subplots(figsize=(7, 5))
    bars1 = ax.bar(x - width / 2, accs, width, label="Accuracy", color="#4C72B0")
    bars2 = ax.bar(x + width / 2, f1s, width, label="Macro-F1", color="#DD8452")

    for bars in (bars1, bars2):
        for b in bars:
            ax.text(
                b.get_x() + b.get_width() / 2,
                b.get_height() + 0.01,
                f"{b.get_height():.3f}",
                ha="center",
                va="bottom",
                fontsize=9,
            )

    ax.set_xticks(x)
    ax.set_xticklabels(names)
    ax.set_ylim(0, 1.0)
    ax.set_ylabel("Skor")
    ax.set_title(f"Model Karsilastirmasi - Pekin PM2.5 ({N_CLASSES} sinif)")
    ax.legend()
    plt.tight_layout()
    out_path = OUTPUT_DIR / f"comparison_bar_{N_CLASSES}class.png"
    fig.savefig(out_path, dpi=120)
    plt.close(fig)
    print(f"\n[grafik] Karsilastirma grafigi: {out_path}")


def append_results(results: dict[str, tuple[float, float]]) -> None:
    """Sonuclari outputs/results.txt dosyasina ekler (uzerine yazmaz, append)."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        "=" * 60,
        f"Calisma zamani : {timestamp}",
        f"Sinif sayisi   : {N_CLASSES}",
        f"Sinif etiketleri: {AQI_LABELS}",
        "-" * 60,
    ]
    for name, (acc, f1m) in results.items():
        lines.append(f"  {name:<15s}  Accuracy={acc:.4f}   Macro-F1={f1m:.4f}")
    winner = max(results, key=lambda n: results[n][0])
    lines.append(f"  KAZANAN: {winner}")
    lines.append("")

    with open(RESULTS_PATH, "a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"\n[kayit] Sonuclar eklendi -> {RESULTS_PATH}")


def main() -> None:
    print(f"\n>>> Calisma: {N_CLASSES} sinifli AQI siniflandirmasi <<<\n")
    download_data()
    X, y = load_and_preprocess()

    print("\n[bolme] Train/test ayriliyor (80/20, stratified)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )
    print(f"[bolme] Train: {X_train.shape}, Test: {X_test.shape}")

    pipelines = make_pipelines()
    results: dict[str, tuple[float, float]] = {}

    for name, pipe in pipelines.items():
        print(f"\n[egitim] {name} egitiliyor...")
        pipe.fit(X_train, y_train)
        print(f"[egitim] {name} tahmin yapiyor...")
        y_pred = pipe.predict(X_test)
        results[name] = evaluate_and_plot(name, y_test, y_pred)

    plot_comparison(results)

    # Final ozet
    print("\n" + "=" * 50)
    print("KARSILASTIRMA OZETI")
    print("=" * 50)
    for name, (acc, f1m) in results.items():
        print(f"  {name:<15s}  Accuracy={acc:.4f}   Macro-F1={f1m:.4f}")

    winner = max(results, key=lambda n: results[n][0])
    print(f"\n>>> KAZANAN: {winner} (en yuksek Accuracy)")
    print(
        f">>> Yorum: {winner} modeli, hava sartlarina bakarak PM2.5 hava kalitesi "
        f"sinifini diger modelden daha iyi tahmin etti."
    )

    append_results(results)


if __name__ == "__main__":
    # Komut satiri argumani: python main.py 4  veya  python main.py 8
    arg = sys.argv[1] if len(sys.argv) > 1 else "8"
    try:
        N_CLASSES = int(arg)
    except ValueError:
        print(f"[HATA] Gecersiz sinif sayisi: {arg}")
        sys.exit(1)
    if N_CLASSES not in CLASS_CONFIGS:
        print(
            f"[HATA] Desteklenmeyen sinif sayisi: {N_CLASSES}. "
            f"Kullanilabilir: {sorted(CLASS_CONFIGS.keys())}"
        )
        sys.exit(1)
    AQI_BINS = CLASS_CONFIGS[N_CLASSES]["bins"]
    AQI_LABELS = CLASS_CONFIGS[N_CLASSES]["labels"]
    main()
