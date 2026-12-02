import numpy as np
from emulator.operations import apply_operator_to_qubits

MAX_QUBITS = 15  # Safety limit for this state-vector emulator.


class QuantumRegister:
    def __init__(self, name, qubit_count, initial_state=None):
        if qubit_count < 1:
            raise ValueError("A quantum register must contain at least one qubit")
        if qubit_count > MAX_QUBITS:
            raise ValueError(f"This emulator supports up to {MAX_QUBITS} qubits.")

        self.name = name
        self.qubit_count = qubit_count

        if initial_state is None:
            self.state = np.zeros(2**qubit_count, dtype=complex)
            self.state[0] = 1.0
        else:
            self.state = np.array(initial_state, dtype=complex)

            if len(self.state) != 2**qubit_count:
                raise ValueError("Invalid initial state size.")

            if not np.isclose(np.linalg.norm(self.state), 1.0):
                raise ValueError("Initial state must be normalized.")

    def apply(self, operator, target_qubits=None):
        if target_qubits is None:
            target_qubits = list(range(self.qubit_count))

        expected_size = 2 ** len(target_qubits)

        if operator.shape != (expected_size, expected_size):
            raise ValueError("Operator size does not match target qubits.")

        self.state = apply_operator_to_qubits(
            self.state, operator, target_qubits, self.qubit_count
        )

    def controlled_apply(self, gate, control, target):
        if control == target:
            raise ValueError("Control and target must be different.")

        if not (0 <= control < self.qubit_count):
            raise ValueError("Invalid control qubit.")

        if not (0 <= target < self.qubit_count):
            raise ValueError("Invalid target qubit.")

        if gate.shape != (2, 2):
            raise ValueError("Gate must be a single-qubit gate.")

        result = self.state.copy()

        control_mask = 1 << (self.qubit_count - 1 - control)
        target_mask = 1 << (self.qubit_count - 1 - target)

        for i in range(len(self.state)):
            if (i & control_mask) and not (i & target_mask):
                j = i | target_mask

                values = gate @ self.state[[i, j]]

                result[i] = values[0]
                result[j] = values[1]

        self.state = result

    def probabilities(self):
        return np.abs(self.state) ** 2

    def display(self):
        print(f"Register {self.name} ({self.qubit_count} qubits)")

        for index, amplitude in enumerate(self.state):
            bits = format(index, f"0{self.qubit_count}b")
            probability = abs(amplitude) ** 2

            if abs(amplitude) > 1e-10:
                print(
                    f"  |{bits}> : {amplitude.real:.4f}"
                    f"{amplitude.imag:+.4f}j  "
                    f"(P={probability:.4f})"
                )
