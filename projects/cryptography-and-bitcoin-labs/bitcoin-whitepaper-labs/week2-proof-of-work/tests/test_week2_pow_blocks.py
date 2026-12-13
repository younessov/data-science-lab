from src.week2_pow_blocks import (
    create_genesis_block,
    create_next_block,
    encode_block,
    hash_block,
    mine_block,
    valid_proof,
    validate_chain,
)


def test_encode_block_is_deterministic() -> None:
    first = {
        "index": 1,
        "transactions": [{"sender": "Alice", "receiver": "Bob", "amount": 1}],
        "timestamp": 10,
        "previous_hash": "a" * 64,
        "nonce": 7,
    }
    second = {
        "nonce": 7,
        "previous_hash": "a" * 64,
        "timestamp": 10,
        "transactions": [{"amount": 1, "receiver": "Bob", "sender": "Alice"}],
        "index": 1,
    }

    assert encode_block(first) == encode_block(second)
    assert hash_block(first) == hash_block(second)


def test_block_hash_returns_64_character_hex_string() -> None:
    block = {
        "index": 0,
        "transactions": [],
        "timestamp": 0,
        "previous_hash": "0" * 64,
        "nonce": 0,
    }

    hash_value = hash_block(block)

    assert len(hash_value) == 64
    int(hash_value, 16)


def test_mined_block_satisfies_difficulty() -> None:
    block = {
        "index": 0,
        "transactions": [],
        "timestamp": 0,
        "previous_hash": "0" * 64,
        "nonce": 0,
    }

    mined_block = mine_block(block, difficulty=2)

    assert valid_proof(mined_block, difficulty=2) is True
    assert mined_block["hash"].startswith("00")


def test_chain_validation_succeeds_for_honest_chain() -> None:
    difficulty = 2
    genesis = create_genesis_block(difficulty)
    block_1 = create_next_block(genesis, [{"sender": "Alice", "receiver": "Bob"}], difficulty)
    block_2 = create_next_block(block_1, [{"sender": "Bob", "receiver": "Carol"}], difficulty)

    assert validate_chain([genesis, block_1, block_2], difficulty) is True


def test_chain_validation_fails_after_modifying_old_transaction() -> None:
    difficulty = 2
    genesis = create_genesis_block(difficulty)
    block_1 = create_next_block(genesis, [{"sender": "Alice", "receiver": "Bob", "amount": 1}], difficulty)
    block_2 = create_next_block(block_1, [{"sender": "Bob", "receiver": "Carol", "amount": 1}], difficulty)
    chain = [genesis, block_1, block_2]

    block_1["transactions"][0]["amount"] = 99

    assert validate_chain(chain, difficulty) is False


def test_changing_previous_hash_invalidates_chain() -> None:
    difficulty = 2
    genesis = create_genesis_block(difficulty)
    block_1 = create_next_block(genesis, [{"sender": "Alice", "receiver": "Bob"}], difficulty)
    chain = [genesis, block_1]

    block_1["previous_hash"] = "f" * 64

    assert validate_chain(chain, difficulty) is False
