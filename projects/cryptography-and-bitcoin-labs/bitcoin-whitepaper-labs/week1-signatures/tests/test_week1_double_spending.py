from coincurve import PrivateKey

from src.week1_double_spending import (
    build_conflicting_transactions,
    encode_transaction,
    hash_transaction,
    run_demo,
    sign_transaction,
    transactions_conflict,
    verify_signed_transaction,
)


def test_encode_transaction_is_deterministic() -> None:
    first = {"sender": "Alice", "input": "x", "amount": 1, "metadata": {}, "receiver": "Bob"}
    second = {"receiver": "Bob", "metadata": {}, "amount": 1, "input": "x", "sender": "Alice"}

    assert encode_transaction(first) == encode_transaction(second)
    assert hash_transaction(first) == hash_transaction(second)


def test_transaction_hash_returns_32_bytes() -> None:
    tx = {"sender": "Alice", "input": "x", "amount": 1, "metadata": {}, "receiver": "Bob"}

    assert len(hash_transaction(tx)) == 32


def test_sign_and_verify_transaction_hash() -> None:
    private_key = PrivateKey()
    public_key = private_key.public_key
    tx1, _ = build_conflicting_transactions(public_key.format(compressed=True).hex())

    signed_tx = sign_transaction(private_key, tx1)

    assert verify_signed_transaction(public_key, signed_tx) is True


def test_signature_verification_succeeds_for_both_conflicting_transactions() -> None:
    private_key = PrivateKey()
    public_key = private_key.public_key
    tx1, tx2 = build_conflicting_transactions(public_key.format(compressed=True).hex())

    signed_tx1 = sign_transaction(private_key, tx1)
    signed_tx2 = sign_transaction(private_key, tx2)

    assert transactions_conflict(tx1, tx2) is True
    assert verify_signed_transaction(public_key, signed_tx1) is True
    assert verify_signed_transaction(public_key, signed_tx2) is True


def test_modified_transaction_does_not_verify() -> None:
    private_key = PrivateKey()
    public_key = private_key.public_key
    tx1, _ = build_conflicting_transactions(public_key.format(compressed=True).hex())
    signed_tx = sign_transaction(private_key, tx1)

    signed_tx.transaction["receiver"] = "receiver_public_key_C"

    assert verify_signed_transaction(public_key, signed_tx) is False


def test_conflicting_transactions_share_input_and_differ() -> None:
    private_key = PrivateKey()
    tx1, tx2 = build_conflicting_transactions(private_key.public_key.format(compressed=True).hex())

    assert transactions_conflict(tx1, tx2) is True


def test_transactions_with_different_inputs_do_not_conflict() -> None:
    private_key = PrivateKey()
    tx1, tx2 = build_conflicting_transactions(private_key.public_key.format(compressed=True).hex())
    tx2 = dict(tx2)
    tx2["input"] = "different_previous_transaction_hash:0"

    assert transactions_conflict(tx1, tx2) is False


def test_demo_conclusion() -> None:
    result = run_demo()

    assert result["tx1_valid"] is True
    assert result["tx2_valid"] is True
    assert result["conflict"] is True
