import argparse
import sys
from pathlib import Path

from compilador.ast_nodes import formatar_ast
from compilador.compilacao import analisar_fonte, compilar, gerar_codigo
from compilador.semantica import formatar_tabelas

COMANDOS = ("compile", "run", "exec", "inspect")
DIRETORIO_BYTECODE = Path(__file__).resolve().parent / "generated_bytecodes"


def _ler_arquivo(caminho):
    try:
        return Path(caminho).read_text(encoding="utf-8")
    except (OSError, UnicodeError) as erro:
        print(f"Erro ao ler arquivo: {erro}", file=sys.stderr)
        return None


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


def run(fonte):
    _, ast, analise = analisar_fonte(fonte)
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
    fonte = _ler_arquivo(args.arquivo)
    if fonte is None:
        return 2
    resultado = compilar(fonte)
    if resultado is None:
        return 1
    _, bytecode = resultado

    from compilador.bytecode_io import salvar_bytecode

    if args.saida:
        saida = Path(args.saida)
    else:
        saida = DIRETORIO_BYTECODE / f"{Path(args.arquivo).stem}.bc"
    try:
        saida.parent.mkdir(parents=True, exist_ok=True)
        salvar_bytecode(bytecode, str(saida))
    except OSError as erro:
        print(f"Erro ao salvar bytecode: {erro}", file=sys.stderr)
        return 2
    print(f"Bytecode gerado em {saida}")
    return 0


def _cmd_run(args):
    return _executar_bc(args.arquivo)


def _cmd_exec(args):
    fonte = _ler_arquivo(args.arquivo)
    if fonte is None:
        return 2
    resultado = compilar(fonte)
    if resultado is None:
        return 1
    _, bytecode = resultado

    return _executar_bytecode(bytecode)


def _mostrar_secao(titulo, texto):
    print(f"=== {titulo} ===")
    print(texto)
    print()


def _cmd_inspect(args):
    fonte = _ler_arquivo(args.arquivo)
    if fonte is None:
        return 2

    tudo = not (args.tokens or args.ast or args.symbols or args.ri or args.bc)
    tokens, ast, analise = analisar_fonte(fonte)
    if analise is None:
        return 1

    if tudo or args.tokens:
        _mostrar_secao("TOKENS", "\n".join(str(token) for token in tokens))
    if tudo or args.ast:
        _mostrar_secao("AST ANOTADA", formatar_ast(ast, anotada=True))
    if tudo or args.symbols:
        _mostrar_secao("SÍMBOLOS E TIPOS", formatar_tabelas(analise.escopos))

    if analise.diagnosticos:
        for diagnostico in analise.diagnosticos:
            print(diagnostico, file=sys.stderr)
        return 1

    if tudo or args.ri or args.bc:
        resultado = gerar_codigo(ast)
        if resultado is None:
            return 1
        ri, bytecode = resultado

        from compilador.bytecode_io import formatar_bytecode
        from compilador.representacao_intermediaria import (
            formatar_representacao_intermediaria,
        )

        if tudo or args.ri:
            _mostrar_secao(
                "REPRESENTAÇÃO INTERMEDIÁRIA",
                formatar_representacao_intermediaria(ri),
            )
        if tudo or args.bc:
            _mostrar_secao("BYTECODE", formatar_bytecode(bytecode))
    return 0


def _montar_parser():
    parser = argparse.ArgumentParser(prog="main.py", description="Compilador MiniLang")
    comandos = parser.add_subparsers(dest="comando", required=True)

    comando = comandos.add_parser("compile", help="compila um .min e gera o .bc")
    comando.add_argument("arquivo", help="programa .min")
    comando.add_argument(
        "-o",
        "--saida",
        help="caminho do .bc (padrão: generated_bytecodes/<nome>.bc)",
    )
    comando.set_defaults(func=_cmd_compile)

    comando = comandos.add_parser("run", help="executa um .bc na VM")
    comando.add_argument("arquivo", help="arquivo .bc")
    comando.set_defaults(func=_cmd_run)

    comando = comandos.add_parser("exec", help="compila e executa um .min")
    comando.add_argument("arquivo", help="programa .min")
    comando.set_defaults(func=_cmd_exec)

    comando = comandos.add_parser("inspect", help="mostra as etapas da compilacao")
    comando.add_argument("arquivo", help="programa .min")
    comando.add_argument("--tokens", action="store_true")
    comando.add_argument("--ast", action="store_true")
    comando.add_argument("--symbols", action="store_true")
    comando.add_argument("--ri", action="store_true")
    comando.add_argument("--bc", action="store_true")
    comando.set_defaults(func=_cmd_inspect)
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
    fonte = _ler_arquivo(argv[1])
    if fonte is None:
        return 2
    return run(fonte)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
