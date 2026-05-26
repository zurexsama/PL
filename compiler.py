import re

# =====================================================================
# MiniPy Compiler Engine
# Language Translation Process Simulator
# =====================================================================

# ── TOKEN DESCRIPTIONS (matches ai.js reference) ──
TOKEN_DESC = {
    "KEYWORD":    "Reserved word - has special meaning in MiniPy",
    "IDENTIFIER": "Variable name - stores a value",
    "NUMBER":     "Numeric literal - integer or decimal value",
    "OPERATOR":   "Symbol - performs arithmetic or comparison",
    "STRING":     "String literal - text enclosed in double quotes",
    "COLON":      "Colon - separates if-condition from body",
    "LPAREN":     "Left parenthesis - opens function argument",
    "RPAREN":     "Right parenthesis - closes function argument",
}

# ── LEXER ──

class Token:
    def __init__(self, type_, value, line, column):
        self.type = type_
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Token({self.type}, '{self.value}', L{self.line}:C{self.column})"

    def to_dict(self):
        return {
            "type": self.type,
            "value": self.value,
            "line": self.line,
            "column": self.column,
            "description": TOKEN_DESC.get(self.type, "")
        }

TOKEN_SPEC = [
    ("STRING",     r'"[^"]*"'),
    ("KEYWORD",    r'\b(if|print)\b'),
    ("NUMBER",     r'\b\d+\.?\d*\b'),
    ("IDENTIFIER", r'\b[a-zA-Z_][a-zA-Z0-9_]*\b'),
    ("OPERATOR",   r'==|>=|<=|[+\-*/=><]'),
    ("COLON",      r':'),
    ("LPAREN",     r'\('),
    ("RPAREN",     r'\)'),
    ("NEWLINE",    r'\n'),
    ("SKIP",       r'[ \t\r]+'),
    ("MISMATCH",   r'.'),
]

def lex(code):
    """Lexical analysis: scan source code into tokens."""
    tokens = []
    errors = []

    regex_parts = [f"(?P<{name}>{pattern})" for name, pattern in TOKEN_SPEC]
    master_re = re.compile("|".join(regex_parts))

    line_num = 1
    line_start = 0

    for match in master_re.finditer(code):
        type_ = match.lastgroup
        value = match.group(type_)
        start_idx = match.start()
        column = start_idx - line_start + 1

        if type_ == "NEWLINE":
            line_num += 1
            line_start = match.end()
            continue
        elif type_ == "SKIP":
            continue
        elif type_ == "MISMATCH":
            errors.append({
                "lineNum": line_num,
                "phase": "Lexical Error",
                "phaseNum": 1,
                "msg": f'Invalid character "{value}" on line {line_num}',
                "explain": f'The Lexer scans each character and tries to produce a valid token. The character "{value}" does not belong to any token pattern in MiniPy\'s language definition. The Lexer cannot classify it and stops scanning at this point.',
                "fix": f'Remove "{value}". Variable names may only use letters (a-z, A-Z), digits (0-9), and underscores (_).'
            })
            continue

        token = Token(type_, value, line_num, column)
        tokens.append(token)

    # Check for unclosed strings
    lines = code.split("\n")
    for i, line in enumerate(lines):
        quote_count = line.count('"')
        if quote_count % 2 != 0:
            errors.append({
                "lineNum": i + 1,
                "phase": "Lexical Error",
                "phaseNum": 1,
                "msg": f"Unclosed string literal on line {i + 1}",
                "explain": "The Lexer found an opening double-quote but reached the end of the line without finding a matching closing quote. A string token must begin and end with double-quote characters.",
                "fix": 'Add a closing " to complete the string. Example: print("High")'
            })

    return tokens, errors


# ── VALIDATOR (Syntax + Semantic checks matching MiniPy reference) ──

