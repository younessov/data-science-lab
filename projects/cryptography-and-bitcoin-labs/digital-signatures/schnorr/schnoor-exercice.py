#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Schnorr Signatures over a Finite Field
Implementé avec l'interface SignatureScheme
"""

from sympy import randprime, isprime
import secrets
import hashlib

# ============================================
# 1. Interface SignatureScheme (reprise du fichier)
# ============================================

class SignatureScheme:
    """Common shape for every scheme implemented in this lab."""
    
    def keygen(self):
        """Return (public_key, secret_key)."""
        raise NotImplementedError
    
    def sign(self, sk, message: bytes):
        """Return a signature sigma over 'message', using secret key sk."""
        raise NotImplementedError
    
    def verify(self, pk, message: bytes, sigma) -> bool:
        """Return True iff sigma is a valid signature on message under pk."""
        raise NotImplementedError


# ============================================
# 2. Fonctions Schnorr (telles quelles dans le PDF)
# ============================================

def schnorr_group(q_bits: int = 160, p_bits: int = 512):
    """
    Construit un groupe Schnorr (p, q, g).
    Code exactement comme dans le PDF.
    """
    # 1. Pick a prime q (the subgroup order)
    q = randprime(2**(q_bits - 1), 2**q_bits)
    
    # 2. Search for k such that p = k * q + 1 is prime
    while True:
        k = secrets.randbelow(2**(p_bits - q_bits)) | 1
        p = k * q + 1 # q | p-1
        print(f"First while : p = {p}")
        if p.bit_length() == p_bits and isprime(p):
            break
    
    # keep k odd - ish
    # 3. Find a generator g of the order - q subgroup :
    # pick random h in [2 , p -2] , set g = h ^(( p -1) / q ) mod p , retry if g == 1
    '''
    def trouver_generateur(p, q):
    """Trouve un générateur d'ordre q dans Z_p*"""
    for g in range(2, p):
        if pow(g, q, p) == 1:  # g^q ≡ 1 mod p
            return g
    return None
    '''
    while True:
        h = secrets.randbelow(p - 3) + 2
        g = pow(h, (p - 1) // q, p)
        print(f"Second while : g = {g}")
        if g != 1:
            break
    
    # Exercise 4.1 - Assertions
    # Vérification 1 : p et q sont premiers et q divise p-1
    assert isprime(p) and isprime(q) and (p - 1) % q == 0
    print("p et q sont premiers")
    print(f"q divise p-1 : (p-1)/q = {(p-1)//q}")
    
    # Vérification 2 : g^q ≡ 1 (mod p)
    assert pow(g, q, p) == 1
    print(f"g^q ≡ 1 (mod p) : {pow(g, q, p)}")
    
    # Vérification 3 : g ≠ 1 (ordre exact q, car q est premier)
    assert g != 1
    print(f"g ≠ 1 : g = {g}")
    
    # Vérification 4 : ordre de g est exactement q (car q premier)
    print("g a l'ordre exact q (car q est premier)")
    print("="*60)
    print(f"p = {p}")
    print(f"q = {q}")
    print(f"g = {g}")
    print(f"p a {p.bit_length()} bits, q a {q.bit_length()} bits")
    
    # g has order dividing q
    return p, q, g


def schnorr_keygen(p: int, q: int, g: int):
    """
    Génère les clés Schnorr.
    Code exactement comme dans le PDF.
    """
    x = secrets.randbelow(q - 1) + 1  # secret key
    y = pow(g, x, p)                   # public key
    return (p, q, g, y), x             # pk, sk


def schnorr_challenge(r: int, y: int, message: bytes, q: int) -> int:
    """
    Calcule le challenge c = H(r || y || m) mod q.
    Code exactement comme dans le PDF.
    """
    data = f"{r}{y}".encode() + message
    digest = hashlib.sha256(data).digest()
    return int.from_bytes(digest, "big") % q


def schnorr_sign(sk_x: int, message: bytes, p: int, q: int, g: int, y: int):
    """
    Signe un message avec Schnorr.
    Code exactement comme dans le PDF.
    """
    k = secrets.randbelow(q - 1) + 1  # fresh nonce, MUST be random each time
    r = pow(g, k, p)
    c = schnorr_challenge(r, y, message, q)
    s = (k + c * sk_x) % q
    return (r, s)


def schnorr_verify(pk, message: bytes, sigma) -> bool:
    """
    Vérifie une signature Schnorr.
    Code exactement comme dans le PDF.
    """
    p, q, g, y = pk
    r, s = sigma
    c = schnorr_challenge(r, y, message, q)
    return pow(g, s, p) == (r * pow(y, c, p)) % p


def schnorr_sign_with_fixed_nonce(sk_x: int, message: bytes, p: int, q: int, g: int, y: int, k: int):
    """
    Signe avec un nonce fixé (pour l'exercice 4.2).
    """
    r = pow(g, k, p)
    c = schnorr_challenge(r, y, message, q)
    s = (k + c * sk_x) % q
    return (r, s)


# ============================================
# 3. Classe SchnorrSignature (hérite de SignatureScheme)
# ============================================

class SchnorrSignature(SignatureScheme):
    """
    Signature Schnorr implémentant l'interface SignatureScheme.
    """
    
    def __init__(self, q_bits: int = 160, p_bits: int = 512):
        """
        Initialise le schéma Schnorr avec les paramètres du groupe.
        """
        self.q_bits = q_bits
        self.p_bits = p_bits
        self.p = None
        self.q = None
        self.g = None
        self._pk = None
        self._sk = None
    
    def keygen(self):
        """
        Génère le groupe et les clés.
        Retourne (pk, sk).
        """
        # Générer le groupe
        self.p, self.q, self.g = schnorr_group(
            q_bits=self.q_bits,
            p_bits=self.p_bits
        )
        
        # Générer les clés
        self._pk, self._sk = schnorr_keygen(self.p, self.q, self.g)
        
        return self._pk, self._sk
    
    def sign(self, sk, message: bytes):
        """
        Signe un message avec la clé privée sk.
        """
        # sk est x (la clé privée)
        # On a besoin de p, q, g, y
        p, q, g, y = self._pk
        
        # Signer
        return schnorr_sign(sk, message, p, q, g, y)
    
    def verify(self, pk, message: bytes, sigma) -> bool:
        """
        Vérifie une signature.
        """
        return schnorr_verify(pk, message, sigma)


# ============================================
# 4. Exercice 4.2 : Nonce reuse breaks the secret key
# ============================================

def exercise_4_2_nonce_reuse():
    """
    Démontre que réutiliser le même nonce k compromet la clé privée.
    """
    print("\n" + "="*60)
    print("EXERCICE 4.2 : NONCE REUSE BREAKS THE SECRET KEY")
    print("="*60)
    
    # 1. Générer le groupe et les clés
    print("\n[1] Génération du groupe et des clés...")
    p, q, g = schnorr_group(q_bits=160, p_bits=512)
    pk, sk = schnorr_keygen(p, q, g)
    p, q, g, y = pk
    x = sk
    
    print(f"Clé privée x = {x}")
    print(f"Clé publique y = {y}")
    
    # 2. Choisir un nonce k fixé (réutilisé)
    print("\n[2] Signature de deux messages avec le MÊME nonce k...")
    k = secrets.randbelow(q - 1) + 1
    print(f"Nonce k = {k} (réutilisé pour les deux messages)")
    
    # 3. Signer deux messages différents avec le même k
    message1 = b"Alice signs this first message"
    message2 = b"Alice signs this second message"
    
    # Signer avec le nonce fixé
    r1, s1 = schnorr_sign_with_fixed_nonce(x, message1, p, q, g, y, k)
    r2, s2 = schnorr_sign_with_fixed_nonce(x, message2, p, q, g, y, k)
    
    # Les r sont identiques (car même k)
    print(f"\nmessage1 = {message1}")
    print(f"  r1 = {r1}")
    print(f"  s1 = {s1}")
    print(f"\nmessage2 = {message2}")
    print(f"  r2 = {r2}")
    print(f"  s2 = {s2}")
    print(f"\nLes r sont identiques ? {r1 == r2} (car même k)")
    
    # 4. Vérifier les signatures
    print("\n[3] Vérification des signatures originales...")
    assert schnorr_verify(pk, message1, (r1, s1)) is True
    assert schnorr_verify(pk, message2, (r2, s2)) is True
    print("Les deux signatures sont valides")
    
    # 5. Récupérer la clé privée x à partir des deux signatures
    print("\n[4] Récupération de la clé privée x à partir des deux signatures...")
    
    # Calcul des challenges
    c1 = schnorr_challenge(r1, y, message1, q)
    c2 = schnorr_challenge(r2, y, message2, q)
    
    print(f"c1 = {c1}")
    print(f"c2 = {c2}")
    
    # Formule : x = (s1 - s2) * (c1 - c2)^(-1) mod q
    # Vérifier que c1 != c2 (messages différents)
    assert c1 != c2, "Les challenges sont identiques, ce n'est pas normal"
    
    # Calcul de l'inverse modulaire de (c1 - c2)
    diff_c = (c1 - c2) % q
    inv_diff_c = pow(diff_c, -1, q)  # Inverse modulaire
    
    # Récupération de x
    diff_s = (s1 - s2) % q
    x_recovered = (diff_s * inv_diff_c) % q
    
    print(f"\nx récupéré = {x_recovered}")
    print(f"x réel      = {x}")
    
    # 6. Vérifier que x récupéré est correct
    print("\n[5] Vérification de la récupération...")
    assert x_recovered == x, "La clé récupérée ne correspond pas !"
    print("La clé récupérée correspond à la vraie clé privée !")
    
    # 7. Vérifier qu'on peut maintenant signer n'importe quel message
    print("\n[6] Vérification qu'on peut signer avec la clé récupérée...")
    message3 = b"Eve signs this message with recovered key"
    
    # Signer avec la clé récupérée
    k_new = secrets.randbelow(q - 1) + 1
    r3 = pow(g, k_new, p)
    c3 = schnorr_challenge(r3, y, message3, q)
    s3 = (k_new + c3 * x_recovered) % q
    
    # Vérifier la signature
    assert schnorr_verify(pk, message3, (r3, s3)) is True
    print("Signature avec la clé récupérée est valide !")
    
    print("\n" + "="*60)
    print("CONCLUSION DE L'EXERCICE 4.2")
    print("="*60)
    print("La réutilisation du nonce k permet de récupérer la clé privée x")
    print("C'est exactement le bug qui a compromis la PS3 en 2010")
    print("Moralité : il faut ABSOLUMENT utiliser un nonce aléatoire UNIQUE")
    print("="*60)


# ============================================
# 5. Exécution principale
# ============================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("SCHNORR SIGNATURES - IMPLÉMENTATION COMPLÈTE")
    print("="*60)
    
    # 1. Créer une instance de SchnorrSignature
    print("\n[1] Création du schéma Schnorr...")
    schnorr = SchnorrSignature(q_bits=160, p_bits=512)
    
    # 2. Générer les clés
    print("\n[2] Génération des clés...")
    pk, sk = schnorr.keygen()
    print(f"Clé publique pk = {pk[0]}, {pk[1]}, {pk[2]}, {pk[3]}")
    print(f"Clé privée sk = {sk}")
    
    # 3. Signer un message
    print("\n[3] Signature d'un message...")
    message = b"Alice signs this with Schnorr"
    sigma = schnorr.sign(sk, message)
    print(f"Message : {message}")
    print(f"Signature : r={sigma[0]}, s={sigma[1]}")
    
    # 4. Vérifier la signature
    print("\n[4] Vérification de la signature...")
    assert schnorr.verify(pk, message, sigma) is True
    print("Signature valide")
    
    # 5. Test de rejet d'un message modifié
    print("\n[5] Test de rejet d'un message modifié...")
    assert schnorr.verify(pk, b"tampered message", sigma) is False
    print("Message modifié correctement rejeté")
    
    # 6. Exécution de l'exercice 4.2
    exercise_4_2_nonce_reuse()
    
    print("\n" + "="*60)
    print("TOUS LES TESTS SONT PASSÉS AVEC SUCCÈS !")
    print("="*60)
