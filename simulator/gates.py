"""
Core Logic Gates and Flip-Flops with propagation delay simulation.
"""

from abc import ABC, abstractmethod
from typing import List, Optional
import time


# ─────────────────────────────────────────
#  Base Gate
# ─────────────────────────────────────────

class Gate(ABC):
    """Abstract base class for all logic gates."""

    def __init__(self, name: str, delay_ns: float = 10.0):
        self.name = name
        self.delay_ns = delay_ns          # propagation delay in nanoseconds
        self._inputs: List[int] = []
        self._output: Optional[int] = None

    @abstractmethod
    def compute(self, *inputs: int) -> int:
        """Compute the gate output given binary inputs."""
        pass

    def evaluate(self, *inputs: int) -> int:
        """Evaluate gate (simulates propagation delay)."""
        if not all(i in (0, 1) for i in inputs):
            raise ValueError(f"Gate '{self.name}' received non-binary input: {inputs}")
        self._inputs = list(inputs)
        # Simulate propagation delay (scaled down: 1 ns = 0.0000001 s)
        time.sleep(self.delay_ns * 1e-9)
        self._output = self.compute(*inputs)
        return self._output

    def __repr__(self):
        return f"{self.__class__.__name__}(name={self.name!r}, delay={self.delay_ns}ns)"


# ─────────────────────────────────────────
#  Basic Gates
# ─────────────────────────────────────────

class ANDGate(Gate):
    def __init__(self, name="AND", delay_ns=10.0):
        super().__init__(name, delay_ns)

    def compute(self, *inputs: int) -> int:
        return int(all(i == 1 for i in inputs))


class ORGate(Gate):
    def __init__(self, name="OR", delay_ns=10.0):
        super().__init__(name, delay_ns)

    def compute(self, *inputs: int) -> int:
        return int(any(i == 1 for i in inputs))


class NOTGate(Gate):
    def __init__(self, name="NOT", delay_ns=5.0):
        super().__init__(name, delay_ns)

    def compute(self, *inputs: int) -> int:
        if len(inputs) != 1:
            raise ValueError("NOT gate takes exactly 1 input.")
        return int(not inputs[0])


class NANDGate(Gate):
    def __init__(self, name="NAND", delay_ns=10.0):
        super().__init__(name, delay_ns)

    def compute(self, *inputs: int) -> int:
        return int(not all(i == 1 for i in inputs))


class NORGate(Gate):
    def __init__(self, name="NOR", delay_ns=10.0):
        super().__init__(name, delay_ns)

    def compute(self, *inputs: int) -> int:
        return int(not any(i == 1 for i in inputs))


class XORGate(Gate):
    def __init__(self, name="XOR", delay_ns=12.0):
        super().__init__(name, delay_ns)

    def compute(self, *inputs: int) -> int:
        result = 0
        for i in inputs:
            result ^= i
        return result


class XNORGate(Gate):
    def __init__(self, name="XNOR", delay_ns=12.0):
        super().__init__(name, delay_ns)

    def compute(self, *inputs: int) -> int:
        result = 0
        for i in inputs:
            result ^= i
        return int(not result)


class BUFFERGate(Gate):
    def __init__(self, name="BUFFER", delay_ns=5.0):
        super().__init__(name, delay_ns)

    def compute(self, *inputs: int) -> int:
        if len(inputs) != 1:
            raise ValueError("BUFFER gate takes exactly 1 input.")
        return inputs[0]


# ─────────────────────────────────────────
#  Gate Factory
# ─────────────────────────────────────────

GATE_MAP = {
    "AND":    ANDGate,
    "OR":     ORGate,
    "NOT":    NOTGate,
    "NAND":   NANDGate,
    "NOR":    NORGate,
    "XOR":    XORGate,
    "XNOR":   XNORGate,
    "BUFFER": BUFFERGate,
}


def create_gate(gate_type: str, name: str = "", delay_ns: float = None) -> Gate:
    gate_type = gate_type.upper()
    if gate_type not in GATE_MAP:
        raise ValueError(f"Unknown gate type '{gate_type}'. Valid: {list(GATE_MAP.keys())}")
    cls = GATE_MAP[gate_type]
    kwargs = {"name": name or gate_type}
    if delay_ns is not None:
        kwargs["delay_ns"] = delay_ns
    return cls(**kwargs)


# ─────────────────────────────────────────
#  Flip-Flops (Sequential Logic)
# ─────────────────────────────────────────

class FlipFlop(ABC):
    """Abstract base for flip-flops."""

    def __init__(self, name: str):
        self.name = name
        self.Q: int = 0       # current state
        self.Q_bar: int = 1   # complement

    def _set_state(self, q: int):
        self.Q = q
        self.Q_bar = int(not q)

    @abstractmethod
    def clock(self, **inputs) -> dict:
        pass

    def reset(self):
        self._set_state(0)

    def state(self) -> dict:
        return {"Q": self.Q, "Q_bar": self.Q_bar}


class SRFlipFlop(FlipFlop):
    """SR (Set-Reset) Flip-Flop."""

    def __init__(self, name="SR-FF"):
        super().__init__(name)

    def clock(self, S: int, R: int, **_) -> dict:
        if S == 1 and R == 1:
            return {"Q": "X", "Q_bar": "X", "note": "Invalid state (S=R=1)"}
        elif S == 1:
            self._set_state(1)
        elif R == 1:
            self._set_state(0)
        # else S=R=0 → no change
        return self.state()


class DFlipFlop(FlipFlop):
    """D (Data) Flip-Flop."""

    def __init__(self, name="D-FF"):
        super().__init__(name)

    def clock(self, D: int, **_) -> dict:
        self._set_state(D)
        return self.state()


class JKFlipFlop(FlipFlop):
    """JK Flip-Flop."""

    def __init__(self, name="JK-FF"):
        super().__init__(name)

    def clock(self, J: int, K: int, **_) -> dict:
        if J == 1 and K == 1:
            self._set_state(int(not self.Q))   # toggle
        elif J == 1:
            self._set_state(1)
        elif K == 1:
            self._set_state(0)
        # else J=K=0 → no change
        return self.state()


class TFlipFlop(FlipFlop):
    """T (Toggle) Flip-Flop."""

    def __init__(self, name="T-FF"):
        super().__init__(name)

    def clock(self, T: int, **_) -> dict:
        if T == 1:
            self._set_state(int(not self.Q))
        return self.state()
