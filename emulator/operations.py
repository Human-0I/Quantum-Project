import numpy as np


def tensor_product(first, second):
    return np.kron(first, second)


def concatenate(first, second):
    # The first operator runs first, so the second matrix is on the left.
    return second @ first


def inverse(operator):
    return operator.conjugate().T


def apply_operator_to_qubits(state, operator, target_qubits, total_qubits):
    """
    Apply a k-qubit matrix to selected qubits.
    Qubit 0 is the left-most / most-significant bit in basis labels.
    """
    targets = list(target_qubits)
    if not targets:
        raise ValueError("At least one target qubit is required.")
    if len(set(targets)) != len(targets):
        raise ValueError("A target qubit cannot be selected more than once.")
    if any(q < 0 or q >= total_qubits for q in targets):
        raise ValueError("A target qubit index is out of range.")

    target_count = len(targets)
    dimension = 2**target_count
    if operator.shape != (dimension, dimension):
        raise ValueError(
            f"Expected a {dimension}x{dimension} operator for "
            f"{target_count} target qubits."
        )

    result = np.zeros_like(state, dtype=complex)
    target_set = set(targets)

    # Each group contains basis states that differ only on target bits.
    for base in range(2**total_qubits):
        bits = format(base, f"0{total_qubits}b")
        if any(bits[q] == "1" for q in targets):
            continue

        indices = []
        for pattern in range(dimension):
            pattern_bits = format(pattern, f"0{target_count}b")
            changed = list(bits)
            for position, qubit in enumerate(targets):
                changed[qubit] = pattern_bits[position]
            indices.append(int("".join(changed), 2))

        result[indices] = operator @ state[indices]

    return result
