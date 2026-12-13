# Week 4 Lab — Confirmations and Attacker Catch-Up Probability

## Objective / Objectif

Ce lab compare deux estimations de la probabilité qu'un `attacker` rattrape les `honest nodes` après \(z\) confirmations.

Le programme :

1. valide les paramètres \(q\) et \(z\) ;
2. calcule l'approximation simplifiée \((q/p)^z\) ;
3. calcule une approximation Poisson inspirée de la Section 11 du whitepaper ;
4. génère une table pour plusieurs valeurs de \(q\) et \(z\) ;
5. affiche la conclusion : les confirmations réduisent le risque lorsque \(q<p\), un `attacker hash power` plus élevé augmente le risque, et la sécurité reste probabiliste.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run

```bash
python src/week4_attacker_probability.py
```

## Test

```bash
python -m pytest
```

## Expected conclusion / Conclusion attendue

```text
- increasing confirmations reduces attack success probability when q < p
- higher attacker hash power increases risk
- confirmation security is probabilistic
```

## Notes

Le lab utilise `math` et `pytest`. Il ne simule pas un réseau réel. Il calcule des probabilités pour de petites valeurs pédagogiques de \(z\), afin de relier la Section 11 du whitepaper à la notion de confirmation.
