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


def parse_text(source):
    lines = []

    for number, line in enumerate(source.splitlines(), start=1):
        line = line.split("//", 1)[0]
        line = line.strip()

        if not line or line.startswith("#"):
            continue

        lines.append((number, line))

    def parse_block(index, stop_at_brace=False):
        instructions = []

        while index < len(lines):
            line_number, line = lines[index]

            if line == "}":
                if stop_at_brace:
                    return instructions, index + 1
                raise ValueError(f"Line {line_number}: unexpected '}}'")

            # WHILE (RES != [10]) {
            match = re.fullmatch(
                r"WHILE\s*\(\s*(\w+)\s*(==|!=)\s*(\[[01]*\])\s*\)\s*\{",
                line,
                re.IGNORECASE,
            )

            if match:
                result_name, operator, expected = match.groups()

                body, next_index = parse_block(index + 1, stop_at_brace=True)

                instructions.append(
                    Instruction(
                        "WHILE",
                        [result_name, operator, expected],
                        line_number,
                        body=body,
                    )
                )

                index = next_index
                continue

            # IF (RES == [10]) THEN APPLY CNOT R ELSE APPLY H R
            match = re.fullmatch(
                r"IF\s*\(\s*(\w+)\s*(==|!=)\s*(\[[01]*\])\s*\)"
                r"\s*THEN\s*(.*?)\s*ELSE\s*(.*)",
                line,
                re.IGNORECASE,
            )

            if match:
                result_name, operator, expected, then_text, else_text = match.groups()

                then_instruction = parse_simple(then_text, line_number)

                else_instruction = parse_simple(else_text, line_number)

                if then_instruction is None or else_instruction is None:
                    raise ValueError(f"Line {line_number}: invalid IF branches")

                instructions.append(
                    Instruction(
                        "IF",
                        [result_name, operator, expected],
                        line_number,
                        body=[then_instruction],
                        else_body=[else_instruction],
                    )
                )

                index += 1
                continue

            instruction = parse_simple(line, line_number)

            if instruction:
                instructions.append(instruction)

            index += 1

        if stop_at_brace:
            raise ValueError("WHILE block is missing closing '}'")

        return instructions, index

    instructions, _ = parse_block(0)
    return instructions


def parse_file(filename):
    source = Path(filename).read_text(encoding="utf-8")
    return parse_text(source)
