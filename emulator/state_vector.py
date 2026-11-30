import numpy as np


# * the zero state 2^n
def zero_state(qubit_count):
    if qubit_count > 1:
        state = np.zeros(2**qubit_count, dtype=complex)
        state[0] = 1.0
        return state
    else:
        raise ValueError("The number of qubits must > 1")


# * probability must never leak
def is_normalized(state, tolerance=1e-9):
    total_probability = float(np.sum(np.abs(state) ** 2))
    return abs(total_probability - 1.0) < tolerance
