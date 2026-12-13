from __future__ import annotations

import math


def validate_inputs(q: float, z: int) -> None:
    if isinstance(q, bool) or not isinstance(q, (int, float)):
        raise ValueError("q must be a number between 0 and 1")

    if math.isnan(float(q)) or math.isinf(float(q)):
        raise ValueError("q must be finite")

    if q < 0 or q > 1:
        raise ValueError("q must be between 0 and 1")

    if isinstance(z, bool) or not isinstance(z, int):
        raise ValueError("z must be a non-negative integer")

    if z < 0:
        raise ValueError("z must be a non-negative integer")


def simplified_catch_up_probability(q: float, z: int) -> float:
    validate_inputs(q, z)
    p = 1.0 - q

    if q >= p:
        return 1.0

    if z == 0:
        return 1.0

    return (q / p) ** z


def poisson_catch_up_probability(q: float, z: int) -> float:
    validate_inputs(q, z)
    p = 1.0 - q

    if q >= p:
        return 1.0

    if z == 0:
        return 1.0

    ratio = q / p
    lambda_value = z * ratio
    poisson_probability = math.exp(-lambda_value)
    probability_not_catching_up = 0.0

    for k in range(z + 1):
        if k > 0:
            poisson_probability *= lambda_value / k

        remaining_deficit = z - k
        probability_not_catching_up += poisson_probability * (1.0 - ratio**remaining_deficit)

    probability = 1.0 - probability_not_catching_up
    return min(1.0, max(0.0, probability))


def probability_table(q_values: list[float], z_values: list[int]) -> list[dict]:
    rows = []

    for q in q_values:
        for z in z_values:
            rows.append(
                {
                    "q": q,
                    "z": z,
                    "simplified": simplified_catch_up_probability(q, z),
                    "poisson": poisson_catch_up_probability(q, z),
                }
            )

    return rows


def main() -> None:
    q_values = [0.1, 0.2, 0.3, 0.4]
    z_values = [1, 2, 3, 6, 10]
    rows = probability_table(q_values, z_values)

    print("q     z   simplified   poisson")
    for row in rows:
        print(
            f"{row['q']:<5.2f} "
            f"{row['z']:<3d} "
            f"{row['simplified']:<12.8f} "
            f"{row['poisson']:<12.8f}"
        )

    print("Conclusion:")
    print("- increasing confirmations reduces attack success probability when q < p")
    print("- higher attacker hash power increases risk")
    print("- confirmation security is probabilistic")


if __name__ == "__main__":
    main()
