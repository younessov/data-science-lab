from __future__ import annotations

import json
from hashlib import sha256


def encode_transaction(tx: dict) -> bytes:
    return json.dumps(
        tx,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    ).encode("utf-8")


def hash_bytes(data: bytes) -> str:
    return sha256(data).hexdigest()


def hash_transaction(tx: dict) -> str:
    return hash_bytes(encode_transaction(tx))


def combine_hashes(left: str, right: str) -> str:
    return hash_bytes(bytes.fromhex(left) + bytes.fromhex(right))


def build_merkle_tree(transactions: list[dict]) -> list[list[str]]:
    if not transactions:
        raise ValueError("transactions must not be empty")

    current_level = [hash_transaction(tx) for tx in transactions]
    tree = [current_level]

    while len(current_level) > 1:
        next_level = []
        for index in range(0, len(current_level), 2):
            left = current_level[index]
            right = current_level[index + 1] if index + 1 < len(current_level) else left
            next_level.append(combine_hashes(left, right))

        tree.append(next_level)
        current_level = next_level

    return tree


def merkle_root(transactions: list[dict]) -> str:
    return build_merkle_tree(transactions)[-1][0]


def generate_merkle_proof(transactions: list[dict], index: int) -> list[dict]:
    if index < 0 or index >= len(transactions):
        raise IndexError("transaction index out of range")

    tree = build_merkle_tree(transactions)
    proof = []
    current_index = index

    for level in tree[:-1]:
        if current_index % 2 == 0:
            sibling_index = current_index + 1 if current_index + 1 < len(level) else current_index
            proof.append({"position": "right", "hash": level[sibling_index]})
        else:
            sibling_index = current_index - 1
            proof.append({"position": "left", "hash": level[sibling_index]})

        current_index //= 2

    return proof


def verify_merkle_proof(tx: dict, proof: list[dict], root: str) -> bool:
    current_hash = hash_transaction(tx)

    for step in proof:
        position = step["position"]
        sibling_hash = step["hash"]

        if position == "left":
            current_hash = combine_hashes(sibling_hash, current_hash)
        elif position == "right":
            current_hash = combine_hashes(current_hash, sibling_hash)
        else:
            raise ValueError("proof position must be left or right")

    return current_hash == root


def main() -> None:
    transactions = [
        {"input": "coinbase", "receiver": "Alice", "amount": 50},
        {"input": "tx0:0", "sender": "Alice", "receiver": "Bob", "amount": 12},
        {"input": "tx1:0", "sender": "Bob", "receiver": "Carol", "amount": 5},
        {"input": "tx2:0", "sender": "Carol", "receiver": "David", "amount": 2},
        {"input": "tx3:0", "sender": "David", "receiver": "Erin", "amount": 1},
    ]

    index = 2
    root = merkle_root(transactions)
    proof = generate_merkle_proof(transactions, index)
    original_verifies = verify_merkle_proof(transactions[index], proof, root)

    modified_transaction = dict(transactions[index])
    modified_transaction["amount"] = 6
    modified_verifies = verify_merkle_proof(modified_transaction, proof, root)

    print(f"Merkle root: {root}")
    print(f"Proof for transaction index: {index}")
    print(f"Proof verifies for original transaction: {original_verifies}")
    print(f"Proof verifies for modified transaction: {modified_verifies}")
    print("Conclusion:")
    print("- Merkle root commits to transactions")
    print("- Merkle proofs allow efficient inclusion verification")
    print("- SPV is lighter than full validation but has weaker assumptions")


if __name__ == "__main__":
    main()
