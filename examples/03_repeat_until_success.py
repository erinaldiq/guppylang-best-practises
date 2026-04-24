"""
Repeat Until Success
=====================
Source: https://docs.quantinuum.com/guppy/guppylang/examples/repeat-until-success.html

Demonstrates:
- While/for loops with mid-circuit measurement (repeat-until-success paradigm)
- Functional-style gate application: q = h(qubit())
- Toffoli gate usage
- Classical feedforward: branching on measurement outcomes inside loops
- Recording intermediate results with result()
"""

from guppylang import guppy
from guppylang.std.builtins import result
from guppylang.std.quantum import qubit, toffoli, s, measure, discard
from guppylang.std.quantum.functional import h


@guppy
def repeat_until_success(q: qubit, attempts: int) -> bool:
    """Repeat-until-success circuit for Rz(acos(3/5)).

    From Nielsen and Chuang, Fig. 4.17.
    Allocates ancilla qubits each iteration and measures them.
    Returns True if the circuit succeeded within the attempt limit.
    """
    for i in range(attempts):
        # Allocate two ancillae in |+⟩ using functional-style h
        a, b = h(qubit()), h(qubit())

        # Apply Toffoli + S + Toffoli sequence
        toffoli(a, b, q)
        s(q)
        toffoli(a, b, q)

        # Measure ancillae in X-basis (Hadamard before measurement)
        # Success condition: both measurements return 0
        if not (measure(h(a)) | measure(h(b))):
            result("rus_attempts", i)
            return True

    return False


@guppy
def run_rus() -> None:
    """Run the repeat-until-success protocol on a fresh qubit."""
    q = qubit()
    success = repeat_until_success(q, 20)
    result("success", success)
    result("final", measure(q))


# ── Run ────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Repeat Until Success ===")
    # Type-check
    repeat_until_success.check()
    print("Type-check passed.")

    # Emulate (needs statevector sim since non-Clifford gates are used)
    sim_result = run_rus.emulator(n_qubits=3).with_seed(42).with_shots(10).run()
    for shot in sim_result.results:
        print(shot)
