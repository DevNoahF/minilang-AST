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