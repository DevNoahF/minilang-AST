from .erros import ErroBytecode

ARGUMENTO_POR_OPCODE = {
    "ADD": None,
    "SUB": None,
    "MUL": None,
    "DIV": None,
    "LT": None,
    "LE": None,
    "GT": None,
    "GE": None,
    "EQ": None,
    "NE": None,
    "AND": None,
    "OR": None,
    "PRINT": None,
    "HALT": None,
    "PUSH_INT": "int",
    "PUSH_BOOL": "bool",
    "LOAD": "endereco",
    "STORE": "endereco",
    "JMP": "salto",
    "JMP_FALSE": "salto",
}


def validar_bytecode(dados):
    if type(dados) is not dict:
        raise ErroBytecode("a raiz do bytecode deve ser um objeto")

    campos = {"version", "instructions", "memory_types", "source_map"}
    faltando = campos - dados.keys()
    if faltando:
        raise ErroBytecode(f"campos ausentes: {', '.join(sorted(faltando))}")

    if type(dados["version"]) is not int or dados["version"] != 1:
        raise ErroBytecode("versão de bytecode não suportada")

    instrucoes = dados["instructions"]
    if type(instrucoes) is not list or not instrucoes:
        raise ErroBytecode("instructions deve ser uma lista não vazia")

    tipos_memoria = dados["memory_types"]
    if type(tipos_memoria) is not list or any(
        tipo not in ("int", "bool") for tipo in tipos_memoria
    ):
        raise ErroBytecode("memory_types só pode conter int ou bool")

    if type(dados["source_map"]) is not dict:
        raise ErroBytecode("source_map deve ser um objeto")

    for indice, instrucao in enumerate(instrucoes):
        _validar_instrucao(instrucao, indice)

    if instrucoes[-1].get("op") != "HALT":
        raise ErroBytecode("a última instrução deve ser HALT")
    return dados


def _validar_instrucao(instrucao, indice):
    if type(instrucao) is not dict:
        raise ErroBytecode(f"instrução {indice} deve ser um objeto")

    opcode = instrucao.get("op")
    if type(opcode) is not str or opcode not in ARGUMENTO_POR_OPCODE:
        raise ErroBytecode(f"instrução inválida no índice {indice}: {opcode}")

    tipo_argumento = ARGUMENTO_POR_OPCODE[opcode]
    tem_argumento = "arg" in instrucao
    if (tipo_argumento is None and tem_argumento) or (
        tipo_argumento is not None and not tem_argumento
    ):
        raise ErroBytecode(f"argumento inválido para {opcode} no índice {indice}")

    if tipo_argumento == "int" and type(instrucao["arg"]) is not int:
        raise ErroBytecode(f"{opcode} exige argumento inteiro")
    if tipo_argumento == "bool" and type(instrucao["arg"]) is not bool:
        raise ErroBytecode(f"{opcode} exige argumento booleano")
    if tipo_argumento in ("endereco", "salto") and type(
        instrucao["arg"]
    ) is not int:
        raise ErroBytecode(f"{opcode} exige argumento inteiro")
