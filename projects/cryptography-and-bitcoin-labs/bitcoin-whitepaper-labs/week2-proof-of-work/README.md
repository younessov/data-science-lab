# Week 2 Lab — Hash Pointers and Proof-of-Work

## Objective / Objectif

Ce lab montre comment une petite `chain` de blocks peut rendre un historique de transactions tamper-evident (difficile à modifier) et coûteux à réécrire.

Le programme :

1. encode les blocks en JSON déterministe ;
2. calcule des hashes SHA-256 avec `hashlib` ;
3. crée un genesis block ;
4. crée deux blocks supplémentaires avec `previous hash` ;
5. cherche un `nonce` satisfaisant une difficulté simple ;
6. valide la `chain` ;
7. modifie une ancienne transaction ;
8. montre que la `chain` devient invalide ;
9. affiche la conclusion : les `hash pointers` détectent la modification et le `proof-of-work` demande des essais répétés.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run

```bash
python src/week2_pow_blocks.py
```

## Test

```bash
python -m pytest
```

## Expected conclusion / Conclusion attendue

```text
- hash pointers detect modification
- proof-of-work requires repeated trials
- rewriting history requires recomputing work
```

Les hashes, les nombres d'essais et les temps de minage varient selon l'exécution.

## Notes

Le lab utilise SHA-256 via `hashlib`. La difficulté est modélisée par des zéros hexadécimaux initiaux pour garder le code lisible. Ce modèle ne reproduit pas le format réel des blocks Bitcoin ni les règles complètes de validation.
