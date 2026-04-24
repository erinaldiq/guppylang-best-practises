# Types & Data Reference

## Primitive Types

| Type | Description | Notes |
|------|-------------|-------|
| `int` | Signed 64-bit integer | Overflows silently on arithmetic |
| `nat` | Unsigned 64-bit integer | Import from `guppylang.std.builtins` |
| `float` | 64-bit floating point | Standard IEEE 754 |
| `bool` | Boolean | `True` / `False` |
| `str` | String | Limited operations in Guppy |
| `qubit` | Quantum bit | **Linear type** — see ownership rules |

```python
from guppylang.std.builtins import nat

@guppy
def types_demo() -> None:
    a: int = 42
    b: nat = 9_223_372_036_854_775_808  # fits unsigned 64-bit
    c: float = 3.14
    d: bool = True
    e: str = "hello"
```

## Arrays

Fixed-size, homogeneous, mutable containers. **Size is part of the type.**

```python
from guppylang.std.builtins import array

@guppy
def array_basics() -> array[int, 3]:
    xs = array(1, 2, 3)       # Create with values
    xs[0] = 99                 # Mutation allowed
    return xs

# Array comprehension
@guppy
def make_range() -> array[int, 10]:
    return array(i * 2 for i in range(10))

# Nested arrays
@guppy
def nested() -> array[array[int, 2], 3]:
    return array(array(1, 2), array(3, 4), array(5, 6))
```

**Key rules:**
- `array[T, n]` — both element type `T` and size `n` are required in signatures.
- No negative indexing. No slicing.
- Arrays of copyable types: use `xs.copy()` to duplicate.
- Arrays of qubits: **cannot be copied**; must use `discard_array()` to clean up.
- For loops take ownership of the iterable: `for x in xs:` moves `xs`.
- No conditional statements in array comprehensions.

### Generic Array Size

```python
n = guppy.nat_var("n")

@guppy
def sum_array(xs: array[int, n]) -> int:
    total = 0
    for i in range(n):
        total += xs[i]
    return total
```

## Tuples

Immutable, heterogeneous, fixed-length sequences.

```python
@guppy
def tuple_demo() -> tuple[int, float, str]:
    return (42, 3.14, "guppy")

@guppy
def unpack() -> int:
    a, b, c = tuple_demo()
    return a

# Star unpacking
@guppy
def star_unpack() -> array[int, 3]:
    initial, *tail = (0.01, 2, 9, 6)  # tail: array[int, 3]
    return tail
```

**Key rules:**
- Indexing must be a **literal** (known at compile time): `t[0]` OK, `t[i]` compile error.
- Create with comma-separated literals, NOT with `tuple()` keyword.
- Star unpacking only works when remaining elements share the same type.
- Tuples containing qubits are linear (can swap elements to transfer ownership).

## Structs

User-defined composite types declared with class syntax.

```python
@guppy.struct
class MyPoint:
    x: float
    y: float

@guppy
def use_struct() -> float:
    p = MyPoint(1.0, 2.0)
    return p.x + p.y
```

**Key rules:**
- Declared with `@guppy.struct` decorator.
- Cannot be created dynamically — must use class syntax.
- Fields are accessed with dot notation.
- Structs containing qubits are linear types.

## Option Type (for partial functions / error handling)

```python
from guppylang.std.option import Option, some, nothing

@guppy
def safe_divide(a: int, b: int) -> Option[float]:
    if b == 0:
        return nothing()
    return some(a / b)
```

Since Guppy has no try/except, `Option[T]` is the idiomatic way to handle operations that might fail.

## Either Type

```python
from guppylang.std.either import Either, left, right

@guppy
def classify(x: int) -> Either[str, int]:
    if x < 0:
        return left("negative")
    return right(x)
```

## Result Type

```python
from guppylang.std.err import Result, ok, err

@guppy
def parse_positive(x: int) -> Result[int, str]:
    if x <= 0:
        return err("must be positive")
    return ok(x)
```

## Type Annotations for Functions

```python
from collections.abc import Callable

@guppy
def apply(f: Callable[[int], bool], x: int) -> bool:
    return f(x)
```

## Angle Type

The function, `guppylang.std.angles.angle()`, accepts half-turns as input. The output instance corresponds to a value in radians.

```python
from guppylang.std.angles import pi

@guppy
def rotate(q: qubit) -> None:
    rx(q, pi)          # Full X rotation
    rz(q, pi / 4)     # T-equivalent rotation
```

Quantum rotation gates (`rx`, `ry`, `rz`, `crz`) use the `angle` type.
