import pytest

from src.week5_merkle_spv import (
    build_merkle_tree,
    encode_transaction,
    generate_merkle_proof,
    hash_bytes,
    merkle_root,
    verify_merkle_proof,
)


def sample_transactions() -> list[dict]:
    return [
        {"input": "coinbase", "receiver": "Alice", "amount": 50},
        {"input": "tx0:0", "sender": "Alice", "receiver": "Bob", "amount": 12},
        {"input": "tx1:0", "sender": "Bob", "receiver": "Carol", "amount": 5},
        {"input": "tx2:0", "sender": "Carol", "receiver": "David", "amount": 2},
    ]


def test_transaction_encoding_is_deterministic() -> None:
    first = {"sender": "Alice", "receiver": "Bob", "amount": 3}
    second = {"amount": 3, "receiver": "Bob", "sender": "Alice"}

    assert encode_transaction(first) == encode_transaction(second)


def test_hash_output_is_64_hex_characters() -> None:
    digest = hash_bytes(b"transaction")

    assert len(digest) == 64
    int(digest, 16)


def test_merkle_root_is_deterministic() -> None:
    transactions = sample_transactions()

    assert merkle_root(transactions) == merkle_root(list(transactions))


def test_merkle_proof_verifies_for_valid_transaction() -> None:
    transactions = sample_transactions()
    root = merkle_root(transactions)
    proof = generate_merkle_proof(transactions, 2)

    assert verify_merkle_proof(transactions[2], proof, root) is True


def test_merkle_proof_fails_for_modified_transaction() -> None:
    transactions = sample_transactions()
    root = merkle_root(transactions)
    proof = generate_merkle_proof(transactions, 2)
    modified_transaction = dict(transactions[2])
    modified_transaction["amount"] = 6

    assert verify_merkle_proof(modified_transaction, proof, root) is False


def test_odd_number_of_transactions_is_handled_deterministically() -> None:
    transactions = sample_transactions() + [
        {"input": "tx3:0", "sender": "David", "receiver": "Erin", "amount": 1}
    ]

    tree = build_merkle_tree(transactions)
    proof = generate_merkle_proof(transactions, 4)

    assert len(tree[0]) == 5
    assert len(tree[1]) == 3
    assert merkle_root(transactions) == merkle_root(list(transactions))
    assert verify_merkle_proof(transactions[4], proof, merkle_root(transactions)) is True


def test_invalid_index_raises_error() -> None:
    transactions = sample_transactions()

    with pytest.raises(IndexError):
        generate_merkle_proof(transactions, -1)

    with pytest.raises(IndexError):
        generate_merkle_proof(transactions, len(transactions))
