import re
import json
from typing import Tuple
from pygments.lexers import guess_lexer, TextLexer
from pygments.util import ClassNotFound

# Explicit regex patterns for high-confidence language matching
LANGUAGE_PATTERNS = [
    ("javascript", [
        r'^\s*(const|let|var)\s+[a-zA-Z_]\w*\s*=',
        r'^\s*(function|async\s+function)\s*\w*\(',
        r'=>\s*\{',
        r'console\.log\(',
        r'^\s*import\s+.*from\s+[\'"].*[\'"]',
    ]),
    ("python", [
        r'^\s*(def|class)\s+[a-zA-Z_]\w*\s*\(',
        r'^\s*(import|from)\s+[a-zA-Z_]\w*(\s+import\s+)?',
        r'^\s*if\s+__name__\s*==\s*[\'"]__main__[\'"]:',
        r'^\s*(elif|except|finally)\s*:',
        r'^\s*print\(',
    ]),
    ("typescript", [
        r'^\s*(interface|type|enum)\s+[a-zA-Z_]',
        r':\s*(string|number|boolean|any|void|unknown)\b',
    ]),
    ("html", [
        r'<!DOCTYPE\s+html>',
        r'</?(div|span|p|a|h[1-6]|table|tr|td|body|head|html|script|style)[^>]*>',
    ]),
    ("css", [
        r'^\s*[.#]?[a-zA-Z0-9_-]+\s*\{[^}]*:[^}]*\}',
    ]),
    ("sql", [
        r'^\s*(SELECT|INSERT\s+INTO|UPDATE|DELETE\s+FROM|CREATE\s+TABLE|DROP\s+TABLE|ALTER\s+TABLE)\b',
    ]),
    ("bash", [
        r'^#!/(usr/)?bin/(bash|sh|zsh)',
        r'^\s*(sudo|apt-get|yum|npm|pip|cargo|git|docker)\s+',
    ]),
    ("cpp", [
        r'^\s*#include\s+<[a-zA-Z0-9_.]+>',
        r'^\s*using\s+namespace\s+std;',
        r'\bstd::(cout|cin|vector|string|map)\b',
    ]),
    ("go", [
        r'^\s*package\s+[a-zA-Z_]',
        r'^\s*func\s+(\([^)]+\)\s*)?[a-zA-Z_]\w*\(',
    ]),
    ("rust", [
        r'^\s*fn\s+[a-zA-Z_]\w*\(',
        r'^\s*let\s+mut\s+',
        r'println!\(',
    ]),
]

# Obscure Pygments lexers that often give false positives on general code or text
OBSCURE_LEXERS = {"scdoc", "gdscript", "ragel", "chaiscript", "lasso", "postscript", "tcl", "pawn", "befunge"}

class CodeDetector:
    """Detects whether clipboard content is code and determines its programming language."""

    @classmethod
    def detect(cls, text: str) -> Tuple[bool, str]:
        if not text or not text.strip():
            return False, ""

        trimmed = text.strip()

        # 1. JSON check
        if (trimmed.startswith('{') and trimmed.endswith('}')) or (trimmed.startswith('[') and trimmed.endswith(']')):
            try:
                json.loads(trimmed)
                return True, "json"
            except Exception:
                pass

        # 2. Check high-confidence regex pattern rules first
        for lang, patterns in LANGUAGE_PATTERNS:
            for pat in patterns:
                if re.search(pat, trimmed, re.MULTILINE | re.IGNORECASE):
                    return True, lang

        # 3. Check for general code structure (braces, indents, assignment, statements)
        lines = [line for line in trimmed.splitlines() if line.strip()]
        code_symbol_count = len(re.findall(r'[{}()<>=;+\-*/|&!@#$^%]', trimmed))
        word_count = len(re.findall(r'\b[a-zA-Z_]\w*\b', trimmed))

        # Check if text is plain prose text (sentences ending with punctuation, no code symbols)
        if code_symbol_count == 0 or (word_count > 0 and code_symbol_count / max(word_count, 1) < 0.1):
            # Check if looks like plain sentence
            if not re.search(r'(def|class|function|var|val|let|const|if|for|while|return)\b', trimmed):
                return False, ""

        # 4. Pygments lexer guess fallback
        try:
            lexer = guess_lexer(trimmed)
            lexer_name = lexer.name.lower()
            aliases = [a.lower() for a in getattr(lexer, 'aliases', [])]

            if isinstance(lexer, TextLexer) or lexer_name == "text":
                return False, ""

            # Filter out obscure Pygments false positives
            if any(alias in OBSCURE_LEXERS for alias in aliases) or lexer_name in OBSCURE_LEXERS:
                # Fallback to general code fence without obscure tag if code-like, else false
                if code_symbol_count > 2 or '\n' in trimmed:
                    return True, ""
                return False, ""

            matched_alias = aliases[0] if aliases else lexer_name.split()[0]
            return True, matched_alias

        except ClassNotFound:
            if code_symbol_count > 2:
                return True, ""
            return False, ""
        except Exception:
            return False, ""
