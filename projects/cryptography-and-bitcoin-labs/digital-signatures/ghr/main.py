#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Main - Exécution des tests GHR
"""

from ghr_signature import GHRSignature
from exercise_6_1 import exercise_6_1


def main():
    print("\n" + "="*60)
    print("GHR SIGNATURES - IMPLÉMENTATION COMPLÈTE")
    print("="*60)
    
    # 1. Créer et tester GHRSignature
    print("\n[1] Création du schéma GHR...")
    ghr = GHRSignature(bit_length=512)
    
    print("\n[2] Génération des clés...")
    pk, sk = ghr.keygen()
    N, u = pk
    p, q = sk
    print(f"  N a {N.bit_length()} bits")
    print(f"  u = {u}")
    
    print("\n[3] Signature d'un message...")
    message = b"Alice pays Bob"
    sigma = ghr.sign(sk, message)
    print(f"  Signature : {sigma}")
    
    print("\n[4] Vérification de la signature...")
    assert ghr.verify(pk, message, sigma) is True
    print("  ✅ Signature valide")
    
    print("\n[5] Test de rejet d'un message modifié...")
    assert ghr.verify(pk, b"Alice pays Carol", sigma) is False
    print("  ✅ Message modifié correctement rejeté")
    
    # 2. Exercice 6.1
    exercise_6_1(bits=32)


if __name__ == "__main__":
    main()
