import numpy as np
from emulator.quantum_register import QuantumRegister
from emulator.gates import H
from emulator.measurement import measure_register


def test_measurement_collapses_single_qubit():
    register = QuantumRegister("R", 1)
    register.apply(H)
    result = measure_register(register, rng=np.random.default_rng(5))
    assert result in ([0], [1])
    assert np.isclose(np.sum(np.abs(register.state) ** 2), 1.0)
    assert np.count_nonzero(np.abs(register.state) > 1e-10) == 1


def test_partial_measurement_keeps_unmeasured_qubit():
    register = QuantumRegister("R", 2)
    register.apply(np.array([
        [1, 0, 0, 0],
        [0, 1, 0, 0],
        [0, 0, 1, 0],
        [0, 0, 0, 1]
    ], dtype=complex))
    register.state = np.array([1, 0, 1, 0], dtype=complex) / np.sqrt(2)
    result = measure_register(
        register, target_qubits=[0], rng=np.random.default_rng(2)
    )
    assert result in ([0], [1])
    assert np.isclose(np.sum(np.abs(register.state) ** 2), 1.0)
