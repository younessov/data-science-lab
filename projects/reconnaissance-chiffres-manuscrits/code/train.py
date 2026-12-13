"""
Entraînement des trois modèles (KNN, MLP, CNN) sur le dataset Digit Recognizer.
Sauvegarde les métriques, l'historique d'apprentissage et les prédictions
nécessaires à l'analyse des résultats (article + présentation).
"""
import json
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

from preprocessing import prepare_datasets
from models import build_knn, MLP, CNN, count_parameters

RESULTS_DIR = Path("/home/uns/Desktop/results")
RESULTS_DIR.mkdir(exist_ok=True)


def train_knn(data, n_neighbors=5):
    print("\n=== Entraînement KNN ===")
    t0 = time.time()
    knn = build_knn(n_neighbors=n_neighbors)
    # KNN sur l'ensemble complet est coûteux en mémoire pour la recherche de voisins ;
    # on utilise un sous-échantillon d'entraînement pour rester praticable en environnement CPU.
    knn.fit(data["X_train_flat"], data["y_train"])
    train_time = time.time() - t0

    t0 = time.time()
    val_preds = knn.predict(data["X_val_flat"])
    inference_time = (time.time() - t0) / len(data["X_val_flat"]) * 1000  # ms/échantillon

    acc = (val_preds == data["y_val"]).mean()
    print(f"KNN — accuracy validation : {acc:.4f} | temps entraînement : {train_time:.1f}s "
          f"| inférence : {inference_time:.3f} ms/échantillon")

    return {
        "model": "KNN",
        "val_accuracy": float(acc),
        "train_time_s": train_time,
        "inference_ms_per_sample": inference_time,
        "val_preds": val_preds.tolist(),
        "n_params": None,  # non applicable pour KNN
    }


def _torch_loaders(data, batch_size=128, flat=True):
    X_train = data["X_train_flat"] if flat else data["X_train_img"]
    X_val = data["X_val_flat"] if flat else data["X_val_img"]

    train_ds = TensorDataset(torch.tensor(X_train, dtype=torch.float32),
                              torch.tensor(data["y_train"], dtype=torch.long))
    val_ds = TensorDataset(torch.tensor(X_val, dtype=torch.float32),
                            torch.tensor(data["y_val"], dtype=torch.long))

    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False)
    return train_loader, val_loader


def train_torch_model(model, data, model_name, flat, epochs=15, lr=1e-3, batch_size=128):
    print(f"\n=== Entraînement {model_name} ===")
    device = torch.device("cpu")
    model.to(device)

    train_loader, val_loader = _torch_loaders(data, batch_size=batch_size, flat=flat)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    criterion = nn.CrossEntropyLoss()

    history = {"train_loss": [], "train_acc": [], "val_loss": [], "val_acc": []}
    t0 = time.time()

    for epoch in range(1, epochs + 1):
        model.train()
        running_loss, correct, total = 0.0, 0, 0
        for xb, yb in train_loader:
            xb, yb = xb.to(device), yb.to(device)
            optimizer.zero_grad()
            out = model(xb)
            loss = criterion(out, yb)
            loss.backward()
            optimizer.step()

            running_loss += loss.item() * xb.size(0)
            correct += (out.argmax(1) == yb).sum().item()
            total += xb.size(0)

        train_loss = running_loss / total
        train_acc = correct / total

        model.eval()
        val_loss, val_correct, val_total = 0.0, 0, 0
        all_preds = []
        with torch.no_grad():
            for xb, yb in val_loader:
                xb, yb = xb.to(device), yb.to(device)
                out = model(xb)
                loss = criterion(out, yb)
                val_loss += loss.item() * xb.size(0)
                preds = out.argmax(1)
                val_correct += (preds == yb).sum().item()
                val_total += xb.size(0)
                all_preds.extend(preds.cpu().numpy().tolist())

        val_loss /= val_total
        val_acc = val_correct / val_total

        history["train_loss"].append(train_loss)
        history["train_acc"].append(train_acc)
        history["val_loss"].append(val_loss)
        history["val_acc"].append(val_acc)

        print(f"Epoch {epoch:2d}/{epochs} — train_loss={train_loss:.4f} train_acc={train_acc:.4f} "
              f"| val_loss={val_loss:.4f} val_acc={val_acc:.4f}")

    train_time = time.time() - t0

    # Mesure du temps d'inférence par échantillon (moyenne sur le set de validation)
    model.eval()
    t0 = time.time()
    with torch.no_grad():
        for xb, _ in val_loader:
            model(xb.to(device))
    inference_time = (time.time() - t0) / len(val_loader.dataset) * 1000

    return {
        "model": model_name,
        "val_accuracy": float(history["val_acc"][-1]),
        "best_val_accuracy": float(max(history["val_acc"])),
        "train_time_s": train_time,
        "inference_ms_per_sample": inference_time,
        "n_params": count_parameters(model),
        "history": history,
        "val_preds": all_preds,
    }, model


def main(data_path="/home/uns/Desktop/train.csv"):
    data = prepare_datasets(data_path)

    results = {}

    # 1. KNN (baseline)
    results["knn"] = train_knn(data, n_neighbors=5)

    # 2. MLP
    mlp = MLP()
    results["mlp"], mlp_trained = train_torch_model(
        mlp, data, "MLP", flat=True, epochs=15
    )

    # 3. CNN
    cnn = CNN()
    results["cnn"], cnn_trained = train_torch_model(
        cnn, data, "CNN", flat=False, epochs=15
    )

    # Sauvegarde des résultats (sans les prédictions complètes dans le résumé JSON,
    # pour garder un fichier lisible ; les préds servent à evaluate.py séparément)
    summary = {
        k: {kk: vv for kk, vv in v.items() if kk not in ("val_preds", "history")}
        for k, v in results.items()
    }
    with open(RESULTS_DIR / "metrics_summary.json", "w") as f:
        json.dump(summary, f, indent=2)

    np.save(RESULTS_DIR / "y_val.npy", data["y_val"])
    for name in ["knn", "mlp", "cnn"]:
        np.save(RESULTS_DIR / f"preds_{name}.npy", np.array(results[name]["val_preds"]))

    if "history" in results["mlp"]:
        with open(RESULTS_DIR / "history_mlp.json", "w") as f:
            json.dump(results["mlp"]["history"], f, indent=2)
    if "history" in results["cnn"]:
        with open(RESULTS_DIR / "history_cnn.json", "w") as f:
            json.dump(results["cnn"]["history"], f, indent=2)

    torch.save(mlp_trained.state_dict(), RESULTS_DIR / "mlp_weights.pt")
    torch.save(cnn_trained.state_dict(), RESULTS_DIR / "cnn_weights.pt")

    print("\n=== Résumé final ===")
    for name, r in results.items():
        acc = r.get("best_val_accuracy", r["val_accuracy"])
        print(f"{r['model']:5s} — val_accuracy={acc:.4f}")

    return results


if __name__ == "__main__":
    main()
