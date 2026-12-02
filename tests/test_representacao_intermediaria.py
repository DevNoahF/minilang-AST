import pytest

from compilador import Lexer, Parser
from compilador.ast_nodes import Binaria, Inteiro, Programa, Saida
from compilador.diagnosticos import ExceptionRepresentacaoIntermediaria
from compilador.gerador_bytecode import gerar_bytecode
from compilador.models.models_bytecode import (
    Constante, Referencia, RIBinaria, RICopia, RIGoto,
    RIIfFalse, RIPrint, RIRotulo,
)
from compilador.representacao_intermediaria import (
    formatar_representacao_intermediaria,
    gerar_representacao_intermediaria,
)
from compilador.semantica import AnalisadorSemantico
from vm.maquina import executar_bytecode


def compilar_para_ri(fonte):
    tokens, diagnosticos = Lexer(fonte).scan_tokens()
    assert diagnosticos == []
    programa = Parser(tokens).programa()
    analise = AnalisadorSemantico().analisar(programa)
    assert analise.diagnosticos == []
    return gerar_representacao_intermediaria(programa)


def executar(fonte):
    ri = compilar_para_ri(fonte)
    return executar_bytecode(gerar_bytecode(ri))


def test_exemplo_do_pdf_em_ordem_posfixa():
    ri = compilar_para_ri("int x; x = 2 + 3 * 4; print(x);")
    s0 = Referencia("s0", "int")
    t1 = Referencia("t1", "int")
    t2 = Referencia("t2", "int")

    assert ri == [
        RICopia(s0, Constante(0), 1, 5),
        RIBinaria(t1, Constante(3), "*", Constante(4), 1, 18),
        RIBinaria(t2, Constante(2), "+", t1, 1, 14),
        RICopia(s0, t2, 1, 8),
        RIPrint(s0, 1, 23),
    ]
    assert formatar_representacao_intermediaria(ri) == (
        "s0 = 0\n"
        "t1 = 3 * 4\n"
        "t2 = 2 + t1\n"
        "s0 = t2\n"
        "PRINT s0"
    )
    assert executar_bytecode(gerar_bytecode(ri)) == ["14"]


def test_bool_e_operadores_logicos():
    ri = compilar_para_ri("bool b; b = true OR false AND false; print(b);")
    assert ri[0] == RICopia(Referencia("s0", "bool"), Constante(False), 1, 6)
    assert [r.operador for r in ri if isinstance(r, RIBinaria)] == ["AND", "OR"]
    assert ri[-1].linha == 1 and ri[-1].coluna == 38
    assert executar_bytecode(gerar_bytecode(ri)) == ["true"]


def test_sombreamento_usa_identidades_distintas():
    ri = compilar_para_ri("int x; x = 7; { print(x); bool x; x = true; print(x); } print(x);")
    copias = [r for r in ri if isinstance(r, RICopia)]
    saidas = [r.operando for r in ri if isinstance(r, RIPrint)]
    assert copias[0].destino == Referencia("s0", "int")
    assert copias[2].destino == Referencia("s1", "bool")
    assert saidas == [Referencia("s0", "int"), Referencia("s1", "bool"), Referencia("s0", "int")]
    assert executar_bytecode(gerar_bytecode(ri)) == ["7", "true", "7"]


def test_while_recalcula_condicao_e_reinicializa_declaracao_local():
    fonte = "int i; while (i < 2) { int k; k = k + 1; print(k); i = i + 1; }"
    ri = compilar_para_ri(fonte)
    assert isinstance(ri[1], RIRotulo)
    assert isinstance(ri[3], RIIfFalse)
    assert isinstance(ri[-2], RIGoto)
    assert isinstance(ri[-1], RIRotulo)
    assert ri[-2].rotulo == ri[1].nome
    assert ri[3].rotulo == ri[-1].nome
    assert executar_bytecode(gerar_bytecode(ri)) == ["1", "1"]


def test_if_else_e_mapa_de_origem_da_divisao():
    fonte = "if (false) { print(1); } else { print(2); }\nprint(1 / 0);"
    ri = compilar_para_ri(fonte)
    assert any(isinstance(r, RIIfFalse) for r in ri)
    assert any(isinstance(r, RIGoto) for r in ri)
    divisao = next(r for r in ri if isinstance(r, RIBinaria) and r.operador == "/")
    assert (divisao.linha, divisao.coluna) == (2, 9)
    bc = gerar_bytecode(ri)
    indice = next(i for i, r in enumerate(bc["instructions"]) if r["op"] == "DIV")
    assert bc["source_map"][str(indice)] == {"line": 2, "column": 9}


def test_compilacoes_criam_temporarios_e_rotulos_novos():
    fonte = "while (false) { print(1 + 2); }"
    assert compilar_para_ri(fonte) == compilar_para_ri(fonte)


def test_ast_precisa_estar_anotada():
    with pytest.raises(ExceptionRepresentacaoIntermediaria, match="Expressão sem tipo válido"):
        gerar_representacao_intermediaria(Programa([Saida(Binaria("+", Inteiro(1), Inteiro(2)))]))


def test_rejeita_no_desconhecido():
    with pytest.raises(ExceptionRepresentacaoIntermediaria, match="Instrução desconhecida"):
        gerar_representacao_intermediaria(Programa([object()]))


def test_rejeita_instrucao_desconhecida_ao_formatar():
    with pytest.raises(ExceptionRepresentacaoIntermediaria, match="Instrução de RI desconhecida"):
        formatar_representacao_intermediaria([object()])
