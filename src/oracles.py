from qiskit import QuantumCircuit
from qiskit.circuit.library import DiagonalGate


def sat_oracle(num_vars: int = 3) -> QuantumCircuit:
    """
    Boolean SAT / Scheduling Oracle for 3 variables (x0, x1, x2).
    Marks all bitstrings |x2 x1 x0> satisfying:
        (x0 XOR x1) AND (x1 OR x2)
    Valid solutions: '010', '011', '101' (3 out of 8 states).
    """
    # 3 data qubits + 2 ancilla qubits (clause 1, clause 2)
    qc = QuantumCircuit(num_vars + 2, name="SAT_Oracle")
    x0, x1, x2 = 0, 1, 2
    c1, c2 = 3, 4

    # Clause 1: c1 = x0 XOR x1
    qc.cx(x0, c1)
    qc.cx(x1, c1)

    # Clause 2: c2 = x1 OR x2  (using De Morgan: NOT((NOT x1) AND (NOT x2)))
    qc.x([x1, x2])
    qc.ccx(x1, x2, c2)
    qc.x(c2)
    qc.x([x1, x2])

    # Flip phase if BOTH clauses are satisfied (c1 AND c2)
    qc.cz(c1, c2)

    # Uncompute ancillas back to |0>
    qc.x([x1, x2])
    qc.x(c2)
    qc.ccx(x1, x2, c2)
    qc.x([x1, x2])

    qc.cx(x1, c1)
    qc.cx(x0, c1)
    return qc


def threshold_rule_oracle(
    num_flags: int = 3,
    min_active: int = 2,
    required_bit: tuple[int, int] | None = (0, 1),
) -> QuantumCircuit:
    """
    Database / Rule Matching Oracle (e.g., portfolio flags or parameter sets).
    Marks states where:
      - At least `min_active` flags are 1 (Hamming weight >= min_active)
      - Optional: `required_bit = (qubit_index, value)` must hold (e.g. flag 0 == 1)
    For n=3, min_active=2, required_bit=(0, 1):
      Valid solutions: '011', '101', '111' (3 out of 8 states).
    """
    # Use a diagonal phase-oracle matrix computed directly from the rule
    import numpy as np

    dim = 2**num_flags
    diag = np.ones(dim, dtype=complex)
    for state in range(dim):
        bits = [(state >> i) & 1 for i in range(num_flags)]
        meets_weight = sum(bits) >= min_active
        meets_req = True if required_bit is None else (bits[required_bit[0]] == required_bit[1])
        if meets_weight and meets_req:
            diag[state] = -1.0

    qc = QuantumCircuit(num_flags, name="Rule_Oracle")
    qc.append(DiagonalGate(diag.tolist()), list(range(num_flags)))
    return qc


def build_constraint_grover(
    oracle: QuantumCircuit,
    num_data_qubits: int,
    iterations: int = 1,
) -> QuantumCircuit:
    """Wraps any constraint oracle (with or without ancillas) into Grover's search."""
    total_qubits = oracle.num_qubits
    qc = QuantumCircuit(total_qubits, num_data_qubits, name=f"Grover_{oracle.name}")

    # Uniform superposition over data qubits only
    qc.h(range(num_data_qubits))

    # Build diffuser on data qubits
    diff = QuantumCircuit(num_data_qubits, name="Diffuser")
    diff.h(range(num_data_qubits))
    diff.x(range(num_data_qubits))
    diff.h(num_data_qubits - 1)
    diff.mcx(list(range(num_data_qubits - 1)), num_data_qubits - 1)
    diff.h(num_data_qubits - 1)
    diff.x(range(num_data_qubits))
    diff.h(range(num_data_qubits))

    for _ in range(iterations):
        qc.compose(oracle, range(total_qubits), inplace=True)
        qc.compose(diff, range(num_data_qubits), inplace=True)

    qc.measure(range(num_data_qubits), range(num_data_qubits))
    return qc
