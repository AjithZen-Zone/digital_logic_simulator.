"""
Main Menu — Digital Logic Gate Simulator
Interactive CLI interface.
"""

import sys
import os

# ──── Color helpers ────────────────────────
class C:
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    GREEN  = "\033[92m"
    CYAN   = "\033[96m"
    YELLOW = "\033[93m"
    RED    = "\033[91m"
    MAGENTA= "\033[95m"
    BLUE   = "\033[94m"
    DIM    = "\033[2m"

def color(text, *codes):
    return "".join(codes) + str(text) + C.RESET

def hr(char="─", width=55):
    print(color(char * width, C.DIM))

def banner():
    print()
    hr("═")
    print(color("  ⚡  DIGITAL LOGIC GATE SIMULATOR", C.BOLD, C.CYAN))
    print(color("       Gates · Flip-Flops · K-Maps · Minimization", C.DIM))
    hr("═")

def prompt(msg):
    return input(color(f"\n  ▶ {msg}: ", C.YELLOW)).strip()

def info(msg):
    print(color(f"  ✔ {msg}", C.GREEN))

def error(msg):
    print(color(f"  ✖ {msg}", C.RED))

def header(msg):
    print()
    hr()
    print(color(f"  {msg}", C.BOLD, C.MAGENTA))
    hr()


# ──── Sub-menus ────────────────────────────

class GateMenu:
    def run(self):
        from simulator.gates import create_gate, GATE_MAP
        from simulator.truth_table import generate_truth_table_gate, print_truth_table

        header("Single Gate Simulator")
        print(color(f"  Available gates: {', '.join(GATE_MAP.keys())}", C.CYAN))

        gate_type = prompt("Enter gate type").upper()
        if gate_type not in GATE_MAP:
            error(f"Unknown gate: {gate_type}")
            return

        gate = create_gate(gate_type)

        if gate_type in ("NOT", "BUFFER"):
            num_inputs = 1
        else:
            try:
                num_inputs = int(prompt("Number of inputs (2–4)"))
                if not 2 <= num_inputs <= 4:
                    raise ValueError
            except ValueError:
                error("Invalid input count.")
                return

        inputs = []
        for i in range(num_inputs):
            v = prompt(f"Input {i+1} (0 or 1)")
            if v not in ("0", "1"):
                error("Only 0 or 1 accepted.")
                return
            inputs.append(int(v))

        output = gate.evaluate(*inputs)
        print()
        info(f"{gate_type}({', '.join(map(str, inputs))}) = {color(output, C.BOLD, C.GREEN)}")
        print(color(f"  Propagation delay: {gate.delay_ns} ns", C.DIM))

        show_tt = prompt("Show full truth table? (y/n)").lower()
        if show_tt == "y":
            table = generate_truth_table_gate(gate_type, num_inputs)
            print_truth_table(table)


class TruthTableMenu:
    def run(self):
        from simulator.truth_table import (
            generate_truth_table_gate, generate_truth_table_expression,
            print_truth_table
        )
        from simulator.gates import GATE_MAP

        header("Truth Table Generator")
        print(color("  1. Built-in gate", C.CYAN))
        print(color("  2. Boolean expression", C.CYAN))
        choice = prompt("Choice")

        if choice == "1":
            print(color(f"  Gates: {', '.join(GATE_MAP.keys())}", C.DIM))
            gate_type = prompt("Gate type").upper()
            if gate_type not in GATE_MAP:
                error("Unknown gate.")
                return
            if gate_type in ("NOT", "BUFFER"):
                num_in = 1
            else:
                try:
                    num_in = int(prompt("Inputs (2–4)"))
                except ValueError:
                    error("Invalid.")
                    return
            table = generate_truth_table_gate(gate_type, num_in)
            print_truth_table(table)

        elif choice == "2":
            print(color("  Examples: A & B, ~A | B, A XOR B & C, (A | B) & ~C", C.DIM))
            expr = prompt("Expression")
            try:
                table = generate_truth_table_expression(expr)
                print_truth_table(table)
            except Exception as e:
                error(f"Error: {e}")
        else:
            error("Invalid choice.")


