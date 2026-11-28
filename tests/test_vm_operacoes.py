import pytest

from vm.erros import ErroExecucao
from vm.operacoes import aplicar_operacao


@pytest.mark.parametrize(
    ("opcode", "esquerda", "direita", "esperado"),
    [
        ("ADD", 2, 3, 5),
        ("SUB", 8, 3, 5),
        ("MUL", 3, 4, 12),
        ("DIV", 7, 2, 3),
        ("LT", 2, 3, True),
        ("LE", 3, 3, True),
        ("GT", 4, 3, True),
        ("GE", 3, 3, True),
        ("EQ", True, True, True),
        ("EQ", 4, 4, True),
        ("NE", False, True, True),
        ("AND", True, False, False),
        ("OR", True, False, True),
    ],
)
def test_operacoes(opcode, esquerda, direita, esperado):
    assert aplicar_operacao(opcode, esquerda, direita) == esperado


def test_divisao_trunca_em_direcao_a_zero():
    assert aplicar_operacao("DIV", -7, 2) == -3
    assert aplicar_operacao("DIV", 7, -2) == -3


def test_divisao_por_zero_tem_posicao():
    with pytest.raises(ErroExecucao) as resultado:
        aplicar_operacao("DIV", 1, 0, 5, 12)

    assert (resultado.value.linha, resultado.value.coluna) == (5, 12)
    assert "divisão por zero" in str(resultado.value)


@pytest.mark.parametrize(
    ("opcode", "esquerda", "direita"),
    [
        ("ADD", True, 1),
        ("LT", 1, False),
        ("AND", True, 1),
        ("EQ", 1, True),
    ],
)
def test_operacao_rejeita_tipos_incompativeis(opcode, esquerda, direita):
    with pytest.raises(ErroExecucao, match="exige"):
        aplicar_operacao(opcode, esquerda, direita)


def test_opcode_desconhecido_gera_erro():
    with pytest.raises(ErroExecucao, match="instrução inválida"):
        aplicar_operacao("OP_INVALIDO", 1, 2)