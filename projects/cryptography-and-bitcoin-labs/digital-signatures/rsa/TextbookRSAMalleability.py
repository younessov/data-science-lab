#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Exercice 3.2 – Textbook-RSA malleability
Démontre que RSA textbook est multiplicativement homomorphe.
"""

from RSASignature import RSASignature, hash_to_Zn

class TextbookRSAMalleability:
    def __init__(self, bit_length: int = 512):
        self.rsa = RSASignature(bit_length=bit_length)
        self.pk, self.sk = self.rsa.keygen()
        self.n, self.e = self.pk
        self.d = self.sk
        print(f"N={self.n}\ne={self.e}\nd={self.d}\n")
    
    def _print(self, *args):
        """Helper pour afficher avec un format uniforme."""
        print(" ".join(str(a) for a in args))
    
    def demonstrate(self, m1: bytes, m2: bytes):
        """Démontre la malléabilité de RSA."""
        # Calculs
        h1, h2 = hash_to_Zn(m1, self.n), hash_to_Zn(m2, self.n)
        σ1, σ2 = pow(h1, self.d, self.n), pow(h2, self.d, self.n)
        h3, σ3 = (h1 * h2) % self.n, (σ1 * σ2) % self.n
        valid = pow(σ3, self.e, self.n) == h3
        
        # Affichage compact
        self._print("="*70)
        self._print("DÉMONSTRATION DE LA MALLEABILITÉ")
        self._print("="*70)
        self._print(f"m1={m1} → h1={h1}\n    σ1={σ1}")
        self._print(f"m2={m2} → h2={h2}\n    σ2={σ2}")
        self._print(f"\nh3=h1×h2={h3}")
        self._print(f"σ3=σ1×σ2={σ3} (SANS d !)")
        self._print(f"\nVérification : σ3^e mod N = {pow(σ3, self.e, self.n)} == h3 ?")
        self._print(f"Résultat : {'✅ VALIDE' if valid else '❌ INVALIDE'}")
        
        if valid:
            self._print("\n✅ RSA textbook EST malléable !")
            self._print("✅ On peut créer des signatures sans connaître d !")
            self._print("⚠️ C'est un problème de sécurité.")
        
        return valid


if __name__ == "__main__":
    demo = TextbookRSAMalleability(bit_length=512)
    demo.demonstrate(b"I sent you 10 $", b"I sent you 200 $")
