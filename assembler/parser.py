import re
from pathlib import Path
from assembler.instructions import Instruction
from assembler.lexer import tokenize_line


def parse_simple(line, line_number):
    tokens = tokenize_line(line)

    if not tokens:
        return None

    if len(tokens) >= 2 and tokens[1].upper() in {
        "TENSOR",
        "CONCAT",
        "INVERSE",
        "CONTROLLED",
    }:
        name = tokens[1].upper()
        arguments = [tokens[0]] + tokens[2:]
    else:
        name = tokens[0].upper()
        arguments = tokens[1:]

    return Instruction(name, arguments, line_number)


def parse_block(lines, index=0, stop_words=None):
    instructions = []
    stop_words = stop_words or set()
    stack = []

    while index < len(lines):
        line_number = index + 1
        line = lines[index].split("//", 1)[0].strip()
        index += 1

        if not line or line.startswith("#"):
            continue

        first_word = line.split()[0].upper()

        if first_word in stop_words:
            return instructions, index, first_word

        if first_word in ("IF", "WHILE"):
            match = re.fullmatch(r"(IF|WHILE)\s+(.+)", line, re.IGNORECASE)
            if not match:
                raise ValueError(f"Line {line_number}: invalid {first_word} syntax")

            name = match.group(1).upper()
            condition = match.group(2).strip()

            if condition.startswith("(") and condition.endswith(")"):
                condition = condition[1:-1].strip()

            instruction = Instruction(
                name=name, arguments=[condition], line_number=line_number
            )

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

        if first_word in ("ELSE", "ENDIF", "ENDWHILE"):
            raise ValueError(f"Line {line_number}: unexpected {first_word}")

        # Keep your existing operator-definition handling here.
        tokens = tokenize_line(line)

        if len(tokens) >= 2 and tokens[1].upper() in {"TENSOR", "CONCAT", "INVERSE"}:
            instruction_name = tokens[1].upper()
            arguments = [tokens[0]] + tokens[2:]
        else:
            instruction_name = tokens[0].upper()
            arguments = tokens[1:]

        instructions.append(
            Instruction(
                name=instruction_name, arguments=arguments, line_number=line_number
            )
        )

    return instructions, index, None


def parse_text(source):
    lines = source.splitlines()
    instructions, index, ending = parse_block(lines)

    return instructions


def parse_file(filename):
    source = Path(filename).read_text(encoding="utf-8")
    return parse_text(source)
