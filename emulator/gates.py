import math
import re
import numpy as np

SQRT2 = math.sqrt(2)

H = np.array([[1, 1], [1, -1]], dtype=complex) / SQRT2

X = np.array([[0, 1], [1, 0]], dtype=complex)

Y = np.array([[0, -1j], [1j, 0]], dtype=complex)

Z = np.array([[1, 0], [0, -1]], dtype=complex)

I = np.eye(2, dtype=complex)

CNOT = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]], dtype=complex)


def get_gate(name):
    key = name.upper()
    gates = {
        "H": H,
        "X": X,
        "Y": Y,
        "Z": Z,
        "I": I,
        "I2": I,
        "CNOT": CNOT,
    }

    if key in gates:
        return gates[key].copy()

    # ? R(0)
    match = re.fullmatch(r"R\(([^)]+)\)", key)
    if match:
        angle_text = match.group(1).upper().replace(" ", "")
        try:
            if "PI" in angle_text:
                phase_match = re.fullmatch(
                    r"([+-]?)PI(?:/(\d+(?:\.\d+)?))?", angle_text
                )
                if not phase_match:
                    raise ValueError
                sign = -1 if phase_match.group(1) == "-" else 1
                divisor = float(phase_match.group(2)) if phase_match.group(2) else 1.0
                if divisor == 0:
                    raise ValueError
                angle = sign * math.pi / divisor
            else:
                angle = float(angle_text)
        except ValueError:
            raise ValueError(f"Invalid phase angle in gate '{name}'")
        return np.array([[1, 0], [0, np.exp(1j * angle)]], dtype=complex)

    raise ValueError(f"Unknown gate '{name}'")
