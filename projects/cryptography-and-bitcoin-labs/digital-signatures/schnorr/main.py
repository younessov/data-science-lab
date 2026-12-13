#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Main - Exécution des tests Schnorr
"""

from schnorr_signature import SchnorrSignature
from exercise_4_2 import exercise_4_2_nonce_reuse

def main():
    print("\n" + "="*60)
    print("SCHNORR SIGNATURES - IMPLÉMENTATION COMPLÈTE")
    print("="*60)
    
    # 1. Créer et tester SchnorrSignature
    schnorr = SchnorrSignature(q_bits=160, p_bits=512)
    pk, sk = schnorr.keygen()
    
    message = b"Alice signs this with Schnorr"
    sigma = schnorr.sign(sk, message)
    
    assert schnorr.verify(pk, message, sigma) is True
    assert schnorr.verify(pk, b"tampered message", sigma) is False
    
    print("\nSchnorrSignature fonctionne correctement")
    
    # 2. Exercice 4.2
    exercise_4_2_nonce_reuse()


if __name__ == "__main__":
    main()
