from vm.maquina import executar_bytecode
import pytest
from vm.erros import ErroExecucao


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

def test_emite_saida_e_mantem_lista_de_resultados():
    bytecode = {
        "version": 1,
        "instructions": [
            {"op": "PUSH_INT", "arg": 5},
            {"op": "PRINT"},
            {"op": "PUSH_BOOL", "arg": False},
            {"op": "PRINT"},
            {"op": "HALT"},
        ],
        "memory_types": [],
        "source_map": {},
    }
    saida = []

    assert executar_bytecode(bytecode, emitir_saida=saida.append) == ["5", "false"]
    assert saida == ["5", "false"]


def test_emite_saida_antes_de_erro():
    bytecode = {
        "version": 1,
        "instructions": [
            {"op": "PUSH_INT", "arg": 1},
            {"op": "PRINT"},
            {"op": "PUSH_INT", "arg": 1},
            {"op": "PUSH_INT", "arg": 0},
            {"op": "DIV"},
            {"op": "HALT"},
        ],
        "memory_types": [],
        "source_map": {"4": {"line": 3, "column": 9}},
    }
    saida = []

    with pytest.raises(ErroExecucao, match="divisão por zero") as erro:
        executar_bytecode(bytecode, emitir_saida=saida.append)

    assert saida == ["1"]
    assert (erro.value.linha, erro.value.coluna) == (3, 9)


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

def test_jmp_false_com_true_continua():
    bytecode = {
        "version": 1,
        "instructions": [
            {"op": "PUSH_BOOL", "arg": True},
            {"op": "JMP_FALSE", "arg": 4},
            {"op": "PUSH_INT", "arg": 1},
            {"op": "PRINT"},
            {"op": "HALT"},
        ],
        "memory_types": [],
        "source_map": {},
    }
    assert executar_bytecode(bytecode) == ["1"]


def test_jmp_false_com_false_salva():
    bytecode = {
        "version": 1,
        "instructions": [
            {"op": "PUSH_BOOL", "arg": False},
            {"op": "JMP_FALSE", "arg": 3},
            {"op": "PUSH_INT", "arg": 1},
            {"op": "HALT"},
        ],
        "memory_types": [],
        "source_map": {},
    }
    assert executar_bytecode(bytecode) == []


def test_laco_com_varias_iteracoes():
    bytecode = {
        "version": 1,
        "instructions": [
            {"op": "PUSH_INT", "arg": 0},  
            {"op": "STORE", "arg": 0},
            {"op": "LOAD", "arg": 0},    
            {"op": "PUSH_INT", "arg": 3},
            {"op": "LT"},
            {"op": "JMP_FALSE", "arg": 13},
            {"op": "LOAD", "arg": 0},     
            {"op": "PRINT"},
            {"op": "LOAD", "arg": 0},     
            {"op": "PUSH_INT", "arg": 1},
            {"op": "ADD"},
            {"op": "STORE", "arg": 0},
            {"op": "JMP", "arg": 2},
            {"op": "HALT"},
        ],
        "memory_types": ["int"],
        "source_map": {},
    }
    assert executar_bytecode(bytecode) == ["0", "1", "2"]

def test_divisao_por_zero_preserva_posicao_da_instrucao():
    bytecode = {
        "version": 1,
        "instructions": [
            {"op": "PUSH_INT", "arg": 5},
            {"op": "PUSH_INT", "arg": 0},
            {"op": "DIV"},
            {"op": "HALT"},
        ],
        "memory_types": [],
        "source_map": {"2": {"line": 4, "column": 6}},
    }

    with pytest.raises(ErroExecucao) as erro:
        executar_bytecode(bytecode)

    assert (erro.value.linha, erro.value.coluna) == (4, 6)

def test_execucoes_consecutivas_comecam_com_memoria_nova():
    bytecode = {
        "version": 1,
        "instructions": [
            {"op": "PUSH_INT", "arg": 8},
            {"op": "STORE", "arg": 0},
            {"op": "LOAD", "arg": 0},
            {"op": "PRINT"},
            {"op": "HALT"},
        ],
        "memory_types": ["int"],
        "source_map": {},
    }
    assert executar_bytecode(bytecode) == ["8"]
    assert executar_bytecode(bytecode) == ["8"]


@pytest.mark.parametrize(
    "instrucoes, memory_types, indice_erro, mensagem",
    [
        (
            [{"op": "LOAD", "arg": 1}, {"op": "HALT"}],
            ["int"],
            0,
            "endereço de memória inválido",
        ),
        (
            [{"op": "LOAD", "arg": 0}, {"op": "HALT"}],
            ["int"],
            0,
            "antes da escrita",
        ),
        (
            [
                {"op": "PUSH_BOOL", "arg": True},
                {"op": "STORE", "arg": 0},
                {"op": "HALT"},
            ],
            ["int"],
            1,
            "tipo incompatível",
        ),
        (
            [{"op": "PRINT"}, {"op": "HALT"}],
            [],
            0,
            "pilha insuficiente",
        ),
    ],
)
def test_erros_de_execucao_preservam_posicao(instrucoes, memory_types, indice_erro, mensagem):
    bytecode = {
        "version": 1,
        "instructions": instrucoes,
        "memory_types": memory_types,
        "source_map": {
            str(indice_erro): {"line": 4, "column": 6},
        },
    }

    with pytest.raises(ErroExecucao, match=mensagem) as erro:
        executar_bytecode(bytecode)

    assert (erro.value.linha, erro.value.coluna) == (4, 6)

def test_opcode_invalido_preserva_posicao():
    bytecode = {
        "version": 1,
        "instructions": [
            {"op": "NOPE"},
            {"op": "HALT"},
        ],
        "memory_types": [],
        "source_map": {"0": {"line": 2, "column": 4}},
    }

    with pytest.raises(ErroExecucao, match="instrução inválida") as erro:
        executar_bytecode(bytecode)

    assert (erro.value.linha, erro.value.coluna) == (2, 4)
