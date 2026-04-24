# Emulator (Selene) Reference

## Overview

Guppy programs are emulated using the **Selene** emulator, which is bundled with
`guppylang` as of v0.21. The emulator supports stabilizer simulation and
statevector simulation.

## Basic Usage

```python
from guppylang import guppy
from guppylang.std.builtins import result
from guppylang.std.quantum import qubit, h, measure

@guppy
def my_circuit() -> None:
    q = qubit()
    h(q)
    result("m", measure(q))

# Build emulator: specify n_qubits, choose simulator, optionally seed
emulator = my_circuit.emulator(n_qubits=1).stabilizer_sim().with_seed(42)

# Run 
sim_result = emulator.run()

# Run multiple shots
# new emulator: statevector by default, specify seed, specify number of shots
emulator = my_circuit.emulator(n_qubits=1).with_seed(42).with_shots(100)
sim_result = emulator.run()
```

## Accessing Results

```python
# List of QsysShot objects
for shot in sim_result.results:
    print(shot)  # QsysShot(entries=[('m', 0)])

# Collated results as dictionaries
for shot_dict in sim_result.collated_shots():
    print(shot_dict)  # {'m': [0]}
```

## Simulator Options

### Stabilizer Simulator (fast, limited to Clifford circuits)
```python
emulator = my_func.emulator(n_qubits=2).stabilizer_sim()
```

### Statevector Simulator (general, slower)
```python
emulator = my_func.emulator(n_qubits=2)  # default simulator
```

### Setting a Random Seed
```python
emulator = my_func.emulator(n_qubits=2).stabilizer_sim().with_seed(123)
```

### Setting a Number of Shots
```python
emulator = my_func.emulator(n_qubits=2).with_shots(1000)
```

## EmulatorResult API

| Method | Returns | Description |
|--------|---------|-------------|
| `.results` | `list[QsysShot]` | Raw shot results |
| `.collated_shots()` | `list[dict[str, list]]` | Results grouped by tag per shot |
| `.partial_states()` | `list[list[tuple]]` | State results from `state_result()` calls |
| `.partial_state_dicts()` | `list[dict]` | State results as dictionaries |

## Debug: State Results

Use `state_result()` to capture intermediate statevector snapshots during emulation.

```python
from guppylang.std.debug import state_result

@guppy
def debug_circuit() -> None:
    q = qubit()
    state_result("initial", q)    # Capture |0⟩
    h(q)
    state_result("after_h", q)    # Capture |+⟩
    result("m", measure(q))

sim = debug_circuit.emulator(n_qubits=1).with_seed(1).run()
for tag, vec in sim.partial_states()[0]:
    print(f"{tag}: {vec}")
```

## Result Tag Convention

The `result("tag", value)` function uses a tagging convention:
- Simple tags like `"q1"` are treated as 1-bit registers.
- Tags matching `register[n]` pattern (e.g., `"c[0]"`, `"c[1]"`) are grouped into bit registers.
- Values can be `bool` (0/1), `int`, `nat`, `float`.

```python
@guppy
def tagged_results() -> None:
    q0, q1 = qubit(), qubit()
    h(q0)
    cx(q0, q1)
    result("c[0]", measure(q0))
    result("c[1]", measure(q1))
```

## Full Example: Bell State Statistics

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

sim = bell_state.emulator(n_qubits=2).stabilizer_sim().with_seed(1)
data = sim.run()

from collections import Counter
outcomes = Counter()
for shot in data.collated_shots():
    key = (shot["q0"][0], shot["q1"][0])
    outcomes[key] += 1

print(outcomes)
# Expected: roughly 50/50 split between (0,0) and (1,1)
```
