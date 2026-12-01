import numpy as np
import pytest

from assembler.parser import parse_text
from assembler.validator import validate_program
from emulator.executor import Executor
from emulator.quantum_register import QuantumRegister
from emulator.gates import H, X


def run_program(source, seed=42):
    instructions = parse_text(source)
    validate_program(instructions)

    computer = Executor(seed=seed)
    computer.run(instructions)

    return computer


def test_custom_initial_state():
    computer = run_program("""
    INITIALIZE R 2 STATE 10
    """)

    expected = np.array([0, 0, 1, 0], dtype=complex)

    assert np.allclose(computer.registers["R"].state, expected)


def test_invalid_initial_state():
    with pytest.raises(ValueError):
        run_program("""
        INITIALIZE R 2 STATE 1
        """)


def test_probabilities_do_not_change_state():
    computer = run_program("""
    INITIALIZE R 1
    APPLY H R
    PROBABILITIES R
    """)

    expected = np.array([1, 1], dtype=complex) / np.sqrt(2)

    assert np.allclose(computer.registers["R"].state, expected)


def test_controlled_x():
    register = QuantumRegister("R", 2, np.array([0, 0, 1, 0], dtype=complex))

    register.controlled_apply(X, 0, 1)

    expected = np.array([0, 0, 0, 1], dtype=complex)

    assert np.allclose(register.state, expected)


def test_controlled_h():
    register = QuantumRegister("R", 2, np.array([0, 0, 1, 0], dtype=complex))

    register.controlled_apply(H, 0, 1)

    expected = np.array([0, 0, 1 / np.sqrt(2), 1 / np.sqrt(2)], dtype=complex)

    assert np.allclose(register.state, expected)


def test_controlled_operation_on_selected_qubits():
    computer = run_program("""
    INITIALIZE R 3 STATE 010
    SELECT S R 1 2
    CONTROL X S 0 1
    """)

    expected = np.zeros(8, dtype=complex)
    expected[3] = 1

    assert np.allclose(computer.registers["R"].state, expected)


def test_invalid_control_indices():
    instructions = parse_text("""
    INITIALIZE R 2
    CONTROL X R 0 2
    """)

    with pytest.raises(ValueError):
        validate_program(instructions)


def test_same_control_and_target_rejected():
    instructions = parse_text("""
    INITIALIZE R 2
    CONTROL X R 0 0
    """)

    with pytest.raises(ValueError):
        validate_program(instructions)


def test_one_qubit_register_is_supported():
    computer = run_program("""
    INITIALIZE R 1
    APPLY H R
    """)

    probabilities = computer.registers["R"].probabilities()
    assert len(probabilities) == 2
    assert np.allclose(probabilities, [0.5, 0.5])
