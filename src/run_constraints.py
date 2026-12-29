import json
import math
from pathlib import Path
import matplotlib.pyplot as plt
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error

from oracles import sat_oracle, threshold_rule_oracle, build_constraint_grover


def make_simple_noise_model(p1: float = 0.01, p2: float = 0.04) -> NoiseModel:
    nm = NoiseModel()
    nm.add_all_qubit_quantum_error(depolarizing_error(p1, 1), ["h", "x", "rz", "sx"])
    nm.add_all_qubit_quantum_error(depolarizing_error(p2, 2), ["cx", "cz"])
    return nm


def to_probs(counts: dict[str, int]) -> dict[str, float]:
    total = sum(counts.values())
    return {k: v / total for k, v in counts.items()}


def tvd(p: dict[str, float], q: dict[str, float]) -> float:
    keys = set(p) | set(q)
    return 0.5 * sum(abs(p.get(k, 0.0) - q.get(k, 0.0)) for k in keys)


def run_all(shots: int = 4096):
    Path("results").mkdir(exist_ok=True)
    ideal_sim = AerSimulator()
    noisy_sim = AerSimulator(noise_model=make_simple_noise_model())

    experiments = {
        "sat": {
            "qc": build_constraint_grover(sat_oracle(3), num_data_qubits=3, iterations=1),
            "valid": {"010", "011", "101"},
            "title": "Boolean SAT: (x0 XOR x1) AND (x1 OR x2)",
        },
        "rule_match": {
            "qc": build_constraint_grover(
                threshold_rule_oracle(num_flags=3, min_active=2, required_bit=(0, 1)),
                num_data_qubits=3,
                iterations=1,
            ),
            "valid": {"011", "101", "111"},
            "title": "Rule Matching: sum(flags)>=2 AND flag0==1",
        },
    }

    summary = {}
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
    bitstrings = [format(i, "03b") for i in range(8)]
    x = list(range(8))

    for ax, (name, exp) in zip(axes, experiments.items()):
        ideal_c = ideal_sim.run(exp["qc"], shots=shots).result().get_counts()
        noisy_c = noisy_sim.run(exp["qc"], shots=shots).result().get_counts()
        p_ideal, p_noisy = to_probs(ideal_c), to_probs(noisy_c)

        ideal_ok = sum(p_ideal.get(b, 0.0) for b in exp["valid"])
        noisy_ok = sum(p_noisy.get(b, 0.0) for b in exp["valid"])
        dist = tvd(p_ideal, p_noisy)

        summary[name] = {
            "valid_solutions": sorted(exp["valid"]),
            "ideal_success": round(ideal_ok, 4),
            "noisy_success": round(noisy_ok, 4),
            "tvd": round(dist, 4),
        }
        print(f"=== {name.upper()} ===")
        print(f"Valid states : {sorted(exp['valid'])}")
        print(f"Ideal P(ok)  : {ideal_ok:.4f}")
        print(f"Noisy P(ok)  : {noisy_ok:.4f} | TVD = {dist:.4f}\n")

        ax.bar([i - 0.18 for i in x], [p_ideal.get(b, 0.0) for b in bitstrings], width=0.36, label="ideal")
        ax.bar([i + 0.18 for i in x], [p_noisy.get(b, 0.0) for b in bitstrings], width=0.36, label="noisy_sim")
        ax.set_xticks(x)
        ax.set_xticklabels(bitstrings)
        ax.set_title(exp["title"], fontsize=10)
        ax.set_ylabel("Probability")
        ax.legend()

    plt.tight_layout()
    plt.savefig("results/constraints_comparison.png", dpi=150)
    with open("results/constraints_summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    print("Saved results/constraints_comparison.png and results/constraints_summary.json")


if __name__ == "__main__":
    run_all()
