import numpy as np
from emulator.gates import H, X, CNOT, get_gate
from emulator.operations import tensor_product, inverse


def test_hadamard_is_unitary():
    assert np.allclose(H.conjugate().T @ H, np.eye(2))


def test_x_flips_zero_to_one():
    assert np.allclose(X @ np.array([1, 0]), np.array([0, 1]))


def test_cnot_maps_10_to_11():
    state = np.array([0, 0, 1, 0], dtype=complex)
    assert np.allclose(CNOT @ state, np.array([0, 0, 0, 1]))


def test_tensor_h_h_has_dimension_four():
    assert tensor_product(H, H).shape == (4, 4)


def test_inverse_of_h_is_h():
    assert np.allclose(inverse(H), H)


def test_phase_gate():
    gate = get_gate("R(0)")
    assert np.allclose(gate, np.eye(2))


def test_phase_gate_numeric_angle():
    gate = get_gate("R(1.57079632679)")

    assert gate.shape == (2, 2)
    assert abs(gate[0, 0] - 1) < 1e-9
    assert abs(gate[1, 1] - 1j) < 1e-6
