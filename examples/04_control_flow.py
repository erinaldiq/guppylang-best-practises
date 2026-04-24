"""
Control Flow and Mid-Circuit Measurement
==========================================
Source: https://docs.quantinuum.com/guppy/language_guide/control_flow.html
        https://docs.quantinuum.com/guppy/getting_started.html

Demonstrates:
- if/else branching on measurement outcomes
- for loops with qubit arrays
- while loops with break/continue
- Recursive functions
- Mid-circuit measurement with classical correction
"""

from guppylang import guppy
from guppylang.std.builtins import owned, result, array
from guppylang.std.quantum import qubit, h, cx, x, measure

n = guppy.nat_var("n")


# ── If/Else on measurement ─────────────────────────────────────────────────────

@guppy
def outcome_message(q: qubit @owned) -> str:
    """Branch on a measurement result."""
    if measure(q):
        return "Measured 1!"
    else:
        return "Measured 0!"


# ── For loop: entangle a chain ──────────────────────────────────────────────────

@guppy
def entangle(qs: array[qubit, n]) -> None:
    """Create a GHZ-like entangled chain using a for loop."""
    h(qs[0])
    for i in range(len(qs)):
        if i != 0:
            cx(qs[0], qs[i])


# ── While loop: repeat until success ────────────────────────────────────────────

@guppy
def repeat_until_success_iter() -> None:
    """Use a while loop with continue/break for repeat-until-success."""
    while True:
        q = qubit()
        x(q)
        if measure(q) == False:
            continue
        # Success — qubit measured 1
        break


# ── Recursion ────────────────────────────────────────────────────────────────────

@guppy
def repeat_until_success_rec() -> None:
    """Recursive version of repeat-until-success."""
    q = qubit()
    x(q)
    if measure(q) == False:
        repeat_until_success_rec()
    # Success — qubit measured 1


# ── Simple circuit with feedforward ──────────────────────────────────────────────

@guppy
def simple_circuit() -> qubit:
    """Prepare a Bell pair, measure one qubit, correct the other.

    From the Getting Started guide.
    """
    q1, q2 = qubit(), qubit()
    h(q1)
    cx(q1, q2)
    outcome = measure(q1)
    result("q1", outcome)
    if outcome:
        x(q2)
    return q2


@guppy
def evaluate() -> None:
    """Run the simple circuit and measure the output."""
    q = simple_circuit()
    result("q2", measure(q))


# ── Run ────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Type-check all functions
    outcome_message.check()
    entangle.check()
    repeat_until_success_iter.check()
    repeat_until_success_rec.check()
    evaluate.check()
    print("All type-checks passed.")

    # Emulate the simple circuit
    print("\n=== Simple Circuit with Feedforward ===")
    sim = evaluate.emulator(n_qubits=2).stabilizer_sim().with_seed(3).run()
    print(list(sim.results))

    # Multiple shots
    print("\n=== 100 shots ===")
    sim = evaluate.emulator(n_qubits=2).stabilizer_sim().with_seed(1).with_shots(100).run()
    for shot in sim.results[:5]:
        print(shot)
    print(f"... ({len(sim.results)} total shots)")
