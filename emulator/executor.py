import numpy as np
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
        self.rng = np.random.default_rng(seed)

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
            if parent_name not in self.registers:
                raise ValueError(f"Source register '{parent_name}' no longer exists.")
            return self.registers[parent_name], target_qubits

        raise ValueError(f"Unknown register '{name}'")

    def run(self, instructions):
        for item in instructions:
            name = item.name
            args = item.arguments

            if name == "INITIALIZE":
                register_name, count = args
                self.registers[register_name] = QuantumRegister(
                    register_name, int(count)
                )
                print(f"Initialized {register_name} with {count} qubit(s).")

            elif name == "SELECT":
                selected, source, offset, count = args
                parent, source_targets = self.get_register_and_targets(source)
                offset, count = int(offset), int(count)

                if offset < 0 or offset + count > len(source_targets):
                    raise ValueError(f"SELECT range is outside register '{source}'.")

                # Store the original register name and the selected qubit indexes.
                if source in self.registers:
                    parent_name = source
                else:
                    parent_name = self.selections[source][0]

                self.selections[selected] = (
                    parent_name,
                    source_targets[offset : offset + count],
                )
                print(f"Selected {count} qubit(s) from {source} " f"into {selected}.")

            elif name == "TENSOR":
                target, first, second = args
                self.operators[target] = tensor_product(
                    self.get_operator(first), self.get_operator(second)
                )
                print(f"Created operator {target} using TENSOR.")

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

            elif name == "MEASURE":
                register_name, result_name = args
                register, targets = self.get_register_and_targets(register_name)
                result = measure_register(register, targets, self.rng)
                self.results[result_name] = result
                print(f"Measurement {result_name} = {result}")
                register.display()

        print("\nExecution finished.")
        if self.results:
            print("Measurement results:")
            for name, result in self.results.items():
                print(f"  {name} = {result}")
