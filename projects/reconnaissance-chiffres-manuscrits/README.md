# Reconnaissance automatique de chiffres manuscrits

**Comparaison de trois approches de classification : KNN, MLP et CNN**

## Présentation du projet

Ce projet porte sur la reconnaissance automatique de chiffres manuscrits à partir d'images numériques. Il consiste à étudier et comparer trois approches de classification de complexité croissante : les **K plus proches voisins (KNN)**, le **Perceptron multicouche (MLP)** et le **Réseau de neurones convolutif (CNN)**.

L'objectif est d'évaluer leurs performances sur un même jeu de données et selon un protocole expérimental commun, afin de comprendre l'apport des réseaux de neurones et, plus particulièrement, des architectures convolutives pour la classification d'images.

Le travail comprend l'étude théorique des méthodes, le prétraitement des données, l'expérimentation, l'évaluation comparative et l'analyse des résultats.

## Objectifs

- Comprendre le problème de la reconnaissance automatique de chiffres manuscrits.
- Explorer et préparer un jeu de données d'images au format CSV.
- Étudier trois approches de classification : KNN, MLP et CNN.
- Comprendre le fonctionnement et les caractéristiques de chaque architecture.
- Comparer les modèles à l'aide de métriques d'évaluation communes.
- Analyser les erreurs de classification et les confusions entre les chiffres.
- Étudier l'intérêt de la convolution pour exploiter la structure spatiale des images.

## Jeu de données

Le projet utilise le jeu de données **Digit Recognizer de Kaggle**, dérivé de MNIST.

Le fichier `train.csv` contient 42 000 exemples répartis sur 785 colonnes :

| Élément | Description |
|---|---|
| `label` | Chiffre correspondant à l'image (0 à 9) |
| `pixel0` à `pixel783` | Valeurs des 784 pixels de l'image |
| Dimensions originales | 28 × 28 pixels |
| Valeurs des pixels | De 0 à 255 |
| Nombre de classes | 10 |

Chaque image est représentée par un vecteur de 784 valeurs, associé à son étiquette.

## Méthodologie

### 1. Prétraitement des données

Le prétraitement comprend :

- Chargement des données depuis le fichier CSV.
- Vérification des valeurs manquantes.
- Séparation des variables explicatives (`pixels`) et de la variable cible (`label`).
- Normalisation des valeurs des pixels dans l'intervalle [0, 1].
- Division stratifiée des données en ensembles d'entraînement (90 %) et de validation (10 %).
- Réorganisation des images sous forme de tenseurs 28 × 28 pour le CNN.

### 2. Modèles étudiés

#### KNN — K-Nearest Neighbors

Le modèle KNN classe une image en recherchant ses `k` voisins les plus proches dans l'espace des pixels. La classe prédite correspond au vote majoritaire des voisins.

- Nombre de voisins : k = 5
- Distance utilisée : distance euclidienne.
- Rôle : modèle de référence (*baseline*).

#### MLP — Multilayer Perceptron

Le MLP est un réseau de neurones entièrement connecté qui apprend des représentations à partir des valeurs des pixels.

Architecture :

`784 → 256 → 128 → 10`

Caractéristiques :
- Fonction d'activation ReLU.
- Dropout de 0,3 pour limiter le surapprentissage.
- Fonction de perte : Cross-Entropy Loss.
- Optimiseur : Adam.
- Entraînement : 15 époques.

#### CNN — Convolutional Neural Network

Le CNN exploite directement la structure spatiale des images grâce à des filtres convolutifs.

Architecture générale :
- Deux blocs de convolution suivis de ReLU et de Max Pooling.
- Premier bloc : 1 canal d'entrée vers 32 cartes de caractéristiques.
- Deuxième bloc : 32 vers 64 cartes de caractéristiques.
- Classifieur dense final : 3136 → 128 → 10.
- Dropout de 0,3.
- Entraînement : 15 époques avec Adam.

## Évaluation et résultats

Les trois modèles sont évalués sur le même ensemble de validation, composé de 4 200 images.

Les métriques utilisées sont :
- Accuracy
- Précision (*Precision*)
- Rappel (*Recall*)
- F1-score
- Temps moyen d'inférence par image

### Comparaison des modèles

