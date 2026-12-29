# Grover's Search & Entangled States on IBM Quantum Hardware

A reproducible Qiskit benchmark that builds **Bell/GHZ entangled states** and **$n$-qubit Grover's search circuits**, then compares execution across:
1. **Ideal AerSimulator** (noiseless baseline)
2. **Backend-Matched Noise Model** (`NoiseModel.from_backend(backend)`)
3. **Real IBM Quantum Hardware** via `SamplerV2` (unmitigated vs. error-mitigated)

## Project Structure

```text
grover-ibm-noise-analysis/
├── README.md# Grover's Search for Combinatorial Optimization & Constraint Satisfaction

A reproducible Qiskit benchmark that applies **Grover's search algorithm** to real constraint-satisfaction problems—replacing hardcoded target bitstrings with reusable phase-flip constraint oracles—and compares execution across **ideal simulation**, **depolarizing noise models**, and **real IBM Quantum hardware**.

## Applications Included

1. **Boolean SAT / Puzzle Solver (`sat_oracle`)**
   Encodes logical constraints using ancilla qubits and uncomputation to mark all bitstrings satisfying:
   $$(x_0 \oplus x_1) \land (x_1 \lor x_2)$$
   *Valid solutions:* `010`, `011`, `101` (3 of 8 states)

2. **Database / Rule Matching (`threshold_rule_oracle`)**
   Searches binary configurations (e.g., parameter sets or portfolio flags) meeting a threshold condition:
   $$\sum \text{flags} \ge 2 \quad \text{AND} \quad \text{flag}_0 = 1$$
   *Valid solutions:* `011`, `101`, `111` (3 of 8 states)

## Project Structure

```text
grover-ibm-noise-analysis/
├── README.md
├── requirements.txt
├── src/
│   ├── oracles.py           # Boolean SAT & threshold rule-matching phase oracles
│   ├── run_constraints.py   # Runs SAT & rule-matching benchmarks (ideal vs. noisy)
│   ├── circuits.py          # GHZ state & single-target Grover baseline
│   ├── run_benchmark.py     # Ideal, backend noise model & real IBM QPU runner
│   └── noise_analysis.py    # TVD, Hellinger fidelity & comparison plots
└── results/                 # Saved JSON summaries and PNG comparison charts
```

## Quick Start

```bash
python -m venv .venv
.venv\Scripts\activate      # Windows (use `source .venv/bin/activate` on Linux/macOS)
pip install -r requirements.txt

# 1. Run Boolean SAT & Rule-Matching constraint benchmarks
python src/run_constraints.py

# 2. Run the GHZ + single-target Grover baseline
python src/run_benchmark.py
python src/noise_analysis.py
```

### Real IBM Quantum Hardware (Optional)
```bash
python -c "from qiskit_ibm_runtime import QiskitRuntimeService; QiskitRuntimeService.save_account(channel='ibm_quantum', token='YOUR_API_TOKEN')"
set RUN_IBM_HARDWARE=1      # Windows (use `export RUN_IBM_HARDWARE=1` on Linux/macOS)
python src/run_benchmark.py
```
├── requirements.txt
├── src/
│   ├── circuits.py          # GHZ state + parameterized Grover oracle/diffuser
│   ├── run_benchmark.py     # Ideal, noisy sim, and real IBM QPU runner
│   └── noise_analysis.py    # TVD, Hellinger fidelity, and comparison plots
└── results/                 # Output JSON counts and PNG charts
```

## Core Theory

### Grover's Algorithm
For $N = 2^n$ basis states and a single marked target state $|x^*\rangle$, the optimal number of oracle + diffuser iterations is:

$$k = \left\lfloor \frac{\pi}{4} \sqrt{N} \right\rfloor$$

### Noise Metrics
- **Total Variation Distance (TVD):** Measures statistical distance between the ideal distribution $P$ and measured distribution $Q$ ($0$ = identical, $1$ = disjoint):
  $$\text{TVD}(P, Q) = \frac{1}{2} \sum_{x} |P(x) - Q(x)|$$
- **Hellinger Fidelity:** Measures overlap between distributions ($1$ = perfect fidelity):
  $$F_H(P, Q) = \left(\sum_x \sqrt{P(x)Q(x)}\right)^2$$

## Quick Start

```bash
python -m venv .venv
.venv\Scripts\activate      # Windows (use `source .venv/bin/activate` on Linux/macOS)
pip install -r requirements.txt

# 1. Local ideal simulation
python src/run_benchmark.py
python src/noise_analysis.py

# 2. Save IBM Quantum token (one-time)
python -c "from qiskit_ibm_runtime import QiskitRuntimeService; QiskitRuntimeService.save_account(channel='ibm_quantum', token='YOUR_API_TOKEN')"

# 3. Run on real IBM QPU + noise model
set RUN_IBM_HARDWARE=1      # Windows (use `export RUN_IBM_HARDWARE=1` on Linux/macOS)
python src/run_benchmark.py
python src/noise_analysis.py
```
