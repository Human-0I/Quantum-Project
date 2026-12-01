from assembler.parser import parse_text
from assembler.validator import validate_program
from emulator.executor import Executor


def run_program(source, seed=3):
    instructions = parse_text(source)
    validate_program(instructions)
    computer = Executor(seed=seed)
    computer.run(instructions)
    return computer


def test_two_qubit_superposition_probabilities():
    computer = run_program("""
    INITIALIZE R 2
    U TENSOR H H
    APPLY U R
    """)
    probabilities = computer.registers["R"].probabilities()
    assert all(abs(value - 0.25) < 1e-9 for value in probabilities)


def test_bell_state_has_only_00_and_11():
    computer = run_program("""
    INITIALIZE R 2
    U TENSOR H I
    APPLY U R
    APPLY CNOT R
    """)
    probabilities = computer.registers["R"].probabilities()
    assert abs(probabilities[0] - 0.5) < 1e-9
    assert abs(probabilities[3] - 0.5) < 1e-9
    assert abs(probabilities[1]) < 1e-9
    assert abs(probabilities[2]) < 1e-9


def test_if_else_execution():
    computer = run_program("""
    INITIALIZE R 1
    MEASURE R RES

    IF RES == [0]
        APPLY X R
    ELSE
        APPLY Z R
    ENDIF
    """)

    result = computer.results["RES"]
    probabilities = computer.registers["R"].probabilities()

    if result == [0]:
        assert abs(probabilities[1] - 1.0) < 1e-9
    else:
        assert abs(probabilities[0] - 1.0) < 1e-9


def test_if_else_on_selected_qubit():
    computer = run_program("""
    INITIALIZE R 2
    MEASURE R RES
    SELECT S R 0 1

    IF RES == [0, 0]
        APPLY X S
    ELSE
        APPLY H S
    ENDIF
    """)

    assert computer.registers["R"].state.shape == (4,)


def test_while_execution():
    computer = run_program("""
    INITIALIZE R 1
    MEASURE R RES

    WHILE RES != [1]
        APPLY X R
        MEASURE R RES
    ENDWHILE
    """)

    assert computer.results["RES"] == [1]
