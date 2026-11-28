import json

from .bytecode import validar_bytecode
from .erros import ErroBytecode


def carregar_bytecode(caminho):
    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
    except (OSError, UnicodeError) as erro:
        raise ErroBytecode(f"não foi possível ler o bytecode: {erro}") from erro
    except json.JSONDecodeError as erro:
        raise ErroBytecode(f"JSON de bytecode inválido: {erro}") from erro

    return validar_bytecode(dados)
