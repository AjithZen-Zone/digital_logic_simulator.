/**
 * LogicLab UI Controller
 */

document.addEventListener('DOMContentLoaded', () => {
    const { GATES, BooleanParser, QM } = window.LogicLab;

    // ──── State ──────────────────────────────────────────────
    let activeTab = 'gates';
    let gateState = {
        type: 'AND',
        inputCount: 2,
        inputs: [1, 1, 0, 0]
    };

    // ──── Tab Navigation ─────────────────────────────────────
    const navLinks = document.querySelectorAll('.nav-links li');
    const tabContents = document.querySelectorAll('.tab-content');

    navLinks.forEach(link => {
        link.addEventListener('click', () => {
            const tabId = link.getAttribute('data-tab');
            switchTab(tabId);
        });
    });

    function switchTab(tabId) {
        activeTab = tabId;
        navLinks.forEach(l => l.classList.toggle('active', l.getAttribute('data-tab') === tabId));
        tabContents.forEach(c => c.classList.toggle('hidden', c.id !== tabId));
    }

    // ──── Single Gate UI ─────────────────────────────────────
    const gateTypeSelect = document.getElementById('gate-type');
    const inputCountButtons = document.querySelectorAll('#input-count-group button');
    const gateInputsContainer = document.getElementById('gate-inputs');
    const gateOutputEl = document.getElementById('gate-output');
    const gateSymbolContainer = document.getElementById('gate-symbol-svg');

    gateTypeSelect.addEventListener('change', (e) => {
        gateState.type = e.target.value;
        updateGateUI();
    });

    inputCountButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            inputCountButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            gateState.inputCount = parseInt(btn.getAttribute('data-val'));
            updateGateUI();
        });
    });

    function updateGateUI() {
        // Handle NOT/BUFFER special case
        if (gateState.type === 'NOT' || gateState.type === 'BUFFER') {
            document.getElementById('input-count-group').style.display = 'none';
            gateState.inputCount = 1;
        } else {
            document.getElementById('input-count-group').style.display = 'block';
        }

        // Generate input switches
        gateInputsContainer.innerHTML = '';
        for (let i = 0; i < gateState.inputCount; i++) {
            const item = document.createElement('div');
            item.className = 'switch-item';
            item.innerHTML = `
                <span>Input ${String.fromCharCode(65 + i)}</span>
                <div class="segmented-control mini">
                    <button class="${gateState.inputs[i] === 0 ? 'active' : ''}" data-bit="0">0</button>
                    <button class="${gateState.inputs[i] === 1 ? 'active' : ''}" data-bit="1">1</button>
                </div>
            `;
            
            const btns = item.querySelectorAll('button');
            btns.forEach(b => {
                b.addEventListener('click', () => {
                    btns.forEach(x => x.classList.remove('active'));
                    b.classList.add('active');
                    gateState.inputs[i] = parseInt(b.getAttribute('data-bit'));
                    evaluateGate();
                });
            });
            
            gateInputsContainer.appendChild(item);
        }

        updateGateSVG();
        evaluateGate();
    }

    function evaluateGate() {
        const activeInputs = gateState.inputs.slice(0, gateState.inputCount);
        const result = GATES[gateState.type](activeInputs);
        gateOutputEl.textContent = result;
        gateOutputEl.style.color = result === 1 ? 'var(--accent-cyan)' : 'var(--text-secondary)';
        gateOutputEl.style.textShadow = result === 1 ? 'var(--glow-cyan)' : 'none';
    }

    function updateGateSVG() {
        const type = gateState.type;
        // Simple placeholder SVG icons
        const svgs = {
            AND: `<svg width="120" height="80"><path d="M20 10 L60 10 A30 30 0 0 1 60 70 L20 70 Z" fill="none" stroke="var(--accent-cyan)" stroke-width="4"/><line x1="10" y1="25" x2="20" y2="25" stroke="var(--accent-cyan)" stroke-width="3"/><line x1="10" y1="55" x2="20" y2="55" stroke="var(--accent-cyan)" stroke-width="3"/><line x1="90" y1="40" x2="110" y2="40" stroke="var(--accent-cyan)" stroke-width="3"/></svg>`,
            OR: `<svg width="120" height="80"><path d="M20 10 Q40 10 60 10 Q90 40 60 70 Q40 70 20 70 Q35 40 20 10 Z" fill="none" stroke="var(--accent-cyan)" stroke-width="4"/><line x1="10" y1="25" x2="23" y2="25" stroke="var(--accent-cyan)" stroke-width="3"/><line x1="10" y1="55" x2="23" y2="55" stroke="var(--accent-cyan)" stroke-width="3"/><line x1="85" y1="40" x2="110" y2="40" stroke="var(--accent-cyan)" stroke-width="3"/></svg>`,
            NOT: `<svg width="120" height="80"><path d="M30 15 L70 40 L30 65 Z" fill="none" stroke="var(--accent-cyan)" stroke-width="4"/><circle cx="78" cy="40" r="6" fill="none" stroke="var(--accent-cyan)" stroke-width="3"/><line x1="10" y1="40" x2="30" y2="40" stroke="var(--accent-cyan)" stroke-width="3"/><line x1="84" y1="40" x2="110" y2="40" stroke="var(--accent-cyan)" stroke-width="3"/></svg>`,
            XOR: `<svg width="120" height="80"><path d="M15 10 Q30 40 15 70" fill="none" stroke="var(--accent-cyan)" stroke-width="4"/><path d="M25 10 Q45 10 65 10 Q95 40 65 70 Q45 70 25 70 Q40 40 25 10 Z" fill="none" stroke="var(--accent-cyan)" stroke-width="4"/><line x1="5" y1="25" x2="18" y2="25" stroke="var(--accent-cyan)" stroke-width="3"/><line x1="5" y1="55" x2="18" y2="55" stroke="var(--accent-cyan)" stroke-width="3"/><line x1="90" y1="40" x2="110" y2="40" stroke="var(--accent-cyan)" stroke-width="3"/></svg>`
        };
        gateSymbolContainer.innerHTML = svgs[type] || svgs.AND;
    }

    // ──── Truth Table UI ─────────────────────────────────────
    const ttExprInput = document.getElementById('tt-expression');
    const ttBtn = document.getElementById('btn-gen-tt');
    const ttOutput = document.getElementById('tt-output');

    ttBtn.addEventListener('click', () => {
        const exprStr = ttExprInput.value.trim();
        if (!exprStr) return;

        try {
            const parser = new BooleanParser(exprStr);
            const vars = parser.variables;
            const numCombos = Math.pow(2, vars.length);

            // Build header
            let head = `<tr>${vars.map(v => `<th>${v}</th>`).join('')}<th>Result</th></tr>`;
            ttOutput.querySelector('thead').innerHTML = head;

            // Build body
            let body = '';
            for (let i = 0; i < numCombos; i++) {
                const combo = i.toString(2).padStart(vars.length, '0').split('').map(Number);
                const assignment = {};
                vars.forEach((v, idx) => assignment[v] = combo[idx]);
                
                const result = parser.evaluate(assignment);
                body += `<tr>${combo.map(c => `<td>${c}</td>`).join('')}<td style="color: ${result === 1 ? 'var(--accent-cyan)' : 'inherit'}">${result}</td></tr>`;
            }
            ttOutput.querySelector('tbody').innerHTML = body;
        } catch (e) {
            alert("Error: " + e.message);
        }
    });

    // ──── K-Map UI ───────────────────────────────────────────
    const kmapBtn = document.getElementById('btn-gen-kmap');
    const kmapGrid = document.getElementById('kmap-grid-container');
    const kmapResult = document.getElementById('kmap-result');
    const kmapVars = document.getElementById('kmap-vars');
    const kmapMinterms = document.getElementById('kmap-minterms');

    kmapBtn.addEventListener('click', () => {
        const vars = parseInt(kmapVars.value);
        const minterms = kmapMinterms.value.split(',').map(s => parseInt(s.trim())).filter(n => !isNaN(n));
        
        // Render Grid
        const size = Math.pow(2, vars);
        const cols = vars === 4 ? 4 : (vars === 3 ? 4 : 2);
        kmapGrid.style.gridTemplateColumns = `repeat(${cols}, 1fr)`;
        
        kmapGrid.innerHTML = '';
        for (let i = 0; i < size; i++) {
            const cell = document.createElement('div');
            cell.className = `kmap-cell ${minterms.includes(i) ? 'active' : ''}`;
            cell.textContent = minterms.includes(i) ? '1' : '0';
            cell.setAttribute('data-idx', i);
            cell.addEventListener('click', () => {
                // Toggle minterm logic could go here
            });
            kmapGrid.appendChild(cell);
        }

        // Simplify
        try {
            const minimized = QM.minimize(minterms, [], vars);
            kmapResult.textContent = minimized;
        } catch (e) {
            kmapResult.textContent = "Error";
        }
    });

    // ──── Minimizer UI ───────────────────────────────────────
    const qmExprInput = document.getElementById('qm-expression');
    const qmBtn = document.getElementById('btn-minimize');
    const qmOrig = document.getElementById('qm-orig');
    const qmMin = document.getElementById('qm-min');

    qmBtn.addEventListener('click', () => {
        const exprStr = qmExprInput.value.trim();
        if (!exprStr) return;

        try {
            const parser = new BooleanParser(exprStr);
            const vars = parser.variables;
            const minterms = [];
            
            for (let i = 0; i < Math.pow(2, vars.length); i++) {
                const combo = i.toString(2).padStart(vars.length, '0').split('').map(Number);
                const assignment = {};
                vars.forEach((v, idx) => assignment[v] = combo[idx]);
                if (parser.evaluate(assignment)) minterms.push(i);
            }

            const minimized = QM.minimize(minterms, [], vars.length);
            qmOrig.textContent = exprStr;
            qmMin.textContent = minimized;
        } catch (e) {
            alert(e.message);
        }
    });

    // Initialize
    updateGateUI();
});
