#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Classe SchnorrSignature implémentant l'interface SignatureScheme
"""

from SignatureScheme import SignatureScheme
from schnorr_core import (
    schnorr_group,
    schnorr_keygen,
    schnorr_sign,
    schnorr_verify
)

class SchnorrSignature(SignatureScheme):
    """Signature Schnorr implémentant l'interface SignatureScheme."""
    
    def __init__(self, q_bits: int = 160, p_bits: int = 512):
        self.q_bits = q_bits
        self.p_bits = p_bits
        self._pk = None
        self._sk = None
    
    def keygen(self):
        """Génère le groupe et les clés. Retourne (pk, sk)."""
        p, q, g = schnorr_group(q_bits=self.q_bits, p_bits=self.p_bits)
        self._pk, self._sk = schnorr_keygen(p, q, g)
        return self._pk, self._sk
    
    def sign(self, sk, message: bytes):
        """Signe un message avec la clé privée sk."""
        p, q, g, y = self._pk
        return schnorr_sign(sk, message, p, q, g, y)
    
    def verify(self, pk, message: bytes, sigma) -> bool:
        """Vérifie une signature."""
        return schnorr_verify(pk, message, sigma)
