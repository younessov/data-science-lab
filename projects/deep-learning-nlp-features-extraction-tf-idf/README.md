# NLP Feature Extraction: TF-IDF

Implementation and practical exploration of **TF-IDF (Term Frequency–Inverse Document Frequency)** for numerical text representation, as part of a Deep Learning course.

## Overview

Text data must be converted into numerical representations before it can be processed by most Machine Learning algorithms.

This project explores text feature extraction through two approaches:

- **Bag of Words (BoW):** represents documents using word frequencies.
- **TF-IDF:** assigns weights to terms according to their frequency within a document and their distribution across the corpus.

The project also demonstrates how TF-IDF vectors can be used for document similarity and information retrieval.

## Objectives

- Understand the motivation behind numerical text representation.
- Explore the Bag of Words model and its limitations.
- Understand the TF, IDF and TF-IDF calculations.
- Implement TF-IDF using Scikit-learn.
- Visualize the TF-IDF matrix and IDF values.
- Calculate cosine similarity between a query and a set of documents.
- Rank documents according to their similarity scores.

## Project Structure

```text
deep-learning-nlp-features-extraction-tf-idf/
├── src/
│   ├── tfidf_vectorization.py
│   └── similarity_search.py
├── presentation/
│   └── Features_Extraction_TFIDF.pdf
├── results/
│   └── figures/
│       ├── fig_heatmap.png
│       ├── fig_idf.png
│       └── fig_scores.png
├── README.md
├── requirements.txt
└── .gitignore
```

## Technologies

- Python
- NumPy
- Scikit-learn
- Matplotlib

## Installation

Clone the repository:

```bash
git clone https://github.com/younessov/data-science-lab.git
cd data-science-lab/projects/deep-learning-nlp-features-extraction-tf-idf
```

Install the dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Execution

Run the TF-IDF vectorization script:

```bash
python src/tfidf_vectorization.py
```

Run the similarity search example:

```bash
python src/similarity_search.py
```

## Results

The project includes visualizations illustrating:

- The TF-IDF document-term matrix.
- IDF values learned from the corpus.
- Similarity scores and document ranking.

The generated figures are available in `results/figures/`.

### TF-IDF matrix

![TF-IDF Heatmap](results/figures/fig_heatmap.png)

### IDF values

![IDF visualization](results/figures/fig_idf.png)

### Similarity scores

![Similarity scores](results/figures/fig_scores.png)

## Presentation

The accompanying presentation explains the theoretical foundations of text feature extraction, the TF-IDF weighting mechanism, its applications and limitations, and its implementation with Scikit-learn.

See [`presentation/Features_Extraction_TFIDF.pdf`](presentation/Features_Extraction_TFIDF.pdf).

## References

- [Scikit-learn – TfidfVectorizer](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html)
- [Scikit-learn – Cosine Similarity](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html)
- [Scikit-learn – Feature Extraction: Text](https://scikit-learn.org/stable/modules/feature_extraction.html#text-feature-extraction)

## Author

**Youness Eddamej**

Master's Student in Data Science

[GitHub](https://github.com/younessov)
