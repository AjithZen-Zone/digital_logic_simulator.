# ⚡ Digital Logic Gate Simulator

A full-featured Python terminal simulator for digital logic — gates, flip-flops,
truth tables, K-maps, Quine-McCluskey minimization, and bitwise operations.

---

## 🚀 Quick Start

```bash
python main.py
```

No external dependencies — pure Python 3.7+.

---

## 📦 Project Structure

```
digital_logic_simulator/
│
├── main.py                        ← Entry point
│
├── simulator/
│   ├── gates.py                   ← Gates + Flip-Flops
│   ├── boolean_parser.py          ← Boolean expression parser
│   ├── truth_table.py             ← Truth table generator
│   ├── kmap.py                    ← Karnaugh Map simplification
│   ├── minimization.py            ← Quine-McCluskey algorithm
│   ├── bitwise_ops.py             ← Bitwise operations
│   ├── circuit.py                 ← Class-based circuit simulator
│   └── menu.py                    ← Interactive CLI menu
│
└── tests/
    └── test_all.py                ← Full test suite
```

---

## 🔧 Features

### 1. Single Gate Simulator
- AND, OR, NOT, NAND, NOR, XOR, XNOR, BUFFER
- Multi-input support (up to 4 inputs)
- Propagation delay simulation

### 2. Truth Table Generator
- Any built-in gate with n inputs
- Custom Boolean expressions:
  ```
  A & B        (AND)
  A | B        (OR)
  ~A           (NOT)
  A ^ B        (XOR)
  A XOR B      (word syntax)
  (A | B) & ~C (parentheses)
  A NAND B     (NAND)
  A NOR B      (NOR)
  A XNOR B     (XNOR)
  ```

### 3. K-Map Simplification
- 2, 3, and 4 variable K-maps
- Enter minterms manually or from a Boolean expression
- Displays the grid + simplified SOP expression
- Supports don't-care conditions

### 4. Sequential Logic — Flip-Flops
- SR (Set-Reset)
- D (Data)
- JK
- T (Toggle)
- Interactive clock pulsing with state display

### 5. Circuit Simulator
- Class-based gate + wire modeling
- Preset circuits: Half Adder, Full Adder, 2-to-1 MUX
- Simulate all input combinations
- Propagation delay tracking per gate

### 6. Logic Minimization (Quine-McCluskey)
- Exact two-level minimization
- Enter expression or minterm list
- Handles don't-cares

### 7. Bitwise Operations
- AND, OR, NOT, XOR, NAND, NOR, XNOR
- Logical/Arithmetic shift left/right
- Rotate left/right
- Bit manipulation: get/set/clear/toggle
- 8, 16, or 32-bit width

---

## 🧪 Running Tests

```bash
python tests/test_all.py
```

Or with pytest:
```bash
pip install pytest
pytest tests/ -v
```

---

## 📖 Boolean Expression Syntax

| Operation | Symbols | Words |
|-----------|---------|-------|
| AND       | `&`, `*`, `·` | `AND` |
| OR        | `\|`, `+` | `OR` |
| NOT       | `~`, `!` | `NOT` |
| XOR       | `^` | `XOR` |
| NAND      | — | `NAND` |
| NOR       | — | `NOR` |
| XNOR      | — | `XNOR` |

Parentheses `( )` are supported.

---

## 💡 Examples

**Half Adder output for A=1, B=1:**
- Sum = 0, Carry = 1

**K-Map for minterms 0,1,2,3 (2-var):**
- Simplified: `1`

**Quine-McCluskey for minterms 1,3 (2-var, f=A'B+AB = B):**
- Simplified: `B`

---

MIT License — Built with ❤️ and logic gates.
