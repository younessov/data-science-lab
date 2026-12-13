#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Fonctions de base pour GHR Signatures
"""

from sympy import randprime, isprime, lcm, nextprime
from math import gcd
import secrets
import hashlib


def ghr_modulus(bit_length: int = 512):
    """Génère N = p*q et λ(N) = lcm(p-1, q-1)."""
    p = randprime(2**(bit_length - 1), 2**bit_length)
    q = randprime(2**(bit_length - 1), 2**bit_length)
    while q == p:
        q = randprime(2**(bit_length - 1), 2**bit_length)
    
    N = p * q
    lam = lcm(p - 1, q - 1)
    
    return int(N), int(lam), int(p), int(q)


def pick_u(N: int) -> int:
    """Choisit u ∈ Z_N* (premier avec N)."""
    while True:
        u = secrets.randbelow(N - 2) + 2
        if gcd(u, N) == 1:
            return u


def hash_to_prime(message: bytes, bits: int = 128) -> int:
    """Convertit un message en un nombre premier."""
    seed = int.from_bytes(hashlib.sha256(message).digest(), "big")
    seed &= (1 << bits) - 1
    seed |= (1 << (bits - 1))
    return int(nextprime(seed))


def ghr_sign(message: bytes, u: int, lam: int, N: int) -> int:
    """Signe un message avec GHR."""
    e_m = hash_to_prime(message)
    assert gcd(e_m, lam) == 1
    d_m = pow(e_m, -1, lam)
    return pow(u, d_m, N)


def ghr_verify(message: bytes, sigma: int, u: int, N: int) -> bool:
    """Vérifie une signature GHR."""
    e_m = hash_to_prime(message)
    return pow(sigma, e_m, N) == u
