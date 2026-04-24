---
name: guppylang
description: |
  Write, debug, and review code in Guppy (guppylang) — a quantum-first programming language
  embedded in Python, developed by Quantinuum. Use this skill whenever the user mentions guppy,
  guppylang, quantum programming with Python decorators, Quantinuum quantum computing, linear
  types for qubits, or asks to write quantum circuits/algorithms using the @guppy decorator.
  Also trigger for: qubit ownership models, mid-circuit measurement control flow, comptime
  expressions, Selene emulator usage, or any code involving imports from guppylang.*.
---

# Guppylang Programming Skill

## What is Guppy?

Guppy (package name `guppylang`) is a **quantum-first programming language embedded in Python**,
created by Quantinuum. It lets you write hybrid quantum-classical programs using familiar Python
syntax with the `@guppy` decorator. The compiler enforces **linear types** (qubits can't be
cloned or implicitly discarded) and provides **compile-time safety guarantees** for quantum
resource management.

**Key characteristics:**
- Installed via `pip install guppylang` (Python 3.10–3.13, macOS/Linux/Windows)
- Functions decorated with `@guppy` are compiled, not interpreted
- Strong static type system with mandatory type annotations
- Linear ownership model for qubits (inspired by Rust)
- Full classical control flow: if/else, for, while, break, continue, recursion
- Mid-circuit measurement with classical feedforward
- Comptime expressions for compile-time metaprogramming
- Built-in emulator (Selene) via `guppylang.emulator`

## CRITICAL RULES — Read Before Writing Any Guppy Code

### 1. Every function needs the `@guppy` decorator and full type annotations

```python
from guppylang import guppy

@guppy
def my_func(x: int, q: qubit) -> bool:
    ...
```

Never omit type annotations — Guppy will not compile without them.

### 2. Qubit ownership is enforced at compile time

- **Qubits are linear types**: they must be used exactly once (consumed or returned).
- **Unitary gates BORROW** qubits (modify in-place, don't consume).
- **Measurement and discard CONSUME** qubits (require ownership).
- **Function arguments are BORROWED by default** — to consume an argument, annotate with `@owned`.
- **You cannot pass the same qubit twice** to a single function call: `cx(q, q)` is a compile error.
- **You cannot use a qubit after it's consumed**: measuring then gating is a compile error.
- **Qubits must not be leaked**: every owned qubit must be consumed or returned.

```python
from guppylang.std.builtins import owned
from guppylang.std.quantum import qubit, h, measure, discard

@guppy
def consumes_qubit(q: qubit @owned) -> bool:
    h(q)
    return measure(q)  # consumes q

@guppy
def borrows_qubit(q: qubit) -> None:
    h(q)  # borrows q, does not consume
```

### 3. Arrays have static sizes tracked in types

```python
from guppylang.std.builtins import array

@guppy
def f() -> array[int, 3]:
    return array(1, 2, 3)
```

- Type signature: `array[ElementType, Size]` — size is REQUIRED.
- No negative indexing or slicing.
- Arrays of qubits are linear and must be discarded with `discard_array()`.
- Use `array.copy()` for copyable element types; qubit arrays cannot be copied.

### 4. Use `result()` to extract classical data from quantum programs

```python
from guppylang.std.builtins import result

@guppy
def main() -> None:
    q = qubit()
    h(q)
    result("outcome", measure(q))
```

### 5. Compiling and emulating

```python
# Type-check only
my_func.check()

# Compile to HUGR (entrypoint functions only — no arguments)
package = my_func.compile()

# Emulate
sim_result = my_func.emulator(n_qubits=2).stabilizer_sim().with_seed(42).run()
# For multiple shots:
sim_result = my_func.emulator(n_qubits=2).stabilizer_sim().with_shots(1000).run()
```

### 6. Key differences from Python

- **64-bit integers** (not arbitrary precision). Use `nat` for unsigned.
- **No try/except** — use `Option[T]` for error handling.
- **No classes at runtime** — use `@guppy.struct` for custom types.
- **No negative indexing**, no slicing on arrays.
- **No closures or partial application** currently supported.
- **`tuple()` constructor not available** — use literal syntax `(a, b, c)`.
- **Only single ownership/borrow** of mutable objects.

## Reference Files

For detailed information, consult these reference files in this skill directory:

| File | Contents |
|------|----------|
| `references/imports_and_setup.md` | Standard imports, installation, project setup |
| `references/types_and_data.md` | All data types: int, float, nat, bool, str, array, tuple, struct, qubit, Option |
| `references/ownership_and_linearity.md` | Linear types, borrowing, @owned, qubit lifecycle |
| `references/functions_and_control_flow.md` | Functions, higher-order functions, overloading, if/else/for/while, recursion |
| `references/quantum_operations.md` | All quantum gates, measurement, reset, discard, functional variants |
| `references/comptime.md` | Compile-time expressions, @guppy.comptime, metaprogramming |
| `references/emulator.md` | Selene emulator API, running simulations, retrieving results |
| `references/patterns.md` | Common patterns: Bell states, teleportation, GHZ, repeat-until-success, QEC |
| `examples/README.md` | Index of 9 runnable example scripts from the official docs |
| `examples/01_ghz_and_graph_state.py` | GHZ & graph state prep with comptime and networkx |
| `examples/02_quantum_teleportation.py` | Teleportation with @owned and feedforward |
| `examples/03_repeat_until_success.py` | RUS protocol with loops and measurement |
| `examples/04_control_flow.py` | if/else, for, while, recursion, mid-circuit measurement |
| `examples/05_postselection.py` | exit(), panic(), structs, parity checking |
| `examples/06_state_result_debugging.py` | Statevector debugging with state_result() |
| `examples/07_comptime_metaprogramming.py` | comptime expressions, @guppy.comptime, factories |
| `examples/08_ownership_and_linearity.py` | Borrowing, @owned, discard, common errors |
| `examples/09_repetition_code_qec.py` | 3-qubit repetition code QEC workflow |
| `examples/10_parameterized_angle_TQ` | A two-qubit parameterized gate native on Quantinuum Systems |

## Quick-Start Template

```python
from guppylang import guppy
from guppylang.std.builtins import result, array, owned
from guppylang.std.quantum import qubit, h, cx, measure, discard

@guppy
def my_quantum_program() -> None:
    # Allocate qubits
    q0, q1 = qubit(), qubit()

    # Apply gates (borrowing)
    h(q0)
    cx(q0, q1)

    # Measure and record results
    result("q0", measure(q0))
    result("q1", measure(q1))

# Type-check
my_quantum_program.check()

# Emulate
sim = my_quantum_program.emulator(n_qubits=2).with_seed(1).with_shots(100)
print(list(sim.run().results))
```
