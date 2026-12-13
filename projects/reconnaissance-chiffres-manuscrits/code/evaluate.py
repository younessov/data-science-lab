"""
Évaluation détaillée des trois modèles : matrices de confusion,
métriques par classe, analyse des erreurs, courbes d'apprentissage.
Génère les figures utilisées dans le rapport LaTeX et les slides.
"""
import json
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    accuracy_score, precision_recall_fscore_support,
    confusion_matrix, classification_report
)

RESULTS_DIR = Path("../results")
FIG_DIR = RESULTS_DIR / "figures"
FIG_DIR.mkdir(exist_ok=True, parents=True)

MODEL_NAMES = ["knn", "mlp", "cnn"]
MODEL_LABELS = {"knn": "KNN", "mlp": "MLP", "cnn": "CNN"}


def load_results():
    y_val = np.load(RESULTS_DIR / "y_val.npy")
    preds = {name: np.load(RESULTS_DIR / f"preds_{name}.npy") for name in MODEL_NAMES}
    with open(RESULTS_DIR / "metrics_summary.json") as f:
        summary = json.load(f)
    return y_val, preds, summary


def compute_metrics_table(y_val, preds):
    """Tableau comparatif des métriques macro pour les 3 modèles."""
    rows = []
    for name in MODEL_NAMES:
        p = preds[name]
        acc = accuracy_score(y_val, p)
        precision, recall, f1, _ = precision_recall_fscore_support(
            y_val, p, average="macro"
        )
        rows.append({
            "Modèle": MODEL_LABELS[name],
            "Accuracy": round(acc * 100, 2),
            "Précision": round(precision * 100, 2),
            "Rappel": round(recall * 100, 2),
            "F1-score": round(f1 * 100, 2),
        })
    return rows


def plot_confusion_matrices(y_val, preds):
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    for ax, name in zip(axes, MODEL_NAMES):
        cm = confusion_matrix(y_val, preds[name])
        cm_pct = cm.astype(float) / cm.sum(axis=1, keepdims=True) * 100
        sns.heatmap(cm_pct, annot=True, fmt=".1f", cmap="Blues", ax=ax,
                    xticklabels=range(10), yticklabels=range(10), cbar=False)
        acc = accuracy_score(y_val, preds[name])
        ax.set_title(f"{MODEL_LABELS[name]} — Acc: {acc*100:.2f}%")
        ax.set_xlabel("Prédit")
        ax.set_ylabel("Vrai")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "confusion_matrices.png", dpi=150)
    plt.close()
    print(f"Sauvegardé : {FIG_DIR / 'confusion_matrices.png'}")


def plot_learning_curves():
    """Courbes loss/accuracy pour MLP et CNN (KNN n'a pas de courbe d'apprentissage)."""
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    for name, color in [("mlp", "tab:orange"), ("cnn", "tab:blue")]:
        hist_path = RESULTS_DIR / f"history_{name}.json"
        if not hist_path.exists():
            continue
        with open(hist_path) as f:
            hist = json.load(f)
        epochs = range(1, len(hist["train_loss"]) + 1)
        axes[0, 0].plot(epochs, hist["train_loss"], label=f"{MODEL_LABELS[name]} train", color=color)
        axes[0, 1].plot(epochs, hist["val_loss"], label=f"{MODEL_LABELS[name]} val", color=color)
        axes[1, 0].plot(epochs, hist["train_acc"], label=f"{MODEL_LABELS[name]} train", color=color)
        axes[1, 1].plot(epochs, hist["val_acc"], label=f"{MODEL_LABELS[name]} val", color=color)

    axes[0, 0].set_title("Perte (entraînement)")
    axes[0, 1].set_title("Perte (validation)")
    axes[1, 0].set_title("Accuracy (entraînement)")
    axes[1, 1].set_title("Accuracy (validation)")
    for ax in axes.flat:
        ax.set_xlabel("Époque")
        ax.legend()
        ax.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "learning_curves.png", dpi=150)
    plt.close()
    print(f"Sauvegardé : {FIG_DIR / 'learning_curves.png'}")


def analyze_errors(y_val, preds, X_val_flat=None, top_n=10):
    """Identifie les confusions les plus fréquentes pour le meilleur modèle (CNN)."""
    best = "cnn"
    p = preds[best]
    errors = np.where(p != y_val)[0]
    confusion_pairs = {}
    for idx in errors:
        pair = (int(y_val[idx]), int(p[idx]))
        confusion_pairs[pair] = confusion_pairs.get(pair, 0) + 1

    sorted_pairs = sorted(confusion_pairs.items(), key=lambda x: -x[1])[:top_n]
    print(f"\nTop {top_n} confusions ({MODEL_LABELS[best]}) — (vrai -> prédit) : nombre")
    for (true_c, pred_c), count in sorted_pairs:
        print(f"  {true_c} -> {pred_c} : {count} erreurs")

    return sorted_pairs, errors


def plot_misclassified_examples(y_val, preds, X_val_img, model_name="cnn", n=12):
    """Affiche des exemples d'images mal classées (utile pour la partie qualitative de l'article)."""
    p = preds[model_name]
    errors = np.where(p != y_val)[0]
    n = min(n, len(errors))
    sample = np.random.RandomState(42).choice(errors, size=n, replace=False)

    fig, axes = plt.subplots(2, 6, figsize=(15, 5))
    for ax, idx in zip(axes.flat, sample):
        img = X_val_img[idx].reshape(28, 28)
        ax.imshow(img, cmap="gray")
        ax.set_title(f"Vrai: {y_val[idx]} | Préd: {p[idx]}", fontsize=10)
        ax.axis("off")
    plt.suptitle(f"Exemples mal classés — {MODEL_LABELS[model_name]}")
    plt.tight_layout()
    plt.savefig(FIG_DIR / f"misclassified_{model_name}.png", dpi=150)
    plt.close()
    print(f"Sauvegardé : {FIG_DIR / f'misclassified_{model_name}.png'}")


def generate_submission(model, X_test_img, output_path="../submission.csv"):
    """Génère le fichier de soumission au format attendu par Kaggle."""
    import torch
    import pandas as pd

    model.eval()
    with torch.no_grad():
        preds = model(torch.tensor(X_test_img, dtype=torch.float32)).argmax(1).numpy()

    submission = pd.DataFrame({
        "ImageId": np.arange(1, len(preds) + 1),
        "Label": preds
    })
    submission.to_csv(output_path, index=False)
    print(f"Fichier de soumission sauvegardé : {output_path}")


def main():
    y_val, preds, summary = load_results()

    print("=== Tableau comparatif des métriques ===")
    table = compute_metrics_table(y_val, preds)
    for row in table:
        print(row)
    with open(RESULTS_DIR / "metrics_table.json", "w") as f:
        json.dump(table, f, indent=2)

    plot_confusion_matrices(y_val, preds)
    plot_learning_curves()
    analyze_errors(y_val, preds)

    print("\nÉvaluation terminée. Figures dans results/figures/")


if __name__ == "__main__":
    main()
