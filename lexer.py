#!/usr/bin/env python3
"""Configurable lexer/tokenizer."""
import sys, re
RULES=[
    ('NUMBER',r'\d+(\.\d+)?'),('STRING',r'"[^"]*"'),('IDENT',r'[a-zA-Z_]\w*'),
    ('OP',r'[+\-*/=<>!]=?|[(){}\[\],;.]'),('WS',r'\s+'),('COMMENT',r'//[^\n]*'),
]
def lex(code):
    tokens=[]; pos=0; pattern='|'.join(f'(?P<{n}>{p})' for n,p in RULES)
    for m in re.finditer(pattern,code):
        kind=m.lastgroup
        if kind not in ('WS','COMMENT'): tokens.append((kind,m.group(),m.start()))
    return tokens
code=sys.argv[1] if len(sys.argv)>1 else 'x = 42 + y * 3.14; // comment\nif (x > 0) { print("hello"); }'
for kind,val,pos in lex(code): print(f"  {kind:8s} {val!r}")
