"""
Circuit Simulator
- Class-based gate modeling
- Wire connections between gates
- Propagation delay tracking
- Supports combinational and sequential circuits
"""

from typing import Dict, List, Optional, Tuple, Any
import time
from simulator.gates import Gate, create_gate, FlipFlop, DFlipFlop, JKFlipFlop, SRFlipFlop, TFlipFlop


class Wire:
    """Represents a connection between gates."""

    def __init__(self, name: str):
        self.name = name
        self.value: Optional[int] = None

    def drive(self, value: int):
        self.value = value

    def read(self) -> Optional[int]:
        return self.value

    def __repr__(self):
        return f"Wire({self.name!r}, value={self.value})"


class CircuitNode:
    """A node in the circuit: gate + its input/output wires."""

    def __init__(self, gate: Gate, input_wires: List[Wire], output_wire: Wire):
        self.gate = gate
        self.input_wires = input_wires
        self.output_wire = output_wire
        self.evaluated_at: Optional[float] = None
        self.propagation_delay_ns: float = gate.delay_ns

    def evaluate(self) -> Tuple[int, float]:
        """Evaluate this node. Returns (output, cumulative_delay_ns)."""
        inputs = [w.read() for w in self.input_wires]
        if any(v is None for v in inputs):
            raise RuntimeError(f"Gate '{self.gate.name}' has undriven inputs: {inputs}")
        t0 = time.perf_counter()
        output = self.gate.compute(*inputs)
        self.output_wire.drive(output)
        self.evaluated_at = time.perf_counter() - t0
        return output, self.propagation_delay_ns


class Circuit:
    """
    Combinational / sequential circuit composed of gates and wires.

    Usage:
        c = Circuit("Half Adder")
        c.add_input("A")
        c.add_input("B")
        c.add_gate("XOR", "XOR1", inputs=["A", "B"], output="Sum")
        c.add_gate("AND", "AND1", inputs=["A", "B"], output="Carry")
        result = c.simulate({"A": 1, "B": 1})
    """

    def __init__(self, name: str = "Circuit"):
        self.name = name
        self.wires: Dict[str, Wire] = {}
        self.nodes: List[CircuitNode] = []
        self.input_names: List[str] = []
        self.output_names: List[str] = []
        self._flip_flops: Dict[str, FlipFlop] = {}

    # ─── Builder API ──────────────────────────────────────────────

    def add_input(self, name: str):
        """Declare an input wire."""
        self.input_names.append(name)
        self.wires[name] = Wire(name)

    def add_output(self, name: str):
        """Declare an output wire (must already exist)."""
        self.output_names.append(name)

    def _get_or_create_wire(self, name: str) -> Wire:
        if name not in self.wires:
            self.wires[name] = Wire(name)
        return self.wires[name]

    def add_gate(self, gate_type: str, gate_name: str,
                 inputs: List[str], output: str,
                 delay_ns: float = None):
        """Add a gate to the circuit."""
        gate = create_gate(gate_type, gate_name, delay_ns)
        in_wires = [self._get_or_create_wire(n) for n in inputs]
        out_wire = self._get_or_create_wire(output)
        node = CircuitNode(gate, in_wires, out_wire)
        self.nodes.append(node)

    def add_flip_flop(self, ff_type: str, name: str):
        """Add a flip-flop to the circuit."""
        ff_map = {
            "SR": SRFlipFlop,
            "D":  DFlipFlop,
            "JK": JKFlipFlop,
            "T":  TFlipFlop,
        }
        ff_type = ff_type.upper()
        if ff_type not in ff_map:
            raise ValueError(f"Unknown flip-flop type '{ff_type}'")
        self._flip_flops[name] = ff_map[ff_type](name)

    # ─── Simulation ───────────────────────────────────────────────

    def simulate(self, inputs: Dict[str, int]) -> Dict[str, Any]:
        """
        Drive inputs and evaluate all gates in topological order.
        Returns output wire values and propagation info.
        """
        # Drive inputs
        for name, value in inputs.items():
            if name not in self.wires:
                self.wires[name] = Wire(name)
            self.wires[name].drive(value)

        # Evaluate nodes (assumes they were added in topological order)
        total_delay = 0.0
        gate_log = []

        for node in self.nodes:
            output, delay = node.evaluate()
            total_delay += delay
            gate_log.append({
                "gate": node.gate.name,
                "type": node.gate.__class__.__name__,
                "inputs": {w.name: w.value for w in node.input_wires},
                "output": {node.output_wire.name: output},
                "delay_ns": delay,
            })

        # Collect outputs
        result = {}
        for name in self.output_names:
            result[name] = self.wires[name].read()

        # If no outputs declared, return all non-input wires
        if not result:
            for name, wire in self.wires.items():
                if name not in inputs:
                    result[name] = wire.read()

        return {
            "outputs": result,
            "total_propagation_delay_ns": total_delay,
            "gate_log": gate_log,
        }

    def simulate_flip_flop(self, ff_name: str, clock_inputs: Dict[str, int]) -> dict:
        """Clock a flip-flop and return its new state."""
        if ff_name not in self._flip_flops:
            raise ValueError(f"No flip-flop named '{ff_name}'")
        ff = self._flip_flops[ff_name]
        return ff.clock(**clock_inputs)

    def reset_flip_flops(self):
        """Reset all flip-flops to 0."""
        for ff in self._flip_flops.values():
            ff.reset()

    # ─── Info ─────────────────────────────────────────────────────

    def describe(self):
        """Print circuit description."""
        print(f"\n  Circuit: {self.name}")
        print(f"  Inputs : {self.input_names}")
        print(f"  Outputs: {self.output_names}")
        print(f"  Gates  : {len(self.nodes)}")
        for node in self.nodes:
            ins = [w.name for w in node.input_wires]
            out = node.output_wire.name
            print(f"    [{node.gate.__class__.__name__}] {node.gate.name}: {ins} → {out}  (delay={node.gate.delay_ns}ns)")
        if self._flip_flops:
            print(f"  Flip-Flops: {list(self._flip_flops.keys())}")


