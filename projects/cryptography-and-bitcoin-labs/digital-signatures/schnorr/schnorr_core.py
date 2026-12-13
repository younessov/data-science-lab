#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Fonctions de base pour Schnorr Signatures
"""

from sympy import randprime, isprime
import secrets
import hashlib


def schnorr_group(q_bits: int = 160, p_bits: int = 512):
    """Construit un groupe Schnorr (p, q, g)."""
    # 1. Pick a prime q (the subgroup order)
    q = randprime(2**(q_bits - 1), 2**q_bits)
    
    # 2. Search for k such that p = k * q + 1 is prime
    while True:
        k = secrets.randbelow(2**(p_bits - q_bits)) | 1
        p = k * q + 1
        if p.bit_length() == p_bits and isprime(p):
            break
    
    # 3. Find a generator g of the order-q subgroup
    while True:
        h = secrets.randbelow(p - 3) + 2
        g = pow(h, (p - 1) // q, p)
        if g != 1:
            break
    
    # Exercise 4.1 - Vérifications
    assert isprime(p) and isprime(q) and (p - 1) % q == 0
    assert pow(g, q, p) == 1
    assert g != 1
    
    return p, q, g

def schnorr_keygen(p: int, q: int, g: int):
    """Génère les clés Schnorr."""
    x = secrets.randbelow(q - 1) + 1
    y = pow(g, x, p)
    return (p, q, g, y), x

def schnorr_challenge(r: int, y: int, message: bytes, q: int) -> int:
    """Calcule le challenge c = H(r || y || m) mod q."""
    data = f"{r}{y}".encode() + message
    digest = hashlib.sha256(data).digest()
    return int.from_bytes(digest, "big") % q

def schnorr_sign(sk_x: int, message: bytes, p: int, q: int, g: int, y: int):
    """Signe un message avec Schnorr."""
    k = secrets.randbelow(q - 1) + 1
    r = pow(g, k, p)
    c = schnorr_challenge(r, y, message, q)
    s = (k + c * sk_x) % q
    return (r, s)

def schnorr_sign_with_fixed_nonce(sk_x: int, message: bytes, p: int, q: int, g: int, y: int, k: int):
    """Signe avec un nonce fixé (pour l'exercice 4.2)."""
    r = pow(g, k, p)
    c = schnorr_challenge(r, y, message, q)
    s = (k + c * sk_x) % q
    return (r, s)

def schnorr_verify(pk, message: bytes, sigma) -> bool:
    """Vérifie une signature Schnorr."""
    p, q, g, y = pk
    r, s = sigma
    c = schnorr_challenge(r, y, message, q)
    return pow(g, s, p) == (r * pow(y, c, p)) % p
