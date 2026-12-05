"""Persian/English query normalization + safe arithmetic folding (no eval)."""
import re
_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
B_BEFORE = r"(?<![^\W_])"
B_AFTER = r"(?![^\W_])"
NOT_LETTER_AFTER = r"(?![^\W\d_])"

def normalize_digits(t):
    """Persian / Arabic-Indic digits -> Latin, remove commas, trim."""
    return str(t).translate(_DIGITS).replace(",", "").replace("٬", "").strip()

def normalize_query_text(t):
    t = str(t).translate(_DIGITS)
    t = t.replace("٫", ".").replace("٬", "")
    t = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", t)
    for ch in ("\u200c", "\u200f", "\u200e"):
        t = t.replace(ch, " ")
    for ch in "؟?!،:;,":
        t = t.replace(ch, " ")
    t = t.replace("ي", "ی").replace("ك", "ک")
    return " ".join(t.split()).lower()

_TOK = re.compile(r"\s*(?:(\d+(?:\.\d+)?|\.\d+)|([+\-*/x×÷()]))")
_MUL, _DIV = {"*", "x", "×"}, {"/", "÷"}
_MAX_EXPR, _MAX_DEPTH = 80, 20

class _Bad(Exception):
    pass

def _tokenize(expr):
    out, pos = [], 0
    expr = expr.strip()
    while pos < len(expr):
        m = _TOK.match(expr, pos)
        if not m:
            raise _Bad
        out.append(float(m.group(1)) if m.group(1) is not None else m.group(2))
        pos = m.end()
    return out

class _Parser:
    def __init__(self, toks):
        self.t, self.i, self.depth = toks, 0, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def take(self):
        v = self.peek()
        self.i += 1
        return v

    def expr(self):
        v = self.term()
        while self.peek() in ("+", "-"):
            op = self.take()
            r = self.term()
            v = v + r if op == "+" else v - r
        return v

    def term(self):
        v = self.factor()
        while self.peek() in _MUL | _DIV:
            op = self.take()
            r = self.factor()
            if op in _MUL:
                v *= r
            else:
                if r == 0:
                    raise _Bad
                v /= r
        return v

    def factor(self):
        self.depth += 1
        if self.depth > _MAX_DEPTH:
            raise _Bad
        t = self.take()
        try:
            if t in ("+", "-"):
                v = self.factor()
                return v if t == "+" else -v
            if t == "(":
                v = self.expr()
                if self.take() != ")":
                    raise _Bad
                return v
            if isinstance(t, float):
                return t
            raise _Bad
        finally:
            self.depth -= 1

def safe_eval(expr):
    """Evaluate +,-,*,/,x,×,÷ and parentheses. Returns float or None on any problem."""
    if not expr or len(expr) > _MAX_EXPR:
        return None
    try:
        p = _Parser(_tokenize(expr))
        v = p.expr()
        if p.i != len(p.t):
            return None
        return v if v == v and abs(v) != float("inf") else None
    except (_Bad, OverflowError, ZeroDivisionError, RecursionError):
        return None

_ARITH_PREFIX = re.compile(r"^[\d\s.+\-*/x×÷()]+")
_HAS_OP = re.compile(r"[\d)]\s*[+\-*/x×÷]")

def _fmt_plain(v):
    s = f"{v:.10f}".rstrip("0").rstrip(".")
    return s or "0"

def fold_arithmetic(text):
    """If the text starts with an arithmetic expression that has an operator, replace it
    with its (positive) result: '2*3 btc' -> '6 btc'. Otherwise unchanged."""
    m = _ARITH_PREFIX.match(text)
    if not m:
        return text
    cand = m.group(0)
    for end in range(len(cand), 0, -1):
        expr = cand[:end].strip()
        if not expr or not (expr[-1].isdigit() or expr[-1] in ").") or not _HAS_OP.search(expr):
            continue
        v = safe_eval(expr)
        if v is not None:
            if v > 0:
                rest = text[end:].lstrip()
                return _fmt_plain(v) + (" " + rest if rest else "")
            return text
    return text

def clean_query(raw):
    """normalize_query_text + fold_arithmetic: the canonical pre-parse cleanup."""
    return fold_arithmetic(normalize_query_text(raw or ""))
