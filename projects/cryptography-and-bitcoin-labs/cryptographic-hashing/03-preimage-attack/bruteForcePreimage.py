import hashlib
import time
import random
import matplotlib.pyplot as plt
import numpy as np

def H_trunc(data: bytes, n_bits: int) -> int:
    """SHA-256 tronqué à n_bits bits, retourné comme entier."""
    full = int.from_bytes(hashlib.sha256(data).digest(), "big")
    return full >> (256 - n_bits)

def find_preimage(target: int, n_bits: int, max_attempts: int = None) -> tuple:
    """
    Recherche une préimage pour le hash tronqué.
    Retourne (message_trouvé, nombre_tentatives, temps_écoulé)
    """
    if max_attempts is None:
        max_attempts = 2 ** (n_bits + 1)  # On s'arrête si on dépasse
    
    start_time = time.time()
    
    for i in range(max_attempts):
        # Génère un message aléatoire
        test = f"message_{i}_{random.randint(0, 10**9)}".encode()
        if H_trunc(test, n_bits) == target:
            elapsed = time.time() - start_time
            return test, i + 1, elapsed
    
    elapsed = time.time() - start_time
    return None, max_attempts, elapsed

# ============================================
# 1. Exécuter l'expérience pour différentes valeurs de n_bits
# ============================================

n_values = [16, 20, 24]
results = []

for n in n_values:
    print(f"\n=== Test avec n_bits = {n} ===")
    
    # Choisir un message cible aléatoire
    target_message = f"target_{random.randint(0, 10**9)}".encode()
    target_hash = H_trunc(target_message, n)
    
    print(f"Target hash: {target_hash:0{n//4}x} ({n} bits)")
    print(f"Nombre de valeurs possibles: 2^{n} = {2**n}")
    
    # Rechercher la préimage
    found, attempts, elapsed = find_preimage(target_hash, n)
    
    if found:
        print(f"   Préimage Trouvée: {found}")
        print(f"   Tentatives: {attempts}")
        print(f"   Temps: {elapsed:.2f} secondes")
        print(f"   Ratio tries/2^n: {attempts / (2**n):.3f}")
    else:
        print(f"   Préimage Non Trouvée après {attempts} tentatives")
        print(f"   Temps: {elapsed:.2f} secondes")
    
    results.append({
        'n_bits': n,
        '2^n': 2**n,
        'tries': attempts,
        'time': elapsed,
        'found': found is not None
    })

# ============================================
# 2. Tracer les graphiques
# ============================================

# Graphique 1: tries vs 2^n_bits (comme demandé dans l'énoncé)
plt.figure(figsize=(12, 5))

plt.subplot(1, 2, 1)
n_bits = [r['n_bits'] for r in results]
tries = [r['tries'] for r in results]
two_pow_n = [r['2^n'] for r in results]

plt.plot(two_pow_n, tries, 'bo-', linewidth=2, markersize=8, label='Tentatives mesurées')
plt.plot(two_pow_n, [t/2 for t in two_pow_n], 'r--', linewidth=1.5, label='Théorique: 2^(n-1)')
plt.xlabel('2^n_bits (nombre de valeurs possibles)')
plt.ylabel('Nombre de tentatives (tries)')
plt.title('Tentatives vs 2^n_bits')
plt.legend()
plt.grid(True, alpha=0.3)
plt.xscale('log')
plt.yscale('log')

# Graphique 2: temps vs n_bits
plt.subplot(1, 2, 2)
plt.plot(n_bits, [r['time'] for r in results], 'go-', linewidth=2, markersize=8)
plt.xlabel('n_bits (taille de troncature en bits)')
plt.ylabel('Temps écoulé (secondes)')
plt.title('Temps de recherche vs n_bits')
plt.grid(True, alpha=0.3)
plt.yscale('log')

plt.tight_layout()
plt.show()

# ============================================
# 3. Tableau récapitulatif
# ============================================
print("\n" + "="*66)
print("RÉSULTATS RÉCAPITULATIFS")
print("="*60)
print(f"{'n_bits':<8} {'2^n':<12} {'Tentatives':<15} {'Temps (s)':<12} {'Ratio tries/2^n':<15}")
print("-"*66)
for r in results:
    print(f"{r['n_bits']:<8} {r['2^n']:<12} {r['tries']:<15} {r['time']:<12.3f} {r['tries']/r['2^n']:<15.3f}")
