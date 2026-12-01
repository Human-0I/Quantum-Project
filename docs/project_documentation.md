# Project Documentation

## 1. Project overview

This project implements a small quantum assembly language and a state-vector
emulator. A user writes instructions in a `.qasm` text file. The assembler
parses and validates those instructions, and the emulator executes them using
complex vectors and matrices.

The project is implemented from scratch with Python and NumPy for numerical
operations. It does not depend on Qiskit, Cirq, or another quantum-computing
framework.

## 2. Project structure

```text
Quantum-Project/
├── assembler/
│   ├── lexer.py
│   ├── parser.py
│   ├── instructions.py
│   └── validator.py
├── emulator/
│   ├── gates.py
│   ├── operations.py
│   ├── quantum_register.py
│   ├── measurement.py
│   └── executor.py
├── examples/
│   ├── superposition.qasm
│   ├── bell_state.qasm
│   ├── selected_measurement.qasm
│   ├── Test.qasm
│   ├── custom_state.qasm
│   ├── phase_gate.qasm
│   └── if_while.qasm
├── tests/
├── docs/
├── main.py
├── requirements.txt
└── README.md
```

## 3. How a program runs

1. `main.py` reads the path of the requested `.qasm` file.
2. `assembler/lexer.py` splits assembly lines into tokens.
3. `assembler/parser.py` converts lines into `Instruction` objects. It also
   builds nested instruction blocks for `IF`, `ELSE`, and `WHILE`.
4. `assembler/validator.py` checks instruction names, argument counts, register
   names, selected ranges, measurement results, and other supported constraints.
5. `emulator/executor.py` executes the validated instructions.
6. The emulator prints probabilities before measurement and prints the final
   classical measurement results.

## 4. Quantum state representation

A register containing `n` qubits is represented by a complex NumPy vector with
`2^n` entries. Each entry is the amplitude of one computational basis state.

For a two-qubit register, the state vector order is:

$$
|\psi\rangle =
\begin{bmatrix}
a_{00} & a_{01} & a_{10} & a_{11}
\end{bmatrix}^{T}
$$
The probability of measuring a basis state is the squared magnitude of its
amplitude:

$$
P(x)=|a_x|^2
$$

The initial state of a normal register is `|00...0>`. The assembly language
also supports initializing a computational basis state, such as `STATE 10`.

## 5. Gate and operator implementation

`emulator/gates.py` defines the supported gate matrices. The phase gate is
constructed from a numeric angle in radians.

`emulator/operations.py` implements:

- Tensor products using `numpy.kron`.
- Operator concatenation, where the first operation runs before the second.
- The inverse (conjugate transpose) of an operator.
- Applying an operator to selected qubits while leaving the other qubits
  unchanged.

`emulator/quantum_register.py` stores the register state and applies operators.
It also implements controlled single-qubit operations.

## 6. Measurement

`emulator/measurement.py` calculates the probability of each possible measured
outcome, samples an outcome using NumPy's random number generator, and collapses
the state by removing amplitudes inconsistent with the measured bits. The
remaining state is normalized.

The executor stores each result as a list of classical bits. Reusing a result
name overwrites its previous value.

## 7. Classical control flow

The executor supports classical control flow based on stored measurement
results:

- `IF` executes its body when a comparison is true.
- `ELSE` executes the alternative body when the IF comparison is false.
- `WHILE` repeats its body while the comparison remains true.

The parser stores these bodies as nested instruction lists. The executor
recursively executes the selected list. Conditions currently support `==` and
`!=` comparisons against bit lists.

A WHILE body should normally measure again and update the result used by its
condition. A 1,000-iteration limit prevents an endless loop from running
indefinitely.

## 8. Included examples

| Example                       | What it demonstrates                                                  |
| ----------------------------- | --------------------------------------------------------------------- |
| `superposition.qasm`        | Applying Hadamard gates to create equal superposition                 |
| `bell_state.qasm`           | Creating a two-qubit Bell state using H and CNOT                      |
| `selected_measurement.qasm` | Measuring a selected qubit and then the full register                 |
| `Test.qasm`                 | Tensor operators, selection, measurement, and CNOT                    |
| `custom_state.qasm`         | Initializing a computational basis state and displaying probabilities |
| `phase_gate.qasm`           | Applying a numeric phase shift to a one-qubit superposition           |
| `if_while.qasm`             | Conditional execution and a measurement-driven loop                   |

Quantum measurement is probabilistic. Therefore, examples that measure a
superposition can produce different valid outcomes on different runs.

## 9. Running the project

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run an example:

```bash
python main.py examples/bell_state.qasm
```

Run all automated tests:

```bash
python -m pytest -v
```

## 10. Testing

The test suite covers parsing, validation, gate matrices, measurement,
register operations, custom basis-state initialization, probabilities,
controlled operations, selected qubit operations, and classical control flow.

The tests should be run from the project root so Python can import the
`assembler` and `emulator` packages.

## 11. Limitations and possible future improvements

- The simulator stores the full state vector, so the memory requirement grows
  exponentially with the number of qubits.
- Custom initialization is limited to computational basis states.
- The phase gate accepts numeric angles only.
- Controlled operations currently support one control qubit and one target.
- IF/WHILE conditions support equality and inequality against measured bit
  lists; general arithmetic and boolean expressions are not implemented.
- WHILE loops have a fixed 1,000-iteration safety limit.
- The validator does not yet perform complete path-sensitive analysis of
  classical results across every possible branch. Some matrix-dimension errors
  are detected at execution time rather than validation time.

## 12. Conclusion

The project combines a simple assembly language with a matrix-based
state-vector emulator. It demonstrates register initialization, gate
construction and application, selected-qubit operations, measurement,
controlled operations, and classical branching based on measurement results.
