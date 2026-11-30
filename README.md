# Quantum-Project Assembler and Emulator

A student project that parses a small quantum assembly language and executes it using a state-vector emulator.

## Requirements
- Python 3.10+
- NumPy
- Pytest (for tests)


## Run an example
```bash
python main.py examples/superposition.qasm
python main.py examples/bell_state.qasm
python main.py examples/selected_measurement.qasm
```

## Run tests
```bash
python -m pytest -v  
```

Read `docs/assembly_language.md` for the language syntax and `docs/project_documentation.md` for the design overview.

This project implements quantum operations itself and does not use Qiskit, Cirq, or another quantum computing framework.
