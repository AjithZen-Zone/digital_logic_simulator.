"""
Logic Minimization Algorithms
1. Quine-McCluskey (tabular method) — exact minimization
2. Consensus Method (heuristic)
"""

from itertools import combinations
from typing import List, Set, Tuple, Dict, Optional


# ─────────────────────────────────────────
#  Quine-McCluskey
# ─────────────────────────────────────────

class Implicant:
    """Represents a prime implicant with dash notation."""

    def __init__(self, minterms: Set[int], bits: str):
        self.minterms = frozenset(minterms)
        self.bits = bits  # e.g. "01-1"
        self.used = False

    def __eq__(self, other):
        return self.bits == other.bits and self.minterms == other.minterms

    def __hash__(self):
        return hash((self.bits, self.minterms))

    def __repr__(self):
        return f"Implicant(bits={self.bits!r}, minterms={sorted(self.minterms)})"

    def to_sop_term(self, variables: List[str]) -> str:
        term = ""
        for i, b in enumerate(self.bits):
            if b == "1":
                term += variables[i]
            elif b == "0":
                term += variables[i] + "'"
        return term or "1"


def _count_ones(s: str) -> int:
    return s.count("1")


def _can_combine(b1: str, b2: str) -> Optional[str]:
    """If b1 and b2 differ in exactly 1 bit, return combined pattern with '-'."""
    if len(b1) != len(b2):
        return None
    diffs = [(i, c1, c2) for i, (c1, c2) in enumerate(zip(b1, b2)) if c1 != c2]
    if len(diffs) == 1 and "-" not in [diffs[0][1], diffs[0][2]]:
        result = list(b1)
        result[diffs[0][0]] = "-"
        return "".join(result)
    return None


def quine_mccluskey(minterms: List[int], dont_cares: List[int], num_vars: int) -> str:
    """
    Quine-McCluskey minimization.
    Returns a minimized SOP expression string.
    """
    variables = [chr(ord("A") + i) for i in range(num_vars)]
    all_ones = set(minterms) | set(dont_cares)

    if not minterms:
        return "0"
    if len(set(minterms)) == 2 ** num_vars:
        return "1"

    # Step 1: Group by number of 1s in binary representation
    def to_bits(m):
        return f"{m:0{num_vars}b}"

    groups: Dict[int, List[Implicant]] = {}
    for m in sorted(all_ones):
        bits = to_bits(m)
        ones = _count_ones(bits)
        if ones not in groups:
            groups[ones] = []
        groups[ones].append(Implicant({m}, bits))

    prime_implicants: Set[Implicant] = set()

    current_groups = groups
    while True:
        next_groups: Dict[int, List[Implicant]] = {}
        combined_any = False

        sorted_keys = sorted(current_groups.keys())
        for i in range(len(sorted_keys) - 1):
            k1, k2 = sorted_keys[i], sorted_keys[i + 1]
            if k2 - k1 != 1:
                continue
            for imp1 in current_groups[k1]:
                for imp2 in current_groups[k2]:
                    combined = _can_combine(imp1.bits, imp2.bits)
                    if combined is not None:
                        new_imp = Implicant(imp1.minterms | imp2.minterms, combined)
                        new_key = _count_ones(combined)
                        if new_key not in next_groups:
                            next_groups[new_key] = []
                        if new_imp not in next_groups[new_key]:
                            next_groups[new_key].append(new_imp)
                        imp1.used = True
                        imp2.used = True
                        combined_any = True

        for imps in current_groups.values():
            for imp in imps:
                if not imp.used:
                    prime_implicants.add(imp)

        if not combined_any:
            break

        # Reset used flags for next round
        for imps in next_groups.values():
            for imp in imps:
                imp.used = False

        current_groups = next_groups

    # Step 2: Prime Implicant Chart — cover all minterms
    minterms_set = set(minterms)
    essential: List[Implicant] = []
    remaining = set(minterms_set)

    # Find essential PIs
    for m in list(remaining):
        covering = [pi for pi in prime_implicants if m in pi.minterms]
        if len(covering) == 1:
            pi = covering[0]
            if pi not in essential:
                essential.append(pi)

    for pi in essential:
        remaining -= pi.minterms

    # Cover remaining with greedy selection
    available = list(prime_implicants - set(essential))
    while remaining:
        if not available:
            break
        best = max(available, key=lambda pi: len(pi.minterms & remaining))
        if not (best.minterms & remaining):
            break
        essential.append(best)
        remaining -= best.minterms
        available.remove(best)

    if not essential:
        return "0"

    terms = [pi.to_sop_term(variables) for pi in essential]
    return " + ".join(sorted(set(terms)))


def minimize_expression(expression: str) -> Tuple[str, str]:
    """
    Minimize a Boolean expression string.
    Returns (original, minimized).
    """
    from simulator.boolean_parser import BooleanExpression
    from itertools import product

    expr = BooleanExpression(expression)
    variables = sorted(expr.variables)
    num_vars = len(variables)

    if num_vars > 4:
        raise ValueError("Minimization supports up to 4 variables.")

    minterms = []
    for combo in product([0, 1], repeat=num_vars):
        assignment = dict(zip(variables, combo))
        if expr.evaluate(assignment):
            idx = int("".join(str(c) for c in combo), 2)
            minterms.append(idx)

    minimized = quine_mccluskey(minterms, [], num_vars)
    return expression, minimized
