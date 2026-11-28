import pytest

from vm.erros import ErroExecucao
from vm.pilha import PilhaOperandos


def test_push_e_pop_seguem_lifo():
    pilha = PilhaOperandos()
    pilha.push(2)
    pilha.push(5)

    assert pilha.pop() == 5
    assert pilha.pop() == 2
    assert pilha.tamanho() == 0


def test_pop_dois_retorna_esquerda_e_direita():
    pilha = PilhaOperandos()
    pilha.push(8)
    pilha.push(3)

    assert pilha.pop_dois() == (8, 3)
    assert pilha.tamanho() == 0


def test_pop_em_pilha_vazia_gera_erro_com_posicao():
    pilha = PilhaOperandos()

    with pytest.raises(ErroExecucao) as resultado:
        pilha.pop(4, 7)

    assert str(resultado.value) == (
        "Erro de execução na linha 4, coluna 7: pilha insuficiente"
    )


def test_pop_dois_com_um_valor_nao_altera_pilha():
    pilha = PilhaOperandos()
    pilha.push(9)

    with pytest.raises(ErroExecucao, match="pilha insuficiente"):
        pilha.pop_dois()

    assert pilha.tamanho() == 1
    assert pilha.pop() == 9