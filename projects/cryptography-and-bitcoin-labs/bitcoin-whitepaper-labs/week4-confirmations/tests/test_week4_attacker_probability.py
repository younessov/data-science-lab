import pytest

from src.week4_attacker_probability import (
    poisson_catch_up_probability,
    probability_table,
    simplified_catch_up_probability,
)


def test_invalid_q_values_raise_errors() -> None:
    with pytest.raises(ValueError):
        simplified_catch_up_probability(-0.1, 1)

    with pytest.raises(ValueError):
        poisson_catch_up_probability(1.1, 1)


def test_invalid_z_values_raise_errors() -> None:
    with pytest.raises(ValueError):
        simplified_catch_up_probability(0.2, -1)

    with pytest.raises(ValueError):
        poisson_catch_up_probability(0.2, 1.5)  # type: ignore[arg-type]


def test_probabilities_are_between_zero_and_one() -> None:
    for q in [0.0, 0.1, 0.3, 0.45]:
        for z in [0, 1, 2, 6]:
            simplified = simplified_catch_up_probability(q, z)
            poisson = poisson_catch_up_probability(q, z)

            assert 0.0 <= simplified <= 1.0
            assert 0.0 <= poisson <= 1.0


def test_probability_decreases_as_z_increases_when_q_is_less_than_p() -> None:
    q = 0.3

    assert simplified_catch_up_probability(q, 1) > simplified_catch_up_probability(q, 2)
    assert simplified_catch_up_probability(q, 2) > simplified_catch_up_probability(q, 3)
    assert poisson_catch_up_probability(q, 1) > poisson_catch_up_probability(q, 2)
    assert poisson_catch_up_probability(q, 2) > poisson_catch_up_probability(q, 3)


def test_probability_increases_as_q_increases_for_fixed_z() -> None:
    z = 6

    assert simplified_catch_up_probability(0.1, z) < simplified_catch_up_probability(0.2, z)
    assert simplified_catch_up_probability(0.2, z) < simplified_catch_up_probability(0.3, z)
    assert poisson_catch_up_probability(0.1, z) < poisson_catch_up_probability(0.2, z)
    assert poisson_catch_up_probability(0.2, z) < poisson_catch_up_probability(0.3, z)


def test_probability_is_one_when_q_is_not_less_than_p() -> None:
    assert simplified_catch_up_probability(0.5, 3) == 1.0
    assert poisson_catch_up_probability(0.5, 3) == 1.0
    assert simplified_catch_up_probability(0.6, 3) == 1.0
    assert poisson_catch_up_probability(0.6, 3) == 1.0


def test_probability_table_contains_expected_rows() -> None:
    rows = probability_table([0.1, 0.3], [1, 2, 6])

    assert len(rows) == 6
    assert rows[0]["q"] == 0.1
    assert rows[0]["z"] == 1
    assert set(rows[0]) == {"q", "z", "simplified", "poisson"}
    assert rows[-1]["q"] == 0.3
    assert rows[-1]["z"] == 6
