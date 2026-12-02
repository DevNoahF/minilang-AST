import argparse

from .carregador import carregar_bytecode
from .erros import ErroBytecode, ErroExecucao
from .maquina import executar_bytecode


def main():
    parser = argparse.ArgumentParser(description="Executa um arquivo MiniLang .bc")
    parser.add_argument("arquivo", help="caminho do arquivo .bc")
    args = parser.parse_args()

    try:
        bytecode = carregar_bytecode(args.arquivo)
        executar_bytecode(bytecode, emitir_saida=print)
    except (ErroBytecode, ErroExecucao) as erro:
        parser.exit(1, f"{erro}\n")


if __name__ == "__main__":
    main()
