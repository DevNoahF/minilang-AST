from .caracteres import (
    is_ascii_digit, is_identifier_part, is_identifier_start, is_whitespace,
)
from .diagnostic import Diagnostic
from .token import Token
from .token_type import KEYWORDS, SIMBOLOS_SIMPLES, TokenType


class Lexer:
    def __init__(self, source):
        self.source = source.replace("\r\n", "\n")

        self.start = 0
        self.current = 0
        self.line = 1
        self.column = 1
        self.start_line = 1
        self.start_column = 1

        self.tokens = []
        self.diagnostics = []

    def scan_tokens(self):
        while not self.at_end():
            self.start = self.current
            self.start_line = self.line
            self.start_column = self.column
            self.scan_token()

        eof = Token(TokenType.EOF, "", self.line, self.column)
        self.tokens.append(eof)
        return self.tokens, self.diagnostics


    def scan_token(self):
        if self.peek() == "/" and self.peek_next() == "/":
            self.advance()
            self.advance()
            self.line_comment()
            return

        caractere = self.advance()

        if is_identifier_start(caractere):
            self.identifier()
        elif is_ascii_digit(caractere):
            self.number()
        elif caractere == "/":
            self.add_token(TokenType.SLASH)
        elif caractere == "=":
            if self.match("="):
                self.add_token(TokenType.EQUAL_EQUAL)
            else:
                self.add_token(TokenType.ASSIGN)
        elif caractere == "!":
            if self.match("="):
                self.add_token(TokenType.BANG_EQUAL)
            else:
                self.report_invalid_character(caractere)
        elif caractere == "<":
            if self.match("="):
                self.add_token(TokenType.LESS_EQUAL)
            else:
                self.add_token(TokenType.LESS)
        elif caractere == ">":
            if self.match("="):
                self.add_token(TokenType.GREATER_EQUAL)
            else:
                self.add_token(TokenType.GREATER)
        elif caractere in SIMBOLOS_SIMPLES:
            self.add_token(SIMBOLOS_SIMPLES[caractere])
        elif is_whitespace(caractere):
            while is_whitespace(self.peek()):
                self.advance()
        else:
            self.report_invalid_character(caractere)


    def at_end(self):
        return self.current >= len(self.source)

    def advance(self):
        caractere = self.source[self.current]
        self.current += 1

        if caractere in ("\r", "\n"):
            self.line += 1
            self.column = 1
        else:
            self.column += 1

        return caractere

    def peek(self):
        if self.at_end():
            return "\0"
        return self.source[self.current]

    def peek_next(self):
        if self.current + 1 >= len(self.source):
            return "\0"
        return self.source[self.current + 1]

    def match(self, expected):
        if self.at_end() or self.source[self.current] != expected:
            return False

        self.advance()
        return True


    def add_token(self, type_):
        lexeme = self.source[self.start:self.current]
        token = Token(type_, lexeme, self.start_line, self.start_column)
        self.tokens.append(token)


    def identifier(self):
        while is_identifier_part(self.peek()):
            self.advance()

        lexeme = self.source[self.start:self.current]
        type_ = KEYWORDS.get(lexeme, TokenType.IDENT)
        self.add_token(type_)

    def number(self):
        while is_ascii_digit(self.peek()):
            self.advance()
        self.add_token(TokenType.INT_LITERAL)

    def line_comment(self):
        while not self.at_end() and self.peek() != "\r" and self.peek() != "\n":
            self.advance()


    def report_invalid_character(self, character):
        message = f"simbolo invalido: {character!r}"
        diagnostic = Diagnostic(
            character,
            self.start_line,
            self.start_column,
            message,
        )
        self.diagnostics.append(diagnostic)
