import copy

import pytest

from vm.bytecode import validar_bytecode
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
    "source_map": {
        "0": {"line": 1, "column": 7},
        "2": {"line": 1, "column": 9},
    },
}


def test_aceita_bytecode_valido():
    assert validar_bytecode(copy.deepcopy(BYTECODE_VALIDO)) == BYTECODE_VALIDO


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