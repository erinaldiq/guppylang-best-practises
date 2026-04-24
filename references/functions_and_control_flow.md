# Functions & Control Flow Reference

## Defining Functions

Every Guppy function requires the `@guppy` decorator and full type annotations.

```python
from guppylang import guppy
from guppylang.std.quantum import qubit, h, x

@guppy
def my_subroutine(q: qubit) -> None:
    h(q)
    x(q)
```

## Entrypoint Functions

Any function with **no parameters** can be an entrypoint for compilation/emulation.

```python
@guppy
def main() -> None:
    q = qubit()
    h(q)
    result("m", measure(q))

# Compile
package = main.compile()

# Emulate
sim = main.emulator(n_qubits=1).stabilizer_sim().run()
```

## First-Class Functions

Functions can be bound to variables and passed around as values.

```python
@guppy
def increment(n: int) -> int:
    return n + 1

@guppy
def use_function() -> None:
    f = increment
    f(100)
```

## Higher-Order Functions

Functions can take functions as arguments and return functions.

```python
from collections.abc import Callable

@guppy
def apply(f: Callable[[int], bool], x: int) -> bool:
    return f(x)

@guppy
def demo() -> None:
    def is_even(n: int) -> bool:
        return n % 2 == 0

    apply(is_even, 42)
```

**Limitation:** Closures and partial application are NOT currently supported.

## Function Overloading (Static Dispatch)

```python
@guppy
def make_plus() -> qubit:
    q = qubit()
    h(q)
    return q

@guppy
def apply_h(q: qubit) -> None:
    h(q)

@guppy.overload(make_plus, apply_h)
def do_h(): ...

@guppy
def main() -> None:
    q = qubit()
    do_h(q)          # dispatches to apply_h (takes qubit arg)
    q2 = do_h()      # dispatches to make_plus (no args, returns qubit)
    measure(q)
    measure(q2)
```

The compiler resolves which overload to use based on the call signature at compile time.

## Control Flow

### If / Else / Elif

```python
@guppy
def conditional(q: qubit @owned) -> str:
    if measure(q):
        return "Measured 1!"
    else:
        return "Measured 0!"
```

### For Loops

```python
from guppylang.std.builtins import array

n = guppy.nat_var("n")

@guppy
def entangle_chain(qs: array[qubit, n]) -> None:
    h(qs[0])
    for i in range(n):
        if i != 0:
            cx(qs[0], qs[i])
```

**Important:** `for x in xs:` takes ownership of `xs`. If you need the container afterward,
iterate by index: `for i in range(len(xs)):`.

### While Loops

```python
@guppy
def repeat_until_success() -> None:
    while True:
        q = qubit()
        x(q)
        if measure(q):
            break
        # else: loop again
```

### Break, Continue, Early Return

All work as expected inside loops.

```python
@guppy
def loop_control() -> int:
    total = 0
    for i in range(100):
        if i > 10:
            break
        if i % 2 == 0:
            continue
        total += i
    return total
```

### Recursion

```python
@guppy
def repeat_until_success_rec() -> None:
    q = qubit()
    x(q)
    if not measure(q):
        repeat_until_success_rec()
    # Success — qubit measured 1
```

## Program Termination

### `exit()` — End current shot, continue to next

```python
from guppylang.std.builtins import exit

@guppy
def postselect(q: qubit @owned) -> None:
    if not measure(q):
        exit()  # discard this shot
```

### `panic(msg)` — End execution entirely with error

```python
from guppylang.std.builtins import panic

@guppy
def critical_check(idx: int) -> None:
    if idx < 0:
        panic("Index must be non-negative")
```

**Note:** Panics cannot be caught — there is no try/except in Guppy.
Use `Option[T]` for recoverable errors.

## Generic Functions (Polymorphism)

```python
n = guppy.nat_var("n")

@guppy
def apply_h_all(qs: array[qubit, n]) -> None:
    for i in range(n):
        h(qs[i])
```

The size `n` is resolved at compile time when the function is called with a
concrete array.
