import numpy as np


def measure_register(register, target_qubits=None, rng=None):
    """
    Measure all or selected qubits.
    Returns the measured bit string. The original register collapses.
    """
    if rng is None:
        rng = np.random.default_rng()

    if target_qubits is None:
        target_qubits = list(range(register.qubit_count))

    target_qubits = list(target_qubits)
    if not target_qubits:
        raise ValueError("Cannot measure an empty selection.")
    if len(set(target_qubits)) != len(target_qubits):
        raise ValueError("A qubit cannot be measured twice.")
    if any(q < 0 or q >= register.qubit_count for q in target_qubits):
        raise ValueError("Measurement qubit index is out of range.")

    probabilities = register.probabilities()
    outcomes = []

    for index, probability in enumerate(probabilities):
        if probability <= 1e-15:
            continue
        bits = format(index, f"0{register.qubit_count}b")
        measured_bits = "".join(bits[q] for q in target_qubits)
        outcomes.append((measured_bits, probability))

    unique_outcomes = sorted(set(bits for bits, _ in outcomes))
    outcome_probabilities = [
        sum(p for bits, p in outcomes if bits == outcome) for outcome in unique_outcomes
    ]
    outcome_probabilities = np.array(outcome_probabilities, dtype=float)
    outcome_probabilities /= outcome_probabilities.sum()

    chosen = rng.choice(unique_outcomes, p=outcome_probabilities)

    # Keep only basis states consistent with the measured bits.
    collapsed = register.state.copy()
    for index in range(len(collapsed)):
        bits = format(index, f"0{register.qubit_count}b")
        actual = "".join(bits[q] for q in target_qubits)
        if actual != chosen:
            collapsed[index] = 0

    norm = np.linalg.norm(collapsed)
    if norm == 0:
        raise RuntimeError("Measurement produced an invalid collapsed state.")

    register.state = collapsed / norm
    return [int(bit) for bit in chosen]
