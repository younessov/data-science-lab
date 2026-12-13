"""
Définitions des trois modèles de la progression pédagogique :
KNN (baseline classique) -> MLP (réseau dense) -> CNN (réseau convolutif).
"""
from sklearn.neighbors import KNeighborsClassifier
import torch
import torch.nn as nn


def build_knn(n_neighbors=5):
    """
    Baseline classique. Le KNN classe un chiffre en regardant les k images
    d'entraînement les plus proches (distance euclidienne sur les 784 pixels)
    et en votant à la majorité. Sert de référence simple avant les réseaux de neurones.
    """
    return KNeighborsClassifier(n_neighbors=n_neighbors, n_jobs=-1)


class MLP(nn.Module):
    """
    Perceptron multicouche (réseau dense).
    Architecture : 784 -> 256 -> 128 -> 10, avec ReLU et Dropout.
    Ne tient pas compte de la structure spatiale 2D de l'image (contrairement au CNN).
    """
    def __init__(self, input_dim=784, hidden1=256, hidden2=128, n_classes=10, dropout=0.3):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, hidden1),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden1, hidden2),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden2, n_classes),
        )

    def forward(self, x):
        # x attendu en (N, 784)
        return self.net(x)


class CNN(nn.Module):
    """
    Réseau convolutif simple.
    Architecture : 2 blocs Conv2D+ReLU+MaxPool, puis classifieur dense.
    Exploite la structure spatiale locale des pixels (contrairement au MLP),
    ce qui est l'intuition centrale justifiant son avantage sur ce type de données.

    Bloc 1 : Conv(1->32, 3x3) -> ReLU -> MaxPool(2x2)   : 28x28 -> 14x14
    Bloc 2 : Conv(32->64, 3x3) -> ReLU -> MaxPool(2x2)  : 14x14 -> 7x7
    Classifieur : Flatten(64*7*7) -> FC(128) -> Dropout -> FC(10)
    """
    def __init__(self, n_classes=10, dropout=0.3):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 32, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),  # 28 -> 14
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),  # 14 -> 7
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Linear(64 * 7 * 7, 128),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(128, n_classes),
        )

    def forward(self, x):
        # x attendu en (N, 1, 28, 28)
        x = self.features(x)
        return self.classifier(x)


def count_parameters(model):
    """Compte les paramètres entraînables d'un modèle PyTorch."""
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


if __name__ == "__main__":
    mlp = MLP()
    cnn = CNN()
    print(f"MLP  : {count_parameters(mlp):,} paramètres")
    print(f"CNN  : {count_parameters(cnn):,} paramètres")
