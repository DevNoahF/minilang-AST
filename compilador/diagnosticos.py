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
    def __init__(self, message):
        self.message = message
        super().__init__(f"Erro semantico: {message}")


class ExceptionRepresentacaoIntermediaria(Exception):
    pass


class ExceptionBytecode(Exception):
    pass


def erro_representacao_intermediaria(mensagem: str) -> NoReturn:
    raise ExceptionRepresentacaoIntermediaria(mensagem)


