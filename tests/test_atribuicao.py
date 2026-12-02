import pytest

from compilador import Lexer, Parser
from compilador.diagnosticos import ExceptionSyntax
from compilador.models.models_ast import Binaria, Inteiro
from compilador.parser.parser_atribuicao import atribuicao


def criar_parser(fonte):
    tokens, diagnosticos = Lexer(fonte).scan_tokens()
    assert diagnosticos == []
    return Parser(tokens)


@pytest.mark.parametrize("fonte,nome,expressao", [
    ("idade = 18;", "idade", Inteiro(18)),
    ("resultado = 10 + 20;", "resultado", Binaria("+", Inteiro(10), Inteiro(20))),
    ("x = 10;", "x", Inteiro(10)),
    (
        "total = (2 + 3) * 4;", "total",
        Binaria("*", Binaria("+", Inteiro(2), Inteiro(3)), Inteiro(4)),
    ),
])
def test_atribuicao_valida(fonte, nome, expressao):
    parser = criar_parser(fonte)
    no = atribuicao(parser)

    assert no.nome == nome
    assert no.expressao == expressao
    assert no.token.lexeme == nome
    assert (no.token.line, no.token.column) == (1, 1)
    assert parser.at_end()


@pytest.mark.parametrize("fonte", [
    "x = 10",
    "idade 18;",
    "x = ;",
    "x = 1 + ;",
    "= 5;",
])
def test_atribuicao_invalida(fonte):
    parser = criar_parser(fonte)
    with pytest.raises(ExceptionSyntax):
        atribuicao(parser)
