import re
from emulator.gates import get_gate


def get_all_instructions(instructions):
    for item in instructions:
        yield item

        if item.name in ("IF", "WHILE"):
            yield from get_all_instructions(item.body)

            if item.name == "IF":
                yield from get_all_instructions(item.else_body)


def validate_program(instructions):
    registers = {}
    operators = set()
    classical_results = set()

    for item in get_all_instructions(instructions):
        name = item.name
        args = item.arguments
        line = item.line_number

        def fail(message):
            raise ValueError(f"Line {line}: {message}")

        if name == "INITIALIZE":
            if len(args) not in (2, 4):
                fail("INITIALIZE syntax: INITIALIZE R 2 [STATE 10]")

            register, count = args[0], args[1]

            if not count.isdigit() or int(count) < 1:
                fail("the number of qubits must be positive")

            count = int(count)

            if register in registers:
                fail(f"register '{register}' already exists")

            if len(args) == 4:
                if args[2].upper() != "STATE":
                    fail("expected STATE")

                state = args[3]

                if len(state) != count or any(bit not in "01" for bit in state):
                    fail("invalid initial state")

            registers[register] = count

        elif name == "SELECT":
            if len(args) != 4:
                fail("SELECT syntax: SELECT S R offset count")

            selected, source, offset, count = args

            if source not in registers:
                fail(f"unknown register '{source}'")

            if not offset.isdigit() or not count.isdigit():
                fail("offset and count must be integers")

            offset, count = int(offset), int(count)

            if count < 1 or offset + count > registers[source]:
                fail("SELECT range is outside the register")

            if selected in registers:
                fail(f"register '{selected}' already exists")

            registers[selected] = count

        elif name == "TENSOR":
            if len(args) != 3:
                fail("TENSOR syntax: U TENSOR A B")

            operators.add(args[0])

            for gate in args[1:]:
                try:
                    get_gate(gate)
                except ValueError:
                    if gate not in operators:
                        fail(f"unknown operator '{gate}'")

        elif name == "CONCAT":
            if len(args) != 3:
                fail("CONCAT syntax: U CONCAT A B")

            operators.add(args[0])

        elif name == "INVERSE":
            if len(args) != 2:
                fail("INVERSE syntax: U INVERSE A")

            operators.add(args[0])

        elif name == "APPLY":
            if len(args) != 2:
                fail("APPLY syntax: APPLY operator register")

            operator, register = args

            if register not in registers:
                fail(f"unknown register '{register}'")

            try:
                get_gate(operator)
            except ValueError:
                if operator not in operators:
                    fail(f"unknown operator '{operator}'")

        elif name == "CONTROL":
            if len(args) != 4:
                fail("CONTROL syntax: CONTROL gate register control target")

            gate, register, control, target = args

            if register not in registers:
                fail(f"unknown register '{register}'")

            try:
                matrix = get_gate(gate)
            except ValueError:
                fail(f"unknown gate '{gate}'")

            if matrix.shape != (2, 2):
                fail("CONTROL requires a single-qubit gate")

            if not control.isdigit() or not target.isdigit():
                fail("qubit indices must be integers")

            control, target = int(control), int(target)

            if control >= registers[register] or target >= registers[register]:
                fail("qubit index is out of range")

            if control == target:
                fail("control and target must be different")

        elif name == "PROBABILITIES":
            if len(args) != 1:
                fail("PROBABILITIES syntax: PROBABILITIES register")

            if args[0] not in registers:
                fail(f"unknown register '{args[0]}'")

        elif name == "MEASURE":
            if len(args) != 2:
                fail("MEASURE syntax: MEASURE register result_name")

            register, result = args

            if register not in registers:
                fail(f"unknown register '{register}'")

            # Reusing a result name is allowed.
            classical_results.add(result)
        # ? validate while and if
        elif name in ("IF", "WHILE"):
            if len(args) != 1:
                fail(f"{name} requires one condition")

            match = re.fullmatch(r"(\w+)\s*(==|!=)\s*\[([01,\s]*)\]", args[0])

            if not match:
                fail("invalid condition syntax")

            result_name = match.group(1)

            if result_name not in classical_results:
                fail(
                    f"measurement result '{result_name}' "
                    "must be created before the condition"
                )
        else:
            fail(f"unknown instruction '{name}'")
