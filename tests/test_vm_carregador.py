import json

import pytest

from vm.carregador import carregar_bytecode
from vm.erros import ErroBytecode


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
    "source_map": {},
}


def test_carrega_bytecode_valido(tmp_path):
    caminho = tmp_path / "programa.bc"
    caminho.write_text(json.dumps(BYTECODE_VALIDO), encoding="utf-8")

    assert carregar_bytecode(caminho) == BYTECODE_VALIDO


def test_json_malformado_gera_erro_bytecode(tmp_path):
    caminho = tmp_path / "ruim.bc"
    caminho.write_text("{ json inválido", encoding="utf-8")

    with pytest.raises(ErroBytecode, match="JSON de bytecode inválido"):
        carregar_bytecode(caminho)


def test_arquivo_inexistente_gera_erro_bytecode(tmp_path):
    caminho = tmp_path / "ausente.bc"

    with pytest.raises(ErroBytecode, match="não foi possível ler"):
        carregar_bytecode(caminho)


def test_json_valido_com_bytecode_invalido_gera_erro_bytecode(tmp_path):
    caminho = tmp_path / "versao.bc"
    bytecode = {**BYTECODE_VALIDO, "version": 99}
    caminho.write_text(json.dumps(bytecode), encoding="utf-8")

    with pytest.raises(ErroBytecode, match="versão"):
        carregar_bytecode(caminho)