class KMapMenu:
    def run(self):
        from simulator.kmap import KarnaughMap, kmap_from_expression

        header("Karnaugh Map Simplification")
        print(color("  1. Enter minterms manually", C.CYAN))
        print(color("  2. From Boolean expression", C.CYAN))
        choice = prompt("Choice")

        if choice == "1":
            try:
                num_vars = int(prompt("Number of variables (2–4)"))
                if num_vars not in (2, 3, 4):
                    raise ValueError
            except ValueError:
                error("Must be 2, 3, or 4.")
                return

            max_m = 2 ** num_vars - 1
            minterms_str = prompt(f"Enter minterms (0–{max_m}), comma-separated")
            try:
                minterms = [int(x.strip()) for x in minterms_str.split(",")]
            except ValueError:
                error("Invalid minterms.")
                return

            dc_str = prompt("Don't-care minterms (press Enter to skip)").strip()
            dont_cares = []
            if dc_str:
                try:
                    dont_cares = [int(x.strip()) for x in dc_str.split(",")]
                except ValueError:
                    error("Invalid don't-cares.")
                    return

            try:
                kmap = KarnaughMap(num_vars, minterms, dont_cares)
            except ValueError as e:
                error(str(e))
                return

            kmap.display()
            simplified = kmap.simplify()
            print()
            info(f"Simplified SOP: {color(simplified, C.BOLD, C.GREEN)}")

        elif choice == "2":
            print(color("  Supports 2–4 variable expressions.", C.DIM))
            expr = prompt("Boolean expression")
            try:
                kmap = kmap_from_expression(expr)
                kmap.display()
                simplified = kmap.simplify()
                print()
                info(f"Simplified SOP: {color(simplified, C.BOLD, C.GREEN)}")
            except Exception as e:
                error(f"Error: {e}")
        else:
            error("Invalid choice.")


class FlipFlopMenu:
    def run(self):
        from simulator.gates import SRFlipFlop, DFlipFlop, JKFlipFlop, TFlipFlop

        FF_MAP = {
            "SR": SRFlipFlop,
            "D":  DFlipFlop,
            "JK": JKFlipFlop,
            "T":  TFlipFlop,
        }

        header("Sequential Logic — Flip-Flops")
        print(color(f"  Types: {', '.join(FF_MAP.keys())}", C.CYAN))
        ff_type = prompt("Flip-flop type").upper()

        if ff_type not in FF_MAP:
            error("Unknown flip-flop.")
            return

        ff = FF_MAP[ff_type]()
        print()
        info(f"Created {ff_type} Flip-Flop. Current state: Q={ff.Q}, Q'={ff.Q_bar}")

        INPUT_PROMPTS = {
            "SR": ["S (Set 0/1)", "R (Reset 0/1)"],
            "D":  ["D (Data 0/1)"],
            "JK": ["J (0/1)", "K (0/1)"],
            "T":  ["T (Toggle 0/1)"],
        }

        INPUT_KEYS = {
            "SR": ["S", "R"],
            "D":  ["D"],
            "JK": ["J", "K"],
            "T":  ["T"],
        }

        while True:
            print()
            clock = prompt("Clock pulse? (y to clock, r to reset, q to quit)").lower()
            if clock == "q":
                break
            elif clock == "r":
                ff.reset()
                info(f"Reset. Q={ff.Q}, Q'={ff.Q_bar}")
                continue
            elif clock != "y":
                continue

            inputs = {}
            for label, key in zip(INPUT_PROMPTS[ff_type], INPUT_KEYS[ff_type]):
                v = prompt(label)
                if v not in ("0", "1"):
                    error("Only 0 or 1.")
                    break
                inputs[key] = int(v)
            else:
                result = ff.clock(**inputs)
                print()
                info(f"After clock: {result}")


class CircuitMenu:
    def run(self):
        from simulator.circuit import PRESET_CIRCUITS
        from itertools import product

        header("Circuit Simulator")
        print(color("  Preset circuits:", C.CYAN))
        names = list(PRESET_CIRCUITS.keys())
        for i, name in enumerate(names, 1):
            print(color(f"    {i}. {name}", C.CYAN))

        try:
            idx = int(prompt("Select circuit (number)")) - 1
            if idx < 0 or idx >= len(names):
                raise ValueError
        except ValueError:
            error("Invalid selection.")
            return

        circuit_fn = PRESET_CIRCUITS[names[idx]]
        circuit = circuit_fn()
        circuit.describe()

        print()
        run_all = prompt("Simulate all input combinations? (y/n)").lower()

        if run_all == "y":
            inputs_names = circuit.input_names
            print()
            # Header
            header_row = " | ".join(inputs_names + circuit.output_names) + " | Delay(ns)"
            print(f"  {header_row}")
            print(f"  {'─' * len(header_row)}")

            for combo in product([0, 1], repeat=len(inputs_names)):
                assignment = dict(zip(inputs_names, combo))
                result = circuit.simulate(assignment)
                vals = [str(assignment[k]) for k in inputs_names]
                vals += [str(result["outputs"].get(k, "?")) for k in circuit.output_names]
                vals.append(f"{result['total_propagation_delay_ns']:.1f}")
                print("  " + " | ".join(f"{v:^{max(4, len(h))}}" for v, h in zip(vals, inputs_names + circuit.output_names + ["Delay(ns)"])))
        else:
            assignment = {}
            for inp in circuit.input_names:
                v = prompt(f"Input {inp} (0/1)")
                if v not in ("0", "1"):
                    error("Invalid.")
                    return
                assignment[inp] = int(v)

            result = circuit.simulate(assignment)
            print()
            info(f"Outputs: {result['outputs']}")
            print(color(f"  Total propagation delay: {result['total_propagation_delay_ns']} ns", C.DIM))