def validate(code):
    """Validate code for syntax and semantic errors (matches reference system)."""
    lines = code.split("\n")
    defined = set()

    for i, raw in enumerate(lines):
        line = raw.strip()
        if not line:
            continue

        # ── LEXICAL: invalid characters ──
        m = re.search(r'[@#$%^&!?`~]', line)
        if m:
            ch = m.group(0)
            return {
                "lineNum": i + 1,
                "phase": "Lexical Error",
                "phaseNum": 1,
                "msg": f'Invalid character "{ch}" on line {i + 1}',
                "explain": f'The Lexer scans each character and tries to produce a valid token. The character "{ch}" does not belong to any token pattern in MiniPy\'s language definition.',
                "fix": f'Remove "{ch}". Variable names may only use letters, digits, and underscores.'
            }

        # ── LEXICAL: unclosed string ──
        quotes = line.count('"')
        if quotes % 2 != 0:
            return {
                "lineNum": i + 1,
                "phase": "Lexical Error",
                "phaseNum": 1,
                "msg": f"Unclosed string literal on line {i + 1}",
                "explain": "The Lexer found an opening double-quote but reached the end of the line without finding a matching closing quote.",
                "fix": 'Add a closing " to complete the string.'
            }

        # ── SYNTAX: assignment missing = ──
        if not line.startswith("if") and not line.startswith("print") and "=" not in line:
            return {
                "lineNum": i + 1,
                "phase": "Syntax Error",
                "phaseNum": 2,
                "msg": f'Missing "=" in assignment on line {i + 1}: "{line}"',
                "explain": 'The Parser expected an assignment statement matching:\n  <assign_stmt> -> <id> "=" <expression>\nAn identifier was found but the "=" operator is missing.',
                "fix": f'Add the "=" operator:\n{line} = <expression>'
            }

        # ── SYNTAX: if missing colon ──
        if line.startswith("if") and not line.endswith(":"):
            return {
                "lineNum": i + 1,
                "phase": "Syntax Error",
                "phaseNum": 2,
                "msg": f'Missing ":" at end of if-statement on line {i + 1}',
                "explain": 'The Parser matched "if" and a condition, but the rule:\n  <if_stmt> -> "if" <condition> ":" <print_stmt>\nrequires a colon after the condition.',
                "fix": f"Add a colon: {line}:"
            }

        # ── SYNTAX: print missing parens ──
        if line.startswith("print") and "(" not in line:
            return {
                "lineNum": i + 1,
                "phase": "Syntax Error",
                "phaseNum": 2,
                "msg": f"Missing parentheses in print on line {i + 1}",
                "explain": 'The rule:\n  <print_stmt> -> "print" "(" <string> ")"\nrequires parentheses around the string argument.',
                "fix": f'Use: print("{line.replace("print", "").strip()}")'
            }

        if line.startswith("print(") and ")" not in line:
            return {
                "lineNum": i + 1,
                "phase": "Syntax Error",
                "phaseNum": 2,
                "msg": f'Missing closing ")" in print on line {i + 1}',
                "explain": 'Every opening parenthesis must have a matching closing parenthesis.',
                "fix": f"Add closing parenthesis: {line})"
            }

        # ── SYNTAX: incomplete expression ──
        if re.search(r'[+\-*/]\s*$', line):
            return {
                "lineNum": i + 1,
                "phase": "Syntax Error",
                "phaseNum": 2,
                "msg": f"Incomplete expression on line {i + 1} - operator at end",
                "explain": "The rule <expression> -> <expression> <op> <term> requires a <term> after every operator.",
                "fix": f"Add a value after the operator: {line} <number or variable>"
            }

        # ── SEMANTIC: undefined variable ──
        if "=" in line and not line.startswith("if"):
            var_name = line.split("=")[0].strip()
            rhs = "=".join(line.split("=")[1:])
            used_vars = re.findall(r'[a-zA-Z_][a-zA-Z0-9_]*', rhs)
            for v in used_vars:
                if v not in defined and v not in ("if", "print"):
                    return {
                        "lineNum": i + 1,
                        "phase": "Semantic Error",
                        "phaseNum": 4,
                        "msg": f'Undefined variable "{v}" on line {i + 1}',
                        "explain": f'The Semantic Analyzer checked the symbol table and found no entry for "{v}". This variable is used in an expression but was never assigned a value before this point.',
                        "fix": f"Add an assignment before line {i + 1}:\n{v} = <value>"
                    }
            defined.add(var_name)

        # ── SEMANTIC: division by zero ──
        if re.search(r'/\s*0\b', line):
            return {
                "lineNum": i + 1,
                "phase": "Semantic Error",
                "phaseNum": 4,
                "msg": f"Division by zero on line {i + 1}",
                "explain": "Division by zero is mathematically undefined and would cause a fatal runtime error.",
                "fix": "Replace the 0 with a non-zero value or valid variable."
            }

        # ── SEMANTIC: undefined in if condition ──
        if line.startswith("if"):
            cond = re.sub(r'^if\s+', '', line).replace(":", "").strip()
            cond_vars = re.findall(r'[a-zA-Z_][a-zA-Z0-9_]*', cond)
            for v in cond_vars:
                if v not in defined and v not in ("if", "print"):
                    return {
                        "lineNum": i + 1,
                        "phase": "Semantic Error",
                        "phaseNum": 4,
                        "msg": f'Undefined variable "{v}" in if-condition on line {i + 1}',
                        "explain": f'"{v}" has no value in the symbol table. A condition cannot be evaluated if one of its operands is unknown.',
                        "fix": f'Assign "{v}" before this if:\n{v} = <value>'
                    }

    return None


