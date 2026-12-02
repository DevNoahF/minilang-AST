import copy

import pytest

from vm.bytecode import validar_bytecode
from vm.erros import ErroBytecode
from vm.maquina import executar_bytecode
from vm.carregador import carregar_bytecode
from compilador.bytecode_io import salvar_bytecode
from compilador.gerador_bytecode import gerar_bytecode
from compilador.models.models_bytecode import Constante, RIPrint


BYTECODE_VALIDO = {
    "version": 1,
    "instructions": [
        {"op": "PUSH_INT", "arg": 2},
        {"op": "PUSH_INT", "arg": 3},
        {"op": "ADD"},
        {"op": "PRINT"},
        {"op": "HALT"},
    ],
    "memory_types": [],
    "source_map": {
        "0": {"line": 1, "column": 7},
        "2": {"line": 1, "column": 9},
    },
}


def test_aceita_bytecode_valido():
    assert validar_bytecode(copy.deepcopy(BYTECODE_VALIDO)) == BYTECODE_VALIDO


def test_aceita_formato_emitido_pelo_gerador_e_executa(tmp_path):
    bytecode_compilador = gerar_bytecode([RIPrint(Constante(17), 4, 8)])
    caminho = tmp_path / "integracao.bc"
    salvar_bytecode(bytecode_compilador, caminho)

    normalizado = carregar_bytecode(caminho)

    assert normalizado["version"] == 1
    assert normalizado["instructions"] == bytecode_compilador["instructions"]
    assert normalizado["source_map"] == {
        "0": {"line": 4, "column": 8},
        "1": {"line": 4, "column": 8},
    }
    assert executar_bytecode(normalizado) == ["17"]


@pytest.mark.parametrize(
    "alterar",
    [
        lambda bc: bc.update(version=2),
        lambda bc: bc["instructions"].__setitem__(0, {"op": "NOPE"}),
        lambda bc: bc["instructions"].__setitem__(
            0, {"op": "PUSH_INT", "arg": True}
        ),
        lambda bc: bc["memory_types"].append("string"),
        lambda bc: bc.update(source_map=[]),
        lambda bc: bc["instructions"].__setitem__(
            4, {"op": "JMP", "arg": True}
        ),
        lambda bc: bc["instructions"].pop(),
    ],
)
def test_rejeita_bytecode_invalido(alterar):
    bytecode = copy.deepcopy(BYTECODE_VALIDO)
    alterar(bytecode)

    with pytest.raises(ErroBytecode):
        validar_bytecode(bytecode)
