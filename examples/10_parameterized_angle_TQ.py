"""
Native Parameterized Angle 2-Qubit Gates (ZZPhase)
==================================================
Source: https://docs.quantinuum.com/systems/trainings/helios/getting_started/parameterized_angle_2_qubit_gates.html

Inspired by the Quantinuum Helios getting-started notebook:
- Use native 2-qubit ZZPhase via `guppylang.std.qsystem.zz_phase`
- Specify angles with `pi` scaling and with `angle(...)` half-turn helper
- Run with Selene emulator and inspect shot counts
"""

from collections import Counter

from guppylang import guppy
from guppylang.emulator import EmulatorResult
from guppylang.std.angles import angle, pi
from guppylang.std.builtins import result
from guppylang.std.qsystem import zz_phase
from guppylang.std.quantum import h, measure, qubit


@guppy
def zzphase_with_pi() -> None:
    """Apply ZZPhase with an angle defined from pi."""
    q0 = qubit()
    q1 = qubit()
    h(q0)
    h(q1)
    theta = pi * -0.125
    zz_phase(q0, q1, theta)
    result("q0_pi", measure(q0))
    result("q1_pi", measure(q1))


@guppy
def zzphase_with_angle_helper() -> None:
    """Apply ZZPhase with angle(half_turns)."""
    q0 = qubit()
    q1 = qubit()
    h(q0)
    h(q1)
    theta = angle(-0.125)
    zz_phase(q0, q1, theta)
    result("q0_angle", measure(q0))
    result("q1_angle", measure(q1))


def get_counts(sim: EmulatorResult, tag0: str, tag1: str) -> Counter[str]:
    """Convert shot entries into bitstring counts for two measurement tags."""
    counts: Counter[str] = Counter()
    for shot in sim.results:
        bits = {}
        for key, value in shot.entries:
            bits[key] = int(value)
        bitstring = f"{bits[tag0]}{bits[tag1]}"
        counts[bitstring] += 1
    return counts


if __name__ == "__main__":
    zzphase_with_pi.check()
    zzphase_with_angle_helper.check()
    print("All type-checks passed.")

    print("\n=== ZZPhase using pi * -0.125 ===")
    sim_pi = (
        zzphase_with_pi.emulator(n_qubits=2)
        .with_seed(11)
        .with_shots(200)
        .run()
    )
    print(get_counts(sim_pi, "q0_pi", "q1_pi"))

    print("\n=== ZZPhase using angle(-0.125) ===")
    sim_angle = (
        zzphase_with_angle_helper.emulator(n_qubits=2)
        .with_seed(11)
        .with_shots(200)
        .run()
    )
    print(get_counts(sim_angle, "q0_angle", "q1_angle"))
