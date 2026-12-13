# Week 3 Lab — Fork Simulation and Chain Selection

## Objective / Objectif

Ce lab simule un `fork` et une règle de `chain selection` sans réseau réel.

Le programme :

1. encode les blocks en JSON déterministe ;
2. calcule des hashes SHA-256 avec `hashlib` ;
3. crée un préfixe commun ;
4. crée deux chaînes concurrentes ;
5. valide les liens `previous_hash` ;
6. calcule le `accumulated work` ;
7. sélectionne la `valid chain` avec le plus de travail ;
8. montre qu'un `valid block` peut devenir un `orphan block` ;
9. affiche la conclusion : les forks peuvent apparaître, les `node` peuvent temporairement diverger, et la sélection dépend du travail accumulé.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run

```bash
python src/week3_fork_simulation.py
```

## Test

```bash
python -m pytest
```

## Expected conclusion / Conclusion attendue

```text
- forks can occur
- nodes may temporarily disagree
- chain selection depends on accumulated work
- valid blocks are not always permanently accepted
```

## Notes

Le champ `work` est un entier pédagogique utilisé pour comparer les chaînes. Le lab ne refait pas le minage de la Week 2 et ne simule pas un réseau réel. Dans Bitcoin, le travail est dérivé de la difficulté du `proof-of-work`.
