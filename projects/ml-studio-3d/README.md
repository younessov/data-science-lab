# ML Studio 3D — Interactive Machine Learning Application

An interactive 3D desktop application designed to make Machine Learning accessible through a graphical interface. Built with Python, Panda3D, Pandas and Scikit-learn.

## Project Overview

ML Studio 3D is an academic project developed as part of the Machine Learning module (Master Data Science, Semester 2).

The application provides a graphical environment where users can load datasets, explore their statistical properties, preprocess data, train Machine Learning models, adjust hyperparameters and evaluate model performance.

Unlike traditional command-line workflows or notebook-based experiments, ML Studio 3D combines Machine Learning workflows with an interactive 3D graphical interface powered by Panda3D.

## Key Features

- **Dataset Loading:** Import CSV datasets with automatic encoding and separator detection.
- **Data Exploration:** View dataset dimensions, missing values and descriptive statistics.
- **Data Preprocessing:** Handle missing values, encode categorical variables and scale numerical features.
- **Automatic Column Detection:** Identify potentially irrelevant columns, such as identifiers, free text and constant features.
- **Machine Learning Models:** Apply multiple classification and regression algorithms.
- **Hyperparameter Optimization:** Adjust model parameters through an interactive interface.
- **Model Evaluation:** Display performance metrics and confusion matrices.
- **Asynchronous Training:** Execute model training in a background thread without freezing the graphical interface.
- **3D Interface:** Navigate through an interactive desktop application with animated visual elements.

## Dataset

The `house_prices.csv` dataset is provided in compressed format
to reduce repository size.

To extract it:

```bash
unzip data/house_prices.zip -d data/

## Supported Algorithms

### Classification
- Logistic Regression
- Decision Tree
- Random Forest
- Support Vector Machine (SVM)
- K-Nearest Neighbors (KNN)
- Stochastic Gradient Descent (SGD)

### Regression
- Linear Regression
- Ridge Regression
- Lasso Regression
- Decision Tree Regressor
- Random Forest Regressor
- Support Vector Regression (SVR)
- K-Nearest Neighbors Regressor
- Stochastic Gradient Descent (SGD)

## Architecture

The application follows a layered architecture combined with the Model-View-Controller (MVC) design pattern.

```text
ml-studio-3d/
│
├── README.md
├── requirements.txt
│
├── code/
│   └── ml_studio_3d/
│       ├── main.py
│       │
│       ├── model/
│       │   ├── dataset_manager.py
│       │   ├── preprocessing.py
│       │   ├── ml_models.py
│       │   └── evaluator.py
│       │
│       ├── controller/
│       │   └── app_controller.py
│       │
│       ├── view/
│       │   ├── app.py
│       │   ├── panels.py
│       │   ├── widgets.py
│       │   ├── charts.py
│       │   └── ...
│       │
│       └── assets/
│           └── fonts/
│
├── data/
│   └── train.csv
│
├── report/
│   └── Rapport_ML_Studio_3D.pdf
│
├── presentation/
│
└── results/
    └── figures/
```

### Architecture Layers

| Layer | Responsibility |
|---|---|
| Model | Data loading, preprocessing, Machine Learning algorithms and evaluation. |
| View | Graphical interface, visualization and user interaction using Panda3D. |
| Controller | Coordinates communication between the Model and View. |

This separation improves modularity, maintainability and testability.

## Technologies Used

- **Python** — Main programming language.
- **Panda3D / DirectGUI** — 3D environment and graphical interface.
- **Pandas** — Data manipulation and analysis.
- **Scikit-learn** — Machine Learning algorithms and evaluation.
- **NumPy** — Numerical computing.
- **Threading / queue** — Background model training.

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd ml-studio-3d
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

```bash
# Linux / macOS
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Running the Application

Navigate to the application directory:

```bash
cd code/ml_studio_3d
```

Launch the application:

```bash
python main.py
```

## Project Documentation

The complete academic report is available in:

`report/Rapport_ML_Studio_3D.pdf`

It documents the project objectives, architecture, application features and technical choices.

## Academic Context & Contributions

- **Academic Program:** Master Data Science
- **Semester:** S2
- **Module:** Machine Learning
- **Academic Year:** 2025–2026
- **Institution:** École Normale Supérieure de Tétouan – Université Abdelmalek Essaâdi
- **Supervisor:** Outman El Hichami

**Project contributors:** [Add the actual project contributors]

**Personal contribution:** [Specify your actual contribution to the project.]

**Code authorship:** The code was developed by [identify the actual developer(s)]. This repository presents the academic project and its associated documentation.

## License

No license has been specified yet. Please check the ownership and redistribution permissions of the source code and included resources before publishing or assigning a license.
