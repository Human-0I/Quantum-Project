---
title: Quantum Computer Assembler and Emulator
description: Full project guide - architecture, modules, and the complete input-to-output flow
tags:
  - quantum-computing
  - assembly
  - emulator
  - python
created: 2026-12-05
--- 

# Quantum Computer Assembler and Emulator — Project Guide

> [!abstract] What this document covers
> A full explanation of the project: what it does, how each module works, and the **complete flow of one program from the input file to the console output**, traced step by step through every stage of the pipeline. This file is written for Obsidian — Mermaid diagrams, callouts, and $\LaTeX$ math all render natively.

---

## 1. Project Overview

The project implements a **Quantum Computer Assembler and Emulator** based on Chapter 7 of *Quantum Computing for Computer Scientists*. It has two cooperating parts:

| Phase   | Component                            | Responsibility                                                                                                                           |
| ------- | ------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------- |
| Phase 1 | **Assembler** (`assembler/`) | Tokenizes, parses, and validates quantum assembly programs written in the project's own `.qasm` language                               |
| Phase 2 | **Emulator** (`emulator/`)   | Executes valid programs on a classical machine by simulating quantum state vectors, unitary matrix operations, and Born-rule measurement |

**Constraints honored by the implementation**

- Built **from scratch** in Python 3 — no Qiskit, Cirq, or any quantum framework.
- NumPy is used only for general matrix/vector arithmetic (explicitly allowed).
- Every quantum gate is constructed explicitly as a complex matrix inside `emulator/gates.py`.
- The register width is **configurable** (1–15 qubits), not fixed.

**How to run**

```bash
python3 main.py program.qasm
```

- Valid program → the emulator prints the state after every register-initializing or state-changing operation, then prints measurement results.
- Invalid program → the assembler prints `Error: Line N: <reason>` and exits with code 1 **without executing anything**.

---

## 2. Repository Structure

```text
Quantum-Project/
├── main.py                    # CLI entry point: parse → validate → execute
├── assembler/
│   ├── instructions.py        # Instruction dataclass (name, args, line, body, else_body)
│   ├── lexer.py               # tokenize_line(): shlex-based tokenizer, # comments
│   ├── parser.py              # line/block parsing, IF-ELSE / WHILE structures
│   └── validator.py           # static checks: operands, registers, operators, indices
├── emulator/
│   ├── gates.py               # H, X, Y, Z, I/I2, CNOT matrices + R(angle) builder
│   ├── operations.py          # tensor_product, concatenate, inverse, apply_operator_to_qubits
│   ├── quantum_register.py    # QuantumRegister: state vector, apply, controlled_apply
│   ├── measurement.py         # Born-rule sampling + state collapse
│   └── executor.py            # instruction interpreter, IF/ELSE/WHILE, console output
├── examples/                  # 8 ready-to-run .qasm programs
└── docs/                      # language reference + project documentation
```

---

## 13. Architecture

```mermaid
flowchart LR
    A[".qasm program file<br/>(input)"] --> B["assembler.lexer<br/>tokenize_line()"]
    B --> C["assembler.parser<br/>Instruction objects"]
    C --> D["assembler.validator<br/>validate_program()"]
    D -- "invalid" --> X["Error: Line N: reason<br/>exit code 1"]
    D -- "valid" --> E["emulator.executor<br/>Executor.run()"]
    E --> F["emulator.gates / operations<br/>matrix algebra"]
    E --> G["emulator.quantum_register<br/>state vectors"]
    E --> H["emulator.measurement<br/>Born rule + collapse"]
    E --> I["Console output<br/>(states + results)"]
```

The assembler is a classic **two-stage front end** (lexing + parsing, then semantic validation) and the emulator is a **tree-walking interpreter** that mutates quantum state held in NumPy arrays. The two halves meet in `main.py`:

```python
instructions = parse_file(args.program)   # Phase 1: source → Instruction tree
validate_program(instructions)            # Phase 1: static semantic checks
computer = Executor()                     # Phase 2: fresh machine state
computer.run(instructions)                # Phase 2: execute
```

---

