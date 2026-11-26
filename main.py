from dataclasses import dataclass


@dataclass
class Token:
    kind: str
    value: object
    line: int


KEYWORDS = {
    "let": "LET",
    "print": "PRINT",
    "true": "BOOL",
    "false": "BOOL",
}

SYMBOLS = {
    "+": "PLUS",
    "-": "MINUS",
    "*": "STAR",
    "/": "SLASH",
    "=": "EQ",
    ";": "SEMI",
    "(": "LPAREN",
    ")": "RPAREN",
}


def tokenize(source: str) -> list[Token]:
    tokens: list[Token] = []
    i = 0
    line = 1
    n = len(source)

    while i < n:
        ch = source[i]

        if ch == "\n":
            line += 1
            i += 1
        elif ch.isspace():
            i += 1
        elif ch == '"':
            i += 1  # skip opening quote
            start = i
            chars: list[str] = []
            while i < n and source[i] != '"':
                if source[i] == "\\" and i + 1 < n:
                    i += 1
                    esc = {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}
                    chars.append(esc.get(source[i], source[i]))
                else:
                    chars.append(source[i])
                i += 1
            if i >= n:
                raise SyntaxError(f"Line {line}: Unterminated string")
            i += 1  # skip closing quote
            tokens.append(Token("STRING", "".join(chars), line))
        elif ch.isdigit():
            start = i
            while i < n and (source[i].isdigit() or source[i] == "."):
                i += 1
            raw = source[start:i]
            num = float(raw) if "." in raw else int(raw)
            tokens.append(Token("NUMBER", num, line))
        elif ch.isalpha() or ch == "_":
            start = i
            while i < n and (source[i].isalnum() or source[i] == "_"):
                i += 1
            word = source[start:i]
            if word == "true":
                tokens.append(Token("BOOL", True, line))
            elif word == "false":
                tokens.append(Token("BOOL", False, line))
            elif word in KEYWORDS:
                tokens.append(Token(KEYWORDS[word], word, line))
            else:
                tokens.append(Token("IDENT", word, line))
        elif ch in SYMBOLS:
            tokens.append(Token(SYMBOLS[ch], ch, line))
            i += 1
        else:
            raise SyntaxError(f"Line {line}: Unexpected character {ch!r}")

    tokens.append(Token("EOF", None, line))
    return tokens


def run_code(source: str, env: dict[str, object] | None = None) -> None:
    if env is None:
        env = {}
    tokens = tokenize(source)
    pos = 0

    def peek() -> Token:
        return tokens[pos]

    def advance() -> Token:
        nonlocal pos
        tok = tokens[pos]
        pos += 1
        return tok

    def eval_expr() -> object:
        tok = peek()
        if tok.kind in {"NUMBER", "STRING", "BOOL"}:
            advance()
            return tok.value
        if tok.kind == "IDENT":
            advance()
            if tok.value not in env:
                raise NameError(f"Unknown variable {tok.value!r}")
            return env[tok.value]
        if tok.kind == "LPAREN":
            advance()
            val = eval_expr()
            if peek().kind == "RPAREN":
                advance()
            return val
        raise SyntaxError(f"Line {tok.line}: Unexpected token {tok.value!r}")

    while peek().kind != "EOF":
        tok = peek()
        if tok.kind == "PRINT":
            advance()
            # Optional parentheses: print("Hello") OR print "Hello"
            has_paren = False
            if peek().kind == "LPAREN":
                has_paren = True
                advance()
            val = eval_expr()
            if has_paren and peek().kind == "RPAREN":
                advance()
            if peek().kind == "SEMI":
                advance()
            print(val)
        elif tok.kind == "LET":
            advance()
            name_tok = advance()
            if peek().kind == "EQ":
                advance()
            val = eval_expr()
            if peek().kind == "SEMI":
                advance()
            env[str(name_tok.value)] = val
        elif tok.kind == "SEMI":
            advance()
        else:
            val = eval_expr()
            if peek().kind == "SEMI":
                advance()


if __name__ == "__main__":
    env: dict[str, object] = {}
    print("Type a line like: print(\"Hello\")  (or 'exit' to quit)")
    while True:
        user_line = input("> ")
        if user_line.strip().lower() == "exit":
            break
        try:
            run_code(user_line, env)
        except Exception as err:
            print(f"Error: {err}")