#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Exercice 5.1 - Reused k leaks x
"""

from math import gcd
import secrets
from elgamal_core import (
    elgamal_params,
    elgamal_keygen,
    hash_to_int,
    elgamal_sign_with_fixed_nonce,
    elgamal_verify
)


def exercise_5_1_nonce_reuse(q_bits: int = 512):
    """
    Démontre que réutiliser le même nonce k compromet la clé privée.
    """
    print("\n" + "="*60)
    print("EXERCICE 5.1 : REUSED k LEAKS x")
    print("="*60)
    
    # 1. Générer les paramètres et les clés
    print("\n[1] Génération des paramètres et clés...")
    p, g = elgamal_params(q_bits)
    
    # Vérifier que les paramètres sont valides
    if p is None or g is None:
        print("✗ Échec de la génération des paramètres")
        return
    
    pk, sk = elgamal_keygen(p, g)
    x = sk
    
    print(f"  p = {p}")
    print(f"  g = {g}")
    print(f"  x = {x}")
    
    # 2. Choisir un nonce k fixé (réutilisé)
    print("\n[2] Signature de deux messages avec le MÊME nonce k...")
    
    max_attempts = 100
    for attempt in range(max_attempts):
        k = secrets.randbelow(p - 2) + 1
        if gcd(k, p - 1) == 1:
            break
    else:
        print("✗ Impossible de trouver un k inversible après {max_attempts} tentatives")
        return
    
    print(f"  k = {k}")
    
    # 3. Signer deux messages différents avec le même k
    message1 = b"Alice signs this first message"
    message2 = b"Alice signs this second message"
    
    print(f"  message1 = {message1}")
    print(f"  message2 = {message2}")
    
    r1, s1 = elgamal_sign_with_fixed_nonce(x, message1, p, g, k)
    r2, s2 = elgamal_sign_with_fixed_nonce(x, message2, p, g, k)
    
    print(f"  r1 = r2 = {r1}")
    print(f"  s1 = {s1}")
    print(f"  s2 = {s2}")
    
    # 4. Vérifier les signatures
    print("\n[3] Vérification des signatures originales...")
    verif1 = elgamal_verify(pk, message1, (r1, s1))
    verif2 = elgamal_verify(pk, message2, (r2, s2))
    
    if verif1 and verif2:
        print("  ⚠ Les deux signatures sont valides")
    else:
        print("  ✗ Une des signatures est invalide")
        return
    
    # 5. Récupérer la clé privée x
    print("\n[4] Récupération de la clé privée x...")
    h1 = hash_to_int(message1) % (p - 1)
    h2 = hash_to_int(message2) % (p - 1)
    
    diff_s = (s1 - s2) % (p - 1)
    gcd_diff_s = gcd(diff_s, p - 1)
    
    if gcd_diff_s != 1:
        print(f"  ⚠ gcd(s1-s2, p-1) = {gcd_diff_s} ≠ 1")
        print("  s1 - s2 n'est pas inversible modulo p-1")
        print("  On ne peut pas récupérer x avec cette méthode simple")
        print("  (Il faudrait utiliser le théorème des restes chinois)")
        return
    
    inv_diff_s = pow(diff_s, -1, p - 1)
    diff_h = (h1 - h2) % (p - 1)
    x_recovered = (diff_h * inv_diff_s) % (p - 1)
    
    print(f"  h1 = {h1}")
    print(f"  h2 = {h2}")
    print(f"  diff_s = {diff_s}")
    print(f"  inv_diff_s = {inv_diff_s}")
    print(f"  diff_h = {diff_h}")
    print(f"  x récupéré = {x_recovered}")
    print(f"  x réel      = {x}")
    
    # 6. Vérifier
    print("\n[5] Vérification de la récupération...")
    if x_recovered == x:
        print("  🗸 La clé récupérée correspond à la vraie clé privée !")
    else:
        print("  ✗ La clé récupérée ne correspond pas !")
        return
    
    # 7. Vérifier qu'on peut signer avec la clé récupérée
    print("\n[6] Vérification qu'on peut signer avec la clé récupérée...")
    message3 = b"Eve signs this message with recovered key"
    
    for attempt in range(max_attempts):
        k_new = secrets.randbelow(p - 2) + 1
        if gcd(k_new, p - 1) == 1:
            break
    else:
        print("✗ Impossible de trouver un k inversible")
        return
    
    r3 = pow(g, k_new, p)
    k_inv = pow(k_new, -1, p - 1)
    h3 = hash_to_int(message3) % (p - 1)
    s3 = (k_inv * (h3 - x_recovered * r3)) % (p - 1)
    
    if elgamal_verify(pk, message3, (r3, s3)):
        print(" 🗸 Signature avec la clé récupérée est valide !")
    else:
        print("  ✗ Signature avec la clé récupérée est invalide")
        return
    
    print("\n" + "="*60)
    print("CONCLUSION DE L'EXERCICE 5.1")
    print("="*60)
    print("La réutilisation du nonce k permet de récupérer la clé privée x")
    print(f"   x = {x_recovered}")
    print("Formule : x = (h1 - h2) * (s1 - s2)^(-1) mod (p-1)")
    print("Condition : gcd(s1 - s2, p-1) = 1")
    print("Moralité : il faut utiliser un nonce aléatoire UNIQUE")
    print("="*60)
