#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Exercice 6.1 - Birthday attack sur hash_to_prime
"""

from ghr_core import hash_to_prime


def exercise_6_1(bits: int = 32):
    """Exercice 6.1 - Birthday attack."""
    print("\n" + "="*60)
    print("EXERCICE 6.1 - BIRTHDAY ATTACK")
    print("="*60)
    
    print(f"bits = {bits}")
    print(f"Nombre de valeurs possibles : 2^{bits} = {2**bits}")
    print(f"Nombre théorique de tentatives : ~2^{bits//2} = {2**(bits//2)}")
    
    seen = {}
    attempts = 0
    
    while True:
        attempts += 1
        message = f"message_{attempts}".encode()
        prime = hash_to_prime(message, bits=bits)
        
        if prime in seen:
            print(f"\n✅ Collision trouvée après {attempts} tentatives !")
            print(f"  message1 = {seen[prime]}")
            print(f"  message2 = {message}")
            print(f"  e_m = {prime}")
            print(f"  Ratio tentatives/2^(bits/2) : {attempts / 2**(bits//2):.2f}")
            break
        
        seen[prime] = message
        
        if attempts % 1000 == 0:
            print(f"Tentatives : {attempts}")
