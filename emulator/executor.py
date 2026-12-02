import re

import numpy as np

from emulator.gates import get_gate
from emulator.measurement import measure_register
from emulator.operations import concatenate, inverse, tensor_product
from emulator.quantum_register import QuantumRegister

MAX_WHILE_ITERATIONS = 1000


class Executor:
    def __init__(self, seed=None):
        self.registers = {}
        self.selections = {}
        self.operators = {}
        self.results = {}
        self.rng = np.random.default_rng(seed)

    # ---------------------------------------------------------
    # Lookup helpers
    # ---------------------------------------------------------

    def get_operator(self, name):
        if name in self.operators:
            return self.operators[name]

        return get_gate(name)

    def get_register_and_targets(self, name):
        if name in self.registers:
            register = self.registers[name]
            return register, list(range(register.qubit_count))

        if name in self.selections:
            register_name, targets = self.selections[name]
            return self.registers[register_name], targets

        raise ValueError(f"Unknown register or selection '{name}'")

    # ---------------------------------------------------------
    # Output helpers
    # ---------------------------------------------------------

    def show_state(self, register):
        """Print the non-zero amplitudes using Dirac notation."""
        terms = []

        for index, amplitude in enumerate(register.state):
            if abs(amplitude) < 1e-10:
                continue

            bits = format(index, f"0{register.qubit_count}b")

            if abs(amplitude.imag) < 1e-10:
                value = amplitude.real

                if np.isclose(value, 1):
                    coefficient = ""
                elif np.isclose(value, -1):
                    coefficient = "-"
                else:
                    coefficient = f"{value:.4g}"
            else:
                coefficient = f"({amplitude.real:.4g}{amplitude.imag:+.4g}j)"

            term = f"{coefficient}|{bits}>"

            if terms and not coefficient.startswith("-"):
                terms.append("+" + term)
            else:
                terms.append(term)

        state_text = "".join(terms) if terms else "0"
        print(f"|{register.name}> = {state_text}")

    def show_probabilities(self, register, targets):
        """Print probabilities for a register or selected qubits."""
        probabilities = {}

        for index, probability in enumerate(register.probabilities()):
            bits = format(index, f"0{register.qubit_count}b")
            selected_bits = "".join(bits[qubit] for qubit in targets)
            probabilities[selected_bits] = (
                probabilities.get(selected_bits, 0.0) + probability
            )

        print("Probabilities:")
        for bits, probability in sorted(probabilities.items()):
            print(f"  {bits}: {probability:.4f} ({probability * 100:.2f}%)")

    # ---------------------------------------------------------
    # Classical condition handling
    # ---------------------------------------------------------

    def check_condition(self, condition):
        match = re.fullmatch(r"(\w+)\s*(==|!=)\s*\[([01,\s]*)\]", condition)

        if not match:
            raise ValueError(f"Invalid condition: {condition}")

        result_name, comparison, expected_text = match.groups()

        if result_name not in self.results:
            raise ValueError(f"Measurement result '{result_name}' does not exist")

        expected = [int(bit) for bit in expected_text if bit in "01"]
        actual = self.results[result_name]

        if comparison == "==":
            return actual == expected

        return actual != expected

    # ---------------------------------------------------------
    # Program execution
    # ---------------------------------------------------------

    def run(self, instructions):
        self._run_block(instructions)

    def _run_block(self, instructions):
        for instruction in instructions:
            name = instruction.name
            args = instruction.arguments

            if name == "INITIALIZE":
                self._initialize(args)

            elif name == "SELECT":
                self._select(args)

            elif name == "TENSOR":
                self._build_tensor(args)

            elif name == "CONCAT":
                self._build_concatenation(args)

            elif name == "INVERSE":
                self._build_inverse(args)

            elif name == "APPLY":
                self._apply_operator(args)

            elif name == "CONTROL":
                self._apply_controlled_gate(args)

            elif name == "PROBABILITIES":
                register, targets = self.get_register_and_targets(args[0])
                self.show_probabilities(register, targets)

            elif name == "MEASURE":
                self._measure(args)

            elif name == "IF":
                self._execute_if(instruction)

            elif name == "WHILE":
                self._execute_while(instruction)

            else:
                raise ValueError(f"Unknown instruction '{name}'")

    # ---------------------------------------------------------
    # Register and operator instructions
    # ---------------------------------------------------------

    def _initialize(self, args):
        register_name = args[0]
        qubit_count = int(args[1])
        initial_state = None

        if len(args) == 4:
            initial_state = [0] * (2**qubit_count)
            initial_state[int(args[3], 2)] = 1

        register = QuantumRegister(register_name, qubit_count, initial_state)
        self.registers[register_name] = register
        self.show_state(register)

    def _select(self, args):
        selected, source, offset, count = args
        register, source_targets = self.get_register_and_targets(source)

        offset = int(offset)
        count = int(count)

        if offset + count > len(source_targets):
            raise ValueError("SELECT range is outside the register")

        if source in self.registers:
            parent_name = source
        else:
            parent_name = self.selections[source][0]

        self.selections[selected] = (
            parent_name,
            source_targets[offset : offset + count],
        )

    def _build_tensor(self, args):
        target, first, second = args
        self.operators[target] = tensor_product(
            self.get_operator(first), self.get_operator(second)
        )

    def _build_concatenation(self, args):
        target, first, second = args
        self.operators[target] = concatenate(
            self.get_operator(first), self.get_operator(second)
        )

    def _build_inverse(self, args):
        target, source = args
        self.operators[target] = inverse(self.get_operator(source))

    def _apply_operator(self, args):
        operator_name, register_name = args
        register, targets = self.get_register_and_targets(register_name)

        register.apply(self.get_operator(operator_name), targets)
        self.show_state(register)

    def _apply_controlled_gate(self, args):
        gate_name, register_name, control, target = args
        register, targets = self.get_register_and_targets(register_name)

        control = int(control)
        target = int(target)

        register.controlled_apply(
            self.get_operator(gate_name), targets[control], targets[target]
        )
        self.show_state(register)

    # ---------------------------------------------------------
    # Measurement
    # ---------------------------------------------------------

    def _measure(self, args):
        register_name, result_name = args
        register, targets = self.get_register_and_targets(register_name)

        result = measure_register(register, targets, self.rng)
        self.results[result_name] = result

        result_text = "".join(str(bit) for bit in result)
        print(f"{result_name.capitalize()} = {result_text}")

    # ---------------------------------------------------------
    # IF / ELSE / WHILE
    # ---------------------------------------------------------

    def _execute_if(self, instruction):
        condition = instruction.arguments[0]

        if self.check_condition(condition):
            self._run_block(instruction.body)
        else:
            self._run_block(instruction.else_body)

    def _execute_while(self, instruction):
        condition = instruction.arguments[0]
        iterations = 0

        while self.check_condition(condition):
            if iterations >= 500:
                raise RuntimeError(f"WHILE loop exceeded 500 iterations")

            self._run_block(instruction.body)
            iterations += 1
