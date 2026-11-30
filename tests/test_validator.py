import pytest
from assembler.parser import parse_text
from assembler.validator import validate_program


def test_valid_program_passes_validation():
    instructions = parse_text("""
    INITIALIZE R 2
    U TENSOR H H
    APPLY U R
    MEASURE R RES
    """)
    validate_program(instructions)


def test_unknown_instruction_is_rejected():
    instructions = parse_text("MAGIC R")
    with pytest.raises(ValueError, match="unknown instruction"):
        validate_program(instructions)


def test_invalid_register_is_rejected():
    instructions = parse_text("APPLY H R")
    with pytest.raises(ValueError, match="unknown register"):
        validate_program(instructions)
