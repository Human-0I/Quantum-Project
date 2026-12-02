# Quantum Computer Assembler and Emulator

A small quantum assembly language and state-vector emulator written in Python.
NumPy is used for matrix and vector calculations. The project does not use
Qiskit, Cirq, or another quantum-computing framework.

## 1. Install

From the project folder:

```bash
python -m pip install -r requirements.txt
```

## 2. Run a program

```bash
python main.py examples/doctor_sample.qasm
python main.py examples/superposition.qasm
```

The emulator prints the register state after initialization and after each
`APPLY` or `CONTROL` operation. Measurement prints the classical result.

Example output (the final result is random):

```text
|R> = |00>
|R> = 0.5|00>+0.5|01>+0.5|10>+0.5|11>
Res = 01
```

## 3. Main instructions

| Instruction | Purpose |
|---|---|
| `INITIALIZE R 2` | Create a register in `|00>` |
| `INITIALIZER R 2` | Alias accepted in the lab sample |
| `U TENSOR H H` | Build a two-qubit operator |
| `APPLY U R` | Apply an operator |
| `SELECT S R 0 1` | Select qubits from a register |
| `CONTROL X R 0 1` | Apply X to qubit 1 when qubit 0 is 1 |
| `PROBABILITIES R` | Display probabilities without measuring |
| `MEASURE R RES` | Measure and store the result |
| `IF ... / ELSE / ENDIF` | Conditional execution |
| `WHILE ... / ENDWHILE` | Repeat while a condition is true |

See [docs/assembly_language.md](docs/assembly_language.md) for the complete
syntax and [docs/project_documentation.md](docs/project_documentation.md) for
the project design.

## 4. Examples

```bash
python main.py examples/doctor_sample.qasm
python main.py examples/superposition.qasm
python main.py examples/bell_state.qasm
python main.py examples/selected_measurement.qasm
python main.py examples/one_qubit_phase.qasm
python main.py examples/if_else.qasm
python main.py examples/if_while.qasm
```

Quantum measurements are probabilistic, so output results can differ between
runs.

## 5. Tests

Run from the project root:

```bash
python -m pytest -v
```

## 6. Qubit limit

The state-vector emulator has a configurable safety limit of 15 qubits in
`emulator/quantum_register.py`. A state vector contains `2^n` complex values,
so memory use grows exponentially. Change `MAX_QUBITS` only if the computer
has enough available memory and the implementation can handle the extra work.
