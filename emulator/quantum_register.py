import numpy as np

from emulator.operations import apply_operator_to_qubits


class QuantumRegister:
    def __init__(self, name, qubit_count):
        if qubit_count < 1:
            raise ValueError("A quantum register must contain at least one qubit.")

        self.name = name
        self.qubit_count = qubit_count
        self.state = np.zeros(2**qubit_count, dtype=complex)
        self.state[0] = 1.0

    def apply(self, operator, target_qubits=None):
        if target_qubits is None:
            target_qubits = list(range(self.qubit_count))

        expected_size = 2 ** len(target_qubits)
        if operator.shape != (
            expected_size,
            expected_size,
        ):  # ? verify the shape of 2 matrices
            raise ValueError(
                f"Operator size {operator.shape} does not match"
                f"{len(target_qubits)} target qubit(s)."
            )

        self.state = apply_operator_to_qubits(
            self.state, operator, target_qubits, self.qubit_count
        )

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
