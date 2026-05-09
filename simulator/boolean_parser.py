"""
Boolean Expression Parser and Evaluator
Supports: AND, OR, NOT, XOR, XNOR, NAND, NOR
Operators: &, |, ~, ^, +, ·
"""

import re
from typing import Set, Dict


class BooleanExpression:
    """
    Parse and evaluate Boolean expressions.

    Syntax:
        AND  →  A & B  or  A * B  or  A AND B
        OR   →  A | B  or  A + B  or  A OR B
        NOT  →  ~A  or  !A  or  NOT A
        XOR  →  A ^ B  or  A XOR B
        NAND →  A NAND B
        NOR  →  A NOR B
        XNOR →  A XNOR B

    Parentheses are supported.
    """

    def __init__(self, expression: str):
        self.original = expression
        self.normalized = self._normalize(expression)
        self.variables: Set[str] = self._extract_variables(self.normalized)

    # ─── Normalization ────────────────────────────────────────────

    def _normalize(self, expr: str) -> str:
        """Convert human-friendly expression to Python-evaluable form."""
        expr = expr.strip()
        # Replace word operators (case-insensitive)
        expr = re.sub(r'\bXNOR\b', ' XNOR ', expr, flags=re.IGNORECASE)
        expr = re.sub(r'\bXOR\b',  ' ^ ',   expr, flags=re.IGNORECASE)
        expr = re.sub(r'\bNAND\b', ' NAND ', expr, flags=re.IGNORECASE)
        expr = re.sub(r'\bNOR\b',  ' NOR ',  expr, flags=re.IGNORECASE)
        expr = re.sub(r'\bAND\b',  ' & ',    expr, flags=re.IGNORECASE)
        expr = re.sub(r'\bOR\b',   ' | ',    expr, flags=re.IGNORECASE)
        expr = re.sub(r'\bNOT\b',  ' ~ ',    expr, flags=re.IGNORECASE)
        # Replace dot/asterisk with &
        expr = expr.replace('*', '&').replace('·', '&')
        # Replace ! with ~
        expr = expr.replace('!', '~')
        # Replace + with |
        expr = expr.replace('+', '|')
        return expr

    def _extract_variables(self, expr: str) -> Set[str]:
        """Extract all single-letter or word variables from expression."""
        # Remove operators and special chars, find identifiers
        tokens = re.findall(r'\b([A-Za-z_][A-Za-z0-9_]*)\b', expr)
        keywords = {'XNOR', 'NAND', 'NOR', 'AND', 'OR', 'NOT', 'XOR'}
        return {t for t in tokens if t.upper() not in keywords}

    # ─── Evaluation ───────────────────────────────────────────────

    def evaluate(self, assignment: Dict[str, int]) -> int:
        """
        Evaluate expression with given variable assignments.
        assignment: e.g. {'A': 1, 'B': 0}
        """
        expr = self.normalized

        # Handle XNOR (not native Python)
        xnor_pattern = re.compile(r'(\w+)\s+XNOR\s+(\w+)')
        while xnor_pattern.search(expr):
            expr = xnor_pattern.sub(
                lambda m: f'(int(not (int({m.group(1)}) ^ int({m.group(2)}))))',
                expr
            )

        # Handle NAND
        nand_pattern = re.compile(r'(\w+)\s+NAND\s+(\w+)')
        while nand_pattern.search(expr):
            expr = nand_pattern.sub(
                lambda m: f'(int(not (int({m.group(1)}) & int({m.group(2)}))))',
                expr
            )

        # Handle NOR
        nor_pattern = re.compile(r'(\w+)\s+NOR\s+(\w+)')
        while nor_pattern.search(expr):
            expr = nor_pattern.sub(
                lambda m: f'(int(not (int({m.group(1)}) | int({m.group(2)}))))',
                expr
            )

        # Build eval namespace
        namespace = {k: int(v) for k, v in assignment.items()}
        # Convert ~ (bitwise NOT) to Python boolean NOT for single-bit values
        # Replace ~VAR with (1 - VAR) style for proper binary semantics
        import re as _re
        expr = _re.sub(r'~\s*(\w+)', r'(1-int(\1))', expr)
        expr = _re.sub(r'~\s*\(', r'(1-int(', expr)

        try:
            result = eval(expr, {"__builtins__": {}, "int": int}, namespace)
            return int(bool(result))
        except Exception as e:
            raise ValueError(f"Cannot evaluate expression '{self.original}': {e}")

    def __str__(self):
        return self.original
