import argparse
import sys
from pathlib import Path

from compilador import Lexer, Parser
from compilador.ast_nodes import formatar_ast
from compilador.diagnosticos import ExceptionSyntax
from compilador.semantica import AnalisadorSemantico, formatar_tabelas

COMANDOS = ("compile", "run", "exec", "inspect")
DIRETORIO_BYTECODE = Path(__file__).resolve().parent / "generated_bytecodes"




def _ler_arquivo(caminho):
    try:
        return Path(caminho).read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        print(f"Erro ao ler arquivo: {error}", file=sys.stderr)
        return None


def _frontend(source):
    """Lexer + parser + semantica.

    Devolve (tokens, ast, analise). Em erro lexico ou sintatico, ast e
    analise ficam None (e a mensagem ja foi impressa em stderr).
    Erros semanticos ficam em analise.diagnosticos.
    """
    tokens, diagnostics = Lexer(source).scan_tokens()
    if diagnostics:
        for diagnostic in diagnostics:
            print(
                f"Erro lexico na linha {diagnostic.line}, "
                f"coluna {diagnostic.column}: {diagnostic.message}",
                file=sys.stderr,
            )
        return tokens, None, None

    try:
        ast = Parser(tokens).programa()
    except ExceptionSyntax as error:
        print(error, file=sys.stderr)
        return tokens, None, None

    analise = AnalisadorSemantico().analisar(ast)
    return tokens, ast, analise


def _gerar(ast):
    """AST anotada -> (RI, bytecode). Devolve None se o bytecode falhar."""
   
    from compilador.gerador_bytecode import ExceptionBytecode, gerar_bytecode
    from compilador.diagnosticos import ExceptionRepresentacaoIntermediaria
    from compilador.representacao_intermediaria import (
        gerar_representacao_intermediaria,
    )

    try:
        ri = gerar_representacao_intermediaria(ast)
        bytecode = gerar_bytecode(ri)
    except (ExceptionRepresentacaoIntermediaria, ExceptionBytecode) as error:
        print(error, file=sys.stderr)
        return None
    return ri, bytecode


def _compilar(source):
    """Pipeline completo ate o bytecode. Devolve (ri, bytecode) ou None.

    So gera RI/bytecode se nao houver erro lexico, sintatico ou semantico.
    """
    _, ast, analise = _frontend(source)
    if analise is None:
        return None
    if analise.diagnosticos:
        for diagnostico in analise.diagnosticos:
            print(diagnostico, file=sys.stderr)
        return None
    return _gerar(ast)


def _executar_bc(caminho):
    """Executa um .bc usando somente a VM (sem compilador, AST ou fonte)."""
    from vm.carregador import carregar_bytecode
    from vm.erros import ErroBytecode

    try:
        bytecode = carregar_bytecode(str(caminho))
    except ErroBytecode as erro:
        print(erro, file=sys.stderr)
        return 1

    return _executar_bytecode(bytecode)


def _executar_bytecode(bytecode):
    from vm.erros import ErroBytecode, ErroExecucao
    from vm.maquina import executar_bytecode

    try:
        saida = executar_bytecode(bytecode)
    except (ErroBytecode, ErroExecucao) as erro:
        print(erro, file=sys.stderr)
        return 1

    for linha in saida:
        print(linha)
    return 0


def run(source):
    _, ast, analise = _frontend(source)
    if analise is None:
        return 1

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


def _cmd_compile(args):
    source = _ler_arquivo(args.arquivo)
    if source is None:
        return 2
    resultado = _compilar(source)
    if resultado is None:
        return 1
    _, bytecode = resultado

    from compilador.bytecode_io import salvar_bytecode

    saida = (
        Path(args.saida)
        if args.saida
        else DIRETORIO_BYTECODE / f"{Path(args.arquivo).stem}.bc"
    )
    try:
        saida.parent.mkdir(parents=True, exist_ok=True)
        salvar_bytecode(bytecode, str(saida))
    except OSError as error:
        print(f"Erro ao salvar bytecode: {error}", file=sys.stderr)
        return 2
    print(f"Bytecode gerado em {saida}")
    return 0


