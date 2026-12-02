import re
from pathlib import Path

from assembler.instructions import Instruction
from assembler.lexer import tokenize_line

OPERATOR_COMMANDS = {"TENSOR", "CONCAT", "INVERSE"}


def parse_simple(line, line_number):
    """Convert one ordinary assembly line into an Instruction."""
    tokens = tokenize_line(line)

    if not tokens:
        return None

    if len(tokens) >= 2 and tokens[1].upper() in OPERATOR_COMMANDS:
        name = tokens[1].upper()
        arguments = [tokens[0]] + tokens[2:]
    else:
        name = tokens[0].upper()
        arguments = tokens[1:]

    # Accept the spelling used in the lab sample as an alias.
    if name == "INITIALIZER":
        name = "INITIALIZE"

    return Instruction(name, arguments, line_number)


def parse_block(lines, index=0, stop_words=None):
    """Parse instructions until a matching block-ending keyword is found."""
    instructions = []
    stop_words = stop_words or set()

    while index < len(lines):
        line_number = index + 1
        line = lines[index].split("//", 1)[0].strip()
        index += 1

        if not line or line.startswith("#"):
            continue

        first_word = line.split()[0].upper()

        if first_word in stop_words:
            return instructions, index, first_word

        if first_word in {"ELSE", "ENDIF", "ENDWHILE"}:
            raise ValueError(f"Line {line_number}: unexpected {first_word}")

        if first_word in {"IF", "WHILE"}:
            match = re.fullmatch(r"(IF|WHILE)\s+(.+)", line, re.IGNORECASE)
            if not match:
                raise ValueError(f"Line {line_number}: invalid {first_word} syntax")

            name = match.group(1).upper()
            condition = match.group(2).strip()

            if condition.startswith("(") and condition.endswith(")"):
                condition = condition[1:-1].strip()

            instruction = Instruction(name, [condition], line_number)
            instructions.append(instruction)

            if name == "IF":
                body, index, ending = parse_block(lines, index, {"ELSE", "ENDIF"})
                instruction.body = body

                if ending == "ELSE":
                    else_body, index, ending = parse_block(lines, index, {"ENDIF"})
                    instruction.else_body = else_body

                if ending != "ENDIF":
                    raise ValueError(f"Line {line_number}: IF block is missing ENDIF")
            else:
                body, index, ending = parse_block(lines, index, {"ENDWHILE"})
                instruction.body = body

                if ending != "ENDWHILE":
                    raise ValueError(
                        f"Line {line_number}: WHILE block is missing ENDWHILE"
                    )

            continue

        instruction = parse_simple(line, line_number)
        if instruction is not None:
            instructions.append(instruction)

    return instructions, index, None


def parse_text(source):
    instructions, _, ending = parse_block(source.splitlines())

    if ending is not None:
        raise ValueError(f"Unexpected block ending: {ending}")

    return instructions


def parse_file(filename):
    source = Path(filename).read_text(encoding="utf-8")
    return parse_text(source)
