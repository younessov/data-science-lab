#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Fonctions de base pour ElGamal Signatures
"""

from sympy import randprime, isprime
from math import gcd
import secrets
import hashlib


def elgamal_params(q_bits: int = 512):
    """
    Génère les paramètres p et g pour ElGamal.
    Utilise un "safe prime" p = 2*q + 1.
    """
    # 1. Trouver un safe prime p = 2*q + 1
    while True:
        q = randprime(2**(q_bits - 1), 2**q_bits)
        p = 2 * q + 1
        if isprime(p):
            break
    
    # 2. Trouver un générateur g
    g = 2
    while True:
        # Vérifier si g est un générateur
        est_generateur = (pow(g, 2, p) != 1 and pow(g, q, p) != 1)
        
        if est_generateur:
            print(f"🗸 g = {g} est un générateur de Z_{p}*")
            break
        else:
            print(f"⚠ g = {g} n'est pas un générateur (ordre q ou 2), on essaie le suivant...")
            g += 1
    
    # Vérifications avec messages (au lieu de assert)
    # Vérification 1 : g^(p-1) ≡ 1 mod p
    if pow(g, p - 1, p) != 1:
        print(f"✗ ERREUR : g^{p-1} mod p = {pow(g, p-1, p)} ≠ 1")
        print("   g n'est pas d'ordre p-1")
        return None, None
    
    # Vérification 2 : g^2 ≠ 1 mod p
    if pow(g, 2, p) == 1:
        print(f"✗ ERREUR : g^2 mod p = {pow(g, 2, p)} = 1")
        print("   g a l'ordre 2, pas un générateur")
        return None, None
    
    # Vérification 3 : g^q ≠ 1 mod p
    if pow(g, q, p) == 1:
        print(f"✗ ERREUR : g^q mod p = {pow(g, q, p)} = 1")
        print("   g a l'ordre q, pas un générateur")
        return None, None
    
    print("🗸 Toutes les vérifications sont passées !")
    return p, g


def elgamal_keygen(p: int, g: int):
    """Génère les clés ElGamal."""
    x = secrets.randbelow(p - 3) + 1
    y = pow(g, x, p)
    return (p, g, y), x


def hash_to_int(message: bytes) -> int:
    """Hash SHA-256 d'un message, retourné comme entier."""
    return int.from_bytes(hashlib.sha256(message).digest(), "big")


def elgamal_sign(sk_x: int, message: bytes, p: int, g: int):
    """Signe un message avec ElGamal."""
    h = hash_to_int(message) % (p - 1)
    
    # Choisir k tel que gcd(k, p-1) = 1
    while True:
        k = secrets.randbelow(p - 2) + 1
        if gcd(k, p - 1) == 1:
            break
    
    r = pow(g, k, p)
    k_inv = pow(k, -1, p - 1)
    s = (k_inv * (h - sk_x * r)) % (p - 1)
    return (r, s)


def elgamal_sign_with_fixed_nonce(sk_x: int, message: bytes, p: int, g: int, k: int):
    """Signe avec un nonce fixé (pour l'exercice 5.1)."""
    h = hash_to_int(message) % (p - 1)
    r = pow(g, k, p)
    k_inv = pow(k, -1, p - 1)
    s = (k_inv * (h - sk_x * r)) % (p - 1)
    return (r, s)


def elgamal_verify(pk, message: bytes, sigma) -> bool:
    """Vérifie une signature ElGamal."""
    p, g, y = pk
    r, s = sigma
    
    if not (0 < r < p):
        print(f"✗ r = {r} n'est pas dans [1, {p-1}]")
        return False
    
    h = hash_to_int(message) % (p - 1)
    lhs = pow(g, h, p)
    rhs = (pow(y, r, p) * pow(r, s, p)) % p
    
    if lhs == rhs:
        print("🗸 Vérification réussie")
        return True
    else:
        print(f"✗ Vérification échouée : {lhs} ≠ {rhs}")
        return False