## 4. The Full Flow: From Input to Output

This section traces one complete program through every stage. The program is the uniform-superposition example from the lab notes (it is `examples/superposition.qasm`, written with the `INITIALIZER` spelling accepted as an alias):

```text
INITIALIZER R 2
U TENSOR H H
APPLY U R
MEASURE R RES
```

### Step 0 — Invocation

`main.py` receives the file path, reads it as UTF-8 text, and calls `parse_file`.

### Step 1 — Lexing and parsing (`assembler`)

Each line goes through `tokenize_line()` (a `shlex` lexer with `#` as the commenter character and whitespace splitting), after which `parse_simple()` classifies it:

1. `//` trailing comments are stripped by the parser; blank lines and `#` lines are skipped.
2. If the **second** token is `TENSOR`, `CONCAT`, or `INVERSE`, the line is an operator construction: the second token becomes the instruction name and the first token becomes its first argument.
3. Otherwise the first token is the instruction name and everything after it are the arguments.
4. The spelling `INITIALIZER` is normalized to `INITIALIZE` (lab-handout alias).

| Line                | Tokens                | Instruction produced                |
| ------------------- | --------------------- | ----------------------------------- |
| `INITIALIZER R 2` | `INITIALIZER, R, 2` | `INITIALIZE ["R", "2"]` (line 1)  |
| `U TENSOR H H`    | `U, TENSOR, H, H`   | `TENSOR ["U", "H", "H"]` (line 2) |
| `APPLY U R`       | `APPLY, U, R`       | `APPLY ["U", "R"]` (line 3)       |
| `MEASURE R RES`   | `MEASURE, R, RES`   | `MEASURE ["R", "RES"]` (line 4)   |

`IF` and `WHILE` lines are parsed recursively into nested `body` / `else_body` lists, so the validator and executor can walk block-structured programs with the same code path.

### Step 2 — Static validation (`assembler/validator.py`)

`validate_program` walks every instruction (including block bodies) and simulates the *symbol table* a program builds up: which registers exist, which composite operators are defined, which measurement results exist. For this program:

- **Line 1** — `INITIALIZE R 2`: 2 operands, count is a positive integer, name `R` is new → registers = `{R: 2}`.
- **Line 2** — `TENSOR U H H`: 3 operands; both `H` factors resolve as built-in gates → operators = `{U}`.
- **Line 3** — `APPLY U R`: register `R` exists; `U` is not a gate but is a defined operator.
- **Line 4** — `MEASURE R RES`: register `R` exists → result `RES` registered.

Any failure raises `ValueError("Line N: message")`, which `main.py` prints as `Error: Line N: message` before exiting with code 1. The program is never half-executed.

### Step 3 — Execution (`emulator/executor.py`)

The executor keeps four dictionaries — `registers`, `selections`, `operators`, `results` — and interprets the instruction tree in order.

**Line 1 — `INITIALIZE R 2`**
Creates a `QuantumRegister` whose state is a NumPy complex vector of length $2^2 = 4$, initialized to the ground state:

$$
|00\rangle \;\widehat{=}\; [\,1,\;0,\;0,\;0\,]^T
$$

The state is printed. Amplitude 1 renders without a coefficient:

```text
|R> = |00>
```

**Line 2 — `U TENSOR H H`**
`tensor_product(H, H)` computes the Kronecker product $\text{kron}(H, H)$:

$$
U = H \otimes H = \frac{1}{2}
\begin{bmatrix} 1 & 1 & 1 & 1 \\ 1 & -1 & 1 & -1 \\ 1 & 1 & -1 & -1 \\ 1 & -1 & -1 & 1 \end{bmatrix}
$$

Stored in `operators["U"]`. This instruction is silent (no console output).

**Line 3 — `APPLY U R`**
The 4×4 operator is multiplied with the 4-amplitude state vector ($v_{next} = U \cdot v_{current}$). Because the state is $|00\rangle$, the result is the **first column of $U$**:

$$
[\,1,0,0,0\,]^T \;\longmapsto\; [\,\tfrac12,\;\tfrac12,\;\tfrac12,\;\tfrac12\,]^T
= \tfrac12|00\rangle + \tfrac12|01\rangle + \tfrac12|10\rangle + \tfrac12|11\rangle
$$

