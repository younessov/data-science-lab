from sklearn.feature_extraction.text import TfidfVectorizer
documents = [
    "Le machine learning permet de construire des modèles prédictifs.",
    "Le deep learning utilise des réseaux de neurones.",
    "Le machine learning et le deep learning sont des domaines de l'intelligence artificielle."
]
# 1. Transformation TF-IDF
vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(documents)
vocab = vectorizer.get_feature_names_out()
print("Matrice TF-IDF :", X.shape)
# 2. Les 2 termes les plus pondérés de chaque document
for i, ligne in enumerate(X.toarray()):
    top = ligne.argsort()[::-1][:2]
    print(f"D{i+1} :", ", ".join(f"{vocab[j]} ({ligne[j]:.3f})" for j in top))
