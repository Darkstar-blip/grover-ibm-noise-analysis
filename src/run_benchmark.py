import json
import os
from pathlib import Path

from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler

from circuits import build_entangled_state, build_grover_circuit


def normalize_counts(counts: dict[str, int], shots: int) -> dict[str, float]:
    return {k: v / shots for k, v in counts.items()}


def run_experiment(
    num_qubits: int = 3,
    target: str = "101",
    shots: int = 4096,
    use_real_hardware: bool = False,
):
    Path("results").mkdir(exist_ok=True)
    ghz_qc = build_entangled_state(num_qubits)
    grover_qc = build_grover_circuit(num_qubits, target)

    # 1. Ideal Statevector/QASM Simulation
    ideal_sim = AerSimulator()
    ideal_ghz = ideal_sim.run(ghz_qc, shots=shots).result().get_counts()
    ideal_grover = ideal_sim.run(grover_qc, shots=shots).result().get_counts()

    results = {
        "meta": {"num_qubits": num_qubits, "target": target, "shots": shots},
        "ghz": {"ideal": ideal_ghz},
        "grover": {"ideal": ideal_grover},
    }

    # 2. IBM Quantum Hardware (or Hardware-Matched Noise Model)
    if use_real_hardware:
        service = QiskitRuntimeService()  # Uses saved IBM Cloud/Quantum credentials
        backend = service.least_busy(
            operational=True, simulator=False, min_num_qubits=num_qubits
        )
        print(f"Selected IBM Quantum backend: {backend.name}")

        pm = generate_preset_pass_manager(backend=backend, optimization_level=3)
        isa_ghz = pm.run(ghz_qc)
        isa_grover = pm.run(grover_qc)

        # Save transpiled circuit depth & 2-qubit gate count for noise analysis
        results["meta"]["backend"] = backend.name
        results["meta"]["transpiled_grover_depth"] = isa_grover.depth()
        results["meta"]["transpiled_grover_ops"] = dict(isa_grover.count_ops())

        # Local noise model cloned from the exact backend calibration
        noise_model = NoiseModel.from_backend(backend)
        noisy_sim = AerSimulator(noise_model=noise_model)
        results["ghz"]["noisy_sim"] = (
            noisy_sim.run(isa_ghz, shots=shots).result().get_counts()
        )
        results["grover"]["noisy_sim"] = (
            noisy_sim.run(isa_grover, shots=shots).result().get_counts()
        )

        # Real QPU execution via SamplerV2
        sampler = Sampler(mode=backend)
        job = sampler.run([isa_ghz, isa_grover], shots=shots)
        print(f"Submitted IBM Quantum job ID: {job.job_id()}")
        pub_results = job.result()

        results["ghz"]["hardware"] = pub_results[0].data.c.get_counts()
        results["grover"]["hardware"] = pub_results[1].data.c.get_counts()

    out_path = Path("results/counts.json")
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Saved results to {out_path}")


if __name__ == "__main__":
    run_experiment(
        num_qubits=3,
        target="101",
        shots=4096,
        use_real_hardware=bool(os.getenv("RUN_IBM_HARDWARE")),
    )
