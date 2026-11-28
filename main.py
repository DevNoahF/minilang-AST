import sys
from pathlib import Path

from compilador import Lexer, Parser
from compilador.ast_nodes import formatar_ast
from compilador.diagnosticos import ExceptionSyntax
from compilador.semantica import AnalisadorSemantico, formatar_tabelas


def run(source):
    tokens, diagnostics = Lexer(source).scan_tokens()
    if diagnostics:
        for diagnostic in diagnostics:
            print(
                f"Erro lexico na linha {diagnostic.line}, "
                f"coluna {diagnostic.column}: {diagnostic.message}",
                file=sys.stderr,
            )
        return 1

    try:
        ast = Parser(tokens).programa()
    except ExceptionSyntax as error:
        print(error, file=sys.stderr)
        return 1

    analise = AnalisadorSemantico().analisar(ast)
    print("TABELAS DE SÍMBOLOS")
    print(formatar_tabelas(analise.escopos))
    print("\nAST ANOTADA")
    print(formatar_ast(ast, anotada=True))
    print("\nDIAGNÓSTICOS")
    if analise.diagnosticos:
        for diagnostico in analise.diagnosticos:
            print(diagnostico)
        return 1
    print("Nenhum erro semântico.")
    return 0


def main(argv):
    if len(argv) != 2:
        print("Uso: python main.py <arquivo.min>", file=sys.stderr)
        return 2
    try:
        source = Path(argv[1]).read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        print(f"Erro ao ler arquivo: {error}", file=sys.stderr)
        return 2
    return run(source)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
