#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Exercice 4.2 - Nonce reuse breaks the secret key
"""

import secrets
from schnorr_core import (
    schnorr_group,
    schnorr_keygen,
    schnorr_challenge,
    schnorr_sign_with_fixed_nonce,
    schnorr_verify
)


def exercise_4_2_nonce_reuse(q_bits: int = 160, p_bits: int = 512):
    """
    Démontre que réutiliser le même nonce k compromet la clé privée.
    """
    print("\n" + "="*60)
    print("EXERCICE 4.2 : NONCE REUSE BREAKS THE SECRET KEY")
    print("="*60)
    
    # 1. Générer le groupe et les clés
    print("\n[1] Génération du groupe et des clés...")
    p, q, g = schnorr_group(q_bits, p_bits)
    pk, sk = schnorr_keygen(p, q, g)
    p, q, g, y = pk
    x = sk
    
    # 2. Choisir un nonce k fixé (réutilisé)
    print("\n[2] Signature de deux messages avec le MÊME nonce k...")
    k = secrets.randbelow(q - 1) + 1
    
    # 3. Signer deux messages différents avec le même k
    message1 = b"Alice signs this first message"
    message2 = b"Alice signs this second message"
    
    r1, s1 = schnorr_sign_with_fixed_nonce(x, message1, p, q, g, y, k)
    r2, s2 = schnorr_sign_with_fixed_nonce(x, message2, p, q, g, y, k)
    
    print(f"  k = {k}")
    print(f"  r1 = r2 = {r1}")
    print(f"  s1 = {s1}")
    print(f"  s2 = {s2}")
    
    # 4. Vérifier les signatures
    assert schnorr_verify(pk, message1, (r1, s1)) is True
    assert schnorr_verify(pk, message2, (r2, s2)) is True
    print("\n[3] Les deux signatures sont valides")
    
    # 5. Récupérer la clé privée x
    print("\n[4] Récupération de la clé privée x...")
    c1 = schnorr_challenge(r1, y, message1, q)
    c2 = schnorr_challenge(r2, y, message2, q)
    
    diff_c = (c1 - c2) % q
    inv_diff_c = pow(diff_c, -1, q)
    diff_s = (s1 - s2) % q
    x_recovered = (diff_s * inv_diff_c) % q
    
    print(f"  x récupéré = {x_recovered}")
    print(f"  x réel      = {x}")
    
    # 6. Vérifier
    assert x_recovered == x, "❌ La clé récupérée ne correspond pas !"
    print("\n[5] La clé récupérée correspond à la vraie clé privée !")
    
    # 7. Vérifier qu'on peut signer avec la clé récupérée
    message3 = b"Eve signs this message with recovered key"
    k_new = secrets.randbelow(q - 1) + 1
    r3 = pow(g, k_new, p)
    c3 = schnorr_challenge(r3, y, message3, q)
    s3 = (k_new + c3 * x_recovered) % q
    
    assert schnorr_verify(pk, message3, (r3, s3)) is True
    print("[6] Signature avec la clé récupérée est valide !")
    
    print("\n" + "="*60)
    print("CONCLUSION")
    print("="*60)
    print("La réutilisation du nonce k permet de récupérer la clé privée x")
    print("Bug qui a compromis la PS3 en 2010")
    print("Moralité : nonce aléatoire UNIQUE à chaque signature")
    print("="*60)
