# Quantum Operations Reference

## Qubit Allocation

```python
from guppylang.std.quantum import qubit

@guppy
def allocate() -> None:
    q = qubit()               # Allocate single qubit in |0⟩ state
    q1, q2 = qubit(), qubit() # Allocate multiple
```

Qubits are always initialized to the |0⟩ state.

## Single-Qubit Gates

All single-qubit gates **borrow** the qubit (modify in-place, don't consume).

| Gate | Import | Description |
|------|--------|-------------|
| `h(q)` | `quantum` | Hadamard |
| `x(q)` | `quantum` | Pauli-X (NOT) |
| `y(q)` | `quantum` | Pauli-Y |
| `z(q)` | `quantum` | Pauli-Z |
| `s(q)` | `quantum` | S gate (√Z) |
| `sdg(q)` | `quantum` | S-dagger |
| `t(q)` | `quantum` | T gate (fourth-root Z) |
| `tdg(q)` | `quantum` | T-dagger |
| `v(q)` | `quantum` | V gate (√X) |
| `vdg(q)` | `quantum` | V-dagger |
| `rx(q, angle)` | `quantum` | Rotation around X |
| `ry(q, angle)` | `quantum` | Rotation around Y |
| `rz(q, angle)` | `quantum` | Rotation around Z |

```python
from guppylang.std.quantum import h, x, y, z, s, t, rx, rz
from guppylang.std.angles import pi

@guppy
def single_gates(q: qubit) -> None:
    h(q)
    x(q)
    rz(q, pi / 4)
    rx(q, pi / 2)
```

## Multi-Qubit Gates

| Gate | Import | Description |
|------|--------|-------------|
| `cx(control, target)` | `quantum` | CNOT |
| `cy(control, target)` | `quantum` | Controlled-Y |
| `cz(control, target)` | `quantum` | Controlled-Z |
| `ch(control, target)` | `quantum` | Controlled-H |
| `crz(control, target, angle)` | `quantum` | Controlled-Rz |
| `toffoli(c1, c2, target)` | `quantum` | Toffoli (CCX) |

```python
from guppylang.std.quantum import cx, cz, toffoli

@guppy
def multi_gates(q0: qubit, q1: qubit, q2: qubit) -> None:
    cx(q0, q1)          # CNOT
    cz(q0, q1)          # CZ
    toffoli(q0, q1, q2) # Toffoli
```

**Critical:** You CANNOT pass the same qubit as both arguments: `cx(q, q)` is a compile error.

## Measurement (Consuming)

Measurement **consumes** the qubit. Requires ownership.

```python
from guppylang.std.quantum import measure, measure_array

@guppy
def measure_demo(q: qubit @owned) -> bool:
    return measure(q)  # Returns bool, consumes qubit

@guppy
def measure_all(qs: array[qubit, 5] @owned) -> array[bool, 5]:
    return measure_array(qs)  # Consumes entire array
```

## Discard (Consuming)

Explicitly discard a qubit without measuring. Required for qubits you don't need.

```python
from guppylang.std.quantum import discard, discard_array

@guppy
def discard_demo() -> None:
    q = qubit()
    h(q)
    discard(q)          # Explicitly discard

@guppy
def discard_arr() -> None:
    qs = array(qubit() for _ in range(3))
    discard_array(qs)   # Discard entire array
```

## Reset

Reset a qubit back to |0⟩. Consumes the old qubit and returns a fresh one.

```python
from guppylang.std.quantum import reset

@guppy
def reset_demo() -> None:
    q = qubit()
    x(q)           # q is now |1⟩
    q = reset(q)   # q is back to |0⟩ (note reassignment)
    discard(q)
```

## Functional Variants

The `functional` submodule provides gates that **return** the modified qubit
instead of modifying in-place. Useful in expression chains.

```python
from guppylang.std.quantum.functional import h, cx

@guppy
def functional_style() -> None:
    q = h(qubit())              # Allocate + Hadamard in one expression
    q1, q2 = cx(q, qubit())    # CNOT returning both qubits
    measure(q1)
    measure(q2)
```

Functional variants exist for all gates listed above.

## Recording Results

Use `result("tag", value)` to record classical values from quantum measurements.
Supported value types: `int`, `nat`, `float`, `bool`.

```python
from guppylang.std.builtins import result

@guppy
def record_results() -> None:
    q = qubit()
    h(q)
    outcome = measure(q)
    result("my_measurement", outcome)
```

## Debug: State Results (Emulator Only)

```python
from guppylang.std.debug import state_result

@guppy
def debug_state(q: qubit) -> None:
    h(q)
    state_result("after_h", q)  # Snapshot statevector (emulator only)
```

## Qsystem Native Operations

For direct hardware-level operations (Quantinuum H-series):

```python
from guppylang.std.qsystem import (
    phased_x,        # PhasedX(angle1, angle2) gate
    rz as qsys_rz,   # Native Rz
    zz_max,           # ZZMax entangling gate
    zz_phase,         # ZZPhase gate
    measure as qsys_measure,
    measure_and_reset,
    qfree,            # Free qubit resource
    reset as qsys_reset,
)
```
