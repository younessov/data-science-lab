from __future__ import annotations

import json
from dataclasses import dataclass
from hashlib import sha256
from typing import Any

from coincurve import PrivateKey, PublicKey


Transaction = dict[str, Any]


@dataclass(frozen=True)
class SignedTransaction:
    transaction: Transaction
    tx_hash: bytes
    signature: bytes


def encode_transaction(tx: dict) -> bytes:
    """Return a deterministic byte representation of a transaction."""
    return json.dumps(
        tx,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    ).encode("utf-8")


def hash_transaction(tx: dict) -> bytes:
    return sha256(encode_transaction(tx)).digest()


def sign_transaction(private_key: PrivateKey, tx: dict) -> SignedTransaction:
    tx_hash = hash_transaction(tx)
    signature = private_key.sign(tx_hash, hasher=None)
    return SignedTransaction(transaction=tx, tx_hash=tx_hash, signature=signature)


def verify_signed_transaction(public_key: PublicKey, signed_tx: SignedTransaction) -> bool:
    current_hash = hash_transaction(signed_tx.transaction)
    return public_key.verify(signed_tx.signature, current_hash, hasher=None)


def transactions_conflict(tx1: dict, tx2: dict) -> bool:
    return tx1["input"] == tx2["input"] and tx1 != tx2


def build_conflicting_transactions(sender_public_key_hex: str) -> tuple[Transaction, Transaction]:
    shared_input = "previous_transaction_hash:0"

    tx1 = {
        "input": shared_input,
        "sender": sender_public_key_hex,
        "receiver": "receiver_public_key_A",
        "amount": 10,
        "metadata": {"purpose": "payment to receiver A"},
    }

    tx2 = {
        "input": shared_input,
        "sender": sender_public_key_hex,
        "receiver": "receiver_public_key_B",
        "amount": 10,
        "metadata": {"purpose": "payment to receiver B"},
    }

    return tx1, tx2


def run_demo() -> dict[str, Any]:
    sender_private_key = PrivateKey()
    sender_public_key = sender_private_key.public_key
    sender_public_key_hex = sender_public_key.format(compressed=True).hex()

    tx1, tx2 = build_conflicting_transactions(sender_public_key_hex)

    signed_tx1 = sign_transaction(sender_private_key, tx1)
    signed_tx2 = sign_transaction(sender_private_key, tx2)

    tx1_valid = verify_signed_transaction(sender_public_key, signed_tx1)
    tx2_valid = verify_signed_transaction(sender_public_key, signed_tx2)
    conflict = transactions_conflict(tx1, tx2)

    return {
        "public_key_hex": sender_public_key_hex,
        "tx1": tx1,
        "tx2": tx2,
        "tx1_hash_hex": signed_tx1.tx_hash.hex(),
        "tx2_hash_hex": signed_tx2.tx_hash.hex(),
        "tx1_signature_hex": signed_tx1.signature.hex(),
        "tx2_signature_hex": signed_tx2.signature.hex(),
        "tx1_valid": tx1_valid,
        "tx2_valid": tx2_valid,
        "conflict": conflict,
    }


def main() -> None:
    result = run_demo()

    print(f"Sender public key: {result['public_key_hex']}")
    print(f"Tx1 hash: {result['tx1_hash_hex']}")
    print(f"Tx2 hash: {result['tx2_hash_hex']}")
    print(f"Signature for tx1 valid: {result['tx1_valid']}")
    print(f"Signature for tx2 valid: {result['tx2_valid']}")
    print(f"Transactions conflict: {result['conflict']}")
    print("Conclusion:")
    print("- both signatures are valid")
    print("- the transactions conflict")
    print("- both cannot be accepted by a correct payment system")
    print("- public history is required")


if __name__ == "__main__":
    main()
