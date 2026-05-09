"""
Karnaugh Map (K-Map) Simplification
Supports 2, 3, and 4 variable K-maps using the Quine-McCluskey inspired grouping.
"""

from itertools import product, combinations
from typing import List, Set, Dict, Tuple, Optional


def _gray_code(n: int) -> List[int]:
    return [i ^ (i >> 1) for i in range(n)]


KMAP_LAYOUT_2VAR = {
    # row: A, col: B
    "rows": ["A=0", "A=1"],
    "cols": ["B=0", "B=1"],
    "cell_order": [(0, 0), (0, 1), (1, 0), (1, 1)],
    "minterm_map": {(0, 0): 0, (0, 1): 1, (1, 0): 2, (1, 1): 3},
}

KMAP_LAYOUT_3VAR = {
    "rows": ["A=0", "A=1"],
    "cols": ["BC=00", "BC=01", "BC=11", "BC=10"],
    "col_gray": [0, 1, 3, 2],
    "minterm_map": {
        (0, 0): 0, (0, 1): 1, (0, 3): 3, (0, 2): 2,
        (1, 0): 4, (1, 1): 5, (1, 3): 7, (1, 2): 6,
    },
}

KMAP_LAYOUT_4VAR = {
    "rows": ["AB=00", "AB=01", "AB=11", "AB=10"],
    "row_gray": [0, 1, 3, 2],
    "cols": ["CD=00", "CD=01", "CD=11", "CD=10"],
    "col_gray": [0, 1, 3, 2],
}


