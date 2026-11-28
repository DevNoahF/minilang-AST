import pytest

from vm.erros import ErroExecucao
from vm.memoria import MemoriaTipada


def test_store_e_load_int_e_bool():
    memoria = MemoriaTipada(["int", "bool"])
    memoria.store(0, 12)
    memoria.store(1, True)

    assert memoria.load(0) == 12
    assert memoria.load(1) is True


def test_load_antes_de_store_gera_erro():
    memoria = MemoriaTipada(["int"])

    with pytest.raises(ErroExecucao, match="antes da escrita"):
        memoria.load(0)


@pytest.mark.parametrize("endereco", [-1, 1])
def test_endereco_invalido_gera_erro(endereco):
    memoria = MemoriaTipada(["int"])

    with pytest.raises(ErroExecucao, match="endereço de memória inválido"):
        memoria.load(endereco)


@pytest.mark.parametrize(
    ("tipo", "valor"),
    [
        ("int", True),
        ("bool", 1),
    ],
)
def test_store_rejeita_tipo_incompativel(tipo, valor):
    memoria = MemoriaTipada([tipo])

    with pytest.raises(ErroExecucao, match="tipo incompatível"):
        memoria.store(0, valor)


def test_erro_de_memoria_preserva_linha_e_coluna():
    memoria = MemoriaTipada(["int"])

    with pytest.raises(ErroExecucao) as resultado:
        memoria.load(0, 3, 8)

    assert (resultado.value.linha, resultado.value.coluna) == (3, 8)