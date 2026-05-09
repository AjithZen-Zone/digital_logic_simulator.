"""
Unit Tests — Digital Logic Gate Simulator
Run: python -m pytest tests/ -v
  or: python tests/test_all.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import unittest
from simulator.gates import (
    ANDGate, ORGate, NOTGate, NANDGate, NORGate, XORGate, XNORGate, BUFFERGate,
    DFlipFlop, JKFlipFlop, SRFlipFlop, TFlipFlop, create_gate
)
from simulator.boolean_parser import BooleanExpression
from simulator.truth_table import generate_truth_table_gate, generate_truth_table_expression
from simulator.kmap import KarnaughMap, kmap_from_expression
from simulator.minimization import quine_mccluskey, minimize_expression
from simulator.bitwise_ops import (
    bitwise_and, bitwise_or, bitwise_not, bitwise_xor,
    bitwise_nand, bitwise_nor, bitwise_xnor,
    logical_shift_left, logical_shift_right,
    count_ones, get_bit, set_bit, clear_bit, toggle_bit
)
from simulator.circuit import Circuit, build_half_adder, build_full_adder, build_2to1_mux


# ─── Gate Tests ───────────────────────────────────────────────────

class TestGates(unittest.TestCase):

    def test_and(self):
        g = ANDGate()
        self.assertEqual(g.compute(0, 0), 0)
        self.assertEqual(g.compute(1, 0), 0)
        self.assertEqual(g.compute(1, 1), 1)

    def test_or(self):
        g = ORGate()
        self.assertEqual(g.compute(0, 0), 0)
        self.assertEqual(g.compute(1, 0), 1)

    def test_not(self):
        g = NOTGate()
        self.assertEqual(g.compute(0), 1)
        self.assertEqual(g.compute(1), 0)

    def test_nand(self):
        g = NANDGate()
        self.assertEqual(g.compute(1, 1), 0)
        self.assertEqual(g.compute(1, 0), 1)

    def test_nor(self):
        g = NORGate()
        self.assertEqual(g.compute(0, 0), 1)
        self.assertEqual(g.compute(1, 0), 0)

    def test_xor(self):
        g = XORGate()
        self.assertEqual(g.compute(0, 0), 0)
        self.assertEqual(g.compute(1, 0), 1)
        self.assertEqual(g.compute(1, 1), 0)

    def test_xnor(self):
        g = XNORGate()
        self.assertEqual(g.compute(0, 0), 1)
        self.assertEqual(g.compute(1, 0), 0)
        self.assertEqual(g.compute(1, 1), 1)

    def test_buffer(self):
        g = BUFFERGate()
        self.assertEqual(g.compute(0), 0)
        self.assertEqual(g.compute(1), 1)

    def test_create_gate_factory(self):
        for gt in ["AND", "OR", "NOT", "NAND", "NOR", "XOR", "XNOR", "BUFFER"]:
            g = create_gate(gt)
            self.assertIsNotNone(g)

    def test_create_gate_invalid(self):
        with self.assertRaises(ValueError):
            create_gate("INVALID")

    def test_gate_invalid_input(self):
        g = ANDGate()
        with self.assertRaises(ValueError):
            g.evaluate(0, 2)


# ─── Flip-Flop Tests ──────────────────────────────────────────────

class TestFlipFlops(unittest.TestCase):

    def test_d_flipflop(self):
        ff = DFlipFlop()
        ff.clock(D=1)
        self.assertEqual(ff.Q, 1)
        self.assertEqual(ff.Q_bar, 0)
        ff.clock(D=0)
        self.assertEqual(ff.Q, 0)

    def test_sr_flipflop_set(self):
        ff = SRFlipFlop()
        ff.clock(S=1, R=0)
        self.assertEqual(ff.Q, 1)

    def test_sr_flipflop_reset(self):
        ff = SRFlipFlop()
        ff.clock(S=1, R=0)
        ff.clock(S=0, R=1)
        self.assertEqual(ff.Q, 0)

    def test_sr_flipflop_invalid(self):
        ff = SRFlipFlop()
        result = ff.clock(S=1, R=1)
        self.assertIn("note", result)

    def test_jk_flipflop_toggle(self):
        ff = JKFlipFlop()
        initial = ff.Q
        ff.clock(J=1, K=1)
        self.assertEqual(ff.Q, int(not initial))
        ff.clock(J=1, K=1)
        self.assertEqual(ff.Q, initial)

    def test_t_flipflop(self):
        ff = TFlipFlop()
        ff.clock(T=1)
        self.assertEqual(ff.Q, 1)
        ff.clock(T=1)
        self.assertEqual(ff.Q, 0)
        ff.clock(T=0)
        self.assertEqual(ff.Q, 0)  # no change

    def test_reset(self):
        ff = DFlipFlop()
        ff.clock(D=1)
        ff.reset()
        self.assertEqual(ff.Q, 0)


# ─── Boolean Parser Tests ─────────────────────────────────────────

class TestBooleanParser(unittest.TestCase):

    def test_and_expr(self):
        expr = BooleanExpression("A & B")
        self.assertEqual(expr.evaluate({"A": 1, "B": 1}), 1)
        self.assertEqual(expr.evaluate({"A": 1, "B": 0}), 0)

    def test_or_expr(self):
        expr = BooleanExpression("A | B")
        self.assertEqual(expr.evaluate({"A": 0, "B": 0}), 0)
        self.assertEqual(expr.evaluate({"A": 1, "B": 0}), 1)

    def test_not_expr(self):
        expr = BooleanExpression("~A")
        self.assertEqual(expr.evaluate({"A": 0}), 1)
        self.assertEqual(expr.evaluate({"A": 1}), 0)

    def test_complex_expr(self):
        expr = BooleanExpression("(A | B) & ~C")
        self.assertEqual(expr.evaluate({"A": 1, "B": 0, "C": 0}), 1)
        self.assertEqual(expr.evaluate({"A": 1, "B": 0, "C": 1}), 0)

    def test_word_operators(self):
        expr = BooleanExpression("A AND B OR NOT C")
        self.assertEqual(expr.evaluate({"A": 1, "B": 1, "C": 0}), 1)

    def test_xor(self):
        expr = BooleanExpression("A XOR B")
        self.assertEqual(expr.evaluate({"A": 1, "B": 0}), 1)
        self.assertEqual(expr.evaluate({"A": 1, "B": 1}), 0)

    def test_variable_extraction(self):
        expr = BooleanExpression("A & B & C")
        self.assertEqual(expr.variables, {"A", "B", "C"})


# ─── Truth Table Tests ────────────────────────────────────────────

class TestTruthTable(unittest.TestCase):

    def test_and_gate_truth_table(self):
        table = generate_truth_table_gate("AND", 2)
        rows = table["rows"]
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[3]["Output"], 1)  # 1&1=1

    def test_not_gate_truth_table(self):
        table = generate_truth_table_gate("NOT", 1)
        self.assertEqual(table["rows"][0]["Output"], 1)  # NOT 0 = 1
        self.assertEqual(table["rows"][1]["Output"], 0)

    def test_expression_truth_table(self):
        table = generate_truth_table_expression("A & B")
        self.assertEqual(len(table["rows"]), 4)


# ─── K-Map Tests ──────────────────────────────────────────────────

class TestKMap(unittest.TestCase):

    def test_2var_simplification(self):
        kmap = KarnaughMap(2, [2, 3])  # A=1 → A
        result = kmap.simplify()
        self.assertIn("A", result)

    def test_3var_kmap(self):
        kmap = KarnaughMap(3, [0, 1, 2, 3])  # A=0 → A'
        result = kmap.simplify()
        self.assertTrue(len(result) > 0)

    def test_all_ones(self):
        kmap = KarnaughMap(2, [0, 1, 2, 3])
        self.assertEqual(kmap.simplify(), "1")

    def test_no_minterms(self):
        kmap = KarnaughMap(2, [])
        self.assertEqual(kmap.simplify(), "0")

    def test_from_expression(self):
        kmap = kmap_from_expression("A & B")
        result = kmap.simplify()
        self.assertIsNotNone(result)

    def test_invalid_vars(self):
        with self.assertRaises(ValueError):
            KarnaughMap(5, [0])

    def test_invalid_minterm(self):
        with self.assertRaises(ValueError):
            KarnaughMap(2, [10])


# ─── Minimization Tests ───────────────────────────────────────────

class TestMinimization(unittest.TestCase):

    def test_qm_basic(self):
        result = quine_mccluskey([0, 1, 2, 3], [], 2)
        self.assertEqual(result, "1")

    def test_qm_single(self):
        result = quine_mccluskey([3], [], 2)  # AB
        self.assertIn("A", result)
        self.assertIn("B", result)

    def test_minimize_expression(self):
        orig, minimized = minimize_expression("A & B | A & ~B")
        self.assertIn("A", minimized)

    def test_qm_empty(self):
        result = quine_mccluskey([], [], 2)
        self.assertEqual(result, "0")


# ─── Bitwise Tests ────────────────────────────────────────────────

class TestBitwiseOps(unittest.TestCase):

    def test_and(self):
        self.assertEqual(bitwise_and(0b1010, 0b1100), 0b1000)

    def test_or(self):
        self.assertEqual(bitwise_or(0b1010, 0b1100), 0b1110)

    def test_xor(self):
        self.assertEqual(bitwise_xor(0b1010, 0b1100), 0b0110)

    def test_not_8bit(self):
        self.assertEqual(bitwise_not(0b00001111, 8), 0b11110000)

    def test_nand(self):
        self.assertEqual(bitwise_nand(0xFF, 0xFF, 8), 0x00)

    def test_nor(self):
        self.assertEqual(bitwise_nor(0x00, 0x00, 8), 0xFF)

    def test_shift_left(self):
        self.assertEqual(logical_shift_left(0b00000001, 3, 8), 0b00001000)

    def test_shift_right(self):
        self.assertEqual(logical_shift_right(0b00001000, 3), 0b00000001)

    def test_count_ones(self):
        self.assertEqual(count_ones(0b10110100), 4)

    def test_get_bit(self):
        self.assertEqual(get_bit(0b1010, 1), 1)
        self.assertEqual(get_bit(0b1010, 0), 0)

    def test_set_bit(self):
        self.assertEqual(set_bit(0b1010, 0), 0b1011)

    def test_clear_bit(self):
        self.assertEqual(clear_bit(0b1011, 0), 0b1010)

    def test_toggle_bit(self):
        self.assertEqual(toggle_bit(0b1010, 0), 0b1011)
        self.assertEqual(toggle_bit(0b1011, 0), 0b1010)


# ─── Circuit Tests ────────────────────────────────────────────────

class TestCircuit(unittest.TestCase):

    def test_half_adder_0_0(self):
        c = build_half_adder()
        r = c.simulate({"A": 0, "B": 0})
        self.assertEqual(r["outputs"]["Sum"], 0)
        self.assertEqual(r["outputs"]["Carry"], 0)

    def test_half_adder_1_1(self):
        c = build_half_adder()
        r = c.simulate({"A": 1, "B": 1})
        self.assertEqual(r["outputs"]["Sum"], 0)
        self.assertEqual(r["outputs"]["Carry"], 1)

    def test_full_adder(self):
        c = build_full_adder()
        r = c.simulate({"A": 1, "B": 1, "Cin": 1})
        self.assertEqual(r["outputs"]["Sum"], 1)
        self.assertEqual(r["outputs"]["Carry"], 1)

    def test_mux_select_0(self):
        c = build_2to1_mux()
        r = c.simulate({"A": 1, "B": 0, "S": 0})
        self.assertEqual(r["outputs"]["Y"], 1)  # A selected

    def test_mux_select_1(self):
        c = build_2to1_mux()
        r = c.simulate({"A": 1, "B": 0, "S": 1})
        self.assertEqual(r["outputs"]["Y"], 0)  # B selected

    def test_propagation_delay(self):
        c = build_half_adder()
        r = c.simulate({"A": 1, "B": 1})
        self.assertGreater(r["total_propagation_delay_ns"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
