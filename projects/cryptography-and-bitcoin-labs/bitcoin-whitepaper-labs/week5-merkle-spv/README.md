# Week 5 Lab — Merkle Trees and SPV

## Objective / Objectif

Ce lab implémente un `Merkle tree`, une `Merkle root` et un `Merkle proof` pour vérifier une `transaction inclusion`.

Le programme :

1. encode les transactions en JSON déterministe ;
2. calcule des hashes SHA-256 avec `hashlib` ;
3. construit un `Merkle tree` ;
4. calcule une `Merkle root` ;
5. génère une preuve pour un index de transaction ;
6. vérifie la preuve ;
7. montre qu'une transaction modifiée ne vérifie plus ;
8. affiche la conclusion : la `Merkle root` engage les transactions, les preuves de Merkle permettent une vérification compacte, et `SPV` est plus léger que la validation complète mais repose sur des hypothèses plus faibles.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run

```bash
python src/week5_merkle_spv.py
```

## Test

```bash
python -m pytest
```

## Expected conclusion / Conclusion attendue

```text
- Merkle root commits to transactions
- Merkle proofs allow efficient inclusion verification
- SPV is lighter than full validation but has weaker assumptions
```

## Notes

Lorsqu'un niveau contient un nombre impair de hashes, le dernier hash est dupliqué. Cette règle est déterministe et permet de construire un arbre pour un nombre non puissance de deux de transactions.
