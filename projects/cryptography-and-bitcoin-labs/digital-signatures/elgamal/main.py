#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" Main - Exécution des tests ElGamal """

from elgamal_signature import ElGamalSignature
from exercise_5_1 import exercise_5_1_nonce_reuse

def main():
    print("\n" + "="*60)
    print("ELGAMAL SIGNATURES - IMPLÉMENTATION COMPLÈTE")
    print("="*60)
    
    # 1. Créer et tester ElGamalSignature
    print("\n[1] Création du schéma ElGamal...")
    elgamal = ElGamalSignature(q_bits=512)
    
    print("\n[2] Génération des clés...")
    pk, sk = elgamal.keygen()
    p, g, y = pk
    print(f"  p a {p.bit_length()} bits")
    print(f"  y = {y}\n  x = {sk}")
    
    print("\n[3] Signature d'un message...")
    message = b"Alice signs this with ElGamal"
    sigma = elgamal.sign(sk, message)
    print(f"  Signature : r={sigma[0]}, s={sigma[1]}")
    
    print("\n[4] Vérification de la signature...")
    assert elgamal.verify(pk, message, sigma) is True
    print("Signature valide")
    
    print("\n[5] Test de rejet d'un message modifié...")
    assert elgamal.verify(pk, b"tampered message", sigma) is False
    print("Message modifié correctement rejeté")
    
    # 2. Exercice 5.1
    exercise_5_1_nonce_reuse()
    print("\n" + "="*60)
    print("TOUS LES TESTS SONT PASSÉS AVEC SUCCÈS !")
    print("="*60)

if __name__ == "__main__":
    main()
