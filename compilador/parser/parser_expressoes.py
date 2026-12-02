from ..diagnosticos import ExceptionSyntax
from ..models.models_ast import Binaria, Booleano, Inteiro, VariavelAST


def expressao(parser):
    return logico_ou(parser)


def logico_ou(parser):
    esquerda = logico_e(parser)
    while parser.peek().type == "KW_OR":
        operador = parser.advance()
        direita = logico_e(parser)
        esquerda = Binaria(operador.lexeme, esquerda, direita, operador)
    return esquerda


def logico_e(parser):
    esquerda = igualdade(parser)
    while parser.peek().type == "KW_AND":
        operador = parser.advance()
        direita = igualdade(parser)
        esquerda = Binaria(operador.lexeme, esquerda, direita, operador)
    return esquerda


def igualdade(parser):
    esquerda = comparacao(parser)
    if parser.peek().type in ("EQUAL_EQUAL", "BANG_EQUAL"):
        operador = parser.advance()
        direita = comparacao(parser)
        esquerda = Binaria(operador.lexeme, esquerda, direita, operador)

    return esquerda


def comparacao(parser):
    esquerda = adicao(parser)
    if parser.peek().type in ("LESS", "LESS_EQUAL", "GREATER", "GREATER_EQUAL"):
        operador = parser.advance()
        direita = adicao(parser)
        esquerda = Binaria(operador.lexeme, esquerda, direita, operador)

    return esquerda


def adicao(parser):
    esquerda = parser.termo()
    while parser.peek().type in ("PLUS", "MINUS"):
        operador = parser.advance()
        direita = parser.termo()
        esquerda = Binaria(operador.lexeme, esquerda, direita, operador)

    return esquerda


def termo(parser):
    esquerda = parser.fator()
    while parser.peek().type in ("STAR", "SLASH"):
        operador = parser.advance()
        direita = parser.fator()
        esquerda = Binaria(operador.lexeme, esquerda, direita, operador)
    return esquerda


def fator(parser):
    token = parser.peek()
    if token.type == "INT_LITERAL":
        parser.advance()
        return Inteiro(int(token.lexeme), token)
    if token.type in ("KW_TRUE", "KW_FALSE"):
        parser.advance()
        return Booleano(token.type == "KW_TRUE", token)
    if token.type == "IDENT":
        parser.advance()
        return VariavelAST(token.lexeme, token)
    if parser.match("LPAREN"):
        no = parser.expressao()
        parser.expect("RPAREN")
        return no
    raise ExceptionSyntax(
        token, ("INT_LITERAL", "IDENT", "LPAREN", "KW_TRUE", "KW_FALSE")
    )