# ── SIMPLE INTERPRETER (for symbol table extraction) ──

def evaluate_expr(expr_str, variables):
    """Evaluate a simple arithmetic expression using defined variables."""
    expr = expr_str.strip()
    # Replace variable names with their values
    for var in sorted(variables.keys(), key=len, reverse=True):
        expr = re.sub(r'\b' + re.escape(var) + r'\b', str(variables[var]), expr)
    try:
        result = eval(expr)
        if isinstance(result, float) and result == int(result):
            return int(result)
        return result
    except Exception:
        return 0

def build_symbol_table(code):
    """Parse assignments and build a symbol table with variable values and types."""
    lines = code.split("\n")
    variables = {}
    symbol_table = []

    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("if") or line.startswith("print"):
            continue

        if "=" in line:
            var_name = line.split("=")[0].strip()
            rhs = "=".join(line.split("=")[1:]).strip()
            value = evaluate_expr(rhs, variables)
            var_type = "float" if isinstance(value, float) else "int"
            variables[var_name] = value
            symbol_table.append({
                "variable": var_name,
                "value": value,
                "type": var_type
            })

    return symbol_table, variables


# ── CONSOLE OUTPUT EVALUATOR ──

def run_program(code):
    """Execute the MiniPy program and return console output lines."""
    lines = code.split("\n")
    variables = {}
    output = []

    for raw in lines:
        line = raw.strip()
        if not line:
            continue

        if line.startswith("if"):
            # Parse: if <condition>:
            cond_str = re.sub(r'^if\s+', '', line).replace(":", "").strip()
            # Evaluate condition
            cond_expr = cond_str
            for var in sorted(variables.keys(), key=len, reverse=True):
                cond_expr = re.sub(r'\b' + re.escape(var) + r'\b', str(variables[var]), cond_expr)
            try:
                result = eval(cond_expr)
            except Exception:
                result = False

            if not result:
                # Skip the next indented print line
                continue

        elif line.startswith("print"):
            # Extract string from print("...")
            m = re.search(r'"([^"]*)"', line)
            if m:
                output.append(m.group(1))

        elif "=" in line:
            var_name = line.split("=")[0].strip()
            rhs = "=".join(line.split("=")[1:]).strip()
            value = evaluate_expr(rhs, variables)
            variables[var_name] = value

    return output
