# Quantum Computer Assembler and Emulator

A small quantum assembly language and state-vector emulator implemented in Python.
The project uses NumPy for matrix and vector calculations. It does not use Qiskit,
Cirq, or another quantum-computing framework.

## Requirements

- NumPy
- Pytest (only needed to run the tests)

## Run a program

Pass a `.qasm` file to `main.py`:

```bash
python main.py examples/superposition.qasm
```

Other examples:

```bash
python main.py examples/bell_state.qasm
python main.py examples/selected_measurement.qasm
python main.py examples/custom_state.qasm
python main.py examples/phase_gate.qasm
python main.py examples/if_while.qasm
```

The program is parsed, validated, and then executed. Measurement probabilities
are printed before measurement, and the measured classical results are printed
at the end.

## Run the tests

```bash
python -m pytest -v
```

## Documentation

- `docs/assembly_language.md` explains the assembly instructions and syntax.
- `docs/project_documentation.md` describes the design, execution flow, examples,
  and current limitations.

## Main features

- Configurable quantum registers, starting from one qubit.
- State-vector representation using complex NumPy arrays.
- Hadamard, Pauli-X/Y/Z, identity, CNOT, and numeric phase-shift gates.
- Tensor product, operator concatenation, and inverse operations.
- Selection and measurement of individual or multiple qubits.
- Measurement probabilities and state collapse.
- Controlled single-qubit operations.
- Classical `IF / ELSE / WHILE` control flow based on measurement results.
- Validation and error reporting for assembly programs.

The simulator is educational: it represents the complete state vector in
classical memory, so memory usage grows exponentially with the number of qubits.