class MinimizationMenu:
    def run(self):
        from simulator.minimization import minimize_expression, quine_mccluskey

        header("Logic Minimization (Quine-McCluskey)")
        print(color("  1. Minimize a Boolean expression", C.CYAN))
        print(color("  2. Enter minterms directly", C.CYAN))
        choice = prompt("Choice")

        if choice == "1":
            print(color("  Example: A & ~B | A & B & ~C", C.DIM))
            expr = prompt("Expression")
            try:
                original, minimized = minimize_expression(expr)
                print()
                info(f"Original  : {original}")
                info(f"Minimized : {color(minimized, C.BOLD, C.GREEN)}")
            except Exception as e:
                error(f"Error: {e}")

        elif choice == "2":
            try:
                num_vars = int(prompt("Number of variables (2–4)"))
                if num_vars not in (2, 3, 4):
                    raise ValueError
            except ValueError:
                error("Must be 2, 3, or 4.")
                return

            max_m = 2 ** num_vars - 1
            minterms_str = prompt(f"Minterms (0–{max_m}), comma-separated")
            try:
                minterms = [int(x.strip()) for x in minterms_str.split(",")]
            except ValueError:
                error("Invalid minterms.")
                return

            dc_str = prompt("Don't-cares (press Enter to skip)")
            dont_cares = []
            if dc_str.strip():
                try:
                    dont_cares = [int(x.strip()) for x in dc_str.split(",")]
                except ValueError:
                    error("Invalid don't-cares.")
                    return

            try:
                result = quine_mccluskey(minterms, dont_cares, num_vars)
                print()
                info(f"Minimized SOP: {color(result, C.BOLD, C.GREEN)}")
            except Exception as e:
                error(f"Error: {e}")
        else:
            error("Invalid choice.")


class BitwiseMenu:
    def run(self):
        from simulator.bitwise_ops import print_all_bitwise, print_bitwise_op

        header("Bitwise Operations")
        print(color("  1. All operations on two numbers", C.CYAN))
        print(color("  2. Single operation", C.CYAN))
        choice = prompt("Choice")

        if choice == "1":
            try:
                a = int(prompt("Value A (decimal or 0b/0x prefix)"), 0)
                b = int(prompt("Value B (decimal or 0b/0x prefix)"), 0)
                bits = int(prompt("Bit width (8/16/32)"))
                if bits not in (8, 16, 32):
                    bits = 8
            except ValueError:
                error("Invalid input.")
                return
            print_all_bitwise(a, b, bits)

        elif choice == "2":
            ops = ["AND", "OR", "XOR", "NAND", "NOR", "XNOR", "NOT"]
            print(color(f"  Operations: {', '.join(ops)}", C.DIM))
            op = prompt("Operation").upper()
            try:
                a = int(prompt("Value A (decimal or 0b/0x prefix)"), 0)
                b = None
                if op != "NOT":
                    b = int(prompt("Value B (decimal or 0b/0x prefix)"), 0)
                bits = int(prompt("Bit width (8/16/32)"))
                if bits not in (8, 16, 32):
                    bits = 8
            except ValueError:
                error("Invalid input.")
                return
            if b is not None:
                print_bitwise_op(op, a, b, bits)
            else:
                from simulator.bitwise_ops import bitwise_not, to_binary_string
                result = bitwise_not(a, bits)
                info(f"NOT {to_binary_string(a, bits)} = {to_binary_string(result, bits)} ({result})")
        else:
            error("Invalid choice.")


# ──── Main Menu ────────────────────────────

class MainMenu:
    MENU_ITEMS = [
        ("1", "Single Gate Simulator",         GateMenu),
        ("2", "Truth Table Generator",          TruthTableMenu),
        ("3", "K-Map Simplification",           KMapMenu),
        ("4", "Sequential Logic (Flip-Flops)",  FlipFlopMenu),
        ("5", "Circuit Simulator",              CircuitMenu),
        ("6", "Logic Minimization (QM)",        MinimizationMenu),
        ("7", "Bitwise Operations",             BitwiseMenu),
        ("q", "Quit",                           None),
    ]

    def run(self):
        while True:
            banner()
            for key, label, _ in self.MENU_ITEMS:
                marker = "  →" if key != "q" else "  ·"
                print(color(f"{marker} [{key}] {label}", C.CYAN if key != "q" else C.DIM))

            choice = prompt("Select option").lower()

            matched = False
            for key, label, menu_cls in self.MENU_ITEMS:
                if choice == key:
                    matched = True
                    if key == "q":
                        print(color("\n  Goodbye! ⚡\n", C.BOLD, C.CYAN))
                        sys.exit(0)
                    try:
                        menu_cls().run()
                    except KeyboardInterrupt:
                        print()
                        info("Returning to main menu...")
                    except Exception as e:
                        error(f"Unexpected error: {e}")
                    break

            if not matched:
                error("Invalid option. Try again.")

            input(color("\n  [Press Enter to continue]", C.DIM))
