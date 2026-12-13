#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Classe GHRSignature implémentant l'interface SignatureScheme
"""

from SignatureScheme import SignatureScheme
from ghr_core import (
    ghr_modulus,
    pick_u,
    ghr_sign,
    ghr_verify
)


class GHRSignature(SignatureScheme):
    """Signature GHR implémentant l'interface SignatureScheme."""
    
    def __init__(self, bit_length: int = 512):
        self.bit_length = bit_length
        self._pk = None
        self._sk = None
        self.N = None
        self.lam = None
        self.u = None
    
    def keygen(self):
        """Génère les clés. Retourne (pk, sk)."""
        self.N, self.lam, p, q = ghr_modulus(self.bit_length)
        self.u = pick_u(self.N)
        
        self._pk = (self.N, self.u)
        self._sk = (p, q)
        
        return self._pk, self._sk
    
    def sign(self, sk, message: bytes):
        """Signe un message avec la clé privée sk."""
        p, q = sk
        return ghr_sign(message, self.u, self.lam, self.N)
    
    def verify(self, pk, message: bytes, sigma) -> bool:
        """Vérifie une signature."""
        N, u = pk
        return ghr_verify(message, sigma, u, N)
