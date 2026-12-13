from __future__ import annotations

import json
import time
from hashlib import sha256
from typing import Any


Block = dict[str, Any]
DERIVED_FIELDS = {"hash"}
GENESIS_PREVIOUS_HASH = "0" * 64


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


def create_block(index: int, transactions: list, previous_hash: str, work: int = 1) -> dict:
    # In real Bitcoin, work is derived from proof-of-work difficulty.
    # This lab uses an integer field so Week 3 can focus on chain selection.
    block: Block = {
        "index": index,
        "transactions": transactions,
        "timestamp": time.time(),
        "previous_hash": previous_hash,
        "nonce": 0,
        "work": work,
    }
    block["hash"] = hash_block(block)
    return block


def validate_block_structure(block: dict) -> bool:
    required_fields = {"index", "transactions", "timestamp", "previous_hash", "nonce", "work", "hash"}
    if set(block) != required_fields:
        return False

    if not isinstance(block["index"], int) or block["index"] < 0:
        return False

    if not isinstance(block["transactions"], list):
        return False

    if not isinstance(block["previous_hash"], str) or len(block["previous_hash"]) != 64:
        return False

    if not isinstance(block["nonce"], int):
        return False

    if not isinstance(block["work"], int) or block["work"] <= 0:
        return False

    return hash_block(block) == block["hash"]


def validate_chain(chain: list) -> bool:
    if not chain:
        return False

    for position, block in enumerate(chain):
        if not validate_block_structure(block):
            return False

        if block["index"] != position:
            return False

        if position == 0:
            if block["previous_hash"] != GENESIS_PREVIOUS_HASH:
                return False
            continue

        previous_block = chain[position - 1]
        if block["previous_hash"] != hash_block(previous_block):
            return False

    return True


def accumulated_work(chain: list) -> int:
    if not validate_chain(chain):
        return 0

    return sum(block["work"] for block in chain)


def select_best_chain(chains: list) -> list:
    valid_chains = [chain for chain in chains if validate_chain(chain)]
    if not valid_chains:
        return []

    return max(valid_chains, key=accumulated_work)


def build_fork_demo() -> tuple[list[dict], list[dict], list[dict]]:
    genesis = create_block(0, ["genesis transaction"], GENESIS_PREVIOUS_HASH)
    block_1 = create_block(1, [{"sender": "Alice", "receiver": "Bob", "amount": 3}], hash_block(genesis))

    branch_a_tip = create_block(2, [{"sender": "Bob", "receiver": "Carol", "amount": 1}], hash_block(block_1))
    chain_a = [genesis, block_1, branch_a_tip]

    branch_b_tip = create_block(2, [{"sender": "Bob", "receiver": "David", "amount": 1}], hash_block(block_1))
    branch_b_extension = create_block(3, [{"sender": "David", "receiver": "Erin", "amount": 1}], hash_block(branch_b_tip))
    chain_b = [genesis, block_1, branch_b_tip, branch_b_extension]

    common_prefix = [genesis, block_1]
    return common_prefix, chain_a, chain_b


def main() -> None:
    _, chain_a, chain_b = build_fork_demo()
    selected_chain = select_best_chain([chain_a, chain_b])
    orphaned_block = chain_a[-1]

    print(f"Chain A valid: {validate_chain(chain_a)}")
    print(f"Chain B valid: {validate_chain(chain_b)}")
    print(f"Chain A accumulated work: {accumulated_work(chain_a)}")
    print(f"Chain B accumulated work: {accumulated_work(chain_b)}")
    print(f"Selected chain tip: {selected_chain[-1]['hash']}")
    print(f"Orphaned valid block: {orphaned_block['hash']}")
    print("Conclusion:")
    print("- forks can occur")
    print("- nodes may temporarily disagree")
    print("- chain selection depends on accumulated work")
    print("- valid blocks are not always permanently accepted")


if __name__ == "__main__":
    main()
