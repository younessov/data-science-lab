from src.week3_fork_simulation import (
    GENESIS_PREVIOUS_HASH,
    accumulated_work,
    create_block,
    hash_block,
    encode_block,
    select_best_chain,
    validate_chain,
)


def test_encode_block_is_deterministic() -> None:
    first = {
        "index": 1,
        "transactions": [{"sender": "Alice", "receiver": "Bob"}],
        "timestamp": 10,
        "previous_hash": "a" * 64,
        "nonce": 0,
        "work": 1,
    }
    second = {
        "work": 1,
        "nonce": 0,
        "previous_hash": "a" * 64,
        "timestamp": 10,
        "transactions": [{"receiver": "Bob", "sender": "Alice"}],
        "index": 1,
    }

    assert encode_block(first) == encode_block(second)
    assert hash_block(first) == hash_block(second)


def test_block_hash_returns_64_character_hex_string() -> None:
    block = create_block(0, ["genesis"], GENESIS_PREVIOUS_HASH)

    hash_value = hash_block(block)

    assert len(hash_value) == 64
    int(hash_value, 16)


def test_valid_chain_passes_validation() -> None:
    genesis = create_block(0, ["genesis"], GENESIS_PREVIOUS_HASH)
    block_1 = create_block(1, [{"sender": "Alice", "receiver": "Bob"}], hash_block(genesis))

    assert validate_chain([genesis, block_1]) is True


def test_broken_previous_hash_fails_validation() -> None:
    genesis = create_block(0, ["genesis"], GENESIS_PREVIOUS_HASH)
    block_1 = create_block(1, [{"sender": "Alice", "receiver": "Bob"}], hash_block(genesis))
    block_1["previous_hash"] = "f" * 64

    assert validate_chain([genesis, block_1]) is False


def test_accumulated_work_is_computed_correctly() -> None:
    genesis = create_block(0, ["genesis"], GENESIS_PREVIOUS_HASH, work=1)
    block_1 = create_block(1, [{"sender": "Alice", "receiver": "Bob"}], hash_block(genesis), work=3)
    block_2 = create_block(2, [{"sender": "Bob", "receiver": "Carol"}], hash_block(block_1), work=2)

    assert accumulated_work([genesis, block_1, block_2]) == 6


def test_best_chain_selection_chooses_valid_chain_with_greater_work() -> None:
    genesis = create_block(0, ["genesis"], GENESIS_PREVIOUS_HASH)
    block_1 = create_block(1, [{"sender": "Alice", "receiver": "Bob"}], hash_block(genesis))

    chain_a_tip = create_block(2, [{"sender": "Bob", "receiver": "Carol"}], hash_block(block_1), work=1)
    chain_a = [genesis, block_1, chain_a_tip]

    chain_b_tip = create_block(2, [{"sender": "Bob", "receiver": "David"}], hash_block(block_1), work=3)
    chain_b = [genesis, block_1, chain_b_tip]

    assert select_best_chain([chain_a, chain_b]) == chain_b


def test_invalid_chains_are_not_selected_over_valid_chains() -> None:
    genesis = create_block(0, ["genesis"], GENESIS_PREVIOUS_HASH)
    block_1 = create_block(1, [{"sender": "Alice", "receiver": "Bob"}], hash_block(genesis))
    valid_chain = [genesis, block_1]

    invalid_tip = create_block(2, [{"sender": "Bob", "receiver": "Carol"}], hash_block(block_1), work=100)
    invalid_chain = [genesis, block_1, invalid_tip]
    invalid_tip["previous_hash"] = "e" * 64

    assert select_best_chain([invalid_chain, valid_chain]) == valid_chain
