# Project Documentation

## 1. Overview

This project is a small quantum assembler and state-vector emulator. A user
writes a program in a `.qasm` file. The assembler parses and validates the
instructions, and the emulator executes them using Python and NumPy.

The project implements its own quantum operations. It does not use Qiskit,
Cirq, or another quantum-computing framework.

## 2. Project structure

```text
Quantum-Project/
├── assembler/
│   ├── __init__.py
│   ├── lexer.py
│   ├── parser.py
│   ├── instructions.py
│   └── validator.py
├── emulator/
│   ├── __init__.py
│   ├── gates.py
│   ├── operations.py
│   ├── quantum_register.py
│   ├── measurement.py
│   └── executor.py
├── examples/
├── tests/
├── docs/
├── main.py
├── requirements.txt
└── README.md
```

## 3. How execution works

1. `main.py` receives the `.qasm` filename.
2. `assembler/lexer.py` splits each line into tokens.
3. `assembler/parser.py` converts lines into `Instruction` objects and builds
   nested instruction blocks for IF/ELSE/WHILE.
4. `assembler/validator.py` checks instruction syntax and many operands.
5. `emulator/executor.py` runs the instructions in order.
6. The emulator prints the state after initialization and gate application,
   then prints classical measurement results.

## 4. Quantum state representation

A register with `n` qubits is stored as a complex vector with `2^n` entries.
Each entry is the amplitude of one computational basis state.

For two qubits:

$$
|\\psi\\rangle =
\\begin{bmatrix}
a_{00} \\
a_{01} \\
a_{10} \\
a_{11}
\\end{bmatrix}
$$

The probability of measuring basis state `x` is:

$$
P(x)=|a_x|^2
$$

A normal register starts in `|00...0>`. The optional `STATE` initialization
selects a computational basis state such as `|10>`.

## 5. Gates and operations

`emulator/gates.py` contains the gate matrices.

`emulator/operations.py` implements:
- Tensor products.
- Operator concatenation.
- Matrix adjoint (inverse for unitary operators).
- Applying an operator to selected qubits.

`emulator/quantum_register.py` stores a register and applies gates. It also
implements a controlled single-qubit operation.

## 6. Measurement

`emulator/measurement.py` calculates outcome probabilities, samples one
outcome using NumPy's random generator, and collapses the state. Amplitudes
that do not match the measured bits are removed, and the remaining state is
normalized.

The executor stores measurement results as lists of classical bits. A result
name can be reused; a new measurement overwrites the old value.

## 7. Classical control flow

The parser stores IF and WHILE bodies as nested instruction lists.
The executor runs the selected IF branch or repeats a WHILE body while its
condition is true.

Conditions compare a measurement result with a bit list using `==` or `!=`.
A WHILE loop should measure again if it needs to update the result in its
condition. The executor stops a loop after 1,000 iterations.

## 8. Example programs

| File | Demonstration |
|---|---|
| `doctor_sample.qasm` | The doctor's requested input/output example |\n| `superposition.qasm` | Equal superposition over four two-qubit states |
| `bell_state.qasm` | Entanglement using H and controlled-X |
| `selected_measurement.qasm` | Measurement of a selected qubit |
| `one_qubit_phase.qasm` | One-qubit phase gate |
| `phase_gate.qasm` | Numeric phase angle |
| `if_else.qasm` | Conditional branch |
| `if_while.qasm` | Measurement-driven loop |

Measurements are probabilistic, so the result can differ between runs.

## 9. Output format

The emulator prints the state in Dirac notation after initialization and
after each APPLY or CONTROL operation. It prints a measurement result as a
binary string, for example `Res = 01`. Probabilities are printed only when
the program explicitly uses `PROBABILITIES`.

## 10. Installation and running

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run an example:

```bash
python main.py examples/superposition.qasm
```

Run tests:

```bash
python -m pytest -v
```

## 11. Limitations

- This is a classical state-vector emulator.
- The safety limit is 15 qubits by default. The state vector grows as `2^n`,
  so memory requirements increase exponentially.
- Custom initialization supports computational basis states only.
- Phase angles must be numeric radians.
- Controlled operations currently support one control and one target.
- Classical conditions support equality and inequality against measured bit
  lists.
- The validator does not perform complete path-sensitive analysis of every
  possible IF/ELSE execution path.