Printed with 4-significant-digit amplitudes:

```text
|R> = 0.5|00>+0.5|01>+0.5|10>+0.5|11>
```

> [!info] Subregister operations
> For a *selection* target, `apply_operator_to_qubits()` never builds the full padded matrix. It groups basis states by their non-target bits and applies the small $2^k \times 2^k$ operator to each group, with qubit 0 as the most-significant bit of the label.

**Line 4 — `MEASURE R RES`**
`measure_register()` performs a full projective measurement:

1. **Born-rule probabilities**: $p_k = |c_k|^2$ for every basis state — here $[\,0.25,\ 0.25,\ 0.25,\ 0.25\,]$.
2. **Sampling**: the pseudo-random generator (`numpy.random.default_rng`) picks one outcome; suppose it picks index 2, i.e. the bit string `10`.
3. **Collapse**: every amplitude inconsistent with `10` is zeroed, then the vector is renormalized: $[\,0,0,0.5,0.5\,] \to [\,0,0,1,0\,]$.
4. **Result storage**: `results["RES"] = [1, 0]`, printed with the result name capitalized:

```text
Res = 10
```

> [!warning] ⚠️ Measurement is random
> All four outcomes have probability 25%, so a different run prints `Res = 00`, `01`, `10`, or `11` with equal likelihood. The distribution, not the single sample, is the reproducible fact.

### Complete captured output

```text
|R> = |00>
|R> = 0.5|00>+0.5|01>+0.5|10>+0.5|11>
Res = 10
```

This matches the input/output sample format of the project specification (`|R> = |00>` → superposition line → `Res = ...`).

```mermaid
flowchart TD
    S0["state [1,0,0,0] = |00>"] -->|"U TENSOR H H<br/>(build 4x4 U)"| U["operators: U = H ⊗ H"]
    S0 -->|"APPLY U R"| S1["state [0.5,0.5,0.5,0.5]"]
    S1 -->|"p_k = |c_k|²"| P["p = [0.25, 0.25, 0.25, 0.25]"]
    P -->|"sample"| M["outcome '10'"]
    M -->|"zero + renormalize"| S2["state [0,0,1,0] = |10>"]
    S2 --> O["Res = 10"]
```

---

## 5. State Representation

- An $n$-qubit register is a 1-D NumPy array of $2^n$ `complex128` amplitudes (the state-vector representation of Section 7.4 of the textbook).
- **Qubit 0 is the most-significant bit**: in `|q0 q1 ... qn-1>`, index $k$ of the array corresponds to the binary label of $k$ read with qubit 0 first.
- Register creation always produces the ground state $|00...0\rangle$; `STATE` initialization places a single 1 at the binary index of the requested bit string.
- Amplitudes stay normalized ($\sum_k |c_k|^2 = 1$) by construction: every operator is unitary and every collapse is followed by renormalization.
- Memory grows exponentially — 15 qubits use $2^{15} = 32{,}768$ amplitudes (≈ 512 KB); 30 qubits would need ≈ 16 GB.

---

## 6. Instruction Set