# ─────────────────────────────────────────
#  Preset Circuits
# ─────────────────────────────────────────

def build_half_adder() -> Circuit:
    c = Circuit("Half Adder")
    c.add_input("A")
    c.add_input("B")
    c.add_gate("XOR", "XOR1", ["A", "B"], "Sum")
    c.add_gate("AND", "AND1", ["A", "B"], "Carry")
    c.add_output("Sum")
    c.add_output("Carry")
    return c


def build_full_adder() -> Circuit:
    c = Circuit("Full Adder")
    c.add_input("A")
    c.add_input("B")
    c.add_input("Cin")
    c.add_gate("XOR", "XOR1", ["A", "B"],    "AB_xor")
    c.add_gate("XOR", "XOR2", ["AB_xor", "Cin"], "Sum")
    c.add_gate("AND", "AND1", ["A", "B"],    "AB_and")
    c.add_gate("AND", "AND2", ["AB_xor", "Cin"], "AB_Cin_and")
    c.add_gate("OR",  "OR1",  ["AB_and", "AB_Cin_and"], "Carry")
    c.add_output("Sum")
    c.add_output("Carry")
    return c


def build_2to1_mux() -> Circuit:
    c = Circuit("2-to-1 Multiplexer")
    c.add_input("A")
    c.add_input("B")
    c.add_input("S")      # Select
    c.add_gate("NOT",  "NOT_S",  ["S"],          "S_bar")
    c.add_gate("AND",  "AND_A",  ["A", "S_bar"], "A_gated")
    c.add_gate("AND",  "AND_B",  ["B", "S"],     "B_gated")
    c.add_gate("OR",   "OR_out", ["A_gated", "B_gated"], "Y")
    c.add_output("Y")
    return c


PRESET_CIRCUITS = {
    "half_adder": build_half_adder,
    "full_adder": build_full_adder,
    "mux_2to1":   build_2to1_mux,
}
