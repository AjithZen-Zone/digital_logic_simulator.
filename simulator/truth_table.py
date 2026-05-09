"""
Truth Table Generator
- Generate truth tables for any gate or Boolean expression
- Supports multi-input gates
"""

from itertools import product
from typing import List, Callable, Optional
from simulator.gates import create_gate, GATE_MAP
from simulator.boolean_parser import BooleanExpression


def generate_truth_table_gate(gate_type: str, num_inputs: int = 2) -> dict:
    """Generate a truth table for a built-in gate."""
    gate = create_gate(gate_type)
    gate_type = gate_type.upper()

    # NOT and BUFFER only take 1 input
    if gate_type in ("NOT", "BUFFER"):
        num_inputs = 1

    var_names = [chr(ord('A') + i) for i in range(num_inputs)]
    rows = []

    for combo in product([0, 1], repeat=num_inputs):
        output = gate.compute(*combo)
        row = dict(zip(var_names, combo))
        row["Output"] = output
        rows.append(row)

    return {
        "gate": gate_type,
        "inputs": var_names,
        "rows": rows
    }


def generate_truth_table_expression(expression: str) -> dict:
    """Generate a truth table for a Boolean expression string."""
    expr = BooleanExpression(expression)
    variables = sorted(expr.variables)
    rows = []

    for combo in product([0, 1], repeat=len(variables)):
        assignment = dict(zip(variables, combo))
        output = expr.evaluate(assignment)
        row = dict(assignment)
        row["Output"] = output
        rows.append(row)

    return {
        "expression": expression,
        "inputs": variables,
        "rows": rows
    }


def print_truth_table(table: dict):
    """Pretty-print a truth table."""
    inputs = table["inputs"]
    rows = table["rows"]

    header = " | ".join(inputs + ["Output"])
    separator = "-+-".join(["-" * max(len(col), 6) for col in inputs + ["Output"]])

    title = table.get("gate") or table.get("expression", "")
    print(f"\n  Truth Table: {title}")
    print(f"  {separator}")
    print(f"  {header}")
    print(f"  {separator}")

    for row in rows:
        vals = [str(row[i]) for i in inputs] + [str(row["Output"])]
        print("  " + " | ".join(f"{v:^{max(len(k), 6)}}" for v, k in zip(vals, inputs + ["Output"])))
    print(f"  {separator}\n")