| Instruction       | Syntax                               | Effect                                                                                                              |
| ----------------- | ------------------------------------ | ------------------------------------------------------------------------------------------------------------------- |
| `INITIALIZE`    | `INITIALIZE R n [STATE bits]`      | Allocate register of *n* qubits in $|0...0\rangle$ or the given basis state (`INITIALIZER` accepted as alias) |
| `SELECT`        | `SELECT S R offset count`          | Named view of *count* adjacent qubits; nestable; operations act on the parent register                            |
| `APPLY`         | `APPLY U R`                        | $v \mapsto U v$ on all qubits of register/selection; dimension must equal $2^k$                                 |
| `CONTROL`       | `CONTROL gate R c t`               | Apply a 1-qubit gate to target *t* only when control *c* is $|1\rangle$                                       |
| `TENSOR`        | `U TENSOR A B`                     | $U = A \otimes B$ (Kronecker product)                                                                             |
| `CONCAT`        | `U CONCAT A B`                     | $U = B \cdot A$ — **A runs first**, then B (per the lab definition $U = U_2 U_1$)                        |
| `INVERSE`       | `U INVERSE A`                      | $U = A^\dagger$ (conjugate transpose) — exact uncomputation                                                      |
| `MEASURE`       | `MEASURE R RES`                    | Born-rule sample, collapse, store classical bits in `RES`                                                         |
| `PROBABILITIES` | `PROBABILITIES R`                  | Print $|c_k|^2$ per basis state without collapsing                                                                |
| `IF / ELSE`     | `IF RES == [b, b] ... ENDIF`       | Branch on a stored result (`!=` also supported)                                                                   |
| `WHILE`         | `WHILE RES != [b, b] ... ENDWHILE` | Repeat-until-success loop; safety limit 500 iterations                                                             |

---

## 7. Built-in Gates

All gates are defined explicitly in `emulator/gates.py` and verified unitary ($U^\dagger U = I$).

$$
H = \frac{1}{\sqrt{2}}\begin{bmatrix} 1 & 1 \\ 1 & -1 \end{bmatrix}
\qquad
X = \begin{bmatrix} 0 & 1 \\ 1 & 0 \end{bmatrix}
\qquad
Y = \begin{bmatrix} 0 & -i \\ i & 0 \end{bmatrix}
\qquad
Z = \begin{bmatrix} 1 & 0 \\ 0 & -1 \end{bmatrix}
$$

$$
I_2 = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}
\qquad
R(\theta) = \begin{bmatrix} 1 & 0 \\ 0 & e^{i\theta} \end{bmatrix}
\qquad
\text{CNOT} = \begin{bmatrix} 1 & 0 & 0 & 0 \\ 0 & 1 & 0 & 0 \\ 0 & 0 & 0 & 1 \\ 0 & 0 & 1 & 0 \end{bmatrix}
$$

- `R(angle)` accepts a numeric angle in radians (e.g. `R(1.5)`); symbolic forms such as `PI/2` are rejected by design.
- `I2` is the 1-qubit identity used for tensor padding: `U TENSOR H I2` = "H on qubit 0, nothing on qubit 1".
- `CNOT` as a matrix treats qubit 0 as control and qubit 1 as target; `CONTROL X R c t` generalizes conditioned single-qubit gates to any control/target pair.

---

## 8. Measurement Mathematics

For a register (or selection) with amplitudes $c_k$ over basis labels $k$:

1. **Outcome distribution** — $p(\text{label } k) = |c_k|^2$ (Born rule). For a selection, probabilities of labels that share the same selected bits are summed.
2. **Sampling** — one outcome is drawn with `rng.choice` over the non-zero-probability outcomes.
3. **Collapse** — amplitudes of basis states inconsistent with the observed bits become 0; the remainder is renormalized to restore $\sum |c_k|^2 = 1$.
4. **Partial measurement** — measuring a selection collapses only the selected subspace; the unmeasured qubits keep the only values compatible with the observed bits. Measuring qubit 0 of $\tfrac{1}{\sqrt2}|00\rangle + \tfrac{1}{\sqrt2}|10\rangle$ yields `0` → $|00\rangle$ or `1` → $|10\rangle$, each with probability 0.5.

> [!tip] 💡 Interleaved measurement
> Unlike pure circuit models, `MEASURE` may appear anywhere in the program; later gates act on the collapsed state. This is exactly the QRAM execution model of the lab notes.

---

## 9. Classical Control Flow

Conditions compare a stored measurement result against a bit list:

```text
IF RES == [1, 0]      # true when the result equals bits 1,0
WHILE RES != [0, 0]   # loop until the result is 00
```

- `[10]` and `[1, 0]` are the same bit list.
- The result must exist **before** the condition is evaluated (`MEASURE R RES` first).
- Blocks may nest; every `IF` needs `ENDIF`, every `WHILE` needs `ENDWHILE`, each marker on its own line.
- A `WHILE` body that never changes its condition result is aborted after 500 iterations with `Error: WHILE loop exceeded 500 iterations`.

