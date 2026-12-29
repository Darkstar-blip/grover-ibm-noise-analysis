# Grover's Search & Entangled States on IBM Quantum Hardware

A reproducible Qiskit benchmark that builds **Bell/GHZ entangled states** and **$n$-qubit Grover's search circuits**, then compares execution across:
1. **Ideal AerSimulator** (noiseless baseline)
2. **Backend-Matched Noise Model** (`NoiseModel.from_backend(backend)`)
3. **Real IBM Quantum Hardware** via `SamplerV2` (unmitigated vs. error-mitigated)

## Project Structure

```text
grover-ibm-noise-analysis/
├── README.md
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
