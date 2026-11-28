from typing import NoReturn


class ExceptionSyntax(SyntaxError):
    def __init__(self, token, expected, line=None, column=None):
        self.token = token
        self.expected = (expected,) if isinstance(expected, str) else tuple(expected)
        self.line = token.line if line is None else line
        self.column = token.column if column is None else column

        message = (
            f"Erro sintatico na linha {self.line}, coluna {self.column}: "
            f"encontrado {token.type} ({token.lexeme!r}); "
            f"esperado: {', '.join(self.expected)}"
        )
        super().__init__(message)


class ExceptionSemantica(Exception):
    def __init__(self, message, line=None, column=None):
        self.message = message
        self.line = line
        self.column = column
        if line is None or column is None:
            message = f"Erro semantico: {message}"
        else:
            message = f"Erro semantico na linha {line}, coluna {column}: {message}"
        super().__init__(message)


class ExceptionRepresentacaoIntermediaria(Exception):
    def __init__(self, message):
        self.message = message
        super().__init__(f"Erro RI: {message}")


class ExceptionBytecode(Exception):
    pass


