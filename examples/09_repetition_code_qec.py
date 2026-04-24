"""
Quantum Error Correction: 3-Qubit Repetition Code
===================================================
Source: https://docs.quantinuum.com/systems/trainings/helios/getting_started/mcmr.html

Demonstrates:
- Structs for logical qubit encoding (@guppy.struct)
- Syndrome extraction with ancilla allocation and mid-circuit measurement
- Classical decoding logic within Guppy
- Corrective action based on syndrome
- panic() for invalid syndrome values
- Complete QEC workflow: encode → extract syndrome → decode → correct → measure
"""

from guppylang import guppy
from guppylang.std.builtins import owned, array, result, panic
from guppylang.std.quantum import qubit, measure, measure_array, h, cx, x, discard


@guppy
def syndrome_extraction(qubit_a: qubit, qubit_b: qubit) -> bool:
    """Extract a single syndrome bit by entangling an ancilla
    with two data qubits and measuring the ancilla.

    The ancilla is allocated fresh, used for parity check, and consumed.
    Data qubits are only borrowed.
    """
    ancilla = qubit()
    cx(qubit_a, ancilla)
    cx(qubit_b, ancilla)
    res = measure(ancilla)
    return res


@guppy
def decode_result(syndromes: array[bool, 2] @owned) -> int:
    """Decode syndrome measurements to identify the error location.

    Returns the index of the qubit that needs correction.
    For the [[3,1,1]] code:
      syndrome (0,0) → no error
      syndrome (1,0) → error on qubit 0
      syndrome (0,1) → error on qubit 2
      syndrome (1,1) → error on qubit 1
    """
    syndrome_value = 0
    for i in range(2):
        if syndromes[i]:
            syndrome_value += pow(2, i)

    if syndrome_value == 0:
        return -1  # No error detected
    elif syndrome_value == 1:
        return 0
    elif syndrome_value == 2:
        return 2
    elif syndrome_value == 3:
        return 1
    else:
        return panic("Invalid syndrome data")


@guppy
def corrective_action(index: int, data_qubits: array[qubit, 3]) -> None:
    """Apply X correction to the identified error qubit."""
    if index >= 0:
        x(data_qubits[index])


@guppy
def main() -> None:
    """Full QEC cycle: prepare |000⟩, extract syndromes, decode, correct, measure."""
    # Prepare 3 data qubits (logical |0⟩ = |000⟩)
    qubits = array(qubit() for _ in range(3))

    # Extract syndromes (ZZI and IZZ stabilizers)
    syndrome_zzi = syndrome_extraction(qubits[0], qubits[1])
    syndrome_izz = syndrome_extraction(qubits[1], qubits[2])

    # Decode
    index = decode_result(array(syndrome_zzi, syndrome_izz))

    # Apply correction if needed
    if index >= 0:
        corrective_action(index, qubits)

    # Final measurement
    result("corrected", measure_array(qubits))


# ── Run ────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    main.check()
    print("Type-check passed.")

    print("\n=== 3-Qubit Repetition Code (no errors) ===")
    sim = main.emulator(n_qubits=5).stabilizer_sim().with_seed(1).with_shots(10).run()
    for shot in sim.results:
        print(f"  {shot}")
