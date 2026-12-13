import hashlib , os
import matplotlib.pyplot as plt
import numpy as np
import unicodeit as uc
import math

def H_trunc(data: bytes, n_bits: int) -> int:
    """SHA-256 tronqué à n_bits bits, retourné comme entier."""
    full = int.from_bytes(hashlib.sha256(data).digest(), "big")
    return full >> (256 - n_bits)

def find_collision ( n_bits : int ) :
	seen = {}
	tries = 0
	while True :
		tries += 1
		x = os.urandom(8)
		h = H_trunc(x , n_bits )
		if h in seen and seen[h] != x :
			print ( f"Collision found after { tries } tries : " )
			print ( f"x1 = { seen[h].hex() } " )
			print ( f"x2 = { x.hex() } " )
			print ( f"H_trunc(x1) = H_trunc(x2) = { h } " )
			return seen[h] , x, tries
		seen[h] = x

n_bits = [16,20,24,28]
results=[]
print("Appending Results Loop")
for i in n_bits:
	seenValue, xValue, tries=find_collision( i )
	print(f"seenValue = {seenValue}\nxValue = {xValue}\ntries = {tries}")
	if seenValue!=xValue:
		results.append({
			'nbits':i,
			'2^n':2**i,
			'tries':tries,
			'sqrt(2^n)': math.sqrt(2**i)
		})
print("Printing Results Loop")
print(f"results size : {len(results)}")
for j in results:
	print(j)		
# ============================================
# 2. Tracer les graphiques
# ============================================

# Graphique 1: tries vs 2^n_bits (comme demandé dans l'énoncé)

# Créer le graphique
plt.figure(figsize=(12, 5))

# Graphique 1: tries vs n_bits
plt.subplot(1, 2, 1)
n_bits = [r['nbits'] for r in results]
tries = [r['tries'] for r in results]
theoretical = [math.sqrt(2**n) for n in n_bits]

plt.plot(n_bits, tries, 'bo-', linewidth=2, markersize=10, label='Mesuré')
plt.plot(n_bits, theoretical, 'r--', linewidth=2, label='Théorique: sqrt(2^n)')
plt.xlabel('n_bits')
plt.ylabel('Tentatives')
plt.title('Tentatives vs n_bits')
plt.legend()
plt.grid(True, alpha=0.3)
plt.yscale('log')

# Graphique 2: tries vs 2^n
plt.subplot(1, 2, 2)
two_pow_n = [r['2^n'] for r in results]
plt.plot(two_pow_n, tries, 'go-', linewidth=2, markersize=10, label='Mesuré')
plt.plot(two_pow_n, [math.sqrt(x) for x in two_pow_n], 'r--', linewidth=2, label='Théorique: sqrt(2^n)')
plt.xlabel('2^n (espace de recherche)')
plt.ylabel('Tentatives')
plt.title('Tentatives vs 2^n')
plt.legend()
plt.grid(True, alpha=0.3)
plt.xscale('log')
plt.yscale('log')

plt.tight_layout()
plt.show()

# Afficher le tableau
print("\n" + "="*60)
print(f"{'n_bits':<8} {'2^n':<15} {'sqrt(2^n)':<15} {'Tentatives':<15} {'Ratio':<10}")
print("-"*70)
for r in results:
    theo = math.sqrt(r['2^n'])
    ratio = r['tries'] / theo
    print(f"{r['nbits']:<8} {r['2^n']:<15} {theo:<15.0f} {r['tries']:<15} {ratio:<10.3f}")