def _cmd_run(args):
    return _executar_bc(args.arquivo)


def _cmd_exec(args):
    source = _ler_arquivo(args.arquivo)
    if source is None:
        return 2
    resultado = _compilar(source)
    if resultado is None:
        return 1
    _, bytecode = resultado

    return _executar_bytecode(bytecode)


def _cmd_inspect(args):
    source = _ler_arquivo(args.arquivo)
    if source is None:
        return 2

    tudo = not (args.tokens or args.ast or args.symbols or args.ri or args.bc)
    tokens, ast, analise = _frontend(source)
    if analise is None:
        return 1

    def secao(titulo, texto):
        print(f"=== {titulo} ===")
        print(texto)
        print()

    if tudo or args.tokens:
        secao("TOKENS", "\n".join(str(token) for token in tokens))
    if tudo or args.ast:
        secao("AST ANOTADA", formatar_ast(ast, anotada=True))
    if tudo or args.symbols:
        secao("SÍMBOLOS E TIPOS", formatar_tabelas(analise.escopos))

    if analise.diagnosticos:
        for diagnostico in analise.diagnosticos:
            print(diagnostico, file=sys.stderr)
        return 1

    if tudo or args.ri or args.bc:
        resultado = _gerar(ast)
        if resultado is None:
            return 1
        ri, bytecode = resultado

        from compilador.bytecode_io import formatar_bytecode
        from compilador.representacao_intermediaria import (
            formatar_representacao_intermediaria,
        )

        if tudo or args.ri:
            secao("REPRESENTAÇÃO INTERMEDIÁRIA", formatar_representacao_intermediaria(ri))
        if tudo or args.bc:
            secao("BYTECODE", formatar_bytecode(bytecode))
    return 0


def _montar_parser():
    parser = argparse.ArgumentParser(prog="main.py", description="Compilador MiniLang")
    sub = parser.add_subparsers(dest="comando", required=True)

    p = sub.add_parser("compile", help="compila um .min e gera o .bc")
    p.add_argument("arquivo", help="programa .min")
    p.add_argument(
        "-o",
        "--saida",
        help="caminho do .bc (padrão: generated_bytecodes/<nome>.bc)",
    )
    p.set_defaults(func=_cmd_compile)

    p = sub.add_parser("run", help="executa um .bc na VM")
    p.add_argument("arquivo", help="arquivo .bc")
    p.set_defaults(func=_cmd_run)

    p = sub.add_parser("exec", help="compila e executa um .min")
    p.add_argument("arquivo", help="programa .min")
    p.set_defaults(func=_cmd_exec)

    p = sub.add_parser("inspect", help="mostra as etapas da compilacao")
    p.add_argument("arquivo", help="programa .min")
    p.add_argument("--tokens", action="store_true")
    p.add_argument("--ast", action="store_true")
    p.add_argument("--symbols", action="store_true")
    p.add_argument("--ri", action="store_true")
    p.add_argument("--bc", action="store_true")
    p.set_defaults(func=_cmd_inspect)
    return parser


def main(argv):
    if len(argv) >= 2 and argv[1] in COMANDOS:
        try:
            args = _montar_parser().parse_args(argv[1:])
        except SystemExit as saida:
            return saida.code if isinstance(saida.code, int) else 0
        return args.func(args)

  
    if len(argv) != 2:
        print(
            "Uso: python main.py <arquivo.min>\n"
            "     python main.py compile <arquivo.min> [-o saida.bc]\n"
            "     python main.py run <arquivo.bc>\n"
            "     python main.py exec <arquivo.min>\n"
            "     python main.py inspect <arquivo.min> "
            "[--tokens] [--ast] [--symbols] [--ri] [--bc]",
            file=sys.stderr,
        )
        return 2
    source = _ler_arquivo(argv[1])
    if source is None:
        return 2
    return run(source)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
