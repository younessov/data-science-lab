from sklearn.metrics.pairwise import cosine_similarity
requete = ["Machine learning et intelligence artificielle"]
# 3. Transformation de la requête (même vocabulaire)
q = vectorizer.transform(requete)
# 4. Similarité cosinus requête / documents
scores = cosine_similarity(q, X).flatten()
for i, score in enumerate(scores):
    print(f"Document D{i+1} : {score:.4f}")
# 5. Classement des documents
classement = scores.argsort()[::-1]
print("\nCLASSEMENT :")
for rang, i in enumerate(classement, start=1):
    print(f"{rang}. Document D{i+1} (score : {scores[i]:.4f})")
