/**
 * LogicLab Core Algorithms
 * Ported from Python digital_logic_simulator
 */

// ──── Gates & Logic ──────────────────────────────────────────

const GATES = {
    AND: (ins) => ins.reduce((a, b) => a & b, 1),
    OR: (ins) => ins.reduce((a, b) => a | b, 0),
    NOT: (ins) => ins[0] === 0 ? 1 : 0,
    NAND: (ins) => ins.reduce((a, b) => a & b, 1) === 0 ? 1 : 0,
    NOR: (ins) => ins.reduce((a, b) => a | b, 0) === 0 ? 1 : 0,
    XOR: (ins) => ins.reduce((a, b) => a ^ b, 0),
    XNOR: (ins) => ins.reduce((a, b) => a ^ b, 0) === 0 ? 1 : 0,
    BUFFER: (ins) => ins[0]
};

// ──── Boolean Parser ─────────────────────────────────────────

class BooleanParser {
    constructor(expression) {
        this.original = expression;
        this.normalized = this.normalize(expression);
        this.variables = this.extractVariables(this.normalized);
    }

    normalize(expr) {
        let e = expr.trim();
        // Replace words
        e = e.replace(/\bXNOR\b/gi, ' XNOR ');
        e = e.replace(/\bXOR\b/gi, ' ^ ');
        e = e.replace(/\bNAND\b/gi, ' NAND ');
        e = e.replace(/\bNOR\b/gi, ' NOR ');
        e = e.replace(/\bAND\b/gi, ' & ');
        e = e.replace(/\bOR\b/gi, ' | ');
        e = e.replace(/\bNOT\b/gi, ' ~ ');
        // Symbols
        e = e.replace(/\*/g, '&').replace(/·/g, '&');
        e = e.replace(/!/g, '~').replace(/\+/g, '|');
        return e;
    }

    extractVariables(expr) {
        const tokens = expr.match(/\b([A-Za-z_][A-Za-z0-9_]*)\b/g) || [];
        const keywords = new Set(['XNOR', 'NAND', 'NOR', 'AND', 'OR', 'NOT', 'XOR']);
        const vars = new Set();
        tokens.forEach(t => {
            if (!keywords.has(t.toUpperCase())) vars.add(t);
        });
        return Array.from(vars).sort();
    }

    evaluate(assignment) {
        let expr = this.normalized;

        // Custom operators handling
        // Simple regex-based evaluation for basic boolean ops
        // For production, a proper AST parser is better, but this matches the Python logic's behavior
        
        // Handle NOT (~A)
        // We replace ~A with (1-A)
        expr = expr.replace(/~\s*([A-Za-z_][A-Za-z0-9_]*)/g, '(1-$1)');
        expr = expr.replace(/~\s*\(/g, '(1-(');

        // Replace vars with values
        for (const [v, val] of Object.entries(assignment)) {
            const re = new RegExp(`\\b${v}\\b`, 'g');
            expr = expr.replace(re, val);
        }

        // Handle custom gates NAND, NOR, XNOR
        // (Simplified: assuming binary ops only for these)
        while (expr.includes('NAND')) expr = expr.replace(/(\d+)\s+NAND\s+(\d+)/g, '(1-($1&$2))');
        while (expr.includes('NOR'))  expr = expr.replace(/(\d+)\s+NOR\s+(\d+)/g,  '(1-($1|$2))');
        while (expr.includes('XNOR')) expr = expr.replace(/(\d+)\s+XNOR\s+(\d+)/g, '(1-($1^$2))');

        try {
            // Using Function instead of eval for slightly better performance/safety
            return !!(new Function(`return (${expr})`)()) ? 1 : 0;
        } catch (e) {
            console.error("Eval error:", e, "Expression:", expr);
            throw e;
        }
    }
}

// ──── Quine-McCluskey ────────────────────────────────────────

class QM {
    static countOnes(s) {
        return (s.match(/1/g) || []).length;
    }

