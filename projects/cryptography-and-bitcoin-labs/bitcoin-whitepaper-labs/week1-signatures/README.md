# Week 1 Lab — Signatures and Double Spending

## Objective / Objectif

Ce lab montre que les signatures numériques sont nécessaires pour autoriser une `transaction`, mais insuffisantes pour prévenir le `double spending`.

Le programme :

1. génère une `private key` et une `public key` pour le `sender` ;
2. définit deux transactions conflictuelles avec le même `input` ;
3. encode les transactions avec un JSON déterministe ;
4. calcule les hashes des transactions avec SHA-256 ;
5. signe les deux hashes avec `coincurve` ;
6. vérifie les deux signatures ;
7. détecte le conflit entre les transactions ;
8. affiche la conclusion : un `public history` est requis.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run

```bash
python src/week1_double_spending.py
```

## Test

```bash
python -m pytest
```

## Expected conclusion / Conclusion attendue

```text
- both signatures are valid
- the transactions conflict
- both cannot be accepted by a correct payment system
- public history is required
```

## Notes

Le lab utilise de vraies signatures avec `coincurve` sur `secp256k1`. Il n'implémente pas ECDSA depuis zéro et ne modélise pas la validation complète des transactions Bitcoin.
