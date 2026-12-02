import pytest

from compilador.diagnosticos import ExceptionBytecode
from compilador.bytecode_io import formatar_bytecode, salvar_bytecode
from compilador.gerador_bytecode import gerar_bytecode
from compilador.models.models_bytecode import (
    Constante,
    Referencia,
    RIBinaria,
    RICopia,
    RIGoto,
    RIIfFalse,
    RIPrint,
    RIRotulo,
)
from vm.carregador import carregar_bytecode

S0 = Referencia("s0", "int")
T1 = Referencia("t1", "int")
T2 = Referencia("t2", "int")


def ops(bc):
    return [(i["op"], i.get("arg")) for i in bc["instructions"]]


def test_programa_vazio_tem_so_halt():
    bc = gerar_bytecode([])
    assert ops(bc) == [("HALT", None)]
    assert bc["memory_types"] == []
    assert bc["source_map"] == {}


def test_exemplo_do_enunciado():
    ri = [
        RICopia(S0, Constante(0)),
        RIBinaria(T1, Constante(3), "*", Constante(4)),
        RIBinaria(T2, Constante(2), "+", T1),
        RICopia(S0, T2),
        RIPrint(S0),
    ]
    bc = gerar_bytecode(ri)
    assert ops(bc) == [
        ("PUSH_INT", 0), ("STORE", 0),
        ("PUSH_INT", 3), ("PUSH_INT", 4), ("MUL", None), ("STORE", 1),
        ("PUSH_INT", 2), ("LOAD", 1), ("ADD", None), ("STORE", 2),
        ("LOAD", 2), ("STORE", 0),
        ("LOAD", 0), ("PRINT", None),
        ("HALT", None),
    ]
    assert bc["memory_types"] == ["int", "int", "int"]


def test_campos_obrigatorios():
    bc = gerar_bytecode([RIPrint(Constante(1), 1, 1)])
    assert set(bc) == {"version", "instructions", "memory_types", "source_map"}
    assert bc["version"] == 1


def test_bool_vira_push_bool():
    b = Referencia("s0", "bool")
    bc = gerar_bytecode([RICopia(b, Constante(True))])
    assert ops(bc)[0] == ("PUSH_BOOL", True)
    assert bc["memory_types"] == ["bool"]


def test_constante_inteira_zero_e_um_nao_viram_bool():
    bc = gerar_bytecode([RIPrint(Constante(1)), RIPrint(Constante(0))])
    assert ops(bc)[0] == ("PUSH_INT", 1)
    assert ops(bc)[2] == ("PUSH_INT", 0)


@pytest.mark.parametrize("op,opcode", [
    ("+", "ADD"), ("-", "SUB"), ("*", "MUL"), ("/", "DIV"),
    ("<", "LT"), ("<=", "LE"), (">", "GT"), (">=", "GE"),
    ("==", "EQ"), ("!=", "NE"),
])
def test_operadores_com_inteiros(op, opcode):
    destino = Referencia("t1", "bool" if op in ("<", "<=", ">", ">=", "==", "!=") else "int")
    bc = gerar_bytecode([RIBinaria(destino, Constante(1), op, Constante(2))])
    assert ops(bc)[2] == (opcode, None)


@pytest.mark.parametrize("op", ["AND", "OR"])
def test_operadores_logicos(op):
    d = Referencia("t1", "bool")
    bc = gerar_bytecode([RIBinaria(d, Constante(True), op, Constante(False))])
    assert ops(bc)[2] == (op, None)


def test_ordem_dos_operandos_em_sub():
    bc = gerar_bytecode([RIBinaria(T1, Constante(10), "-", Constante(3))])
    assert ops(bc)[:3] == [("PUSH_INT", 10), ("PUSH_INT", 3), ("SUB", None)]