    static canCombine(b1, b2) {
        let diffs = [];
        for (let i = 0; i < b1.length; i++) {
            if (b1[i] !== b2[i]) diffs.push(i);
        }
        if (diffs.length === 1 && b1[diffs[0]] !== '-' && b2[diffs[0]] !== '-') {
            let res = b1.split('');
            res[diffs[0]] = '-';
            return res.join('');
        }
        return null;
    }

    static minimize(minterms, dontCares, numVars) {
        if (minterms.length === 0) return "0";
        if (minterms.length === Math.pow(2, numVars)) return "1";

        const variables = "ABCDEFGHIJKLMNOPQRSTUVWXYZ".split('').slice(0, numVars);
        const allOnes = Array.from(new Set([...minterms, ...dontCares])).sort((a, b) => a - b);
        
        let groups = {};
        allOnes.forEach(m => {
            const bits = m.toString(2).padStart(numVars, '0');
            const ones = this.countOnes(bits);
            if (!groups[ones]) groups[ones] = [];
            groups[ones].push({ bits, minterms: [m], used: false });
        });

        const primeImplicants = new Set();

        let currentGroups = groups;
        while (true) {
            let nextGroups = {};
            let combinedAny = false;

            const sortedKeys = Object.keys(currentGroups).map(Number).sort((a, b) => a - b);
            for (let i = 0; i < sortedKeys.length - 1; i++) {
                const k1 = sortedKeys[i];
                const k2 = sortedKeys[i+1];
                if (k2 - k1 !== 1) continue;

                currentGroups[k1].forEach(imp1 => {
                    currentGroups[k2].forEach(imp2 => {
                        const combined = this.canCombine(imp1.bits, imp2.bits);
                        if (combined) {
                            const newMinterms = Array.from(new Set([...imp1.minterms, ...imp2.minterms])).sort((a,b)=>a-b);
                            const newKey = this.countOnes(combined);
                            if (!nextGroups[newKey]) nextGroups[newKey] = [];
                            
                            // Prevent duplicates
                            if (!nextGroups[newKey].some(x => x.bits === combined)) {
                                nextGroups[newKey].push({ bits: combined, minterms: newMinterms, used: false });
                            }
                            
                            imp1.used = true;
                            imp2.used = true;
                            combinedAny = true;
                        }
                    });
                });
            }

            // Collect PIs
            Object.values(currentGroups).forEach(imps => {
                imps.forEach(imp => {
                    if (!imp.used) primeImplicants.add(JSON.stringify(imp));
                });
            });

            if (!combinedAny) break;
            currentGroups = nextGroups;
        }

        const PIs = Array.from(primeImplicants).map(s => JSON.parse(s));
        
        // Essential PI Search (Simplified)
        let remaining = new Set(minterms);
        let essential = [];

        // Find minterms covered by only one PI
        minterms.forEach(m => {
            const covering = PIs.filter(pi => pi.minterms.includes(m));
            if (covering.length === 1) {
                const pi = covering[0];
                if (!essential.includes(pi)) {
                    essential.push(pi);
                    pi.minterms.forEach(mt => remaining.delete(mt));
                }
            }
        });

        // Greedy cover remaining
        while (remaining.size > 0) {
            const uncoveredPIs = PIs.filter(pi => !essential.includes(pi));
            if (uncoveredPIs.length === 0) break;
            
            const best = uncoveredPIs.reduce((prev, curr) => {
                const prevCover = prev.minterms.filter(m => remaining.has(m)).length;
                const currCover = curr.minterms.filter(m => remaining.has(m)).length;
                return currCover > prevCover ? curr : prev;
            });

            if (best.minterms.filter(m => remaining.has(m)).length === 0) break;

            essential.push(best);
            best.minterms.forEach(mt => remaining.delete(mt));
        }

        const terms = essential.map(pi => {
            let term = "";
            for (let i = 0; i < pi.bits.length; i++) {
                if (pi.bits[i] === '1') term += variables[i];
                else if (pi.bits[i] === '0') term += variables[i] + "'";
            }
            return term || "1";
        });

        return terms.sort().join(" + ");
    }
}

// ──── Exports ────────────────────────────────────────────────

window.LogicLab = {
    GATES,
    BooleanParser,
    QM
};
