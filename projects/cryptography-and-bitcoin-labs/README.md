# Cryptography & Bitcoin Labs

A collection of practical exercises and academic laboratories exploring cryptographic primitives, digital signatures, and the fundamental mechanisms behind Bitcoin.

The repository combines hands-on cryptography exercises with a five-week exploration of Satoshi Nakamoto's Bitcoin White Paper.

## Project Overview

This project is organized into three main areas:

1. **Cryptographic Hashing:** Exploration of SHA-256, truncated hashes, preimage resistance, second-preimage resistance and collision attacks.
2. **Digital Signatures:** Educational implementations and experiments involving RSA, Schnorr, ElGamal and GHR signature schemes.
3. **Bitcoin White Paper Labs:** Five practical laboratories exploring the cryptographic and distributed-system mechanisms underlying Bitcoin.

The objective is to connect theoretical cryptographic concepts with Python implementations, experiments and practical observations.

## Repository Contents

### 1. Cryptographic Hashing

Exploration of cryptographic hash functions and their security properties.

Topics include:

- SHA-256 hashing.
- Truncated hash functions.
- Preimage resistance.
- Second-preimage resistance.
- Birthday attacks and collision resistance.

### 2. Digital Signatures

Study and implementation exercises involving different digital signature schemes.

| Algorithm | Main concepts |
|---|---|
| RSA | Key generation, signing and verification |
| Schnorr | Discrete logarithms, signing and verification |
| ElGamal | Public-key signatures and nonce reuse |
| GHR | Signature construction and birthday attacks |

Additional exercises explore RSA malleability and the security implications of nonce reuse.

### 3. Bitcoin White Paper Labs

Five weekly laboratories based on concepts presented in Satoshi Nakamoto's Bitcoin White Paper.

| Laboratory | Main topic | Key concepts |
|---|---|---|
| Week 1 | Signatures and Double Spending | Digital signatures, conflicting transactions |
| Week 2 | Hash Pointers and Proof-of-Work | SHA-256, block chaining, mining |
| Week 3 | Forks and Chain Selection | Consensus, accumulated work, orphan blocks |
| Week 4 | Confirmations and Attacker Probability | Confirmation depth, Poisson approximation |
| Week 5 | Merkle Trees and SPV | Merkle roots, inclusion proofs, lightweight clients |

Each laboratory includes Python source code, instructions, dependencies and automated tests.

## Technical Concepts

The project covers several fundamental concepts:

- Cryptographic hash functions.
- Collision and preimage resistance.
- Public-key cryptography.
- Digital signatures.
- Elliptic-curve signatures.
- Nonce reuse vulnerabilities.
- Hash pointers and blockchain structure.
- Proof-of-Work.
- Fork resolution and accumulated work.
- Confirmation probabilities.
- Merkle trees and Simplified Payment Verification (SPV).

## Technologies Used

- **Python** — Main programming language.
- **hashlib** — SHA-256 hashing.
- **SymPy** — Mathematical operations and prime generation.
- **NumPy** — Numerical experiments.
- **Matplotlib** — Experimental visualization.
- **coincurve** — Elliptic-curve cryptographic operations.
- **pytest** — Automated testing.

## Project Structure

```text
cryptography-and-bitcoin-labs/
│
├── README.md
├── .gitignore
│
├── cryptographic-hashing/
│   ├── 01-sha256/
│   ├── 02-truncated-hash/
│   ├── 03-preimage-attack/
│   ├── 04-second-preimage/
│   └── 05-birthday-attack/
│
├── digital-signatures/
│   ├── rsa/
│   ├── schnorr/
│   ├── elgamal/
│   └── ghr/
│
├── bitcoin-whitepaper-labs/
│   ├── week1-signatures/
│   │   ├── README.md
│   │   ├── requirements.txt
│   │   ├── src/
│   │   └── tests/
│   │
│   ├── week2-proof-of-work/
│   ├── week3-consensus/
│   ├── week4-confirmations/
│   └── week5-merkle-spv/
│
├── docs/
│   └── instructions/
│
├── report/
│   └── Rapport_Bitcoin_Labs.pdf
│
├── presentation/
│   └── Beamer_Bitcoin_Labs.pdf
│
└── results/
    └── figures/
```

## Installation and Execution

### Requirements

- Python 3.10 or later.
- pip.
- Git.

### Bitcoin Labs

Each weekly laboratory has its own dependencies and README instructions.

Example: Week 1

```bash
cd bitcoin-whitepaper-labs/week1-signatures

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

Run the laboratory:

```bash
python src/week1_double_spending.py
```

Run automated tests:

```bash
python -m pytest
```

Repeat the process for the other weekly laboratories using their respective README files.

### Cryptographic Hashing and Digital Signatures

Dependencies for these exercises are documented separately to avoid mixing them with the Bitcoin laboratories.

Consult the corresponding exercise directories for execution instructions.

## Documentation

The academic documentation for the Bitcoin laboratories is available in:

- `report/Rapport_Bitcoin_Labs.pdf`
- `presentation/Beamer_Bitcoin_Labs.pdf`

The `docs/instructions/` directory contains the original weekly laboratory instructions.

## Academic Context

**Program:** Master Data Science  
**Institution:** École Normale Supérieure de Tétouan – Université Abdelmalek Essaâdi  
**Academic Year:** 2026–2027  
**Semester:** S2  

**Bitcoin White Paper Labs:**
- Course: Bitcoin White Paper Course
- Professor: A. Harchaoui

**Academic report and presentation:** Youness Eddamej.

**Code attribution:** The Bitcoin laboratory source code, tests and instructions were provided as part of the course. The repository documents the associated experiments, analysis and academic work. The provenance and attribution of the additional cryptographic exercises should be specified separately where applicable.

## Important Note

The implementations in this repository are intended for educational and experimental purposes.

They demonstrate cryptographic principles and simplified blockchain mechanisms. They are not production-ready cryptographic implementations and should not be used to secure real-world systems.

## License

No license has been specified. Redistribution rights for course materials, source code, reports, images and third-party dependencies should be verified before publication.
