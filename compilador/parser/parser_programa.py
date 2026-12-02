from ..diagnosticos import ExceptionSyntax
from ..models.models_ast import Declaracao, Programa, Saida


def declaracao(parser, permitir_inicializador=False):
    tipo = parser.advance()
    if tipo.type not in ("KW_INT", "KW_BOOL"):
        raise ExceptionSyntax(tipo, ("KW_INT", "KW_BOOL"))
    nome = parser.expect("IDENT")
    inicializador = None
    if permitir_inicializador and parser.match("ASSIGN"):
        inicializador = parser.expressao()
    parser.expect("SEMICOLON")
    return Declaracao(nome.lexeme, inicializador, tipo.lexeme, nome)


def saida(parser):
    token = parser.expect("KW_PRINT")
    parser.expect("LPAREN")
    expressao = parser.expressao()
    parser.expect("RPAREN")
    parser.expect("SEMICOLON")
    return Saida(expressao, token)


def item(parser):
    token = parser.peek()

    if token.type in ("KW_INT", "KW_BOOL"):
        return parser.declaracao()
    if token.type == "IDENT":
        return parser.atribuicao()
    if token.type == "KW_PRINT":
        return parser.saida()
    if token.type == "LBRACE":
        return parser.bloco()
    if token.type == "KW_IF":
        return parser.condicional()
    if token.type == "KW_WHILE":
        return parser.enquanto()
    if token.type == "KW_FOR":
        return parser.para()

    raise ExceptionSyntax(
        token=token,
        expected=(
            "KW_INT", "KW_BOOL", "IDENT", "KW_PRINT", "LBRACE",
            "KW_IF", "KW_WHILE", "KW_FOR",
        ),
    )


def lista_itens(parser, terminador="EOF"):
    itens = []

    while not parser.at_end() and parser.peek().type != terminador:
        itens.append(parser.item())

    return itens


def programa(parser):
    itens = parser.lista_itens()
    parser.expect("EOF")
    return Programa(itens=itens)
