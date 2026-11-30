import argparse
from assembler.parser import parse_file
from assembler.validator import validate_program
from emulator.executor import Executor


def main():
    parser = argparse.ArgumentParser(description="A quantum assembly language emulator")
    parser.add_argument("program", help="Path to a .qasm program")
    args = parser.parse_args()

    try:
        instructions = parse_file(args.program)
        validate_program(instructions)
        computer = Executor()
        computer.run(instructions)
    except (ValueError, RuntimeError, OSError) as error:
        print(f"Error: {error}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
