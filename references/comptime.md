# Comptime (Compile-Time Expressions) Reference

## Overview

Guppy programs are compiled, not interpreted. By default, `for` loops and other
control flow execute at **runtime** on the quantum device. The `comptime` feature
lets you specify that certain expressions or functions should execute at
**compile time** (by the Python interpreter), enabling metaprogramming and
precomputation.

## Comptime Expressions

Wrap any Python expression in `comptime(...)` to evaluate it at compile time.

```python
from guppylang.std.builtins import comptime, array
from guppylang.std.quantum import qubit, cx

import networkx as nx

g = nx.erdos_renyi_graph(n=20, p=0.2)

@guppy
def apply_edges(qs: array[qubit, 20]) -> None:
    for i, j in comptime(list(g.edges)):
        cx(qs[i], qs[j])
```

**Key rules:**
- `comptime(...)` expressions have access to all outer Python variables in scope.
- The result must be a Guppy-compatible type: numbers, bools, tuples, or lists thereof.
- Python lists become immutable Guppy arrays.
- Complex Python objects (e.g., `g.edges`) must be converted to lists first.

### Comptime on Type Level

```python
N = 20

@guppy
def plus_state() -> array[qubit, comptime(N + 1)]:
    qs = array(qubit() for _ in range(comptime(N + 1)))
    for i in range(comptime(N + 1)):
        h(qs[i])
    return qs
```

This is useful when `guppy.nat_var` can't express the needed arithmetic (e.g., `n+1`).

## Comptime Functions

Mark an entire function as compile-time with `@guppy.comptime`.

```python
from guppylang.std.quantum import cx

@guppy.comptime
def ladder(qs: array[qubit, 4]) -> None:
    for q1, q2 in zip(qs[1:], qs[:-1]):
        print("Applying CX")  # Prints at compile time!
        cx(q1, q2)
```

Inside comptime functions:
- You can use **any Python feature**: slicing, zip, list comprehensions, external libraries.
- `print()` executes at compile time (useful for debugging circuit generation).
- Arrays and Python lists are interchangeable.
- The function body is "unrolled" at compile time into concrete Guppy operations.

### Comptime Function Example: Dynamic Circuit Generation

```python
@guppy.comptime
def create_circuit(qs: array[qubit, 4]) -> None:
    import random
    random.seed(42)
    for i in range(4):
        if random.random() > 0.5:
            h(qs[i])
        else:
            x(qs[i])
```

## Limitations

### No Generic Comptime Functions

```python
N_QB = guppy.nat_var("N_QB")

# WRONG — will not compile
@guppy.comptime
def generic_ladder(qs: array[qubit, N_QB]) -> None:
    ...
```

**Workaround:** Use a Python factory function that returns a concrete comptime function.

```python
from guppylang.defs import GuppyFunctionDefinition

def get_ladder(n_qubits: int) -> GuppyFunctionDefinition:
    @guppy.comptime
    def ladder(qs: array[qubit, comptime(n_qubits)]) -> None:
        for q1, q2 in zip(qs[1:], qs[:-1]):
            cx(q1, q2)
    return ladder

four_qubit_ladder = get_ladder(n_qubits=4)
```

### Comptime Values Must Be Guppy-Compatible

Only numbers, bools, strings, tuples, and lists thereof can cross the
comptime/runtime boundary. Arbitrary Python objects will cause a compile error.

```python
# WRONG
@guppy
def bad(qs: array[qubit, 20]) -> None:
    for i, j in comptime(g.edges):  # Error: g.edges is a networkx type
        cx(qs[i], qs[j])

# RIGHT
@guppy
def good(qs: array[qubit, 20]) -> None:
    for i, j in comptime(list(g.edges)):  # Convert to list first
        cx(qs[i], qs[j])
```

## Runtime vs Compile-Time Trade-offs

| Aspect | Runtime (`@guppy`) | Compile-time (`comptime` / `@guppy.comptime`) |
|--------|-------------------|----------------------------------------------|
| Loop unrolling | No — loop runs on device | Yes — loop unrolled at compile time |
| Program size | Constant regardless of iterations | Grows with unrolled iterations |
| Python features | Guppy subset only | Full Python |
| External libraries | Not available | Available |
| Array slicing | Not available | Available |
| `print()` | Not available | Works (at compile time) |
