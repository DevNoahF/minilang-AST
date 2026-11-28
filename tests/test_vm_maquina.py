from vm.maquina import executar_bytecode


def test_executa_push_print_halt():
    bytecode = {
        "version": 1,
        "instructions": [
            {"op": "PUSH_INT", "arg": 5},
            {"op": "PRINT"},
            {"op": "HALT"},
        ],
        "memory_types": [],
        "source_map": {},
    }

    assert executar_bytecode(bytecode) == ["5"]

def test_executa_soma():
    bytecode = {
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

    assert executar_bytecode(bytecode) == ["5"]


def test_executa_operacao_booleana():
    bytecode = {
        "version": 1,
        "instructions": [
            {"op": "PUSH_BOOL", "arg": True},
            {"op": "PUSH_BOOL", "arg": False},
            {"op": "OR"},
            {"op": "PRINT"},
            {"op": "HALT"},
        ],
        "memory_types": [],
        "source_map": {},
    }

    assert executar_bytecode(bytecode) == ["true"]