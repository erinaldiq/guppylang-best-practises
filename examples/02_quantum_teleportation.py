"""
Quantum Teleportation
======================
Source: https://docs.quantinuum.com/guppy/getting_started.html

Demonstrates:
- The @owned annotation for consuming qubit parameters
- Mid-circuit measurement with classical feedforward (if/else on measurement)
- Ancilla qubit allocation and consumption within a function
- Running the Selene emulator
"""

from guppylang import guppy
from guppylang.std.builtins import owned, result
from guppylang.std.quantum import cx, h, measure, qubit, x, z


@guppy
def teleport(src: qubit @owned, tgt: qubit) -> None:
    """Teleports the quantum state from `src` onto `tgt`.

    The `src` qubit is consumed (measured) during the protocol.
    The `tgt` qubit is borrowed and modified in-place.
    """
    # Create ancilla and build Bell pair between ancilla and target
    tmp = qubit()
    h(tmp)
    cx(tmp, tgt)

    # Bell measurement on src + ancilla
    cx(src, tmp)
    h(src)

    # Classical corrections based on measurement outcomes
    if measure(src):
        z(tgt)
    if measure(tmp):
        x(tgt)


@guppy
def teleport_one_state() -> None:
    """Teleport the |1⟩ state and verify the result."""
    src = qubit()
    tgt = qubit()

    # Prepare |1⟩ on source
    x(src)

    # Teleport |1⟩ from src to tgt
    teleport(src, tgt)

    # Measure target — should always be 1
    result("teleported", measure(tgt))


# ── Run ────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Quantum Teleportation of |1⟩ ===")

    # Single shot
    sim_result = teleport_one_state.emulator(n_qubits=3).stabilizer_sim().with_seed(2).run()
    print("Single shot:", list(sim_result.results))

    # Multiple shots — should always give teleported=1
    sim_result = (
        teleport_one_state.emulator(n_qubits=3)
        .stabilizer_sim()
        .with_seed(1)
        .with_shots(100)
        .run()
    )
    outcomes = [shot.entries[0][1] for shot in sim_result.results]
    print(f"100 shots — all ones: {all(o == 1 for o in outcomes)}")
