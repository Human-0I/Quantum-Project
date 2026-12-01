# Quantum Assembly Language Reference

This document describes the instructions accepted by the parser in this project.
Each instruction is written on its own line. Keywords are case-insensitive.

## 1. Comments

A line beginning with `#` is a comment. Text after `//` is also treated as a
comment by the block parser.

```text
# This is a comment
INITIALIZE R 1 // create a one-qubit register
```

## 2. Register initialization

```text
INITIALIZE R 1
INITIALIZE Q 3
```

Creates a register with the given number of qubits. The initial state is the
all-zero computational basis state: `|0>` for one qubit, `|00>` for two qubits,
and so on.

The minimum register size is **one qubit**.

A computational basis state can also be selected at initialization:

```text
INITIALIZE R 2 STATE 10
```

The bit string must contain exactly as many bits as the register has qubits.
This feature initializes a basis state; it does not accept an arbitrary
superposition vector in assembly syntax.

## 3. Supported gates

| Gate | Description |
|---|---|
| `H` | Hadamard gate |
| `X` | Pauli-X gate |
| `Y` | Pauli-Y gate |
| `Z` | Pauli-Z gate |
| `I` | 2x2 identity gate |
| `I2` | Alias for the same 2x2 identity gate |
| `CNOT` | Two-qubit controlled-NOT gate |
| `R(angle)` | Phase-shift gate, with a numeric angle in radians |

The phase gate is:

$$
R(\theta)=
\begin{bmatrix}
1 & 0 \\
0 & e^{i\theta}
\end{bmatrix}
$$

Example:

```text
INITIALIZE R 1
APPLY H R
APPLY R(1.5707963) R
MEASURE R RES
```

`R(angle)` accepts a number that Python can convert to a floating-point value.
Angles are in radians. Expressions such as `PI/2` are not supported.

## 4. Building operators

### Tensor product

```text
U TENSOR H H
```

Builds `U = H ⊗ H`. The resulting matrix acts on two qubits.

### Concatenation

```text
U CONCAT U1 U2
```

Builds a combined operator. The first operator runs first, followed by the
second operator; internally the resulting matrix is `U2 @ U1`.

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

`APPLY operator register_or_selection` applies the operator to every qubit in
the named register or selection.

The matrix dimension must match the number of target qubits:
- One target qubit requires a 2x2 matrix.
- Two target qubits require a 4x4 matrix.
- In general, `k` target qubits require a `2^k` by `2^k` matrix.

For example, `APPLY X R` is valid when `R` contains one qubit. For a two-qubit
register, select one qubit first, or build a two-qubit operator such as
`X ⊗ I`.

## 6. Selecting qubits

```text
INITIALIZE R 2
SELECT S R 0 1
APPLY X S
```

`SELECT selection source offset count` creates a named view of consecutive
qubits in a register or an existing selection. Indices are zero-based.

The selection refers to the original register; applying a gate or measuring
the selection changes the corresponding qubits in that original register.

## 7. Controlled operations

```text
INITIALIZE R 2
CONTROL X R 0 1
```

Applies the X gate to target qubit 1 only when control qubit 0 is `|1>`.

A single-qubit gate can be controlled, for example:

```text
CONTROL H R 0 1
```

The syntax is `CONTROL gate register_or_selection control_index target_index`.
The control and target must be different valid qubit indices. The implementation
supports one control qubit and one target qubit.

## 8. Probabilities

```text
PROBABILITIES R
```

Displays the probabilities of the computational basis outcomes without
performing measurement or changing the state.

Probabilities can also be displayed for a selection:

```text
SELECT S R 0 1
PROBABILITIES S
```

## 9. Measurement

```text
MEASURE R RES
```

Measures all qubits in `R`, collapses the quantum state, and stores the
classical bit list in `RES`.

A selection can be measured instead:

```text
SELECT S R 0 1
MEASURE S RES
```

Only the selected qubits are measured. The rest of the original register
remains in the corresponding collapsed state.

A result name can be reused. A later measurement with the same name replaces
the previous result.

## 10. Classical conditions and loops

Conditions use a previously created measurement result and compare it with a
bit list. The supported comparison operators are `==` and `!=`.

### IF / ELSE

```text
MEASURE R RES

IF RES == [1, 0]
    APPLY CNOT R
ELSE
    APPLY H R
ENDIF
```

The `IF` body runs when the condition is true. Otherwise, the `ELSE` body runs.
The `ELSE` block is optional.

### WHILE

```text
INITIALIZE R 1
MEASURE R RES

WHILE RES != [1]
    APPLY X R
    MEASURE R RES
ENDWHILE
```

The condition is checked before every iteration. The body must update the
measurement result when the loop is expected to terminate. The executor stops
a loop that reaches 1,000 iterations and reports an error.

### Block syntax

- `IF condition` begins a conditional block.
- `ELSE` begins the alternative branch.
- `ENDIF` ends an IF block.
- `WHILE condition` begins a loop.
- `ENDWHILE` ends a WHILE block.

Blocks can be nested. The current syntax uses separate lines for block markers;
inline `THEN` syntax and braces are not supported.

## 11. Qubit ordering

Qubit index 0 is the left-most (most-significant) bit in a displayed basis
state. For example, in `|10>`, qubit 0 is `1` and qubit 1 is `0`.

This convention is used by selection, controlled operations, and measurement.

## 12. Current limitations

- This is a classical state-vector simulator, not a physical quantum computer.
- A state vector for `n` qubits has `2^n` complex amplitudes, so memory and
  computation grow exponentially with the qubit count.
- Assembly custom initialization supports computational basis states only.
- `R(angle)` accepts numeric radians, not symbolic expressions such as `PI/2`.
- `CONTROL` supports one control and one target qubit.
- Classical conditions support measurement-result lists with `==` and `!=`.
- The executor has a 1,000-iteration safety limit for each WHILE loop.
- Validation checks the structure and many operands, but some runtime properties,
  such as an operator matrix having the right dimension for a target selection,
  are checked when the operation is executed.
