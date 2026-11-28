import pytest

from compilador import Lexer, Parser
from compilador.ast_nodes import Binaria, Declaracao, Inteiro, Programa, Saida
from compilador.diagnosticos import (
    ExceptionRepresentacaoIntermediaria,
    ExceptionSemantica,
)
from compilador.models.models_representacao_intermediaria import (
    InstrucaoBinaria,
    InstrucaoCopia,
    InstrucaoImprimir,
    VariavelRI,
)
from compilador.representacao_intermediaria import (
    compilar_para_ri,
    formatar_representacao_intermediaria,
    gerar_representacao_intermediaria,
)


def compilar_para_ri(source):
    tokens, diagnosticos = Lexer(source).scan_tokens()
    assert diagnosticos == []
    return  gerar_representacao_intermediaria(Parser(tokens).programa())


def test_gera_ri_do_exemplo_do_pdf_em_ordem_posfixa():
    instrucoes = compilar_para_ri("int x; x = 2 + 3 * 4; print(x);")

    assert instrucoes == [
        InstrucaoCopia("s0", VariavelRI(0)),
        InstrucaoBinaria("t1", VariavelRI(3), "*", VariavelRI(4)),
        InstrucaoBinaria("t2", VariavelRI(2), "+", VariavelRI("t1")),
        InstrucaoCopia("s0", VariavelRI("t2")),
        InstrucaoImprimir(VariavelRI("s0")),
    ]
    assert formatar_representacao_intermediaria(instrucoes) == (
        "s0 = 0\n"
        "t1 = 3 * 4\n"
        "t2 = 2 + t1\n"
        "s0 = t2\n"
        "PRINT s0"
    )


def test_mantem_simbolos_e_temporarios_distintos():
    instrucoes = compilar_para_ri(
        "int x; int y; x = 1; y = x + 2; print(y);"
    )

    assert formatar_representacao_intermediaria(instrucoes) == (
        "s0 = 0\n"
        "s1 = 0\n"
        "s0 = 1\n"
        "t1 = s0 + 2\n"
        "s1 = t1\n"
        "PRINT s1"
    )


def test_rejeita_variavel_sem_declaracao():
    with pytest.raises(
        ExceptionSemantica,
        match="Variável não declarada: x",
    ):
        compilar_para_ri("print(x);")


def test_rejeita_declaracao_duplicada():
    programa = Programa([Declaracao("x"), Declaracao("x")])

    with pytest.raises(
        ExceptionSemantica,
        match="Variável já declarada: x",
    ):
        gerar_representacao_intermediaria(programa)


def test_rejeita_no_de_expressao_desconhecido():
    programa = Programa([Saida(Binaria("+", Inteiro(1), object()))])

    with pytest.raises(
        ExceptionRepresentacaoIntermediaria,
        match="Expressão desconhecida",
    ):
        gerar_representacao_intermediaria(programa)


def test_rejeita_operador_binario_nao_suportado():
    programa = Programa([Saida(Binaria("%", Inteiro(4), Inteiro(2)))])

    with pytest.raises(
        ExceptionRepresentacaoIntermediaria,
        match="Operador não suportado: %",
    ):
        gerar_representacao_intermediaria(programa)


def test_rejeita_instrucao_desconhecida_ao_formatar():
    with pytest.raises(
        ExceptionRepresentacaoIntermediaria,
        match="Instrução de RI desconhecida: object",
    ):
        formatar_representacao_intermediaria([object()])
