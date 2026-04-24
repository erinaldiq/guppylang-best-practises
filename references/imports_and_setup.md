# Imports & Setup Reference

## Installation

```bash
pip install guppylang
```

Supports Python 3.10, 3.11, 3.12, 3.13 on macOS, Linux, and Windows.
The Selene emulator is bundled with guppylang as of v0.21.

Source: https://github.com/quantinuum/guppylang

## Core Import

```python
from guppylang import guppy
```

## Standard Library Imports

### Quantum Operations (most common)
```python
from guppylang.std.quantum import (
    qubit,          # Qubit allocator
    h, x, y, z,    # Single-qubit Pauli + Hadamard
    s, sdg,         # S gate and S-dagger
    t, tdg,         # T gate and T-dagger
    v, vdg,         # V gate and V-dagger
    rx, ry, rz,     # Rotation gates (take angle parameter)
    cx, cy, cz,     # Controlled gates
    ch, crz,        # Controlled-H and controlled-Rz
    toffoli,        # Toffoli (CCX)
    measure,        # Destructive measurement (consumes qubit, returns bool)
    measure_array,  # Measure entire array of qubits
    discard,        # Explicitly discard a qubit
    discard_array,  # Discard an array of qubits
    reset,          # Reset qubit to |0⟩ (consumes and returns new qubit)
    project_z,      # Project onto Z basis
)
```

### Functional Variants (return modified qubit instead of in-place)
```python
from guppylang.std.quantum.functional import (
    h, x, y, z, s, sdg, t, tdg, rx, ry, rz,
    cx, cy, cz, ch, crz, toffoli, reset, project_z,
)
# Usage: q = h(q)  instead of  h(q)
```

### Builtins
```python
from guppylang.std.builtins import (
    array,      # Fixed-size array constructor and type
    owned,      # Ownership annotation for function params
    nat,        # Unsigned 64-bit integer type
    result,     # Record classical results: result("tag", value)
    exit,       # End current shot (continue to next)
    panic,      # End execution with error
    comptime,   # Compile-time expression marker
)
```

### Option Type (for error handling / partial functions)
```python
from guppylang.std.option import Option, some, nothing
```

### Either Type
```python
from guppylang.std.either import Either, left, right
```

### Result Type (for error handling)
```python
from guppylang.std.err import Result, ok, err
```

### Angles
```python
from guppylang.std.angles import pi
# Used with rotation gates: rx(q, pi), rz(q, pi / 4)
```

### Collections
```python
from guppylang.std.collections import (
    PriorityQueue, Stack,
    empty_priority_queue, empty_stack,
)
```

### Memory Utilities
```python
from guppylang.std.mem import mem_swap, with_owned
```

### Debug
```python
from guppylang.std.debug import state_result
# For inspecting statevector during emulation
```

### Callable Type (for higher-order functions)
```python
from collections.abc import Callable
```

## Generic / Polymorphic Size Variables

```python
n = guppy.nat_var("n")

@guppy
def apply_h_to_all(qs: array[qubit, n]) -> None:
    for i in range(n):
        h(qs[i])
```

## Type-Check, Compile, and Emulate

```python
# Type-check only (no output)
my_func.check()

# Compile to HUGR package (function must take no arguments)
package = my_func.compile()

# Emulate with Selene (stabilizer simulator)
result = my_func.emulator(n_qubits=2).stabilizer_sim().with_seed(42).run()
result = my_func.emulator(n_qubits=5).stabilizer_sim().with_shots(1000).run()

# Access results
for shot in result.results:
    print(shot)  # QsysShot(entries=[('tag', value), ...])
```

## Loading pytket Circuits

```python
from pytket import Circuit
from guppylang.std.angles import pi

circ = Circuit(1)
circ.H(0)
h_func = guppy.load_pytket("h_circ", circ, use_arrays=False)

@guppy
def use_pytket() -> None:
    q = qubit()
    h_func(q)
    result("m", measure(q))
```
