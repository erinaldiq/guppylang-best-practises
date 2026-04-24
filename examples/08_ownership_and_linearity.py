"""
Ownership and Linear Types
============================
Source: https://docs.quantinuum.com/guppy/language_guide/ownership.html

Demonstrates:
- Qubit ownership rules (allocate → use → consume)
- Borrowing vs owning (@owned annotation)
- Transferring ownership via function returns
- Explicit discard for unused qubits
- The Hadamard test (ancilla + discard pattern)
- Common ownership errors (as comments showing what NOT to do)
"""

from guppylang import guppy
from guppylang.std.builtins import owned, result
from guppylang.std.quantum import qubit, h, cx, cy, measure, discard


# ── Ownership transfer via return ─────────────────────────────────────────────

@guppy
def prepare_bell() -> tuple[qubit, qubit]:
    """Allocate qubits, prepare Bell state, transfer ownership to caller."""
    q0, q1 = qubit(), qubit()  # Owned by this scope
    h(q0)                       # Borrow q0
    cx(q0, q1)                  # Borrow q0 and q1
    return q0, q1               # Transfer ownership to caller


@guppy
def use_bell_pair() -> None:
    """Receive ownership of Bell pair and consume both qubits."""
    q0, q1 = prepare_bell()    # Ownership transferred here
    result("q0", measure(q0))  # Consume q0
    result("q1", measure(q1))  # Consume q1


# ── Borrowing (default) vs Owning (@owned) ───────────────────────────────────

@guppy
def apply_gates(q: qubit) -> None:
    """Default: borrows q. Cannot measure or discard it."""
    h(q)    # Borrow — OK
    h(q)    # Borrow again — OK (previous borrow expired)
    # measure(q)  ← Would FAIL: can't consume a borrowed qubit


@guppy
def measure_in_x_basis(q: qubit @owned) -> bool:
    """@owned: takes ownership of q. Can now consume it."""
    h(q)
    return measure(q)  # Consume — OK because we own q


# ── Explicit discard for unused qubits ────────────────────────────────────────

@guppy
def hadamard_test() -> None:
    """Simplified Hadamard test: measure ancilla, discard data qubit.

    The data qubit `q` is not measured, so it must be explicitly discarded
    to satisfy the linearity constraint.
    """
    a, q = qubit(), qubit()

    h(a)
    cy(a, q)

    # Measure ancilla in X-basis
    h(a)
    c0 = measure(a)
    result("c[0]", c0)

    # q was not consumed — must explicitly discard
    discard(q)


# ── Preparing and returning a state ──────────────────────────────────────────

@guppy
def prepare_plus() -> qubit:
    """Prepare |+⟩ and return ownership to caller."""
    q = qubit()
    h(q)
    return q  # Return ownership — no leak


@guppy
def prepare_and_measure() -> None:
    """Prepare |+⟩ and consume it via measurement."""
    q = qubit()
    h(q)
    result("m", measure(q))  # Consume q — no leak


# ── Common errors (commented out — would fail compilation) ────────────────────

# ERROR 1: Copy violation — same qubit as two arguments
# @guppy
# def copy_violation() -> None:
#     q = qubit()
#     cx(q, q)  # ERROR: q borrowed twice simultaneously
#     discard(q)

# ERROR 2: Use after consume
# @guppy
# def use_after_consume() -> None:
#     q = qubit()
#     measure(q)  # consumes q
#     h(q)        # ERROR: q already consumed

# ERROR 3: Qubit leak (not consumed or returned)
# @guppy
# def qubit_leak() -> None:
#     q = qubit()
#     h(q)
#     # ERROR: q is leaked — not measured/discarded/returned


# ── Run ────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Type-check all valid functions
    use_bell_pair.check()
    hadamard_test.check()
    prepare_and_measure.check()
    print("All type-checks passed.")

    # Emulate Bell pair
    print("\n=== Bell Pair Measurement ===")
    sim = use_bell_pair.emulator(n_qubits=2).stabilizer_sim().with_seed(1).with_shots(100).run()
    counts = {}
    for shot in sim.results:
        key = tuple(e[1] for e in shot.entries)
        counts[key] = counts.get(key, 0) + 1
    print(f"Counts: {counts}")

    # Emulate Hadamard test
    print("\n=== Hadamard Test ===")
    sim = hadamard_test.emulator(n_qubits=2).stabilizer_sim().with_seed(1).with_shots(100).run()
    zeros = sum(1 for s in sim.results if s.entries[0][1] == 0)
    ones = sum(1 for s in sim.results if s.entries[0][1] == 1)
    print(f"Ancilla outcomes: 0={zeros}, 1={ones}")
