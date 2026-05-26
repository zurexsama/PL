import streamlit as st
import streamlit.components.v1 as components
import requests
import compiler

# =====================================================================
# PAGE CONFIG
# =====================================================================

st.set_page_config(
    page_title="MiniPy - Language Translation Process Simulator",
    page_icon="🔤",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================================
# CSS — Faithful port of reference style.css
# =====================================================================

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');

:root {
    --bg:#020917;--panel:#0d1526;--card:rgba(255,255,255,0.04);
    --border:rgba(255,255,255,0.08);--border-acc:rgba(34,211,238,0.25);
    --accent:#22d3ee;--accent2:#8b5cf6;--accent3:#f472b6;
    --text:#f1f5f9;--muted:#64748b;--muted2:#94a3b8;
    --success:#22c55e;--error:#ef4444;--warning:#f59e0b;
    --id-col:#22c55e;--num-col:#f59e0b;--op-col:#a78bfa;--kw-col:#22d3ee;--str-col:#f472b6;
}

h1, h2, h3, h4, h5, h6 {
    font-family: 'Inter', sans-serif !important;
    font-weight: 700 !important;
    color: var(--text) !important;
}
p, span, label, div, td, th, li {
    font-family: 'Inter', sans-serif;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: rgba(10,15,30,0.97) !important;
    border-right: 1px solid var(--border);
    backdrop-filter: blur(16px);
}

/* Main background */
.main .block-container {
    background: var(--bg);
    color: var(--text);
}
.stApp {
    background: var(--bg);
}

/* Logo gradient text */
.logo-text {
    font-size: 28px;
    font-weight: 800;
    background: linear-gradient(135deg, #22d3ee, #8b5cf6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
}
.logo-sub {
    color: #94a3b8;
    font-size: 12px;
    margin-top: 4px;
}
.course-tag {
    margin-top: 9px;
    font-size: 11px;
    font-weight: 600;
    background: rgba(139,92,246,.12);
    border: 1px solid rgba(139,92,246,.25);
    color: #8b5cf6;
    border-radius: 8px;
    padding: 4px 10px;
    display: inline-block;
}

/* Pipeline status */
.pipeline-card {
    background: var(--card);
    border: 1px solid var(--border);
    padding: 13px 15px;
    border-radius: 13px;
    margin-bottom: 15px;
}
.pipeline-card h4 {
    font-size: 11px !important;
    font-weight: 700 !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--muted) !important;
    margin-bottom: 11px !important;
}
.status-row {
    display: flex;
    align-items: center;
    gap: 9px;
    margin-bottom: 8px;
    color: #94a3b8;
    font-size: 12.5px;
}
.dot {
    width: 9px; height: 9px;
    border-radius: 50%;
    flex-shrink: 0;
    transition: .35s;
}
.dot-idle { background: #1e293b; }
.dot-done { background: #22c55e; box-shadow: 0 0 8px #22c55e; }
.dot-run  { background: #22d3ee; box-shadow: 0 0 8px #22d3ee; animation: blink 1s infinite; }

/* BNF panel */
.bnf-panel {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 13px;
    margin-bottom: 15px;
    overflow: hidden;
}
.bnf-body {
    padding: 11px 13px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    line-height: 1.9;
    color: #94a3b8;
    white-space: pre;
    overflow-x: auto;
}

/* Members card */
.members-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 13px;
    padding: 13px 15px;
    margin-bottom: 15px;
}
.members-card h4 {
    font-size: 11px !important;
    font-weight: 700 !important;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: var(--muted) !important;
    margin-bottom: 9px !important;
}
.member-row {
    display: flex;
    align-items: center;
    gap: 9px;
    margin-bottom: 7px;
    font-size: 12.5px;
    color: #94a3b8;
}
.member-avatar {
    width: 28px; height: 28px;
    border-radius: 50%;
    background: linear-gradient(135deg, #22d3ee, #8b5cf6);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 11px;
    font-weight: 700;
    color: #fff;
    flex-shrink: 0;
}
.member-name { font-weight: 500; color: #f1f5f9; }
.member-role { font-size: 10.5px; color: #64748b; }

/* Panel cards */
.panel-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 19px;
    backdrop-filter: blur(12px);
    margin-bottom: 17px;
}

/* Editor chrome (macOS-style title bar) */
.editor-chrome {
    border: 1px solid var(--border);
    border-radius: 13px;
    overflow: hidden;
    margin-bottom: 12px;
}
.editor-chrome-bar {
    display: flex;
    align-items: center;
    gap: 7px;
    padding: 7px 13px;
    border-bottom: 1px solid var(--border);
    background: rgba(255,255,255,.02);
}
.chrome-dot {
    width: 10px; height: 10px;
    border-radius: 50%;
    display: inline-block;
}
.chrome-filename {
    font-size: 11.5px;
    color: #64748b;
    margin-left: 6px;
    font-family: 'JetBrains Mono', monospace;
}

/* Token chips */
.token-container {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    min-height: 50px;
    margin-bottom: 12px;
}
.token-chip {
    padding: 7px 12px;
    border-radius: 10px;
    font-size: 12px;
    font-weight: 700;
    font-family: 'JetBrains Mono', monospace;
    cursor: default;
    transition: transform .2s;
    border: 1px solid transparent;
    animation: popIn .3s ease forwards;
}
.token-chip:hover { transform: scale(1.06); }
.chip-IDENTIFIER { background: rgba(34,197,94,.12); color: #22c55e; border-color: rgba(34,197,94,.2); }
.chip-NUMBER     { background: rgba(245,158,11,.12); color: #f59e0b; border-color: rgba(245,158,11,.2); }
.chip-OPERATOR   { background: rgba(139,92,246,.12); color: #a78bfa; border-color: rgba(139,92,246,.2); }
.chip-KEYWORD    { background: rgba(34,211,238,.12); color: #22d3ee; border-color: rgba(34,211,238,.2); }
.chip-STRING     { background: rgba(244,114,182,.12); color: #f472b6; border-color: rgba(244,114,182,.2); }
.chip-COLON      { background: rgba(139,92,246,.12); color: #a78bfa; border-color: rgba(139,92,246,.2); }
.chip-LPAREN     { background: rgba(139,92,246,.12); color: #a78bfa; border-color: rgba(139,92,246,.2); }
.chip-RPAREN     { background: rgba(139,92,246,.12); color: #a78bfa; border-color: rgba(139,92,246,.2); }

/* Token table */
.token-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 12.5px;
}
.token-table th {
    text-align: left;
    padding: 7px 12px;
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .06em;
    color: #64748b;
    border-bottom: 1px solid var(--border);
}
.token-table td {
    padding: 7px 12px;
    border-bottom: 1px solid rgba(255,255,255,.04);
    font-family: 'JetBrains Mono', monospace;
    color: #e2e8f0;
    font-size: 12px;
}
.token-table tr:hover td { background: rgba(255,255,255,.03); }
.tt-num { color: #64748b; font-size: 11px; }
.tt-lex { color: #f1f5f9; font-weight: 600; }

/* Variable table */
.var-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 12.5px;
}
.var-table th {
    background: rgba(34,211,238,.09);
    color: #22d3ee;
    font-weight: 600;
    padding: 8px 13px;
    text-align: left;
    font-size: 11px;
}
.var-table td {
    padding: 7px 13px;
    border-top: 1px solid var(--border);
    font-family: 'JetBrains Mono', monospace;
    color: #e2e8f0;
}
.var-table tr:hover td { background: rgba(255,255,255,.03); }
.var-val { color: #f59e0b; font-weight: 600; }

/* Token badge */
.token-badge {
    background: rgba(34,211,238,.12);
    border: 1px solid rgba(34,211,238,.25);
    color: #22d3ee;
    font-size: 11px;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 20px;
    display: inline-block;
}

/* Phase banner */
.phase-banner {
    padding: 10px 14px;
    border-radius: 10px;
    background: rgba(34,211,238,.07);
    border: 1px solid rgba(34,211,238,.18);
    color: #22d3ee;
    font-weight: 600;
    font-size: 13.5px;
    margin-bottom: 13px;
}
.phase-banner-error {
    background: rgba(239,68,68,.08);
    border: 1px solid rgba(239,68,68,.3);
    color: #ef4444;
}
.phase-banner-success {
    background: rgba(34,197,94,.08);
    border: 1px solid rgba(34,197,94,.3);
    color: #22c55e;
}

/* Error panel */
.error-panel {
    border-radius: 12px;
    border: 1px solid rgba(239,68,68,.3);
    background: rgba(239,68,68,.06);
    overflow: hidden;
    margin-bottom: 13px;
}
.error-panel-hdr {
    display: flex;
    align-items: center;
    gap: 9px;
    padding: 10px 14px;
    background: rgba(239,68,68,.10);
    border-bottom: 1px solid rgba(239,68,68,.2);
    font-size: 13px;
    font-weight: 700;
    color: #ef4444;
}
.error-item {
    border-radius: 9px;
    border: 1px solid rgba(239,68,68,.18);
    background: rgba(239,68,68,.04);
    padding: 10px 12px;
    margin: 10px 13px;
}
.error-msg {
    font-size: 12px;
    color: #cbd5e1;
    font-family: 'JetBrains Mono', monospace;
    margin-bottom: 5px;
}
.error-explain {
    font-size: 12px;
    color: #94a3b8;
    line-height: 1.65;
    margin-bottom: 6px;
}
.error-fix {
    font-size: 11.5px;
    color: #22c55e;
    font-family: 'JetBrains Mono', monospace;
    background: rgba(34,197,94,.07);
    border-radius: 6px;
    padding: 4px 9px;
    border-left: 3px solid #22c55e;
    display: block;
    white-space: pre-wrap;
}

/* Explain card */
.explain-card {
    margin-top: 15px;
    border-radius: 12px;
    border: 1px solid rgba(34,211,238,.16);
    background: linear-gradient(135deg, rgba(34,211,238,.04), rgba(139,92,246,.04));
    overflow: hidden;
}
.explain-hdr {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 10px 13px;
    background: rgba(34,211,238,.07);
    border-bottom: 1px solid rgba(34,211,238,.10);
    font-size: 12.5px;
    font-weight: 700;
    color: #22d3ee;
}
.explain-body {
    padding: 12px 15px;
    font-size: 13px;
    line-height: 1.8;
    color: #94a3b8;
}
.explain-body p { margin-bottom: 8px; }
.hl  { color: #22d3ee; font-weight: 700; font-family: 'JetBrains Mono', monospace; }
.hlp { color: #8b5cf6; font-weight: 700; }
.hlg { color: #22c55e; font-weight: 700; }
.hlr { color: #ef4444; font-weight: 700; }
.hli { color: #22c55e; font-weight: 700; font-family: 'JetBrains Mono', monospace; }
.hln { color: #f59e0b; font-weight: 700; font-family: 'JetBrains Mono', monospace; }
.hlo { color: #a78bfa; font-weight: 700; font-family: 'JetBrains Mono', monospace; }
.hls { color: #f472b6; font-weight: 700; font-family: 'JetBrains Mono', monospace; }

/* Console */
.console-box {
    background: #060d1a;
    border-radius: 12px;
    padding: 12px 14px;
    font-family: 'JetBrains Mono', monospace;
    min-height: 85px;
    border: 1px solid var(--border);
    color: #e2e8f0;
    font-size: 12.5px;
    line-height: 1.7;
    white-space: pre-wrap;
}
.console-success { color: #22c55e; }
.console-error   { color: #ef4444; }
.console-info    { color: #94a3b8; }

/* AI panel */
.ai-panel {
    border: 1px solid rgba(139,92,246,.2);
    border-radius: 13px;
    overflow: hidden;
    margin-top: 12px;
    background: linear-gradient(135deg, rgba(139,92,246,.04), rgba(34,211,238,.04));
}
.ai-panel-hdr {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 10px 13px;
    background: rgba(139,92,246,.08);
    border-bottom: 1px solid rgba(139,92,246,.15);
    font-size: 12.5px;
    font-weight: 700;
    color: #8b5cf6;
}
.ai-response-box {
    padding: 12px 15px;
    font-size: 13px;
    line-height: 1.7;
    color: #94a3b8;
}

/* Summary grid */
.summary-row {
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    color: #94a3b8;
    margin-bottom: 5px;
}
.summary-row strong { color: #22c55e; }

/* Pipeline bar */
.pipeline-bar {
    display: flex;
    align-items: center;
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 13px;
    padding: 13px 18px;
    margin-bottom: 17px;
}
.pipe-step {
    flex: 1;
    text-align: center;
    font-size: 11.5px;
    font-weight: 600;
    color: #64748b;
    position: relative;
}
.pipe-dot {
    display: block;
    width: 8px; height: 8px;
    border-radius: 50%;
    background: #1e293b;
    margin: 0 auto 5px;
    transition: .35s;
}
.pipe-focused {
    color: #8b5cf6;
    background: rgba(139,92,246,.08);
    border-radius: 10px;
    padding: 4px 6px;
}
.pipe-focused .pipe-dot {
    background: #8b5cf6;
    box-shadow: 0 0 10px #8b5cf6;
}
.pipe-done { color: #22c55e; }
.pipe-done .pipe-dot {
    background: #22c55e;
    box-shadow: 0 0 8px #22c55e;
}

/* Animations */
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:.4} }
@keyframes popIn { from{opacity:0;transform:scale(.8) translateY(8px)} to{opacity:1;transform:scale(1) translateY(0)} }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# =====================================================================
# MATRIX RAIN CANVAS (injected via components.html)
# =====================================================================

MATRIX_HTML = """
<canvas id="matrixCanvas" style="position:fixed;top:0;left:0;width:100%;height:100%;z-index:0;opacity:.11;pointer-events:none"></canvas>
<script>
(function(){
  const c=document.getElementById('matrixCanvas'),x=c.getContext('2d');
  const CH='01アイウカキクケサシスセタチツ{}[]()=+*/><;:ABCDEF'.split('');
  const F=14;let co,dr;
  function rs(){c.width=window.innerWidth;c.height=window.innerHeight;co=Math.floor(c.width/F);dr=Array(co).fill(1)}
  function dw(){
    x.fillStyle='rgba(2,9,23,.06)';x.fillRect(0,0,c.width,c.height);
    x.font=F+'px "JetBrains Mono",monospace';
    for(let i=0;i<dr.length;i++){
      const ch=CH[Math.floor(Math.random()*CH.length)],y=dr[i]*F,r=Math.random();
      if(y<c.height*.12)x.fillStyle='#fff';
      else if(r>.97)x.fillStyle='#a78bfa';
      else if(r>.92)x.fillStyle='#22d3ee';
      else x.fillStyle='#00e87a';
      x.fillText(ch,i*F,y);
      if(y>c.height&&Math.random()>.975)dr[i]=0;dr[i]++
    }
  }
  rs();window.addEventListener('resize',rs);setInterval(dw,34)
})();
</script>
"""
components.html(MATRIX_HTML, height=0)

# =====================================================================
# SAMPLE PROGRAMS (matching reference)
# =====================================================================

SAMPLES = {
    "Basic Math": 'x = 5\ny = 10\nresult = x + y\n\nif result > 8:\n    print("Greater")',
    "Price Calculation": 'price1 = 100\ndiscount_rate = 5\ntotal = price1 + discount_rate\ncount = 3\navg = total + count\n\nif avg > 50:\n    print("High")',
    "Score Assessment": 'raw_score = 60\nweight = 5\nbonus = 15\nadjusted = raw_score + weight\nfinal = adjusted + bonus\n\nif final > 70:\n    print("Qualified")',
    "Inventory Check": 'unit_price = 80\nquantity = 4\ntax_rate = 2\nsubtotal = unit_price + quantity\ntotal_cost = subtotal + tax_rate\n\nif total_cost > 90:\n    print("Approved")',
    "Err: Lexical (@)": 'price1 = 100\ndiscount@ = 10\ntotal = price1 + discount\n\nif total > 50:\n    print("High")',
    "Err: Missing Colon": 'score = 85\npenalty = 5\nfinal = score + penalty\n\nif final > 80\n    print("Excellent")',
    "Err: Undefined Var": 'base_price = 200\ntax_rate = 5\ntotal = base_price + tax_rate\navg = total + unknown_count\n\nif avg > 50:\n    print("High")',
    "Err: Unclosed Quote": 'item = 10\nprice = 20\ntotal = item + price\n\nif total > 15:\n    print("Hello)',
}

# =====================================================================
# CLAUDE AI — DEMO ANSWERS (from reference ai.js)
# =====================================================================

DEMO_ANSWERS = {
    "token": "A token is the smallest meaningful unit produced by the Lexer. For example, in \"x = 5 + 2\", the tokens are: IDENTIFIER(x), OPERATOR(=), NUMBER(5), OPERATOR(+), NUMBER(2).",
    "lexer": "The Lexer (also called Scanner) is the first phase of the compiler. It reads source code character by character and groups them into tokens based on pattern-matching rules.",
    "scanner": "The Scanner is another name for the Lexer. It scans the source code left to right, one character at a time, and groups characters into tokens using pattern-matching rules defined by the language.",
    "error": "A Lexical Error occurs when the Lexer encounters a character it cannot classify into any valid token. For example @ # $ % are not valid in MiniPy and will cause the scanner to stop at that point.",
    "identifier": "An IDENTIFIER token represents a variable name. It must start with a letter or underscore, followed by letters, digits, or underscores. Examples: total, avg, price1, base_salary.",
    "keyword": "A KEYWORD token is a reserved word that has special meaning in MiniPy. MiniPy has two keywords: \"if\" and \"print\". They cannot be used as variable names because the Lexer always classifies them as KEYWORD first.",
    "number": "A NUMBER token represents a numeric literal - either an integer like 25 or a decimal like 50.5. The Lexer uses digit patterns to identify these.",
    "operator": "An OPERATOR token represents a symbol that performs an operation. Arithmetic operators: + - * /. Assignment operator: =. Relational operators: > and <. Each produces its own token.",
    "string": 'A STRING token is text enclosed in double quotation marks, like "High" or "Pass". It is used as the argument inside print() statements.',
    "lexeme": "A lexeme is the actual text that was matched in the source code - for example, the word \"total\" or the symbol \"+\". Every token has a lexeme. The Lexer extracts the lexeme and assigns it a token type.",
    "pattern": "A pattern is a rule the Lexer uses to recognize a token. For example, the pattern for NUMBER is: one or more digits (0-9), optionally followed by a dot and more digits. Patterns are usually written as regular expressions.",
    "phase": "Lexical Analysis is Phase 1 of the compiler pipeline. It is the first thing that happens when source code is compiled. Its output - the token list - is passed to the Syntax Analyzer (Phase 2) as input.",
    "table": "The Token Table shows every token extracted from the source code in order. Each row has: the token number (#), the lexeme (exact text), the token type (category), and a description of what that token type means.",
    "default": 'Lexical Analysis is the first compiler phase. The Lexer scans source code and produces a list of tokens - each with a lexeme (the actual text) and a token type (its category: IDENTIFIER, NUMBER, KEYWORD, OPERATOR, or STRING). Ask me anything specific about tokens or errors!'
}

def get_demo_answer(question):
    q = question.lower()
    for key in ["lexeme", "pattern", "scanner", "table", "token", "lexer", "phase", "error",
                 "identifier", "variable", "keyword", "reserved", "number", "digit",
                 "operator", "symbol", "string", "quote"]:
        if key in q:
            mapped = {
                "variable": "identifier", "reserved": "keyword",
                "digit": "number", "symbol": "operator", "quote": "string"
            }
            return DEMO_ANSWERS.get(mapped.get(key, key), DEMO_ANSWERS["default"])
    return DEMO_ANSWERS["default"]

def call_claude_api(api_key, question, model="claude-3-5-sonnet-20241022"):
    if not api_key:
        return get_demo_answer(question)

    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json"
    }
    payload = {
        "model": model,
        "max_tokens": 800,
        "temperature": 0.3,
        "system": "You are a compiler design tutor specializing in Lexical Analysis. Keep answers concise and educational.",
        "messages": [{"role": "user", "content": question}]
    }
    try:
        res = requests.post("https://api.anthropic.com/v1/messages", headers=headers, json=payload, timeout=20)
        if res.status_code == 200:
            return res.json()["content"][0]["text"]
        return f"API Error ({res.status_code}): {res.text}"
    except Exception as e:
        return get_demo_answer(question)

# =====================================================================
# SESSION STATE
# =====================================================================

if "source" not in st.session_state: st.session_state.source = SAMPLES["Basic Math"]
if "compiled" not in st.session_state: st.session_state.compiled = False
if "tokens" not in st.session_state: st.session_state.tokens = []
if "error" not in st.session_state: st.session_state.error = None
if "symbol_table" not in st.session_state: st.session_state.symbol_table = []
if "console_log" not in st.session_state: st.session_state.console_log = ["MiniPy Compiler Simulator Ready..."]
if "console_types" not in st.session_state: st.session_state.console_types = ["info"]

def clog(msg, typ="info"):
    st.session_state.console_log.append(msg)
    st.session_state.console_types.append(typ)

# =====================================================================
# SIDEBAR — Logo, Pipeline, BNF, Members
# =====================================================================

with st.sidebar:
    # Logo
    st.markdown('<p class="logo-text">MiniPy</p>', unsafe_allow_html=True)
    st.markdown('<p class="logo-sub">Language Translation Process Simulator</p>', unsafe_allow_html=True)
    st.markdown('<span class="course-tag">Programming Languages - Final Project</span>', unsafe_allow_html=True)
    st.markdown("---")

    # Pipeline Status
    dot_src = "dot-done"
    dot_lex = "dot-done" if st.session_state.compiled else ("dot-idle")
    st.markdown(f"""
    <div class="pipeline-card">
        <h4>Pipeline Status</h4>
        <div class="status-row"><div class="dot {dot_src}"></div>Source Code Ready</div>
        <div class="status-row"><div class="dot {dot_lex}"></div>Lexical Analysis</div>
    </div>
    """, unsafe_allow_html=True)

    # Compilation Summary
    if st.session_state.compiled and st.session_state.tokens:
        tokens = st.session_state.tokens
        types = {}
        for t in tokens:
            types[t.type] = types.get(t.type, 0) + 1
        st.markdown(f"""
        <div class="pipeline-card">
            <h4>Compilation Summary</h4>
            <div class="summary-row"><span>Total Tokens</span><strong>{len(tokens)}</strong></div>
            <div class="summary-row"><span>Identifiers</span><strong>{types.get('IDENTIFIER',0)}</strong></div>
            <div class="summary-row"><span>Numbers</span><strong>{types.get('NUMBER',0)}</strong></div>
            <div class="summary-row"><span>Operators</span><strong>{types.get('OPERATOR',0)}</strong></div>
            <div class="summary-row"><span>Keywords</span><strong>{types.get('KEYWORD',0)}</strong></div>
            <div class="summary-row"><span>Strings</span><strong>{types.get('STRING',0)}</strong></div>
            <div class="summary-row"><span>Errors</span><strong style="color:#22c55e">0</strong></div>
        </div>
        """, unsafe_allow_html=True)

    # BNF Grammar Reference
    with st.expander("BNF Grammar Reference"):
        st.code("""<program>     -> <stmt_list>
<stmt_list>   -> <stmt> | <stmt> <stmt_list>
<stmt>        -> <assign_stmt>
               | <if_stmt>
               | <print_stmt>

<assign_stmt> -> <id> "=" <expression>
<if_stmt>     -> "if" <condition> ":" <print_stmt>
<print_stmt>  -> "print" "(" <string> ")"

<expression>  -> <expression> "+" <term>
               | <expression> "-" <term>
               | <term>
<term>        -> <term> "*" <factor>
               | <term> "/" <factor>
               | <factor>
<factor>      -> <id> | <number>

<condition>   -> <expression> <relop> <expression>
<relop>       -> ">" | "<"

<id>     -> [a-zA-Z_][a-zA-Z0-9_]*
<number> -> digit+ | digit+\".\"digit+
<string> -> '"' chars '"'""", language="text")

    st.markdown("---")

    # Project Members
    st.markdown("""
    <div class="members-card">
        <h4>Project Members</h4>
        <div class="member-row">
            <div class="member-avatar">EL</div>
            <div>
                <div class="member-name">Exzur Lamanilao</div>
                <div class="member-role">Lead Developer & Lexer Engineer</div>
            </div>
        </div>
        <div class="member-row">
            <div class="member-avatar">LH</div>
            <div>
                <div class="member-name">Leila Jamero Habagat</div>
                <div class="member-role">UI Designer & Presenter</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Claude API Key
    st.markdown("**🔑 Claude AI Config**")
    api_key = st.text_input("API Key (optional)", type="password", help="Leave empty for offline demo mode")
    model_choice = st.selectbox("Model", ["claude-3-5-sonnet-20241022", "claude-3-5-haiku-20241022"], label_visibility="collapsed")

# =====================================================================
# MAIN — TOPBAR
# =====================================================================

st.markdown("""
<div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:17px; flex-wrap:wrap;">
    <div>
        <h2 style="margin:0; font-size:23px;">MiniPy — Language Translation Process</h2>
        <p style="color:#94a3b8; margin-top:3px; font-size:13px;">
            Focused phase: <strong style="color:#22d3ee;">Lexical Analysis</strong> ·
            Stack: <strong style="color:#8b5cf6;">Claude AI (Anthropic)</strong>
        </p>
    </div>
</div>
""", unsafe_allow_html=True)

# Pipeline bar
st.markdown("""
<div class="pipeline-bar">
    <div class="pipe-step pipe-focused"><span class="pipe-dot"></span>Lexer ★</div>
</div>
""", unsafe_allow_html=True)

# =====================================================================
# COMPILE FUNCTION
# =====================================================================

def run_compile():
    code = st.session_state.source.strip()
    if not code:
        clog("No source code detected.", "error")
        return

    st.session_state.console_log = []
    st.session_state.console_types = []
    clog("Starting translation process...", "info")

    # Validate
    err = compiler.validate(code)
    if err:
        st.session_state.error = err
        st.session_state.compiled = False
        st.session_state.tokens = []
        st.session_state.symbol_table = []
        clog(f"[{err['phase']}] {err['msg']}", "error")
        return

    # Lex
    clog("Phase 1: Lexical Analysis Running...", "info")
    tokens, lex_errors = compiler.lex(code)
    if lex_errors:
        st.session_state.error = lex_errors[0]
        st.session_state.compiled = False
        st.session_state.tokens = []
        st.session_state.symbol_table = []
        clog(f"[Lexical Error] {lex_errors[0]['msg']}", "error")
        return

    st.session_state.tokens = tokens
    st.session_state.error = None
    st.session_state.compiled = True

    # Build symbol table
    sym_table, _ = compiler.build_symbol_table(code)
    st.session_state.symbol_table = sym_table

    clog(f"Lexical analysis complete - {len(tokens)} tokens generated.", "success")

# =====================================================================
# DASHBOARD — Two column layout
# =====================================================================

col_left, col_right = st.columns([1, 1], gap="medium")

# ── LEFT: Editor + AI ──
with col_left:
    st.markdown('<div class="panel-card">', unsafe_allow_html=True)

    col_title, col_actions = st.columns([2, 1])
    with col_title:
        st.markdown("### Source Code Editor")
    with col_actions:
        preset_choice = st.selectbox("Templates", list(SAMPLES.keys()), label_visibility="collapsed")

    # Editor chrome bar
    st.markdown("""
    <div class="editor-chrome">
        <div class="editor-chrome-bar">
            <span class="chrome-dot" style="background:#ef4444"></span>
            <span class="chrome-dot" style="background:#f59e0b"></span>
            <span class="chrome-dot" style="background:#22c55e"></span>
            <span class="chrome-filename">program.minipy</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    src_input = st.text_area(
        label="Editor",
        value=st.session_state.source,
        height=260,
        label_visibility="collapsed",
        placeholder="Write MiniPy code here...\n\nExample:\n  x = 10\n  y = x + 5\n  if y > 8:\n      print(\"Result is high\")"
    )
    if src_input != st.session_state.source:
        st.session_state.source = src_input
        st.session_state.compiled = False
        st.session_state.error = None

    col_b1, col_b2, col_b3 = st.columns([1, 1, 1])
    with col_b1:
        if st.button("▶ Start Translation", type="primary", use_container_width=True):
            run_compile()
    with col_b2:
        if st.button("Load Sample", use_container_width=True):
            st.session_state.source = SAMPLES[preset_choice]
            st.session_state.compiled = False
            st.session_state.error = None
            st.rerun()
    with col_b3:
        if st.button("🗑 Clear", use_container_width=True):
            st.session_state.source = ""
            st.session_state.compiled = False
            st.session_state.error = None
            st.session_state.tokens = []
            st.session_state.symbol_table = []
            st.session_state.console_log = ["MiniPy Compiler Simulator Ready..."]
            st.session_state.console_types = ["info"]
            st.rerun()

    # ── AI Panel ──
    st.markdown("""
    <div class="ai-panel">
        <div class="ai-panel-hdr">
            <span>🤖</span>
            <span>Ask Claude — AI Assistant</span>
            <span style="font-size:11px;color:#64748b;">Anthropic · claude-sonnet</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    ai_question = st.text_input("Ask about tokens, errors, lexical analysis...", label_visibility="collapsed",
                                 placeholder="Ask about tokens, errors, lexical analysis...")
    if st.button("Ask ✦", use_container_width=True):
        if ai_question.strip():
            answer = call_claude_api(api_key, ai_question.strip(), model_choice)
            st.session_state.ai_answer = answer
        else:
            st.session_state.ai_answer = DEMO_ANSWERS["default"]

    if "ai_answer" in st.session_state:
        st.markdown(f'<div class="ai-response-box">{st.session_state.ai_answer}</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

# ── RIGHT: Results ──
with col_right:
    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.markdown("### Translation Results")

    # Phase banner
    if st.session_state.error:
        err = st.session_state.error
        st.markdown(f'<div class="phase-banner phase-banner-error">{err["phase"]} on Line {err["lineNum"]} — stopped at Phase {err["phaseNum"]}.</div>', unsafe_allow_html=True)
    elif st.session_state.compiled:
        st.markdown(f'<div class="phase-banner phase-banner-success">Phase 1: Lexical Analysis Complete — {len(st.session_state.tokens)} tokens generated.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="phase-banner">Waiting for compilation...</div>', unsafe_allow_html=True)

    # Error display
    if st.session_state.error:
        err = st.session_state.error
        st.markdown(f"""
        <div class="error-panel">
            <div class="error-panel-hdr">⚠ Error Detected — Fix before compiling</div>
            <div class="error-item">
                <div style="display:flex;align-items:center;gap:7px;font-size:12.5px;font-weight:700;color:#f87171;margin-bottom:5px;">
                    <span>⚠</span>
                    <span>{err['phase']}</span>
                    <span style="font-size:10.5px;font-weight:700;background:rgba(239,68,68,.15);color:#fca5a5;border-radius:6px;padding:2px 7px;">Line {err['lineNum']}</span>
                </div>
                <div class="error-msg">{err['msg']}</div>
                <div class="error-explain">{err['explain']}</div>
                <span class="error-fix">Fix: {err['fix']}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Token chips + table
    if st.session_state.compiled and st.session_state.tokens:
        tokens = st.session_state.tokens

        # Token header
        st.markdown(f"""
        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;">
            <span style="font-size:13px;font-weight:700;color:#22d3ee;">🔤 Generated Tokens</span>
            <span class="token-badge">{len(tokens)} tokens</span>
        </div>
        """, unsafe_allow_html=True)

        # Token chips
        chips_html = '<div class="token-container">'
        for t in tokens:
            chips_html += f'<div class="token-chip chip-{t.type}" title="{compiler.TOKEN_DESC.get(t.type, "")}">{t.type} : {t.value}</div>'
        chips_html += '</div>'
        st.markdown(chips_html, unsafe_allow_html=True)

        # Token Table
        st.markdown('<p style="font-size:13px;font-weight:700;color:#22d3ee;margin-top:13px;margin-bottom:10px;border-bottom:1px solid rgba(255,255,255,0.08);padding-bottom:7px;">📋 Token Table</p>', unsafe_allow_html=True)

        table_html = '<table class="token-table"><thead><tr><th>#</th><th>Lexeme</th><th>Token Type</th><th>Description</th></tr></thead><tbody>'
        type_colors = {
            "KEYWORD": "#22d3ee", "IDENTIFIER": "#22c55e", "NUMBER": "#f59e0b",
            "OPERATOR": "#a78bfa", "STRING": "#f472b6", "COLON": "#a78bfa",
            "LPAREN": "#a78bfa", "RPAREN": "#a78bfa"
        }
        for i, t in enumerate(tokens):
            tc = type_colors.get(t.type, "#e2e8f0")
            desc = compiler.TOKEN_DESC.get(t.type, "")
            badge = f'<span style="background:rgba(255,255,255,.06);color:{tc};border:1px solid {tc}44;padding:2px 8px;border-radius:6px;font-size:11px;font-weight:700">{t.type}</span>'
            table_html += f'<tr><td class="tt-num">{i+1}</td><td class="tt-lex">{t.value}</td><td>{badge}</td><td style="font-size:11.5px;color:#94a3b8">{desc}</td></tr>'
        table_html += '</tbody></table>'
        st.markdown(table_html, unsafe_allow_html=True)

        # Symbol Table
        if st.session_state.symbol_table:
            st.markdown('<p style="font-size:13px;font-weight:700;color:#22d3ee;margin-top:18px;margin-bottom:10px;border-bottom:1px solid rgba(255,255,255,0.08);padding-bottom:7px;">🧾 Symbol Table</p>', unsafe_allow_html=True)

            var_html = '<table class="var-table"><thead><tr><th>Variable</th><th>Value</th><th>Type</th></tr></thead><tbody>'
            for sym in st.session_state.symbol_table:
                var_html += f'<tr><td>{sym["variable"]}</td><td class="var-val">{sym["value"]}</td><td>{sym["type"]}</td></tr>'
            var_html += '</tbody></table>'
            st.markdown(var_html, unsafe_allow_html=True)

    # Explain card
    st.markdown("""
    <div class="explain-card">
        <div class="explain-hdr">
            <span>💡</span>
            <span>What is Lexical Analysis?</span>
        </div>
        <div class="explain-body">
            <p><span class="hlg">Lexical Analysis</span> is the <strong>first and foundational phase</strong> of the compiler. It reads the raw source code <em>character by character</em> and groups them into meaningful units called <span class="hl">tokens</span>.</p>
            <p>The component that does this is called the <span class="hl">Lexer</span> (or Scanner). It uses pattern-matching rules to identify what each character group represents:</p>
            <ul>
                <li><span class="hli">IDENTIFIER</span> — variable names: <span class="hli">total</span>, <span class="hli">avg</span>, <span class="hli">score</span></li>
                <li><span class="hln">NUMBER</span> — numeric values: <span class="hln">25</span>, <span class="hln">50.5</span></li>
                <li><span class="hlo">OPERATOR</span> — symbols: <span class="hlo">+</span> <span class="hlo">-</span> <span class="hlo">*</span> <span class="hlo">/</span> <span class="hlo">=</span> <span class="hlo">&gt;</span></li>
                <li><span class="hl">KEYWORD</span> — reserved words: <span class="hl">if</span>, <span class="hl">print</span></li>
                <li><span class="hls">STRING</span> — quoted text: <span class="hls">"High"</span>, <span class="hls">"Pass"</span></li>
            </ul>
            <p>The token list is then passed to the <span class="hlp">Syntax Analyzer</span> as input for the next phase. Errors here are called <span class="hlr">Lexical Errors</span> — they occur when the lexer finds a character it cannot classify (e.g. <span class="hlr">@</span>, <span class="hlr">#</span>, <span class="hlr">$</span>).</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Console
    st.markdown('<h4 style="font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:#64748b;margin-top:17px;margin-bottom:7px;">🖥 Console Output</h4>', unsafe_allow_html=True)

    console_html = '<div class="console-box">'
    for msg, typ in zip(st.session_state.console_log, st.session_state.console_types):
        prefix = {"success": "✔ ", "error": "✘ ", "info": "  "}.get(typ, "  ")
        css_class = f"console-{typ}"
        console_html += f'<div class="{css_class}">{prefix}{msg}</div>'
    console_html += '</div>'
    st.markdown(console_html, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)
