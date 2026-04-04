# lexer

Configurable lexical analyzer and tokenizer with syntax highlighting.

## Usage

```bash
python3 lexer.py tokenize main.py -l python
python3 lexer.py tokenize data.json -l json --json
python3 lexer.py stats main.py -l python
python3 lexer.py highlight main.py -l python
python3 lexer.py langs
echo 'x = 42' | python3 lexer.py tokenize - -l python
```

## Features

- Regex-based tokenization
- Language presets (Python, JSON, generic)
- Token statistics with type breakdown
- ANSI syntax highlighting
- JSON output mode
- Unique identifier extraction
- Stdin support
- Zero dependencies