---

## 10. Error Handling

Validation happens **before** execution, so an invalid program never runs. Errors carry the line number of the offending instruction.

| Mistake                                | Message                                                                          |
| -------------------------------------- | -------------------------------------------------------------------------------- |
| Unknown instruction                    | `Error: Line 1: unknown instruction 'FOOBAR'`                                  |
| Non-positive / non-numeric qubit count | `Error: Line 1: the number of qubits must be positive`                         |
| Re-initializing a register             | `Error: Line 2: register 'R' already exists`                                   |
| Bad STATE string                       | `Error: Line 1: invalid initial state`                                         |
| SELECT window out of range             | `Error: Line 2: SELECT range is outside the register`                          |
| Unknown operator                       | `Error: Line 2: unknown operator 'FOO'`                                        |
| Dimension mismatch (runtime)           | `Error: Operator size does not match target qubits.`                           |
| Multi-qubit gate in CONTROL            | `Error: Line 2: CONTROL requires a single-qubit gate`                          |
| Equal control/target                   | `Error: Line 2: control and target must be different`                          |
| Qubit index out of range               | `Error: Line 2: qubit index is out of range`                                   |
| Condition before measurement           | `Error: Line 1: measurement result 'RES' must be created before the condition` |
| Missing block marker                   | `Error: Line 3: IF block is missing ENDIF`                                     |
| Runaway loop                           | `Error: WHILE loop exceeded 500 iterations`                                   |

---

## 11. Worked Examples (all outputs are real runs)

**Bell state** — `examples/bell_state.qasm`

```text
INITIALIZE R 2
U TENSOR H I
APPLY U R
APPLY CNOT R
MEASURE R RES
```

```text
|R> = |00>
|R> = 0.7071|00>+0.7071|10>
|R> = 0.7071|00>+0.7071|11>
Res = 00
```

Only `00`/`11` occur (50% each) — the signature of maximal entanglement.

**Repeat-until-success** — `examples/while.qasm`: measures 0.7071|00>+0.7071|10>, loops with an X flip on qubit 0 until the result is `00`.

**Branching** — `examples/if_while.qasm`: IF/ELSE selects X or H on the measured outcome, then a WHILE loop runs until `RES == [1, 0]`.

**Maximum width** — `examples/Test.qasm`: a 15-qubit register (`INITIALIZE R 15`) allocates instantly and measures all zeros.

> [!note] ✏️ Full walkthroughs
> The companion document *Quantum Assembly Examples and Execution Results* (Word) contains every example with its step-by-step math and captured output.

---

## 12. Implementation Limits

- 15-qubit safety limit (`MAX_QUBITS` in `emulator/quantum_register.py`); raise it only with sufficient RAM.
- `INITIALIZE` accepts computational basis states only — superpositions must be built with gates.
- `CONTROL` supports one control and one target qubit.
- `R(angle)` is numeric-radians only; conditions support `==`/`!=` against bit lists only.
- Inline `THEN` and `{ }` block forms of the slides are replaced by the block keywords `IF/ELSE/ENDIF` and `WHILE/ENDWHILE`.

---

## 13. Correctness Verification Summary

The submitted implementation passed a 45-check verification battery (script `verify_project.py`):

| Category                                                                                             | Checks | Result   |
| ---------------------------------------------------------------------------------------------------- | ------ | -------- |
| Error detection (invalid programs rejected with the right message)                                   | 25     | all pass |
| Deterministic math (SELECT targeting, CNOT, CONTROL, CONCAT order, INVERSE uncomputation, unitarity) | 13     | all pass |
| Statistical distributions (superposition 4 × 25%, Bell 00/11 × 50%, 500 shots)                    | 2      | all pass |
| Spec input/output sample match (`INITIALIZER R 2` program)                                         | 1      | pass     |
| Sub-register collapse consistency                                                                    | 4      | all pass |

Statistical evidence: superposition histogram over 500 shots gave ≈ 25% per state; Bell-state histogram gave only `(0,0): 519` and `(1,1): 481` — never 01 or 10.
