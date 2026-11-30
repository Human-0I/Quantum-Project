# Create an entangled Bell state (|00> + |11>) / sqrt(2).
INITIALIZE R 2
U TENSOR H I
APPLY U R
APPLY CNOT R
MEASURE R RES
