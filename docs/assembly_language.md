# Quantum Assembly Language Reference

This document describes the assembly instructions supported by the project.
Write one instruction per line. Keywords are case-insensitive.

## 1. Comments

Lines beginning with `#` and text after `//` are comments.

```text
# Create a one-qubit register
INITIALIZE R 1 // initial state is |0>
```

## 2. Register initialization

```text
INITIALIZE R 1
INITIALIZE Q 3
```

`INITIALIZE` creates a register in the all-zero state. The register must contain
at least one qubit.

The lab handout also uses `INITIALIZER`. It is accepted as an alias:

```text
INITIALIZER R 2
```

A computational basis state can be selected at initialization:

```text
INITIALIZE R 2 STATE 10
```

The state string must contain exactly one bit per qubit. Only basis states are
accepted here; arbitrary superposition vectors are not part of the assembly
syntax.

## 3. Gates

| Gate | Description |
|---|---|
| `H` | Hadamard |
| `X` | Pauli-X |
| `Y` | Pauli-Y |
| `Z` | Pauli-Z |
| `I` | One-qubit identity |
| `I2` | Alias for the one-qubit identity |
| `CNOT` | Two-qubit controlled-NOT |
| `R(angle)` | Phase shift; angle is a number in radians |

The phase gate is:

$$
R(\\theta)=
\\begin{bmatrix}
1 & 0 \\
0 & e^{i\\theta}
\\end{bmatrix}
$$

Example:

```text
INITIALIZE R 1
APPLY H R
APPLY R(1.5707963) R
MEASURE R RES
```

`R(angle)` accepts numeric radians. Symbolic expressions such as `PI/2` are
not supported.

## 4. Building operators

### Tensor product

```text
U TENSOR H H
```

Builds `U = H ⊗ H`, a two-qubit operator.

### Concatenation

```text
U CONCAT U1 U2
```

Combines two operators. `U1` runs first, followed by `U2`.

### Inverse

```text
U INVERSE H
```

Creates the conjugate transpose (adjoint) of the source operator.

## 5. Applying an operator

```text
INITIALIZE R 1
APPLY H R
```

`APPLY operator register_or_selection` applies an operator to all qubits in
the named register or selection. The matrix size must match the number of
target qubits: one qubit requires 2×2, two qubits require 4×4, and so on.

For a single-qubit gate on one qubit of a larger register, select that qubit:

```text
INITIALIZE R 2
SELECT S R 0 1
APPLY X S
```

## 6. Selecting qubits

```text
INITIALIZE R 2
SELECT S R 0 1
```

`SELECT selection source offset count` creates a view of consecutive qubits.
Indices are zero-based. A selection refers to the original register, so
operations and measurements on it update the original register.

## 7. Controlled operations

```text
INITIALIZE R 2
CONTROL X R 0 1
```

Applies X to target qubit 1 only when control qubit 0 is `|1>`. The syntax is:

```text
CONTROL gate register_or_selection control_index target_index
```

The current implementation supports one control and one target qubit.

## 8. Probabilities

```text
PROBABILITIES R
```

Displays computational-basis probabilities without measuring or changing
the quantum state. The same instruction can be used with a selection.

## 9. Measurement

```text
MEASURE R RES
```

Measures all qubits in `R`, collapses the state, and stores the measured bits
in the classical result named `RES`.

A selection can be measured:

```text
SELECT S R 0 1
MEASURE S RES
```

Only the selected qubits are measured; the rest of the original register
remains in the corresponding collapsed state. A result name can be reused;
a later measurement overwrites its previous value.

Measurement output is printed as a bit string, for example:

```text
Res = 01
```

## 10. Classical conditions and loops

Conditions compare an existing measurement result with a bit list. Supported
operators are `==` and `!=`.

### IF / ELSE

```text
MEASURE R RES

IF RES == [1, 0]
    APPLY CNOT R
ELSE
    APPLY H R
ENDIF
```

The IF body runs when the condition is true. Otherwise, the optional ELSE
body runs.

### WHILE

```text
INITIALIZE R 1
MEASURE R RES

WHILE RES != [1]
    APPLY X R
    MEASURE R RES
ENDWHILE
```

The condition is checked before each iteration. The loop body should update
the result used by its condition. A safety limit of 1,000 iterations prevents
an endless loop.

Blocks can be nested. Each block marker must be on its own line. Inline
`THEN` syntax and braces are not supported.

## 11. Qubit ordering

Qubit index 0 is the left-most (most-significant) bit in a displayed basis
state. In `|10>`, qubit 0 is 1 and qubit 1 is 0.

## 12. Output format

The emulator prints the state after register initialization and after each
`APPLY` or `CONTROL` operation. Operator construction and selection are silent.
Measurement prints the classical result. Probabilities are shown only when
`PROBABILITIES` is explicitly requested.

Example:

```text
|R> = |00>
|R> = 0.5|00>+0.5|01>+0.5|10>+0.5|11>
Res = 01
```

The measured bit string is random when multiple outcomes have non-zero
probability.

## 13. Implementation limits

- This is a classical state-vector simulator, not a physical quantum computer.
- The current safety limit is 15 qubits. It is defined by `MAX_QUBITS` in
  `emulator/quantum_register.py` and can be changed if sufficient memory is
  available.
- A state vector contains `2^n` complex amplitudes, so memory use grows
  exponentially with the number of qubits.
- Assembly initialization supports computational basis states only.
- `R(angle)` accepts numeric radians, not symbolic expressions such as `PI/2`.
- `CONTROL` supports one control qubit and one target qubit.
- Conditions support equality and inequality against measurement-result lists.
- The validator checks many syntax and operand errors, while some matrix-size
  errors are detected when an operation executes.