class KarnaughMap:
    """Karnaugh Map for 2–4 variables."""

    def __init__(self, num_vars: int, minterms: List[int], dont_cares: List[int] = None):
        if num_vars not in (2, 3, 4):
            raise ValueError("K-Map supports 2, 3, or 4 variables only.")
        self.num_vars = num_vars
        self.num_cells = 2 ** num_vars
        self.minterms = set(minterms)
        self.dont_cares = set(dont_cares or [])
        self.variables = [chr(ord('A') + i) for i in range(num_vars)]

        # Validate
        all_minterms = self.minterms | self.dont_cares
        if any(m >= self.num_cells or m < 0 for m in all_minterms):
            raise ValueError(f"Minterms must be in range 0–{self.num_cells - 1}")

    # ─── Display ──────────────────────────────────────────────────

    def display(self):
        """Print the K-map grid."""
        print(f"\n  K-Map ({self.num_vars} variables: {', '.join(self.variables)})")

        if self.num_vars == 2:
            self._display_2var()
        elif self.num_vars == 3:
            self._display_3var()
        else:
            self._display_4var()

    def _cell_char(self, minterm: int) -> str:
        if minterm in self.minterms:
            return "1"
        elif minterm in self.dont_cares:
            return "X"
        return "0"

    def _display_2var(self):
        gray_B = [0, 1]
        gray_A = [0, 1]
        print(f"        B=0  B=1")
        for a in gray_A:
            row = f"  A={a} |"
            for b in gray_B:
                m = a * 2 + b
                row += f"  {self._cell_char(m)}  |"
            print(row)

    def _display_3var(self):
        cols = [0, 1, 3, 2]  # Gray code BC
        print("         BC=00 BC=01 BC=11 BC=10")
        for a in [0, 1]:
            row = f"  A={a}  |"
            for bc in cols:
                m = a * 4 + bc
                row += f"   {self._cell_char(m)}  |"
            print(row)

    def _display_4var(self):
        row_gray = [0, 1, 3, 2]
        col_gray = [0, 1, 3, 2]
        header = "          " + "  ".join(f"CD={c:02b}" for c in col_gray)
        print(header)
        for ab in row_gray:
            row = f"  AB={ab:02b}  |"
            for cd in col_gray:
                m = ab * 4 + cd
                row += f"  {self._cell_char(m)}  |"
            print(row)

    # ─── Simplification (Petrick / Prime Implicant Method) ────────

    def simplify(self) -> str:
        """Return a simplified SOP Boolean expression."""
        ones = self.minterms | self.dont_cares
        if not self.minterms:
            return "0"
        if len(self.minterms) == self.num_cells:
            return "1"

        prime_implicants = self._find_prime_implicants(ones)
        essential = self._select_essential(prime_implicants)

        if not essential:
            return "0"

        terms = [self._implicant_to_term(pi) for pi in essential]
        return " + ".join(terms)

    def _find_prime_implicants(self, ones: Set[int]) -> List[Set[int]]:
        """Group minterms into prime implicants."""
        # Start with individual minterms
        groups = [{m} for m in ones]
        prime_implicants = []
        found_new = True

        while found_new:
            found_new = False
            used = set()
            new_groups = []

            for i, g1 in enumerate(groups):
                for j, g2 in enumerate(groups):
                    if i >= j:
                        continue
                    combined = g1 | g2
                    if self._can_combine(g1, g2):
                        if frozenset(combined) not in [frozenset(g) for g in new_groups]:
                            new_groups.append(combined)
                        used.add(i)
                        used.add(j)
                        found_new = True

            for i, g in enumerate(groups):
                if i not in used:
                    if not any(g <= set(p) for p in prime_implicants):
                        prime_implicants.append(g)

            groups = new_groups

        # Add remaining groups
        for g in groups:
            if not any(g <= set(p) for p in prime_implicants):
                prime_implicants.append(g)

        return prime_implicants

    def _can_combine(self, g1: Set[int], g2: Set[int]) -> bool:
        """Check if two groups differ by exactly one bit and are same size power-of-2."""
        if len(g1) != len(g2):
            return False
        l1, l2 = sorted(g1), sorted(g2)
        # Must cover a power-of-2 size
        combined = sorted(g1 | g2)
        n = len(combined)
        if n == 0 or (n & (n - 1)) != 0:
            return False
        # Check if XOR of representative minterms is power of 2
        for a, b in zip(l1, l2):
            xor = a ^ b
            if xor == 0 or (xor & (xor - 1)) != 0:
                return False
        return True

    def _select_essential(self, prime_implicants: List[Set[int]]) -> List[Set[int]]:
        """Select essential prime implicants that cover all minterms."""
        remaining = set(self.minterms)
        selected = []

        # Find essential PIs (cover a minterm no other PI covers)
        for m in list(remaining):
            covers = [pi for pi in prime_implicants if m in pi]
            if len(covers) == 1:
                pi = covers[0]
                if pi not in selected:
                    selected.append(pi)

        # Cover remaining minterms greedily
        for pi in selected:
            remaining -= pi

        # Greedy cover remaining
        while remaining:
            best = max(prime_implicants, key=lambda pi: len(pi & remaining))
            if not (best & remaining):
                break
            selected.append(best)
            remaining -= best

        return selected

    def _implicant_to_term(self, implicant: Set[int]) -> str:
        """Convert an implicant (set of minterms) to a Boolean term."""
        minterms = sorted(implicant)
        num_bits = self.num_vars
        bits = [list(f"{m:0{num_bits}b}") for m in minterms]

        # Find which bits are constant
        term_bits = []
        for bit_pos in range(num_bits):
            vals = set(b[bit_pos] for b in bits)
            if len(vals) == 1:
                term_bits.append((bit_pos, vals.pop()))
            else:
                term_bits.append((bit_pos, None))

        literals = []
        for pos, val in term_bits:
            var = self.variables[pos]
            if val == "1":
                literals.append(var)
            elif val == "0":
                literals.append(f"{var}'")
            # None = eliminated variable

        return "".join(literals) if literals else "1"


def kmap_from_expression(expression: str) -> KarnaughMap:
    """Build a K-map from a Boolean expression string."""
    from simulator.boolean_parser import BooleanExpression
    from itertools import product as iproduct

    expr = BooleanExpression(expression)
    variables = sorted(expr.variables)
    num_vars = len(variables)

    if num_vars not in (2, 3, 4):
        raise ValueError("K-Map only supports expressions with 2–4 variables.")

    minterms = []
    for combo in iproduct([0, 1], repeat=num_vars):
        assignment = dict(zip(variables, combo))
        if expr.evaluate(assignment):
            index = int("".join(str(c) for c in combo), 2)
            minterms.append(index)

    return KarnaughMap(num_vars, minterms)
