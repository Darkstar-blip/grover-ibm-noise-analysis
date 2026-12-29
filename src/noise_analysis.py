import json
import math
from pathlib import Path
import matplotlib.pyplot as plt


def to_probs(counts: dict[str, int]) -> dict[str, float]:
    total = sum(counts.values())
    return {k: v / total for k, v in counts.items()}


def tvd(p: dict[str, float], q: dict[str, float]) -> float:
    keys = set(p) | set(q)
    return 0.5 * sum(abs(p.get(k, 0.0) - q.get(k, 0.0)) for k in keys)


def hellinger_fidelity(p: dict[str, float], q: dict[str, float]) -> float:
    keys = set(p) | set(q)
    return sum(math.sqrt(p.get(k, 0.0) * q.get(k, 0.0)) for k in keys) ** 2


def analyze(results_path: str = "results/counts.json"):
    with open(results_path) as f:
        data = json.load(f)

    target = data["meta"]["target"]
    n = data["meta"]["num_qubits"]
    bitstrings = [format(i, f"0{n}b") for i in range(2**n)]

    for exp_name in ("ghz", "grover"):
        print(f"\n=== {exp_name.upper()} Analysis ===")
        ideal_p = to_probs(data[exp_name]["ideal"])

        for label, counts in data[exp_name].items():
            probs = to_probs(counts)
            dist = tvd(ideal_p, probs)
            fid = hellinger_fidelity(ideal_p, probs)
            if exp_name == "grover":
                print(
                    f"{label:<12} | P({target}) = {probs.get(target, 0):.4f} "
                    f"| TVD = {dist:.4f} | Fidelity = {fid:.4f}"
                )
            else:
                ghz_prob = probs.get("0" * n, 0.0) + probs.get("1" * n, 0.0)
                print(
                    f"{label:<12} | P(0^n)+P(1^n) = {ghz_prob:.4f} "
                    f"| TVD = {dist:.4f} | Fidelity = {fid:.4f}"
                )

    # Plot Grover distribution comparison
    fig, ax = plt.subplots(figsize=(9, 4.5))
    modes = list(data["grover"].keys())
    width = 0.8 / len(modes)
    x = list(range(len(bitstrings)))

    for idx, mode in enumerate(modes):
        probs = to_probs(data["grover"][mode])
        vals = [probs.get(b, 0.0) for b in bitstrings]
        offset = [xi + (idx - (len(modes) - 1) / 2) * width for xi in x]
        ax.bar(offset, vals, width=width, label=mode)

    ax.set_xticks(x)
    ax.set_xticklabels(bitstrings)
    ax.set_ylabel("Probability")
    ax.set_title(f"Grover's Search ({n} qubits, target='{target}') — Noise Comparison")
    ax.legend()
    plt.tight_layout()
    plt.savefig("results/grover_noise_comparison.png", dpi=150)
    print("\nSaved plot to results/grover_noise_comparison.png")


if __name__ == "__main__":
    analyze()
