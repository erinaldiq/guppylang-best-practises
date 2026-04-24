# Ownership & Linear Types Reference

## Core Concept

Quantum mechanics forbids cloning or deleting qubits. Guppy enforces this at **compile time**
through its ownership and linear type system, inspired by Rust.

## Safety Guarantees

1. Qubits cannot be used after they are destructively measured or discarded.
2. A multi-qubit gate cannot use the same qubit more than once.
3. It is impossible to implicitly discard or leak qubits.

## Type Categories

| Category | Can Copy? | Can Drop? | Examples |
|----------|-----------|-----------|----------|
| **Copyable** | Yes | Yes | `int`, `float`, `bool`, `str`, `nat` |
| **Affine** | No | Yes | `array[int, n]` (non-linear element arrays) |
| **Linear** | No | No | `qubit`, `array[qubit, n]`, structs containing qubits |

- Any container holding a linear type becomes linear itself.

## Borrowing vs Owning

### Borrowing (default for function parameters)

Unitary gates **borrow** qubits — they modify state without consuming the qubit.
Function parameters are borrowed by default.

```python
@guppy
def apply_gates(q: qubit) -> None:
    h(q)      # borrows q
    x(q)      # borrows q again (previous borrow expired)
    # q is NOT consumed — caller still owns it
```

### Owning (explicit with `@owned`)

Consuming operations (measure, discard) require ownership.
Use `@owned` annotation to take ownership of a parameter.

```python
from guppylang.std.builtins import owned

@guppy
def measure_in_x(q: qubit @owned) -> bool:
    h(q)
    return measure(q)   # consumes q — requires ownership
```

## Common Compile Errors and Fixes

### Error: Copy violation (same qubit used twice)

```python
# WRONG — q borrowed twice simultaneously
@guppy
def bad() -> None:
    q = qubit()
    cx(q, q)     # ERROR: q borrowed twice at once
    discard(q)
```

**Fix:** Use separate qubits for multi-qubit gates.

### Error: Copy violation (use after consume)

```python
# WRONG — using qubit after measurement
@guppy
def bad() -> None:
    q = qubit()
    measure(q)    # consumes q
    h(q)          # ERROR: q already consumed
```

**Fix:** Don't use a qubit after measurement. If you need the qubit back, use `reset()`.

### Error: Drop violation (qubit leaked)

```python
# WRONG — qubit not consumed or returned
@guppy
def bad() -> None:
    q = qubit()
    h(q)
    # ERROR: q is leaked — not measured, discarded, or returned
```

**Fix:** Always consume (`measure(q)`, `discard(q)`) or return owned qubits.

### Error: Trying to consume a borrowed parameter

```python
# WRONG — parameter is borrowed by default
@guppy
def bad(q: qubit) -> bool:
    return measure(q)   # ERROR: can't consume borrowed qubit
```

**Fix:** Add `@owned` annotation: `def bad(q: qubit @owned) -> bool:`

## Ownership Rules Summary

1. **Moving or consuming a value requires ownership.**
2. **Owned values must be moved or consumed** (no leaking).
3. **Owned values cannot be used after they are moved or consumed.**
4. **Only one borrow can be active at the same time.**

## Practical Patterns

### Allocate, use, consume

```python
@guppy
def standard_pattern() -> None:
    q = qubit()              # allocate (own)
    h(q)                     # borrow
    cx(q, qubit())           # borrow q, own+consume new qubit via discard
    result("m", measure(q))  # consume
```

### Return ownership to caller

```python
@guppy
def prepare_plus() -> qubit:
    q = qubit()
    h(q)
    return q   # transfer ownership to caller

@guppy
def main() -> None:
    q = prepare_plus()    # receive ownership
    result("m", measure(q))  # consume
```

### Discard idling qubits

```python
from guppylang.std.quantum import discard

@guppy
def main() -> None:
    a, q = qubit(), qubit()
    h(a)
    cx(a, q)
    result("a", measure(a))
    discard(q)   # explicitly discard unused qubit
```

### Array of qubits — discard all

```python
from guppylang.std.quantum import discard_array, measure_array

@guppy
def measure_all() -> None:
    qs = array(qubit() for _ in range(5))
    result("bits", measure_array(qs))  # consumes all qubits

@guppy
def discard_all() -> None:
    qs = array(qubit() for _ in range(5))
    discard_array(qs)  # explicitly discard all
```

### Using `@owned` with tuple returns

```python
@guppy
def consume_and_return(q1: qubit @owned, q2: qubit @owned) -> tuple[bool, bool]:
    return measure(q1), measure(q2)
```
