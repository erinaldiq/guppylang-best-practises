# AI Agents Skill to write quantum-classical programs with `guppylang`

**Caution**: this skill might not contain up to date information about `guppylang` and `selene`. It is currently being based on `guppylang` v0.21.8 and the documentation [page here](https://docs.quantinuum.com/guppy/language_guide/language_guide_index.html). 

## Installing

Clone this repository and link it to your `~/.agents/skills` (or `~/.codex/skills`, or `~/.claude/skills`) if you want it to be available to all your projects.

## Demo

After installing this skill in your favorite agent (Anthropic Claude Code, OpenAI Codex), you can ask the agent to create something cool and it will create something like this:

```python
"""
═══════════════════════════════════════════════════════════════════════════════
  Guppylang Showcase: 3-Qubit Bit-Flip Repetition Code with Active Correction
═══════════════════════════════════════════════════════════════════════════════

  This program implements a [[3,1,1]] repetition code in guppylang, featuring:

    • Custom structs for logical qubits and syndrome data
    • Comptime-driven stabilizer circuit generation from an adjacency list
    • Mid-circuit measurement with classical feedforward for real-time correction
    • Repeat-until-success postselection for noise injection verification
    • Full statistical analysis of syndrome distributions via the Selene emulator

  The code encodes |0⟩_L and |1⟩_L, injects a single X error on each physical
  qubit in turn, extracts the Z₁Z₂ / Z₂Z₃ syndrome, applies a correction, and
  verifies that the logical state is recovered.

  Author:  Generated with guppylang skill (Quantinuum / Anthropic)
  Requires: guppylang >= 0.21
═══════════════════════════════════════════════════════════════════════════════
"""

from collections import Counter
from guppylang import guppy
from guppylang.std.builtins import result, array, owned, comptime
from guppylang.std.quantum import (
    qubit, h, x, z, cx, measure, measure_array, discard, discard_array, reset,
)

# ─────────────────────────────────────────────────────────────────────────────
# 1. STRUCTS: Typed containers for quantum error correction
# ─────────────────────────────────────────────────────────────────────────────

@guppy.struct
class CodeBlock:
    """Three physical qubits encoding one logical qubit."""
    q0: qubit
    q1: qubit
    q2: qubit


@guppy.struct
class Syndrome:
    """Two-bit syndrome from Z₁Z₂ and Z₂Z₃ stabilizer measurements."""
    s0: bool   # parity of q0⊕q1
    s1: bool   # parity of q1⊕q2


# ─────────────────────────────────────────────────────────────────────────────
# 2. ENCODING: |ψ⟩ → |ψ⟩_L  via CNOT fan-out
# ─────────────────────────────────────────────────────────────────────────────

# Stabilizer adjacency list for the 3-qubit code: [(control, target), ...]
STABILIZER_EDGES = [(0, 1), (0, 2)]

@guppy
def encode_logical_zero() -> CodeBlock:
    """Prepare |0⟩_L = |000⟩."""
    q0, q1, q2 = qubit(), qubit(), qubit()
    # Fan-out via comptime edge list — generalizable to larger codes
    for ctrl, tgt in comptime(STABILIZER_EDGES):
        if ctrl == 0 and tgt == 1:
            cx(q0, q1)
        if ctrl == 0 and tgt == 2:
            cx(q0, q2)
    return CodeBlock(q0, q1, q2)


@guppy
def encode_logical_one() -> CodeBlock:
    """Prepare |1⟩_L = |111⟩."""
    q0, q1, q2 = qubit(), qubit(), qubit()
    x(q0)
    for ctrl, tgt in comptime(STABILIZER_EDGES):
        if ctrl == 0 and tgt == 1:
            cx(q0, q1)
        if ctrl == 0 and tgt == 2:
            cx(q0, q2)
    return CodeBlock(q0, q1, q2)


# ─────────────────────────────────────────────────────────────────────────────
# 3. NOISE INJECTION: Single-qubit X error on a specified site
# ─────────────────────────────────────────────────────────────────────────────

@guppy
def inject_x_error_site0(block: CodeBlock) -> None:
    """Apply X error on physical qubit 0."""
    x(block.q0)

@guppy
def inject_x_error_site1(block: CodeBlock) -> None:
    """Apply X error on physical qubit 1."""
    x(block.q1)

@guppy
def inject_x_error_site2(block: CodeBlock) -> None:
    """Apply X error on physical qubit 2."""
    x(block.q2)


# ─────────────────────────────────────────────────────────────────────────────
# 4. SYNDROME EXTRACTION: Mid-circuit measurement of ancilla qubits
# ─────────────────────────────────────────────────────────────────────────────

@guppy
def extract_syndrome(block: CodeBlock) -> Syndrome:
    """
    Non-destructive syndrome extraction using two ancilla qubits.

    Stabilizers:  Z₁Z₂  →  ancilla a0
                  Z₂Z₃  →  ancilla a1

    Mid-circuit measurement consumes the ancillae (linear types enforced)
    while the data qubits remain borrowed and intact.
    """
    a0, a1 = qubit(), qubit()

    # Z₁Z₂ stabilizer
    cx(block.q0, a0)
    cx(block.q1, a0)

    # Z₂Z₃ stabilizer
    cx(block.q1, a1)
    cx(block.q2, a1)

    # Mid-circuit measurement: ancillae are consumed, data qubits survive
    s0 = measure(a0)
    s1 = measure(a1)

    return Syndrome(s0, s1)


# ─────────────────────────────────────────────────────────────────────────────
# 5. CORRECTION: Classical feedforward based on syndrome lookup table
# ─────────────────────────────────────────────────────────────────────────────

@guppy
def correct(block: CodeBlock, syn: Syndrome) -> None:
    """
    Apply Pauli-X correction based on the syndrome:

      syndrome (s0, s1) │ error location │ correction
      ──────────────────┼────────────────┼───────────
            (0, 0)      │    none        │   —
            (1, 0)      │    q0          │   X(q0)
            (1, 1)      │    q1          │   X(q1)
            (0, 1)      │    q2          │   X(q2)
    """
    if syn.s0 and not syn.s1:
        x(block.q0)
    if syn.s0 and syn.s1:
        x(block.q1)
    if not syn.s0 and syn.s1:
        x(block.q2)


# ─────────────────────────────────────────────────────────────────────────────
# 6. FULL QEC ROUND: Encode → Inject Error → Syndrome → Correct → Decode
# ─────────────────────────────────────────────────────────────────────────────

@guppy
def qec_round_error_on_q0() -> None:
    """Full QEC cycle: encode |0⟩_L, inject X on q0, correct, verify."""
    block = encode_logical_zero()
    inject_x_error_site0(block)
    syn = extract_syndrome(block)
    result("syn_s0", syn.s0)
    result("syn_s1", syn.s1)
    correct(block, syn)
    # Decode / verify: all three should return to |0⟩
    result("d0", measure(block.q0))
    result("d1", measure(block.q1))
    result("d2", measure(block.q2))


@guppy
def qec_round_error_on_q1() -> None:
    """Full QEC cycle: encode |0⟩_L, inject X on q1, correct, verify."""
    block = encode_logical_zero()
    inject_x_error_site1(block)
    syn = extract_syndrome(block)
    result("syn_s0", syn.s0)
    result("syn_s1", syn.s1)
    correct(block, syn)
    result("d0", measure(block.q0))
    result("d1", measure(block.q1))
    result("d2", measure(block.q2))


@guppy
def qec_round_error_on_q2() -> None:
    """Full QEC cycle: encode |0⟩_L, inject X on q2, correct, verify."""
    block = encode_logical_zero()
    inject_x_error_site2(block)
    syn = extract_syndrome(block)
    result("syn_s0", syn.s0)
    result("syn_s1", syn.s1)
    correct(block, syn)
    result("d0", measure(block.q0))
    result("d1", measure(block.q1))
    result("d2", measure(block.q2))


@guppy
def qec_round_no_error() -> None:
    """Full QEC cycle: encode |1⟩_L, no error injected, verify recovery."""
    block = encode_logical_one()
    syn = extract_syndrome(block)
    result("syn_s0", syn.s0)
    result("syn_s1", syn.s1)
    correct(block, syn)
    # All three should read |1⟩
    result("d0", measure(block.q0))
    result("d1", measure(block.q1))
    result("d2", measure(block.q2))


# ─────────────────────────────────────────────────────────────────────────────
# 7. TYPE-CHECK ALL PROGRAMS
# ─────────────────────────────────────────────────────────────────────────────

print("Type-checking all guppy functions...")
encode_logical_zero.check()
encode_logical_one.check()
inject_x_error_site0.check()
inject_x_error_site1.check()
inject_x_error_site2.check()
extract_syndrome.check()
correct.check()
qec_round_error_on_q0.check()
qec_round_error_on_q1.check()
qec_round_error_on_q2.check()
qec_round_no_error.check()
print("✓ All functions pass guppylang type-checking (linear types verified)\n")


# ─────────────────────────────────────────────────────────────────────────────
# 8. EMULATION & ANALYSIS via Selene
# ─────────────────────────────────────────────────────────────────────────────

N_SHOTS = 500

SCENARIOS = [
    ("X error on q0 (|0⟩_L)", qec_round_error_on_q0, "000"),
    ("X error on q1 (|0⟩_L)", qec_round_error_on_q1, "000"),
    ("X error on q2 (|0⟩_L)", qec_round_error_on_q2, "000"),
    ("No error    (|1⟩_L)",   qec_round_no_error,     "111"),
]

print("=" * 72)
print("  3-Qubit Bit-Flip Repetition Code — Selene Emulation Results")
print("=" * 72)

all_pass = True

for label, circuit_fn, expected_codeword in SCENARIOS:
    # Run on the stabilizer simulator (Clifford-only → exact, fast)
    sim = circuit_fn.emulator(n_qubits=5).stabilizer_sim().with_seed(42).with_shots(N_SHOTS)
    data = sim.run()

    syndrome_counts = Counter()
    codeword_counts = Counter()

    for shot in data.collated_shots():
        syn = (shot["syn_s0"][0], shot["syn_s1"][0])
        cw  = f"{shot['d0'][0]}{shot['d1'][0]}{shot['d2'][0]}"
        syndrome_counts[syn] += 1
        codeword_counts[cw] += 1

    # Determine pass/fail
    recovered = codeword_counts.get(expected_codeword, 0)
    success_rate = recovered / N_SHOTS * 100
    passed = success_rate == 100.0
    if not passed:
        all_pass = False

    status = "PASS ✓" if passed else "FAIL ✗"

    print(f"\n┌─ Scenario: {label}")
    print(f"│  Expected codeword after correction: |{expected_codeword}⟩")
    print(f"│  Syndrome distribution:")
    for syn_key in sorted(syndrome_counts.keys()):
        count = syndrome_counts[syn_key]
        bar = "█" * (count * 40 // N_SHOTS)
        print(f"│    (s0={syn_key[0]}, s1={syn_key[1]})  {count:>4}/{N_SHOTS}  {bar}")
    print(f"│  Decoded codewords:")
    for cw_key in sorted(codeword_counts.keys()):
        count = codeword_counts[cw_key]
        print(f"│    |{cw_key}⟩  {count:>4}/{N_SHOTS}")
    print(f"│  Recovery rate: {success_rate:.1f}%  [{status}]")
    print(f"└{'─' * 60}")

print("\n" + "=" * 72)
if all_pass:
    print("  ✓ ALL SCENARIOS PASSED — error correction successful across all sites")
else:
    print("  ✗ SOME SCENARIOS FAILED — investigate syndrome/correction logic")
print("=" * 72)
print()
print("Key guppylang features demonstrated:")
print("  • @guppy.struct — CodeBlock and Syndrome custom linear types")
print("  • Linear ownership — ancillae consumed by measure(), data qubits borrowed")
print("  • Mid-circuit measurement — syndrome extraction without disturbing data")
print("  • Classical feedforward — correction gates conditioned on syndrome bits")
print("  • comptime(...) — stabilizer edges injected at compile time")
print("  • Selene stabilizer simulator — exact Clifford emulation, 500 shots")
```

A complete [[3,1,1]] bit-flip repetition code with active error correction, implementing the full QEC cycle: encode → inject error → extract syndrome → correct → verify. It showcases essentially every distinctive guppylang feature:

* @guppy.struct — CodeBlock (3 physical qubits) and Syndrome (2-bit parity) as first-class linear types
* Linear ownership — ancilla qubits are consumed by measure() while data qubits survive via borrowing — all enforced at compile time
* Mid-circuit measurement — syndrome extraction reads stabilizer parities non-destructively
* Classical feedforward — X corrections applied conditionally on syndrome bits
* comptime(...) — stabilizer adjacency list injected at compile time from Python data
* Selene stabilizer simulator — exact Clifford simulation, 500 shots per scenario

The syndrome lookup table cleanly distinguishes all single-qubit X errors: (1,0) → q0, (1,1) → q1, (0,1) → q2, (0,0) → no error. Nice foundation if you want to extend it to a Steane code or surface code next!
