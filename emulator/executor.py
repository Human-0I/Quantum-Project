import re
from emulator.gates import get_gate
from emulator.quantum_register import QuantumRegister
from emulator.operations import tensor_product, concatenate, inverse
from emulator.measurement import measure_register


class Executor:
    def __init__(self, seed=None):
        self.registers = {}
        self.selections = {}
        self.operators = {}
        self.results = {}
        self.rng = __import__("numpy").random.default_rng(seed)

    def get_operator(self, name):
        if name in self.operators:
            return self.operators[name]
        return get_gate(name)

    def get_register_and_targets(self, name):
        if name in self.registers:
            register = self.registers[name]
            return register, list(range(register.qubit_count))

        if name in self.selections:
            parent_name, target_qubits = self.selections[name]
            return self.registers[parent_name], target_qubits

        raise ValueError(f"Unknown register '{name}'")

    def show_probabilities(self, register, targets):
        probabilities = {}

        for index, probability in enumerate(register.probabilities()):
            bits = format(index, f"0{register.qubit_count}b")
            selected_bits = "".join(bits[q] for q in targets)

            if selected_bits not in probabilities:
                probabilities[selected_bits] = 0

            probabilities[selected_bits] += probability

        print("\nMeasurement probabilities:")

        for bits, probability in sorted(probabilities.items()):
            print(f"  {bits}: {probability:.4f} " f"({probability * 100:.2f}%)")

    def check_condition(self, condition):
        match = re.fullmatch(r"(\w+)\s*(==|!=)\s*\[([01,\s]*)\]", condition)

        if not match:
            raise ValueError(f"Invalid condition: {condition}")

        result_name, operator, expected_text = match.groups()

        if result_name not in self.results:
            raise ValueError(f"Measurement result '{result_name}' does not exist")

        expected = [int(bit) for bit in expected_text if bit in "01"]

        actual = self.results[result_name]

        if operator == "==":
            return actual == expected

        return actual != expected

    def run(self, instructions):
        self._run_block(instructions)

        print("\nExecution finished.")
        if self.results:
            print("Measurement results:")
            for name, result in self.results.items():
                print(f"  {name} = {result}")

    def _run_block(self, instructions):

        for item in instructions:
            name = item.name
            args = item.arguments

            if name == "INITIALIZE":
                register_name = args[0]
                count = int(args[1])

                initial_state = None

                if len(args) == 4:
                    initial_state = [0] * (2**count)
                    initial_state[int(args[3], 2)] = 1

                self.registers[register_name] = QuantumRegister(
                    register_name, count, initial_state
                )

                print(f"Initialized {register_name} with {count} qubit(s).")

            elif name == "SELECT":
                selected, source, offset, count = args
                parent, source_targets = self.get_register_and_targets(source)

                offset, count = int(offset), int(count)

                if offset + count > len(source_targets):
                    raise ValueError("SELECT range is outside the register.")

                if source in self.registers:
                    parent_name = source
                else:
                    parent_name = self.selections[source][0]

                self.selections[selected] = (
                    parent_name,
                    source_targets[offset : offset + count],
                )

                print(f"Selected {count} qubit(s) into {selected}.")

            elif name == "TENSOR":
                target, first, second = args
                self.operators[target] = tensor_product(
                    self.get_operator(first), self.get_operator(second)
                )

                print(f"Created operator {target} using TENSOR {first} {second}.")

            elif name == "CONCAT":
                target, first, second = args
                self.operators[target] = concatenate(
                    self.get_operator(first), self.get_operator(second)
                )

                print(f"Created operator {target} using CONCAT.")

            elif name == "INVERSE":
                target, source = args
                self.operators[target] = inverse(self.get_operator(source))

                print(f"Created inverse operator {target}.")

            elif name == "APPLY":
                operator_name, register_name = args
                register, targets = self.get_register_and_targets(register_name)

                register.apply(self.get_operator(operator_name), targets)

                print(f"Applied {operator_name} to {register_name}.")

            elif name == "CONTROL":
                gate, register_name, control, target = args
                register, targets = self.get_register_and_targets(register_name)

                control = int(control)
                target = int(target)

                register.controlled_apply(
                    self.get_operator(gate), targets[control], targets[target]
                )

                print(f"Applied controlled-{gate} to {register_name}.")

            elif name == "PROBABILITIES":
                register, targets = self.get_register_and_targets(args[0])
                self.show_probabilities(register, targets)

            elif name == "MEASURE":
                register_name, result_name = args
                register, targets = self.get_register_and_targets(register_name)

                self.show_probabilities(register, targets)

                result = measure_register(register, targets, self.rng)

                # A result name can be reused.
                self.results[result_name] = result

                print(f"\nMeasurement {result_name} = {result}")

            # ? the part of while and if-then
            elif name == "IF":
                condition = args[0]

                if self.check_condition(condition):
                    self._run_block(item.body)
                else:
                    self._run_block(item.else_body)

            elif name == "WHILE":
                condition = args[0]
                iterations = 0

                while self.check_condition(condition):
                    self._run_block(item.body)

                    iterations += 1
                    if iterations >= 1000:
                        raise RuntimeError("WHILE loop exceeded 1000 iterations")
