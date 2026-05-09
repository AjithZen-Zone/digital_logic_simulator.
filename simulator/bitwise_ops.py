"""
Bitwise Operations Module
- Bitwise AND, OR, NOT, XOR, NAND, NOR, XNOR
- Shift operations
- Bit manipulation utilities
- Works on integers of any width
"""

from typing import List


# ─────────────────────────────────────────
#  Core Bitwise Operations
# ─────────────────────────────────────────

def bitwise_and(a: int, b: int) -> int:
    return a & b

def bitwise_or(a: int, b: int) -> int:
    return a | b

def bitwise_not(a: int, bits: int = 8) -> int:
    mask = (1 << bits) - 1
    return (~a) & mask

def bitwise_xor(a: int, b: int) -> int:
    return a ^ b

def bitwise_nand(a: int, b: int, bits: int = 8) -> int:
    mask = (1 << bits) - 1
    return (~(a & b)) & mask

def bitwise_nor(a: int, b: int, bits: int = 8) -> int:
    mask = (1 << bits) - 1
    return (~(a | b)) & mask

def bitwise_xnor(a: int, b: int, bits: int = 8) -> int:
    mask = (1 << bits) - 1
    return (~(a ^ b)) & mask


# ─────────────────────────────────────────
#  Shift Operations
# ─────────────────────────────────────────

def logical_shift_left(a: int, n: int, bits: int = 8) -> int:
    mask = (1 << bits) - 1
    return (a << n) & mask

def logical_shift_right(a: int, n: int) -> int:
    return a >> n

def arithmetic_shift_right(a: int, n: int, bits: int = 8) -> int:
    """Arithmetic right shift (preserves sign bit)."""
    sign_bit = (a >> (bits - 1)) & 1
    result = a >> n
    if sign_bit:
        # Fill MSBs with 1
        for i in range(bits - n, bits):
            result |= (1 << i)
    return result & ((1 << bits) - 1)

def rotate_left(a: int, n: int, bits: int = 8) -> int:
    n = n % bits
    mask = (1 << bits) - 1
    return ((a << n) | (a >> (bits - n))) & mask

def rotate_right(a: int, n: int, bits: int = 8) -> int:
    n = n % bits
    mask = (1 << bits) - 1
    return ((a >> n) | (a << (bits - n))) & mask


# ─────────────────────────────────────────
#  Bit Manipulation Utilities
# ─────────────────────────────────────────

def count_ones(n: int) -> int:
    """Count number of set bits (popcount)."""
    return bin(n).count("1")

def count_zeros(n: int, bits: int = 8) -> int:
    """Count number of zero bits in n-bit representation."""
    return bits - count_ones(n & ((1 << bits) - 1))

def get_bit(n: int, pos: int) -> int:
    """Get the bit at position pos (0 = LSB)."""
    return (n >> pos) & 1

def set_bit(n: int, pos: int) -> int:
    """Set bit at position pos."""
    return n | (1 << pos)

def clear_bit(n: int, pos: int) -> int:
    """Clear bit at position pos."""
    return n & ~(1 << pos)

def toggle_bit(n: int, pos: int) -> int:
    """Toggle bit at position pos."""
    return n ^ (1 << pos)

def to_binary_string(n: int, bits: int = 8) -> str:
    return f"{n & ((1 << bits) - 1):0{bits}b}"

def to_hex_string(n: int, bits: int = 8) -> str:
    hex_digits = bits // 4
    return f"0x{n & ((1 << bits) - 1):0{hex_digits}X}"


# ─────────────────────────────────────────
#  Pretty Printer
# ─────────────────────────────────────────

def print_bitwise_op(op: str, a: int, b: int = None, bits: int = 8):
    """Print a formatted bitwise operation result."""
    mask = (1 << bits) - 1
    a &= mask
    if b is not None:
        b &= mask

    print(f"\n  ─── Bitwise {op} ({bits}-bit) ───")
    print(f"  A      = {to_binary_string(a, bits)}  ({a})")

    if b is not None:
        print(f"  B      = {to_binary_string(b, bits)}  ({b})")

    ops = {
        "AND":  lambda: bitwise_and(a, b),
        "OR":   lambda: bitwise_or(a, b),
        "XOR":  lambda: bitwise_xor(a, b),
        "NAND": lambda: bitwise_nand(a, b, bits),
        "NOR":  lambda: bitwise_nor(a, b, bits),
        "XNOR": lambda: bitwise_xnor(a, b, bits),
        "NOT":  lambda: bitwise_not(a, bits),
    }

    if op.upper() not in ops:
        print(f"  Unknown operation: {op}")
        return

    result = ops[op.upper()]()
    result &= mask
    print(f"  ─────────────────────────────")
    print(f"  Result = {to_binary_string(result, bits)}  ({result})  [{to_hex_string(result, bits)}]")
    print()


def print_all_bitwise(a: int, b: int, bits: int = 8):
    """Print all bitwise operations for two numbers."""
    mask = (1 << bits) - 1
    a &= mask
    b &= mask

    ops = {
        "AND":  bitwise_and(a, b) & mask,
        "OR":   bitwise_or(a, b) & mask,
        "XOR":  bitwise_xor(a, b) & mask,
        "NAND": bitwise_nand(a, b, bits),
        "NOR":  bitwise_nor(a, b, bits),
        "XNOR": bitwise_xnor(a, b, bits),
        "NOT A": bitwise_not(a, bits),
        "NOT B": bitwise_not(b, bits),
    }

    print(f"\n  ═══ Bitwise Operations ({bits}-bit) ═══")
    print(f"  A = {to_binary_string(a, bits)} ({a})  B = {to_binary_string(b, bits)} ({b})")
    print(f"  {'─'*45}")
    print(f"  {'Operation':<10} {'Binary':>{bits+2}}  Decimal   Hex")
    print(f"  {'─'*45}")
    for op_name, result in ops.items():
        print(f"  {op_name:<10} {to_binary_string(result, bits):>{bits+2}}  {result:<9}  {to_hex_string(result, bits)}")
    print()