Résultats expérimentaux rapportés dans l'étude :

| Modèle | Accuracy | Précision | Rappel | F1-score |
|---|---:|---:|---:|---:|
| KNN | 96,93 % | 96,97 % | 96,87 % | 96,89 % |
| MLP | 97,81 % | 97,82 % | 97,76 % | 97,78 % |
| CNN | **99,17 %** | **99,17 %** | **99,16 %** | **99,16 %** |

### Temps d'inférence

| Modèle | Temps moyen par image |
|---|---:|
| KNN | 1,574 ms |
| MLP | 0,014 ms |
| CNN | 0,327 ms |

### Principales observations

- Le KNN constitue une approche de référence simple, mais son calcul des distances devient coûteux lors de la classification.
- Le MLP améliore les performances en apprenant des représentations non linéaires des pixels.
- Le CNN obtient les meilleures performances de classification grâce à sa capacité à exploiter les relations spatiales locales entre les pixels.
- Le MLP présente le temps d'inférence le plus faible parmi les trois modèles étudiés.

## Analyse des erreurs

L'étude des matrices de confusion permet d'identifier les chiffres les plus fréquemment confondus.

L'analyse qualitative des erreurs du CNN permet également d'examiner les images mal classées et de mieux comprendre les difficultés liées à certains tracés manuscrits ambigus.

## Structure du projet

```text
reconnaissance-chiffres-manuscrits/
│
├── README.md
│
├── code/
│   ├── train.py
│   ├── models.py
│   ├── preprocessing.py
│   └── evaluate.py
│
├── data/
│   └── train.csv
│
├── presentation/
│   └── presentation.pptx
│
├── report/
│   ├── rapport_projet.pdf
│   └── article_scientifique.pdf
│
├── results/
│   ├── figures/
│   └── metrics/
│
└── requirements.txt
```

## Technologies et bibliothèques

- **Python** — langage de programmation.
- **NumPy** — manipulation des tableaux numériques.
- **Pandas** — chargement et manipulation des données.
- **Scikit-learn** — implémentation du KNN et outils d'évaluation.
- **PyTorch** — construction et entraînement des réseaux MLP et CNN.
- **Matplotlib** et **Seaborn** — visualisation des résultats.

## Contribution personnelle

J'ai réalisé seul le travail académique de ce projet, à l'exception de l'écriture du code source Python.

Ma contribution comprend notamment :

- L'étude du problème de reconnaissance des chiffres manuscrits et de ses fondements.
- La compréhension des méthodes KNN, MLP et CNN ainsi que de leurs différences structurelles.
- L'étude du prétraitement des images et du protocole expérimental.
- La compréhension du fonctionnement des scripts Python utilisés pour les expériences.
- L'exécution et le test des scripts afin de vérifier leur fonctionnement.
- L'analyse comparative des résultats et l'interprétation des performances.
- La préparation du rapport, de l'article scientifique et de la présentation du projet.

**Note sur l'implémentation :** les scripts Python présents dans ce dépôt ont été étudiés, compris et testés dans le cadre du projet. Leur écriture initiale n'est pas revendiquée comme une contribution personnelle.

## Contexte académique

- **Module :** Traitement des données multimédia et visualisation des données
- **Formation :** Master Sciences des Données
- **Établissement :** École Normale Supérieure de Tétouan
- **Université :** Université Abdelmalek Essaâdi

## Références

- LeCun, Y., Cortes, C. & Burges, C. J. C. — [The MNIST Database of Handwritten Digits](http://yann.lecun.com/exdb/mnist/).
- LeCun, Y. et al. (1998) — [Gradient-Based Learning Applied to Document Recognition](https://ieeexplore.ieee.org/document/726791).
- Pedregosa, F. et al. (2011) — [Scikit-learn: Machine Learning in Python](https://jmlr.org/papers/v12/pedregosa11a.html).
- Géron, A. (2022) — *Hands-On Machine Learning with Scikit-Learn, Keras, and TensorFlow*, 3rd Edition.
- Goodfellow, I., Bengio, Y. & Courville, A. (2016) — [Deep Learning](https://www.deeplearningbook.org/).

---

**Auteur : Youness Eddamej**  
Master Sciences des Données — ENS Tétouan
