#!/usr/bin/env python3
"""lexer - Configurable lexical analyzer and tokenizer.

Tokenize source code or text with regex-based rules. Zero dependencies.
"""

import argparse
import json
import re
import sys

PRESETS = {
    "python": [
        ("COMMENT", r'#[^\n]*'),
        ("STRING", r'"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'|"[^"\n]*"|\'[^\'\n]*\''),
        ("NUMBER", r'\b\d+\.?\d*([eE][+-]?\d+)?\b'),
        ("KEYWORD", r'\b(def|class|if|elif|else|for|while|return|import|from|as|with|try|except|finally|raise|yield|lambda|and|or|not|in|is|True|False|None|pass|break|continue|global|nonlocal|assert|del|async|await)\b'),
        ("DECORATOR", r'@\w+'),
        ("OPERATOR", r'[+\-*/%=<>!&|^~]+|:='),
        ("DELIMITER", r'[()[\]{},;:.]'),
        ("IDENT", r'\b[a-zA-Z_]\w*\b'),
        ("NEWLINE", r'\n'),
        ("WHITESPACE", r'[ \t]+'),
    ],
    "json": [
        ("STRING", r'"(?:[^"\\]|\\.)*"'),
        ("NUMBER", r'-?\d+\.?\d*([eE][+-]?\d+)?'),
        ("BOOL", r'\b(true|false)\b'),
        ("NULL", r'\bnull\b'),
        ("DELIMITER", r'[{}[\],:]'),
        ("WHITESPACE", r'\s+'),
    ],
    "generic": [
        ("COMMENT", r'//[^\n]*|/\*[\s\S]*?\*/|#[^\n]*'),
        ("STRING", r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\''),
        ("NUMBER", r'\b\d+\.?\d*([eE][+-]?\d+)?\b'),
        ("OPERATOR", r'[+\-*/%=<>!&|^~]+'),
        ("DELIMITER", r'[()[\]{},;:.]'),
        ("IDENT", r'\b[a-zA-Z_]\w*\b'),
        ("NEWLINE", r'\n'),
        ("WHITESPACE", r'[ \t]+'),
    ],
}


def tokenize(text, rules):
    tokens = []
    pos = 0
    combined = "|".join(f"(?P<{name}>{pattern})" for name, pattern in rules)
    regex = re.compile(combined)
    for m in regex.finditer(text):
        if m.start() > pos:
            tokens.append(("ERROR", text[pos:m.start()], pos))
        kind = m.lastgroup
        tokens.append((kind, m.group(), m.start()))
        pos = m.end()
    if pos < len(text):
        tokens.append(("ERROR", text[pos:], pos))
    return tokens


def cmd_tokenize(args):
    text = open(args.file).read() if args.file != "-" else sys.stdin.read()
    rules = PRESETS.get(args.lang or "generic", PRESETS["generic"])
    tokens = tokenize(text, rules)

    skip = set()
    if not args.all:
        skip = {"WHITESPACE", "NEWLINE"}

    if args.json:
        out = [{"type": t, "value": v, "pos": p} for t, v, p in tokens if t not in skip]
        print(json.dumps(out, indent=2))
    else:
        for kind, value, pos in tokens:
            if kind in skip:
                continue
            display = repr(value) if len(value) > 40 else value
            print(f"  {pos:>5}  {kind:<12}  {display}")


def cmd_stats(args):
    text = open(args.file).read() if args.file != "-" else sys.stdin.read()
    rules = PRESETS.get(args.lang or "generic", PRESETS["generic"])
    tokens = tokenize(text, rules)

    counts = {}
    for kind, value, _ in tokens:
        counts[kind] = counts.get(kind, 0) + 1

    total = len(tokens)
    print(f"  Total tokens: {total}")
    print(f"\n  By type:")
    for kind, count in sorted(counts.items(), key=lambda x: -x[1]):
        pct = count * 100 / total if total else 0
        print(f"    {kind:<12} {count:>6} ({pct:>5.1f}%)")

    # Unique identifiers
    idents = set(v for k, v, _ in tokens if k == "IDENT")
    print(f"\n  Unique identifiers: {len(idents)}")
    if idents and len(idents) <= 30:
        print(f"    {', '.join(sorted(idents)[:30])}")


def cmd_highlight(args):
    """Syntax highlight with ANSI colors."""
    text = open(args.file).read() if args.file != "-" else sys.stdin.read()
    rules = PRESETS.get(args.lang or "generic", PRESETS["generic"])
    tokens = tokenize(text, rules)

    colors = {
        "KEYWORD": "\033[1;34m", "STRING": "\033[32m", "NUMBER": "\033[33m",
        "COMMENT": "\033[90m", "OPERATOR": "\033[1;35m", "DECORATOR": "\033[36m",
        "IDENT": "\033[0m", "DELIMITER": "\033[0m", "ERROR": "\033[1;31m",
        "BOOL": "\033[33m", "NULL": "\033[33m",
    }
    reset = "\033[0m"

    for kind, value, _ in tokens:
        color = colors.get(kind, "")
        sys.stdout.write(f"{color}{value}{reset}")


def cmd_langs(args):
    print("Available presets:")
    for name, rules in sorted(PRESETS.items()):
        types = [r[0] for r in rules]
        print(f"  {name:<10} {len(rules)} rules: {', '.join(types)}")


def main():
    p = argparse.ArgumentParser(description="Lexical analyzer and tokenizer")
    sub = p.add_subparsers(dest="cmd")

    tp = sub.add_parser("tokenize", help="Tokenize source file")
    tp.add_argument("file", help="Source file (- for stdin)")
    tp.add_argument("-l", "--lang", choices=list(PRESETS.keys()))
    tp.add_argument("--json", action="store_true")
    tp.add_argument("-a", "--all", action="store_true", help="Include whitespace")

    sp = sub.add_parser("stats", help="Token statistics")
    sp.add_argument("file")
    sp.add_argument("-l", "--lang", choices=list(PRESETS.keys()))

    hp = sub.add_parser("highlight", help="Syntax highlight")
    hp.add_argument("file")
    hp.add_argument("-l", "--lang", choices=list(PRESETS.keys()))

    sub.add_parser("langs", help="List language presets")

    args = p.parse_args()
    if not args.cmd:
        p.print_help()
        sys.exit(1)
    {"tokenize": cmd_tokenize, "stats": cmd_stats, "highlight": cmd_highlight, "langs": cmd_langs}[args.cmd](args)


if __name__ == "__main__":
    main()
