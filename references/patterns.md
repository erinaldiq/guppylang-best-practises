# Common Patterns & Templates

## Pattern 1: Bell State Preparation

```python
from guppylang import guppy
from guppylang.std.builtins import result
from guppylang.std.quantum import qubit, h, cx, measure

@guppy
def bell_state() -> None:
    q0, q1 = qubit(), qubit()
    h(q0)
    cx(q0, q1)
    result("q0", measure(q0))
    result("q1", measure(q1))
```

## Pattern 2: Quantum Teleportation

```python
from guppylang.std.builtins import owned, result
from guppylang.std.quantum import qubit, h, cx, x, z, measure

@guppy
def teleport(src: qubit @owned, tgt: qubit) -> None:
    """Teleports state from src to tgt."""
    tmp = qubit()
    h(tmp)
    cx(tmp, tgt)
    cx(src, tmp)
    h(src)
    if measure(src):
        z(tgt)
    if measure(tmp):
        x(tgt)
```

## Pattern 3: GHZ State (Generic N-qubit)

```python
from guppylang.std.builtins import array, result
from guppylang.std.quantum import qubit, h, cx, measure_array

n = guppy.nat_var("n")

@guppy
def build_ghz(qs: array[qubit, n]) -> None:
    h(qs[0])
    for i in range(n - 1):
        cx(qs[i], qs[i + 1])

@guppy
def ghz_5() -> None:
    qs = array(qubit() for _ in range(5))
    build_ghz(qs)
    result("bits", measure_array(qs))
```

## Pattern 4: Repeat Until Success

```python
from guppylang.std.quantum import qubit, h, toffoli, s, measure
from guppylang.std.quantum.functional import h as fh
from guppylang.std.builtins import result

@guppy
def repeat_until_success(q: qubit, attempts: int) -> bool:
    for i in range(attempts):
        a, b = fh(qubit()), fh(qubit())
        toffoli(a, b, q)
        s(q)
        toffoli(a, b, q)
        if not (measure(fh(a)) | measure(fh(b))):
            result("attempts", i)
            return True
    return False
```

## Pattern 5: Mid-Circuit Measurement with Feedforward

```python
from guppylang.std.quantum import qubit, h, cx, x, measure
from guppylang.std.builtins import result

@guppy
def feedforward() -> None:
    q1, q2 = qubit(), qubit()
    h(q1)
    cx(q1, q2)
    outcome = measure(q1)
    result("q1", outcome)
    if outcome:
        x(q2)       # Classical correction based on measurement
    result("q2", measure(q2))
```

## Pattern 6: Postselection with `exit(message: str)`

```python
from guppylang.std.builtins import exit, result
from guppylang.std.quantum import qubit, h, measure

@guppy
def postselect_zero() -> None:
    q = qubit()
    h(q)
    if measure(q):
        exit("Discard this shot")  # Discard this shot, try next one
    # Only shots measuring 0 reach here
    result("success", True)
```

## Pattern 7: Custom Struct for Encoded Qubit

```python
from guppylang.std.quantum import qubit, h, cx, measure_array
from guppylang.std.builtins import array, result

@guppy.struct
class LogicalQubit:
    data: array[qubit, 7]

@guppy
def prepare_logical_zero() -> LogicalQubit:
    qs = array(qubit() for _ in range(7))
    # ... encoding circuit ...
    return LogicalQubit(qs)

@guppy
def measure_logical(lq: LogicalQubit @owned) -> None:
    result("syndrome", measure_array(lq.data))
```

## Pattern 8: Graph State via Comptime

```python
import networkx as nx
from guppylang.std.builtins import array, comptime, result
from guppylang.std.quantum import qubit, h, cz, measure_array

g = nx.erdos_renyi_graph(n=10, p=0.3)

@guppy
def graph_state() -> None:
    qs = array(qubit() for _ in range(comptime(g.number_of_nodes())))
    for i in range(len(qs)):
        h(qs[i])
    for i, j in comptime(list(g.edges)):
        cz(qs[i], qs[j])
    result("measurements", measure_array(qs))
```

## Pattern 9: Option Type for Partial Functions

```python
from guppylang.std.option import Option, some, nothing

@guppy
def safe_inverse(x: float) -> Option[float]:
    if x == 0.0:
        return nothing()
    return some(1.0 / x)
```

## Pattern 10: Loading pytket Circuits

```python
from pytket import Circuit

circ = Circuit(2)
circ.H(0)
circ.CX(0, 1)
bell_func = guppy.load_pytket("bell", circ, use_arrays=False)

@guppy
def use_pytket_bell() -> None:
    q0, q1 = qubit(), qubit()
    bell_func(q0, q1)
    result("q0", measure(q0))
    result("q1", measure(q1))
```

## Pattern 11: Factory Function for Parameterized Circuits


```python
from guppylang.defs import GuppyFunctionDefinition

def make_rotation_circuit(n_qubits: int, angle: float) -> GuppyFunctionDefinition:
    @guppy.comptime
    def circuit(qs: array[qubit, comptime(n_qubits)]) -> None:
        for q in qs:
            rx(q, comptime(angle))
    return circuit

rx_pi_4 = make_rotation_circuit(4, 3.14159 / 4)
```

# Pattern 12: Angles in gates via `guppylang.std.angles.angle()`

The function, `guppylang.std.angles.angle()`, accepts half-turns as input. The output instance corresponds to a value in radians.

```python
from guppylang import guppy
from guppylang.std.angles import angle
from guppylang.std.qsystem import zz_phase
from guppylang.std.quantum import qubit, discard


@guppy
def main() -> None:
    q0 = qubit()
    q1 = qubit()
    a = angle(-0.125)
    zz_phase(q0, q1, a)
    discard(q0)
    discard(q1)

hugr = main.compile()
```

## Anti-Patterns to Avoid

### DON'T: Use qubit after measurement
```python
# WRONG
measure(q)
h(q)  # Compile error: q already consumed
```

### DON'T: Pass same qubit twice to a gate
```python
# WRONG
cx(q, q)  # Compile error: q borrowed twice
```

### DON'T: Forget to consume owned qubits
```python
# WRONG
@guppy
def leaked() -> None:
    q = qubit()
    h(q)
    # Compile error: q leaked (not measured/discarded/returned)
```

### DON'T: Try to measure a borrowed parameter
```python
# WRONG
@guppy
def bad(q: qubit) -> bool:  # borrowed by default
    return measure(q)  # Compile error: can't consume borrowed

# RIGHT
@guppy
def good(q: qubit @owned) -> bool:
    return measure(q)
```

### DON'T: Use tuple() constructor
```python
# WRONG
t = tuple([1, 2, 3])

# RIGHT
t = (1, 2, 3)
```

### DON'T: Use negative indexing on arrays
```python
# WRONG
xs[-1]

# RIGHT
xs[len(xs) - 1]  # or use range(len(xs)) iteration
```
