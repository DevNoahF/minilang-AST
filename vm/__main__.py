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
        saida = executar_bytecode(bytecode)
    except (ErroBytecode, ErroExecucao) as erro:
        parser.exit(1, f"{erro}\n")

    for linha in saida:
        print(linha)


if __name__ == "__main__":
    main()
