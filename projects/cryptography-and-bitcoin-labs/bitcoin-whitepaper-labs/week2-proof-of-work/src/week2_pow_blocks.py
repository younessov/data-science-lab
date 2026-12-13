from __future__ import annotations

import json
import time
from hashlib import sha256
from typing import Any


Block = dict[str, Any]
DERIVED_FIELDS = {"hash", "mining_attempts", "mining_elapsed_seconds"}


def encode_block(block: dict) -> bytes:
    """Return a deterministic byte representation of a block."""
    return json.dumps(
        block,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    ).encode("utf-8")


def hash_block(block: dict) -> str:
    canonical_block = {key: value for key, value in block.items() if key not in DERIVED_FIELDS}
    return sha256(encode_block(canonical_block)).hexdigest()


def valid_proof(block: dict, difficulty: int) -> bool:
    hash_value = hash_block(block)
    return hash_value.startswith("0" * difficulty)


def mine_block(block: dict, difficulty: int) -> dict:
    mined_block = dict(block)
    mined_block["nonce"] = 0

    attempts = 0
    start_time = time.perf_counter()

    while not valid_proof(mined_block, difficulty):
        mined_block["nonce"] += 1
        attempts += 1

    elapsed_seconds = time.perf_counter() - start_time
    mined_block["hash"] = hash_block(mined_block)
    mined_block["mining_attempts"] = attempts + 1
    mined_block["mining_elapsed_seconds"] = elapsed_seconds
    return mined_block


def create_genesis_block(difficulty: int) -> dict:
    block: Block = {
        "index": 0,
        "transactions": ["genesis transaction"],
        "timestamp": 0,
        "previous_hash": "0" * 64,
        "nonce": 0,
    }
    return mine_block(block, difficulty)


def create_next_block(previous_block: dict, transactions: list, difficulty: int) -> dict:
    block: Block = {
        "index": previous_block["index"] + 1,
        "transactions": transactions,
        "timestamp": previous_block["timestamp"] + 1,
        "previous_hash": hash_block(previous_block),
        "nonce": 0,
    }
    return mine_block(block, difficulty)


def validate_chain(chain: list, difficulty: int) -> bool:
    if not chain:
        return False

    for index, block in enumerate(chain):
        if not valid_proof(block, difficulty):
            return False

        if hash_block(block) != block.get("hash"):
            return False

        if index == 0:
            if block.get("previous_hash") != "0" * 64:
                return False
            continue

        previous_block = chain[index - 1]
        if block.get("index") != previous_block.get("index") + 1:
            return False

        if block.get("previous_hash") != hash_block(previous_block):
            return False

    return True


def build_demo_chain(difficulty: int) -> list[dict]:
    genesis = create_genesis_block(difficulty)
    block_1 = create_next_block(
        genesis,
        [
            {"sender": "Alice", "receiver": "Bob", "amount": 5},
            {"sender": "Carol", "receiver": "David", "amount": 2},
        ],
        difficulty,
    )
    block_2 = create_next_block(
        block_1,
        [
            {"sender": "Bob", "receiver": "Eve", "amount": 1},
        ],
        difficulty,
    )
    return [genesis, block_1, block_2]


def main() -> None:
    difficulty = 3
    chain = build_demo_chain(difficulty)

    print(f"Difficulty: {difficulty}")
    for block in chain:
        print(
            "Mined block "
            f"{block['index']} with hash {block['hash']} "
            f"after {block['mining_attempts']} attempts "
            f"in {block['mining_elapsed_seconds']:.6f} seconds"
        )

    print(f"Chain valid before tampering: {validate_chain(chain, difficulty)}")

    chain[1]["transactions"][0]["amount"] = 50

    print(f"Chain valid after tampering: {validate_chain(chain, difficulty)}")
    print("Conclusion:")
    print("- hash pointers detect modification")
    print("- proof-of-work requires repeated trials")
    print("- rewriting history requires recomputing work")


if __name__ == "__main__":
    main()
