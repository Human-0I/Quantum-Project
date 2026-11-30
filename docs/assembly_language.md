
# Quantum Assembly Language

## 1. Comments

Lines beginning with `#` or containing `//` comments are supported.

## 2. Register Initialization

Syntax:

    INITIALIZE R 2

Creates a two-qubit register initialized to |00>.

Custom computational basis state:

    INITIALIZE R 2 STATE 10

Creates a register initialized to |10>.

The number of binary digits must match the register's qubit count.

## 3. Quantum Gates

Supported gates:

- H: Hadamard
- X: Pauli-X
- Y: Pauli-Y
- Z: Pauli-Z
- I: Identity
- I2: Also Identity عشان في اللاب
- CNOT: Controlled-NOT
- R(angle): Phase-shift gate

## 4. Operator Construction

Tensor product:

    U TENSOR H H

Concatenation:

    U CONCAT U1 U2

Inverse:

    U INVERSE H

## 5. Applying Operations

    APPLY H R

Applies the operator to the register.

## 6. Selecting Qubits

    SELECT S R 0 1

Selects one qubit starting at offset zero.

## 7. Controlled Operations

Syntax:

    CONTROL X R 0 1

Applies X to qubit 1 when qubit 0 is |1>.

Other single-qubit gates can also be controlled:

    CONTROL H R 0 1

The control and target indices are zero-based.

## 8. Probabilities

    PROBABILITIES R

Displays the probability of every computational basis outcome without measuring or changing the quantum state.

## 9. Measurement

    MEASURE R RESULT

Measures the selected register and stores the classical result under RESULT.

Probabilities are displayed immediately before measurement.

Measurement collapses the quantum state.

## 10. Qubit Ordering

Qubit 0 is the left-most bit in displayed basis states.

For example:

    |10>

Qubit 0 = 1 and qubit 1 = 0.

This convention is used consistently by SELECT, CONTROL, APPLY, and MEASURE.

## 11. Limitations

- This is a classical state-vector simulator.
- Memory requirements grow exponentially with the number of qubits.
- Custom initialization currently supports computational basis states.
- CONTROL supports one control qubit and one target qubit.
- Classical IF, ELSE, and WHILE blocks are not implemented because they are outside the required project description.
