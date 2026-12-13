#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Classe ElGamalSignature implémentant l'interface SignatureScheme
"""

from SignatureScheme import SignatureScheme
from elgamal_core import (
    elgamal_params,
    elgamal_keygen,
    elgamal_sign,
    elgamal_verify
)


class ElGamalSignature(SignatureScheme):
    """Signature ElGamal implémentant l'interface SignatureScheme."""
    
    def __init__(self, q_bits: int = 512):
        self.q_bits = q_bits
        self._pk = None
        self._sk = None
    
    def keygen(self):
        """Génère les paramètres et les clés. Retourne (pk, sk)."""
        p, g = elgamal_params(q_bits=self.q_bits)
        self._pk, self._sk = elgamal_keygen(p, g)
        return self._pk, self._sk
    
    def sign(self, sk, message: bytes):
        """Signe un message avec la clé privée sk."""
        p, g, _ = self._pk
        return elgamal_sign(sk, message, p, g)
    
    def verify(self, pk, message: bytes, sigma) -> bool:
        """Vérifie une signature."""
        return elgamal_verify(pk, message, sigma)
