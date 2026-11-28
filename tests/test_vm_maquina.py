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


def test_store_e_load():
    bytecode = {
        "version": 1,
        "instructions": [
            {"op": "PUSH_INT", "arg": 42},
            {"op": "STORE", "arg": 0},
            {"op": "LOAD", "arg": 0},
            {"op": "PRINT"},
            {"op": "HALT"},
        ],
        "memory_types": ["int"],
        "source_map": {},
    }

    assert executar_bytecode(bytecode) == ["42"]

def test_jmp_pula_instrucoes():
    bytecode = {
        "version": 1,
        "instructions": [
            {"op": "JMP", "arg": 3},
            {"op": "PUSH_INT", "arg": 99},
            {"op": "PRINT"},
            {"op": "PUSH_INT", "arg": 7},
            {"op": "PRINT"},
            {"op": "HALT"},
        ],
        "memory_types": [],
        "source_map": {},
    }

    assert executar_bytecode(bytecode) == ["7"]