def test_laco_while_resolve_rotulos():
    c = Referencia("s0", "bool")
    ri = [
        RIRotulo("L1"),
        RIIfFalse(c, "L2"),
        RIPrint(Constante(1)),
        RIGoto("L1"),
        RIRotulo("L2"),
    ]
    bc = gerar_bytecode(ri)
    assert ops(bc) == [
        ("LOAD", 0),
        ("JMP_FALSE", 5),
        ("PUSH_INT", 1),
        ("PRINT", None),
        ("JMP", 0),
        ("HALT", None),
    ]


def test_rotulo_final_aponta_para_halt():
    c = Referencia("s0", "bool")
    bc = gerar_bytecode([RIIfFalse(c, "FIM"), RIRotulo("FIM")])
    assert ops(bc) == [("LOAD", 0), ("JMP_FALSE", 2), ("HALT", None)]


def test_rotulos_consecutivos_compartilham_indice():
    ri = [
        RIGoto("A"),
        RIPrint(Constante(1)),
        RIRotulo("A"),
        RIRotulo("B"),
        RIGoto("B"),
    ]
    bc = gerar_bytecode(ri)
    assert ops(bc)[0] == ("JMP", 3)
    assert ops(bc)[3] == ("JMP", 3)


def test_if_else():
    c = Referencia("s0", "bool")
    ri = [
        RIIfFalse(c, "ELSE"),
        RIPrint(Constante(1)),
        RIGoto("FIM"),
        RIRotulo("ELSE"),
        RIPrint(Constante(2)),
        RIRotulo("FIM"),
    ]
    bc = gerar_bytecode(ri)
    assert ops(bc) == [
        ("LOAD", 0), ("JMP_FALSE", 5),
        ("PUSH_INT", 1), ("PRINT", None), ("JMP", 7),
        ("PUSH_INT", 2), ("PRINT", None),
        ("HALT", None),
    ]


def test_mesma_referencia_usa_mesma_posicao():
    ri = [RICopia(S0, Constante(1)), RICopia(S0, Constante(2))]
    bc = gerar_bytecode(ri)
    assert bc["memory_types"] == ["int"]
    assert ops(bc)[1] == ("STORE", 0)
    assert ops(bc)[3] == ("STORE", 0)


def test_source_map_guarda_linha_e_coluna():
    bc = gerar_bytecode([RIPrint(Constante(5), 3, 7)])
    assert bc["source_map"]["0"] == {"line": 3, "column": 7}
    assert bc["source_map"]["1"] == {"line": 3, "column": 7}
    assert "2" not in bc["source_map"]


def test_erro_rotulo_inexistente():
    with pytest.raises(ExceptionBytecode):
        gerar_bytecode([RIGoto("L9")])


def test_erro_rotulo_duplicado():
    with pytest.raises(ExceptionBytecode):
        gerar_bytecode([RIRotulo("L1"), RIRotulo("L1")])


def test_erro_operador_desconhecido():
    with pytest.raises(ExceptionBytecode):
        gerar_bytecode([RIBinaria(T1, Constante(1), "%", Constante(2))])


def test_erro_registro_desconhecido():
    with pytest.raises(ExceptionBytecode):
        gerar_bytecode(["isso nao e RI"])


def test_erro_tipos_diferentes_para_mesmo_nome():
    ri = [
        RICopia(Referencia("s0", "int"), Constante(1)),
        RICopia(Referencia("s0", "bool"), Constante(True)),
    ]
    with pytest.raises(ExceptionBytecode):
        gerar_bytecode(ri)


def test_serializacao_ida_e_volta(tmp_path):
    ri = [RICopia(S0, Constante(0)), RIPrint(S0, 1, 1)]
    bc = gerar_bytecode(ri)
    caminho = tmp_path / "programa.bc"
    salvar_bytecode(bc, caminho)
    assert carregar_bytecode(caminho) == bc


def test_formatar_bytecode():
    bc = gerar_bytecode([RICopia(S0, Constante(0))])
    texto = formatar_bytecode(bc)
    assert texto.splitlines() == [
        "0000  PUSH_INT 0",
        "0001  STORE 0",
        "0002  HALT",
    ]

