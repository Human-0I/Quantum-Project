# Create an equal superposition of four basis states.
INITIALIZE R 2
U TENSOR H H
APPLY U R
MEASURE R RES
