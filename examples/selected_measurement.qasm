# Put the first qubit into superposition, then measure only that qubit.
INITIALIZE R 2
U TENSOR H I
APPLY U R
SELECT S1 R 0 1
MEASURE S1 RES0
MEASURE R RES1
