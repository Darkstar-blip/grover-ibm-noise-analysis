import math
from qiskit import QuantumCircuit


def build_entangled_state(num_qubits: int = 3) -> QuantumCircuit:
    """Builds a Bell state (n=2) or GHZ state (n>=3) with measurements."""
    qc = QuantumCircuit(num_qubits, num_qubits, name=f"GHZ_{num_qubits}")
    qc.h(0)
    for i in range(num_qubits - 1):
        qc.cx(i, i + 1)
    qc.measure(range(num_qubits), range(num_qubits))
    return qc


def grover_oracle(num_qubits: int, target_bitstring: str) -> QuantumCircuit:
    """Phase-flip oracle marking a single target bitstring (e.g., '101')."""
    if len(target_bitstring) != num_qubits:
        raise ValueError("Target bitstring length must match num_qubits.")

    oracle = QuantumCircuit(num_qubits, name=f"Oracle_{target_bitstring}")
    # Reverse bitstring to match Qiskit's little-endian qubit ordering (q0 = rightmost)
    rev_target = target_bitstring[::-1]

    for qubit, bit in enumerate(rev_target):
        if bit == "0":
            oracle.x(qubit)

    # Multi-controlled Z using H + MCX + H on the last qubit
    oracle.h(num_qubits - 1)
    oracle.mcx(list(range(num_qubits - 1)), num_qubits - 1)
    oracle.h(num_qubits - 1)

    for qubit, bit in enumerate(rev_target):
        if bit == "0":
            oracle.x(qubit)

    return oracle


def grover_diffuser(num_qubits: int) -> QuantumCircuit:
    """Inversion-about-the-mean diffusion operator."""
    diff = QuantumCircuit(num_qubits, name="Diffuser")
    diff.h(range(num_qubits))
    diff.x(range(num_qubits))

    diff.h(num_qubits - 1)
    diff.mcx(list(range(num_qubits - 1)), num_qubits - 1)
    diff.h(num_qubits - 1)

    diff.x(range(num_qubits))
    diff.h(range(num_qubits))
    return diff


def build_grover_circuit(
    num_qubits: int,
    target_bitstring: str,
    iterations: int | None = None,
) -> QuantumCircuit:
    """Builds the full Grover's search circuit with optimal iteration count."""
    if iterations is None:
        N = 2**num_qubits
        iterations = max(1, math.floor((math.pi / 4) * math.sqrt(N)))

    qc = QuantumCircuit(num_qubits, num_qubits, name=f"Grover_{target_bitstring}")
    qc.h(range(num_qubits))

    oracle = grover_oracle(num_qubits, target_bitstring)
    diffuser = grover_diffuser(num_qubits)

    for _ in range(iterations):
        qc.compose(oracle, inplace=True)
        qc.compose(diffuser, inplace=True)

    qc.measure(range(num_qubits), range(num_qubits))
    return qc
