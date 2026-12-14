# Deep Learning — Continuous Assessment

This repository contains the practical work completed for the **Deep Learning** module during Semester 3 of the **Master in Data Science** program.

The continuous assessment focuses on applying Artificial Neural Networks to two supervised learning problems: classification and regression. It also compares two implementation approaches: **Scikit-learn** and **TensorFlow/Keras**.

## Project Objectives

The main objectives of this assessment are:

- Understand the fundamentals of Artificial Neural Networks.
- Implement Multi-Layer Perceptrons (MLP) using Scikit-learn.
- Build neural network models using TensorFlow and Keras.
- Apply data preprocessing and feature scaling techniques.
- Evaluate and compare neural network performance.
- Understand the differences between classification and regression tasks.

## Practical Work

### 1. Iris Classification

**Notebook:** `Notebook1_Iris_Classification.ipynb`

This exercise addresses a multiclass classification problem using the Iris dataset.

Two neural network implementations are developed and compared:

- **Scikit-learn:** `MLPClassifier`
- **TensorFlow/Keras:** Sequential Neural Network

Main steps:
- Dataset exploration and visualization.
- Label encoding and train/test splitting.
- Feature standardization using `StandardScaler`.
- Neural network training and evaluation.
- Accuracy comparison between both approaches.
- Confusion matrices and learning curves.

**Evaluation metrics:** Accuracy, Precision, Recall and F1-score.

### 2. House Prices Regression

**Notebook:** `Notebook2_Housing_Regression.ipynb`

This exercise focuses on predicting house prices using the Housing dataset.

Two neural network regression models are implemented:

- **Scikit-learn:** `MLPRegressor`
- **TensorFlow/Keras:** Sequential Neural Network

Main steps:
- Exploratory Data Analysis (EDA).
- Categorical variable encoding.
- Feature and target standardization.
- Neural network training and evaluation.
- Early Stopping to improve training.
- Performance comparison between both models.

**Evaluation metrics:**
- R² (Coefficient of Determination)
- RMSE (Root Mean Squared Error)
- MAE (Mean Absolute Error)
- Accuracy within ±10% and ±20% prediction tolerance.

## Technologies and Libraries

- Python 3
- Jupyter Notebook
- NumPy
- Pandas
- Matplotlib
- Seaborn
- Scikit-learn
- TensorFlow / Keras

## Repository Structure

```text
deep-learning-continuous-assessment/
│
├── README.md
├── requirements.txt
├── .gitignore
│
├── code/
│   ├── Notebook1_Iris_Classification.ipynb
│   └── Notebook2_Housing_Regression.ipynb
│
├── data/
│   ├── iris_-_iris.csv
│   └── Housing_-_Housing.csv
│
├── report/
│   ├── Notebook1_Iris_Classification.pdf
│   └── Notebook2_Housing_Regression.pdf
│
└── results/
    └── figures/
```

## Installation and Execution

### 1. Clone the repository

```bash
git clone https://github.com/USERNAME/deep-learning-continuous-assessment.git
cd deep-learning-continuous-assessment
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows:**
```bash
.venv\Scripts\activate
```

**Linux / macOS:**
```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Launch Jupyter Notebook

```bash
jupyter notebook
```

Open the notebooks inside the `code/` directory and execute the cells.

**Note:** The CSV datasets must be placed in the `data/` directory. Update the dataset paths in the notebooks if necessary.

## Key Learning Outcomes

Through these practical exercises, the assessment demonstrates how neural networks can be applied to different supervised learning tasks.

It also highlights the differences between Scikit-learn and TensorFlow/Keras in terms of model implementation, training configuration, evaluation and flexibility.

## Academic Context

- **Module:** Deep Learning
- **Program:** Master in Data Science
- **Semester:** 3
- **Assessment:** Continuous Assessment (CC)

---

*This repository is intended for academic and educational purposes.*
